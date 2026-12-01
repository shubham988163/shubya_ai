"""Unit tests for Fyers JWT expiry, 06:00 IST reset, -16 recovery, and 429 rate-limit backoff."""
from __future__ import annotations

import base64
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from trading.fno import fyers as F


def _make_jwt(exp_epoch: int) -> str:
    hdr = base64.urlsafe_b64encode(b'{"alg":"HS256"}').decode().rstrip("=")
    pld = base64.urlsafe_b64encode(json.dumps({"exp": exp_epoch}).encode()).decode().rstrip("=")
    return f"APPID-100:{hdr}.{pld}.sig"


def _reset_fyers_caches():
    F._STATUS_CACHE = None
    F._RATE_LIMIT_UNTIL = 0.0
    F._AUTO_LOGIN_LAST_ATTEMPT = 0.0
    F._AUTO_LOGIN_429_UNTIL = 0.0


def test_is_token_expired_detects_jwt_exp_and_0600_ist_reset():
    # Simulate 2026-12-01 05:02 IST -> token expires at 06:00 IST
    created_0502 = datetime(2026, 12, 1, 5, 2, tzinfo=F.IST)
    exp_0600 = int(datetime(2026, 12, 1, 6, 0, tzinfo=F.IST).timestamp())
    tok = _make_jwt(exp_0600)

    # At 05:30 IST -> valid
    t_0530 = datetime(2026, 12, 1, 5, 30, tzinfo=F.IST).timestamp()
    assert F._is_token_expired(tok, created_0502.isoformat(), now_ts=t_0530) is False

    # At 06:01 IST -> expired (both JWT exp and 06:00 cutoff)
    t_0601 = datetime(2026, 12, 1, 6, 1, tzinfo=F.IST).timestamp()
    assert F._is_token_expired(tok, created_0502.isoformat(), now_ts=t_0601) is True

    # Non-JWT token still fails the 06:00 IST cutoff check if created at 05:02 IST
    assert F._is_token_expired("opaque-token", created_0502.isoformat(), now_ts=t_0601) is True

    # Fresh token created at 06:05 IST with next-day 06:00 IST exp -> valid
    created_0605 = datetime(2026, 12, 1, 6, 5, tzinfo=F.IST)
    exp_next = int(datetime(2026, 12, 2, 6, 0, tzinfo=F.IST).timestamp())
    fresh_tok = _make_jwt(exp_next)
    assert F._is_token_expired(fresh_tok, created_0605.isoformat(), now_ts=t_0605_check(created_0605)) is False


def t_0605_check(dt: datetime) -> float:
    return (dt + timedelta(hours=3)).timestamp()


def test_read_token_file_invalidates_expired_jwt(tmp_path: Path, monkeypatch):
    _reset_fyers_caches()
    tok_path = tmp_path / "fyers_token.json"
    monkeypatch.setattr(F, "FYERS_TOKEN_PATH", tok_path)

    today = datetime.now(F.IST).strftime("%Y-%m-%d")
    expired_tok = _make_jwt(int(time.time()) - 600)
    tok_path.write_text(json.dumps({
        "access_token": expired_tok,
        "date": today,
        "created_at": (datetime.now(F.IST) - timedelta(hours=4)).isoformat(),
        "profile": {"name": "Test"},
    }))

    tok, prof = F._read_token_file()
    assert tok is None and prof is None
    assert not tok_path.exists()


def test_status_recovers_from_code_minus_16_and_caches(tmp_path: Path, monkeypatch):
    _reset_fyers_caches()
    tok_path = tmp_path / "fyers_token.json"
    monkeypatch.setattr(F, "FYERS_TOKEN_PATH", tok_path)

    today = datetime.now(F.IST).strftime("%Y-%m-%d")
    exp_future = int(time.time()) + 36000
    tok_path.write_text(json.dumps({
        "access_token": _make_jwt(exp_future),
        "date": today,
        "created_at": datetime.now(F.IST).isoformat(),
        "profile": {"name": "Shubham"},
    }))

    calls = {"profile": 0, "totp": 0}

    class FakeModel:
        def get_profile(self):
            calls["profile"] += 1
            if calls["profile"] == 1:
                return {"s": "error", "code": -16, "message": "Token is Invalid or Expired"}
            return {"s": "ok", "data": {"name": "Shubham Refreshed"}}

    def fake_auto_login(force: bool = False):
        calls["totp"] += 1
        tok_path.write_text(json.dumps({
            "access_token": _make_jwt(exp_future),
            "date": today,
            "created_at": datetime.now(F.IST).isoformat(),
            "profile": {"name": "Shubham Refreshed"},
        }))
        return {"access_token": "new", "profile": {"name": "Shubham Refreshed"}}

    client = F.FyersClient()
    monkeypatch.setattr(client, "_get_direct_model", lambda: FakeModel() if tok_path.exists() else None)
    monkeypatch.setattr(F, "auto_login_totp", fake_auto_login)

    ok, msg = client.status()
    assert ok is True
    assert "Shubham Refreshed" in msg
    assert calls["totp"] == 1
    assert calls["profile"] == 2

    # Second immediate call hits status cache (no extra /profile API hit)
    ok2, _ = client.status()
    assert ok2 is True
    assert calls["profile"] == 2


def test_status_returns_false_when_refresh_fails_and_token_invalidated(tmp_path: Path, monkeypatch):
    _reset_fyers_caches()
    tok_path = tmp_path / "fyers_token.json"
    monkeypatch.setattr(F, "FYERS_TOKEN_PATH", tok_path)

    today = datetime.now(F.IST).strftime("%Y-%m-%d")
    tok_path.write_text(json.dumps({
        "access_token": _make_jwt(int(time.time()) + 36000),
        "date": today,
        "created_at": datetime.now(F.IST).isoformat(),
        "profile": {"name": "Shubham"},
    }))

    class DeadModel:
        def get_profile(self):
            return {"s": "error", "code": -16, "message": "Token is Invalid or Expired"}

    client = F.FyersClient()
    monkeypatch.setattr(client, "_get_direct_model", lambda: DeadModel() if tok_path.exists() else None)
    monkeypatch.setattr(F, "auto_login_totp", lambda force=False: None)

    ok, msg = client.status()
    assert ok is False
    assert "expired" in msg.lower()


def test_parse_fyers_json_sets_429_backoff():
    _reset_fyers_caches()

    class Fake429Resp:
        status_code = 429
        text = "<!doctype html><html>Too Many Requests</html>"

        def json(self):
            raise ValueError("Expecting value: line 1 column 1 (char 0)")

    try:
        F._parse_fyers_json(Fake429Resp(), "send_login_otp_v2")
        assert False, "Expected FyersError"
    except F.FyersError as exc:
        assert "429" in str(exc)
    assert F._AUTO_LOGIN_429_UNTIL > time.time() + 500
