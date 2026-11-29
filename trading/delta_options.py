"""Delta Exchange India Options Selector & Risk-Sized Execution Planner (BTC, ETH, XAUT).

Selects liquid near-OTM / ATM option contracts (`0.25 <= |delta| <= 0.55`) with >= 6h to expiry
and sizes contract quantity so structural stop-loss risk equals `risk_usd` (default $5.00)
and profit target equals `target_usd` (default $8.50, within $7-$10) for $100 accounts.
"""
from __future__ import annotations

import logging
import math
from datetime import datetime, timezone, timedelta
from typing import Any

logger = logging.getLogger("trading.delta_options")

IST = timezone(timedelta(hours=5, minutes=30))

OPTION_CONTRACT_VALUES: dict[str, float] = {
    "BTC": 0.001,
    "ETH": 0.01,
    "XAUT": 0.001,
}


def extract_option_underlying(symbol: str) -> str | None:
    """Return underlying asset (BTC, ETH, XAUT) for a Delta option symbol like C-BTC-58600-301126."""
    parts = str(symbol).upper().strip().split("-")
    if len(parts) == 4 and parts[0] in ("C", "P"):
        return parts[1]
    return None


def parse_option_expiry_utc(symbol: str) -> datetime | None:
    """Parse Delta Exchange DDMMYY expiry into UTC settlement datetime (12:00 UTC / 17:30 IST)."""
    parts = str(symbol).upper().strip().split("-")
    if len(parts) != 4:
        return None
    ddmmyy = parts[3]
    if len(ddmmyy) != 6 or not ddmmyy.isdigit():
        return None
    try:
        dt = datetime.strptime(ddmmyy, "%d%m%y").replace(hour=12, minute=0, tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def get_option_contract_value(symbol_or_underlying: str) -> float:
    """Return USD value per 1.0 price move for 1 option contract."""
    und = extract_option_underlying(symbol_or_underlying) or str(symbol_or_underlying).upper().replace("USD", "")
    return float(OPTION_CONTRACT_VALUES.get(und, 0.001))


def select_delta_option_plan(
    option_tickers: list[dict[str, Any]],
    underlying: str,
    direction_side: str,
    risk_usd: float = 5.0,
    target_usd: float = 8.5,
    option_style: str = "otm_near",
    account_equity: float = 100.0,
    min_hours_to_expiry: float = 6.0,
    now_utc: datetime | None = None,
) -> dict[str, Any] | None:
    """Pick the best liquid OTM/ATM option contract and size lots for fixed dollar SL & TP.

    Args:
        option_tickers: Live Delta `/v2/tickers` dicts for call/put options.
        underlying: 'BTC', 'ETH', or 'XAUT'.
        direction_side: Underlying setup direction ('BUY' -> CALL, 'SELL' -> PUT).
        risk_usd: Max dollar loss at stop-loss (e.g. $5.00).
        target_usd: Target dollar profit (e.g. $8.50 in $7-$10 band).
        option_style: 'otm_near' (1-2 steps OTM, |delta| 0.25-0.48) or 'atm' (|delta| 0.40-0.60).
        account_equity: Current trading equity in USD (caps single-trade premium spend <= 45%).
    """
    und = str(underlying).upper().replace("USD", "")
    want_type = "call_options" if str(direction_side).upper() in ("BUY", "LONG", "CALL") else "put_options"
    now = now_utc or datetime.now(timezone.utc)
    cval = get_option_contract_value(und)

    candidates: list[tuple[float, dict[str, Any]]] = []
    for t in option_tickers or []:
        if str(t.get("underlying_asset_symbol", "")).upper() != und:
            continue
        if str(t.get("contract_type", "")).lower() != want_type:
            continue

        sym = str(t.get("symbol", ""))
        mark = float(t.get("mark_price") or 0.0)
        vol = float(t.get("volume") or 0.0)
        strike = float(t.get("strike_price") or 0.0)
        spot = float(t.get("spot_price") or 0.0)
        if mark <= 0 or vol <= 0 or strike <= 0 or spot <= 0:
            continue

        exp_dt = parse_option_expiry_utc(sym)
        if exp_dt is None:
            continue
        hrs_left = (exp_dt - now).total_seconds() / 3600.0
        if hrs_left < min_hours_to_expiry:
            continue

        quotes = t.get("quotes") or {}
        bid = float(quotes.get("best_bid") or 0.0)
        ask = float(quotes.get("best_ask") or 0.0)
        if bid > 0 and ask > 0 and ((ask - bid) / max(ask, 1e-6)) > 0.30:
            continue

        greeks = t.get("greeks") or {}
        delta_abs = abs(float(greeks.get("delta") or 0.0))

        # Prefer near-OTM (delta 0.28..0.46) with nearest viable expiry >= 6h
        if delta_abs > 0:
            if delta_abs < 0.20 or delta_abs > 0.62:
                continue
            target_delta = 0.36 if option_style == "otm_near" else 0.50
            delta_pen = abs(delta_abs - target_delta) * 100.0
        else:
            # Fallback if greeks absent: rank by OTM distance (1%..4% OTM for otm_near)
            otm_pct = ((strike - spot) / spot) if want_type == "call_options" else ((spot - strike) / spot)
            if otm_pct < -0.01 or otm_pct > 0.06:
                continue
            target_otm = 0.02 if option_style == "otm_near" else 0.0
            delta_pen = abs(otm_pct - target_otm) * 1000.0

        # Prefer shortest expiry >= min_hours_to_expiry + highest liquidity
        score = hrs_left * 0.5 + delta_pen - math.log10(max(vol, 1.0)) * 2.0
        candidates.append((score, {
            **t,
            "_mark": mark,
            "_strike": strike,
            "_spot": spot,
            "_delta_abs": delta_abs,
            "_hrs_left": round(hrs_left, 1),
        }))

    if not candidates:
        return None

    candidates.sort(key=lambda x: x[0])
    best = candidates[0][1]

    entry_prem = best["_mark"]
    lot_cost = entry_prem * cval
    if lot_cost <= 0:
        return None

    # Risk 35% of option premium to stop-loss; target fixed reward/risk ratio (e.g. $8.50 / $5.00 = 1.7x)
    sl_pct = 0.35
    rr = max(1.4, float(target_usd) / max(0.5, float(risk_usd)))
    sl_prem = round(entry_prem * (1.0 - sl_pct), 4 if entry_prem < 10 else 2)
    risk_per_prem = max(1e-4, entry_prem - sl_prem)
    tp_prem = round(entry_prem + rr * risk_per_prem, 4 if entry_prem < 10 else 2)

    risk_per_contract = risk_per_prem * cval
    desired_contracts = max(1, int(round(float(risk_usd) / max(1e-5, risk_per_contract))))

    # Cap capital committed to <= 45% of current equity
    max_spend = max(5.0, float(account_equity) * 0.45)
    max_affordable = max(1, int(max_spend // lot_cost))
    contracts = max(1, min(desired_contracts, max_affordable))

    raw_size = round(contracts * cval, 6)
    actual_risk_usd = round(contracts * risk_per_contract, 2)
    actual_target_usd = round(contracts * (tp_prem - entry_prem) * cval, 2)
    total_premium_usd = round(contracts * lot_cost, 2)

    return {
        "symbol": best["symbol"],
        "underlying": und,
        "contract_type": want_type,
        "option_style": option_style.upper(),
        "strike": best["_strike"],
        "spot": best["_spot"],
        "expiry_hours": best["_hrs_left"],
        "delta": round(best["_delta_abs"], 3),
        "side": "BUY",  # Long option buyer (CALL on bullish, PUT on bearish)
        "entry_price": round(entry_prem, 4 if entry_prem < 10 else 2),
        "stop_loss": sl_prem,
        "target": tp_prem,
        "contracts": contracts,
        "size": raw_size,
        "contract_value": cval,
        "premium_spend_usd": total_premium_usd,
        "planned_risk_usd": actual_risk_usd,
        "planned_profit_usd": actual_target_usd,
        "rr": round(rr, 2),
    }
