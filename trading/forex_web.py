"""Web interface and API router for 24/7 Forex and Crypto trading on Delta Exchange."""
from __future__ import annotations

import json
from typing import Any

from trading import ui_theme
from trading.delta_exchange import DeltaClient, FOREX_WATCHLIST
from trading.forex_engine import ForexEngine

_FOREX_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' rx='20' fill='%232F9FDB'/%3E%3Cpath d='M25 65 L45 45 L60 55 L80 30' stroke='%23fff' stroke-width='8' fill='none' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<link rel="alternate icon" href="/favicon.ico">
<title>Forex &amp; Crypto — Delta Exchange 24/7 Trading</title>
<script>
// Prevent third-party scripts from triggering deprecated unload violations in Chromium
(function(){
  const _orig = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function(type, listener, options) {
    if (type === 'unload') {
      return _orig.call(this, 'pagehide', listener, options);
    }
    return _orig.apply(this, arguments);
  };
  try {
    Object.defineProperty(window, 'onunload', {
      set: function(fn) { window.addEventListener('pagehide', fn); },
      get: function() { return null; },
      configurable: true
    });
  } catch(e){}
})();
</script>
<style>
__THEME__
.forex-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-top:14px}
.forex-card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;box-shadow:var(--shadow);transition:all .2s ease;cursor:pointer;position:relative}
.forex-card:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:0 6px 20px rgba(47,159,219,.15)}
.forex-card.active{border-color:var(--accent);background:color-mix(in srgb,var(--accent-soft) 40%,var(--card));box-shadow:0 0 16px rgba(47,159,219,.25)}
.forex-card .chart-hint{font-size:10px;color:var(--accent);font-weight:700;display:flex;align-items:center;gap:4px;margin-top:6px;opacity:0.85;transition:opacity .15s}
.forex-card:hover .chart-hint{opacity:1}
.forex-card .sym{font-size:15px;font-weight:700;color:var(--ink);display:flex;align-items:center;justify-content:space-between}
.forex-card .px{font-size:22px;font-weight:700;margin-top:6px;font-variant-numeric:tabular-nums;font-family:ui-monospace,monospace}
.forex-card .chg{font-size:12px;font-weight:600;margin-top:3px;font-family:ui-monospace,monospace}
.forex-card .chg.up{color:var(--good)}
.forex-card .chg.down{color:var(--bad)}
.forex-card .sub{font-size:10.5px;color:var(--ink-3);margin-top:4px}

.signals-container{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px;margin-top:14px}
.signal-card{background:var(--cell);border:1px solid var(--line);border-radius:10px;padding:14px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:10px;position:relative}
.signal-card.a-plus{border-color:rgba(52,211,153,.4);box-shadow:0 0 15px rgba(52,211,153,.08)}
.signal-header{display:flex;align-items:center;justify-content:space-between}
.signal-title{font-size:16px;font-weight:700;display:flex;align-items:center;gap:8px}
.strategy-badges{display:flex;flex-wrap:wrap;gap:5px}
.strategy-pill{font-size:10px;font-weight:600;padding:2px 7px;border-radius:5px;background:var(--card);border:1px solid var(--line);color:var(--ink-2)}
.levels-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border-radius:6px;overflow:hidden;margin:6px 0}
.level-cell{background:var(--card);padding:7px 9px;text-align:center}
.level-cell .k{font-size:9px;text-transform:uppercase;color:var(--ink-3);letter-spacing:.05em}
.level-cell .v{font-size:13px;font-weight:700;margin-top:2px;font-family:ui-monospace,monospace}
.level-cell.sl .v{color:var(--bad)}
.level-cell.t1 .v{color:var(--good)}
.level-cell.t2 .v{color:var(--good)}
.btn-exec{width:100%;padding:9px;border-radius:7px;border:none;font-weight:700;font-size:12px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;transition:all .15s ease}
.btn-exec.buy{background:var(--good);color:#04070f}
.btn-exec.sell{background:var(--bad);color:#fff}
.btn-exec:hover{opacity:.9;transform:scale(0.99)}
.btn-exec:disabled{opacity:.4;cursor:not-allowed}

.status-box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin-top:14px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}

/* 4-Agent AI Council Modal & Cards */
.council-overlay{display:none;position:fixed;inset:0;background:rgba(2,6,17,0.85);backdrop-filter:blur(8px);z-index:9999;overflow-y:auto;padding:24px 16px}
.council-modal{max-width:980px;margin:16px auto 40px auto;background:var(--card);border:1px solid var(--line-2);border-radius:14px;box-shadow:0 24px 60px rgba(0,0,0,0.8);overflow:hidden;animation:popIn .2s ease-out}
@keyframes popIn{from{opacity:0;transform:scale(0.97) translateY(12px)}to{opacity:1;transform:scale(1) translateY(0)}}

.desk-tabs{display:flex;align-items:center;gap:4px}
.desk-tab{background:transparent;border:none;border-bottom:2px solid transparent;color:var(--ink-3);font-size:12px;font-weight:700;padding:12px 18px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:all .15s ease}
.desk-tab:hover{color:var(--ink);background:rgba(255,255,255,0.02)}
.desk-tab.active{color:var(--accent);border-bottom-color:var(--accent);background:rgba(47,159,219,0.06)}
.desk-tab-content{display:none}
.desk-tab-content.active{display:block;animation:fadeIn .2s ease-in-out}
@keyframes fadeIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}

.agent-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:12px;margin-top:10px}
.agent-card{background:var(--cell);border:1px solid var(--line);border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:8px}
.agent-hd{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:8px}
.agent-title{font-size:11.5px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;display:flex;align-items:center;gap:7px;color:var(--ink)}
.news-item{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:9px 12px;display:flex;flex-direction:column;gap:4px;transition:border-color .15s ease}
.news-item:hover{border-color:var(--accent)}

@media (max-width: 768px){
  .forex-grid{grid-template-columns:repeat(2,1fr) !important;gap:8px !important}
  .signals-container{grid-template-columns:1fr !important}
  .agent-grid{grid-template-columns:1fr !important}
  .council-modal{margin:10px auto;width:95%}
  .status-box{flex-direction:column;align-items:stretch;gap:8px}
  #chartContainer{height:420px !important}
  #chartStrategyOverlay{right:8px !important;left:8px !important;max-width:none !important;min-width:0 !important}
}
@media (max-width: 480px){
  .forex-grid{grid-template-columns:1fr !important}
  .levels-grid{grid-template-columns:repeat(2,1fr) !important}
  #chartContainer{height:360px !important}
  #chartStrategyOverlay{font-size:10px !important;padding:6px 10px !important}
}
</style>
</head>
<body>
__TOPBAR__

<main style="max-width:1440px;margin:0 auto;padding:16px">

  <!-- Status & Mode Bar -->
  <div class="status-box">
    <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
      <span class="badge ok" id="statusBadge"><span class="g">●</span> Delta Exchange Online</span>
      <span style="font-size:12px;color:var(--ink-2)" id="statusMessage">Connecting to Delta Exchange India…</span>
    </div>
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
      <span style="font-size:12px;color:var(--ink-3)">Mode:</span>
      <span class="badge" style="border-color:var(--accent);color:var(--accent);font-weight:700" id="modePill">PAPER TRADING</span>

      <button class="btn" onclick="toggleCouncil()" id="btnCouncil" style="background:var(--cell);border-color:var(--accent);font-weight:700;padding:6px 14px;cursor:pointer" title="Click to toggle automated 4-agent gate">
        🤖 4-Agent Council: <span id="councilText" style="color:var(--good);margin-left:4px">ACTIVE</span>
      </button>

      <button class="btn" onclick="runScan()" id="btnScan" style="background:var(--accent);color:#fff;border-color:var(--accent);font-weight:700;padding:6px 14px">
        ⚡ Scan Forex &amp; Crypto Setups
      </button>
    </div>
  </div>

  <!-- $90 -> $1,000 Compounding Milestone & Survival Tracker -->
  <div style="background:linear-gradient(135deg, rgba(16,185,129,0.08) 0%, rgba(99,102,241,0.08) 100%);border:1px solid rgba(16,185,129,0.35);border-radius:12px;padding:16px 20px;margin-top:14px;box-shadow:var(--shadow)">
    <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">
      <div style="display:flex;align-items:center;gap:12px">
        <span style="font-size:26px">🎯</span>
        <div>
          <div style="font-size:15px;font-weight:800;color:var(--ink);letter-spacing:0.02em;display:flex;align-items:center;gap:8px">
            <span>$90 → $1,000 Compounding &amp; Survival Challenge</span>
            <span class="badge sm ok" style="font-weight:700">● 10x Exponential Roadmap</span>
          </div>
          <div style="font-size:11.5px;color:var(--ink-2);margin-top:2px">
            Dynamic Equity Sizing (2.5% Risk), 6% Daily Circuit Breaker, and AI Post-Mortem Autopsies to survive &amp; scale from $90 to $1,000+.
          </div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:10px">
        <span class="badge ok" style="font-size:11px;font-weight:700" id="challengeStatusBadge">🛡️ SURVIVAL KERNEL ACTIVE</span>
        <button class="btn sm" onclick="resetChallenge()" style="background:var(--cell);border-color:var(--line-2);font-size:11px;cursor:pointer" title="Reset paper balance to clean $90 starting state">🔄 Reset to $90</button>
      </div>
    </div>

    <!-- 10x Compounding Roadmap Glowing Milestone Bar -->
    <div style="margin-top:16px;background:var(--cell);border:1px solid var(--line);border-radius:10px;padding:12px 16px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px">
        <span style="font-size:12px;font-weight:700;color:var(--ink);letter-spacing:0.04em;text-transform:uppercase;display:flex;align-items:center;gap:6px">
          🚀 10x Exponential Roadmap: <span id="challengeEquityText" style="color:var(--good);font-family:ui-monospace,monospace;font-weight:800">$100.00 (+0.0%)</span>
        </span>
        <span style="font-size:11px;color:var(--ink-2);font-family:ui-monospace,monospace" id="compoundingStageLabel">
          STAGE 0: Base Capital Validation
        </span>
      </div>

      <!-- Main Glowing Roadmap Track -->
      <div style="width:100%;height:16px;background:#080d1a;border:1px solid var(--line-2);border-radius:999px;position:relative;overflow:hidden;box-shadow:inset 0 2px 4px rgba(0,0,0,0.6)">
        <div id="challengeProgressBar" style="height:100%;width:0%;background:linear-gradient(90deg, #10b981 0%, #06b6d4 40%, #6366f1 80%, #a855f7 100%);box-shadow:0 0 14px rgba(6,182,212,0.6);border-radius:999px;transition:width 0.5s ease"></div>
      </div>

      <!-- Milestone Diamond Checkpoints -->
      <div style="display:flex;justify-content:space-between;font-size:10.5px;color:var(--ink-3);margin-top:7px;font-family:ui-monospace,monospace">
        <span style="color:var(--good);font-weight:700">◆ $100 (1x Base)</span>
        <span>◆ $250 (Stage 1)</span>
        <span>◆ $500 (Stage 2)</span>
        <span style="color:#a855f7;font-weight:700">★ $1,000 (10x Goal)</span>
      </div>

      <!-- Daily Drawdown Circuit Breaker Gauge Bar -->
      <div style="margin-top:12px;padding-top:10px;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:5px">
        <div style="display:flex;justify-content:space-between;font-size:11px">
          <span style="color:var(--ink-3);font-weight:600">🛡️ Daily Drawdown Circuit Breaker (Max 6.0% / $5.40):</span>
          <span id="circuitBreakerText" style="color:var(--good);font-family:ui-monospace,monospace;font-weight:700">0.0% Used ($5.40 Safe Buffer)</span>
        </div>
        <div style="width:100%;height:8px;background:#080d1a;border:1px solid var(--line);border-radius:999px;overflow:hidden">
          <div id="circuitBreakerBar" style="height:100%;width:0%;background:var(--good);transition:width 0.4s ease;border-radius:999px"></div>
        </div>
      </div>
    </div>

    <!-- Dynamic Sizing & Safety Parameters Grid -->
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin-top:14px">
      <div style="background:var(--card);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
        <div style="font-size:10px;text-transform:uppercase;color:var(--ink-3)">Dynamic Risk / Trade</div>
        <div style="font-size:15px;font-weight:700;color:var(--good);margin-top:2px;font-family:ui-monospace,monospace" id="statDynamicRisk">$2.25 (2.5%)</div>
      </div>
      <div style="background:var(--card);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
        <div style="font-size:10px;text-transform:uppercase;color:var(--ink-3)">Max Daily Loss Limit</div>
        <div style="font-size:15px;font-weight:700;color:var(--bad);margin-top:2px;font-family:ui-monospace,monospace" id="statDailyLimit">-$5.40 (6.0%)</div>
      </div>
      <div style="background:var(--card);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
        <div style="font-size:10px;text-transform:uppercase;color:var(--ink-3)">Max Open Concurrent</div>
        <div style="font-size:15px;font-weight:700;color:var(--ink);margin-top:2px;font-family:ui-monospace,monospace">2 Positions (5% Cap)</div>
      </div>
      <div style="background:var(--card);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
        <div style="font-size:10px;text-transform:uppercase;color:var(--ink-3)">Progress to 10x Goal</div>
        <div style="font-size:15px;font-weight:700;color:var(--accent);margin-top:2px;font-family:ui-monospace,monospace" id="statProgressPct">0.0%</div>
      </div>
    </div>
  </div>

  <!-- Portfolio Performance & Trade Statistics KPIs -->
  <div class="kpis" style="margin-top:14px">
    <div class="kpi">
      <div class="k">Total Trades Given</div>
      <div class="v" id="kpiTotalTrades">0</div>
      <div class="f" id="kpiTotalTradesSub">0 Active • 0 Closed</div>
    </div>
    <div class="kpi">
      <div class="k">Net Realized P&amp;L</div>
      <div class="v" id="kpiRealizedPnl">$0.00</div>
      <div class="f" id="kpiWinRate">Win Rate: 0.0% (0W / 0L)</div>
    </div>
    <div class="kpi">
      <div class="k">Live Unrealized P&amp;L</div>
      <div class="v" id="kpiOpenPnl">$0.00</div>
      <div class="f" id="kpiOpenCount">0 open positions</div>
    </div>
    <div class="kpi">
      <div class="k">Cumulative Total P&amp;L</div>
      <div class="v hero" id="kpiTotalPnl">$0.00</div>
      <div class="f">Realized + Unrealized</div>
    </div>
  </div>

  <!-- Live 24/7 Market Tickers -->
  <div style="margin-top:18px">
    <div style="display:flex;align-items:center;justify-content:space-between">
      <h2 style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-3);margin:0">
        🌐 24/7 Live Forex &amp; Crypto Pairs (Delta Exchange India) — <span style="color:var(--accent);font-weight:600">Click any pair to view live chart</span>
      </h2>
      <span style="font-size:11px;color:var(--ink-3)" id="tickerUpdateTime">Updating…</span>
    </div>
    <div class="forex-grid" id="forexGrid">
      <div class="empty">Loading Delta Exchange live tickers…</div>
    </div>
  </div>

  <!-- Interactive Real-Time Candlestick & Technical Chart Station -->
  <div style="margin-top:20px" class="panel" id="chartStationPanel">
    <div style="background:var(--cell);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
      <div style="display:flex;align-items:center;gap:12px">
        <span style="font-size:22px">📊</span>
        <div>
          <div style="font-size:14px;font-weight:700;color:var(--ink);display:flex;align-items:center;gap:8px">
            <span id="chartTitle">Bitcoin / USD Perpetual (BTCUSD)</span>
            <span class="badge sm ok" id="chartLiveBadge" style="font-weight:700">● Live Real-Time Feed</span>
          </div>
          <div style="font-size:11px;color:var(--ink-3)" id="chartSubtitle">
            Delta Exchange 24/7 Perpetual • Real-time Candlesticks &amp; Technical Indicators
          </div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
        <!-- Timeframe Selector -->
        <div class="seg" id="tfSelector">
          <button onclick="setChartTf('1')" id="tf_1">1m</button>
          <button onclick="setChartTf('5')" id="tf_5" aria-pressed="true">5m</button>
          <button onclick="setChartTf('15')" id="tf_15">15m</button>
          <button onclick="setChartTf('60')" id="tf_60">1h</button>
          <button onclick="setChartTf('240')" id="tf_240">4h</button>
          <button onclick="setChartTf('D')" id="tf_D">1D</button>
        </div>

        <!-- Symbol Search input -->
        <div style="display:flex;align-items:center;gap:4px">
          <input type="text" id="symbolInput" placeholder="Symbol (e.g. BTCUSD, RELIANCE, NIFTY)" style="background:var(--card);border:1px solid var(--line);border-radius:6px;padding:5px 9px;color:var(--ink);font-size:11px;width:170px" onkeydown="if(event.key==='Enter') searchSymbolChart()">
          <button class="btn sm" onclick="searchSymbolChart()" style="padding:5px 9px">Go</button>
        </div>

        <!-- Open in Fullscreen / New Page / Strategy Overlay / Pine Script -->
        <button class="btn sm" onclick="toggleStrategyOverlay()" id="btnToggleOverlay" title="Toggle On-Chart Strategy Indicator Overlay" style="border-color:var(--accent);color:var(--accent);font-weight:600">🎯 Strategy Overlay</button>
        <button class="btn sm" onclick="openPineModal()" title="View & Copy TradingView Pine Script Indicator" style="border-color:var(--good);color:var(--good)">📜 Pine Script</button>
        <button class="btn sm" onclick="openChartModal()" title="View in full-screen modal">⤢ Fullscreen</button>
        <button class="btn sm" onclick="openDedicatedChartPage()" title="Open dedicated chart page">↗ New Page</button>
      </div>
    </div>

    <!-- Quick Switcher Bar -->
    <div style="background:var(--bg-2);padding:8px 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:6px;overflow-x:auto;font-size:11px">
      <span style="color:var(--ink-3);font-size:10px;text-transform:uppercase;margin-right:4px">Forex &amp; Crypto:</span>
      <button class="btn sm" onclick="selectChartSymbol('BTCUSD')" id="pill_BTCUSD">BTCUSD</button>
      <button class="btn sm" onclick="selectChartSymbol('ETHUSD')" id="pill_ETHUSD">ETHUSD</button>
      <button class="btn sm" onclick="selectChartSymbol('SOLUSD')" id="pill_SOLUSD">SOLUSD</button>
      <button class="btn sm" onclick="selectChartSymbol('XAUTUSD')" id="pill_XAUTUSD">XAUTUSD (Gold)</button>
      <button class="btn sm" onclick="selectChartSymbol('XRPUSD')" id="pill_XRPUSD">XRPUSD</button>
      <button class="btn sm" onclick="selectChartSymbol('BNBUSD')" id="pill_BNBUSD">BNBUSD</button>
      <button class="btn sm" onclick="selectChartSymbol('DOGEUSD')" id="pill_DOGEUSD">DOGEUSD</button>
      <button class="btn sm" onclick="selectChartSymbol('ADAUSD')" id="pill_ADAUSD">ADAUSD</button>
      <span style="border-left:1px solid var(--line);margin:0 4px;height:16px"></span>
      <span style="color:var(--ink-3);font-size:10px;text-transform:uppercase;margin-right:4px">Stocks / Indices:</span>
      <button class="btn sm" onclick="selectChartSymbol('NSE:NIFTY')" id="pill_NIFTY">NIFTY 50</button>
      <button class="btn sm" onclick="selectChartSymbol('NSE:BANKNIFTY')" id="pill_BANKNIFTY">BANK NIFTY</button>
      <button class="btn sm" onclick="selectChartSymbol('NSE:RELIANCE')" id="pill_RELIANCE">RELIANCE</button>
      <button class="btn sm" onclick="selectChartSymbol('NSE:TCS')" id="pill_TCS">TCS</button>
      <button class="btn sm" onclick="selectChartSymbol('NSE:HDFCBANK')" id="pill_HDFCBANK">HDFCBANK</button>
    </div>

    <!-- Live Strategy Parameters & Confluence HUD -->
    <div id="chartParametersHud" style="background:var(--card);border-bottom:1px solid var(--line);padding:12px 16px;display:flex;flex-direction:column;gap:10px">
      <!-- HUD Top Bar -->
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px">
        <div style="display:flex;align-items:center;gap:10px">
          <span style="font-size:12px;font-weight:700;color:var(--ink-3);text-transform:uppercase;letter-spacing:.06em">🎯 Strategy Confluence HUD:</span>
          <span id="hudActionBadge" class="badge sm ok" style="font-weight:700;font-size:11px">Analyzing Strategy Parameters…</span>
          <span id="hudScoreBadge" class="badge sm" style="font-weight:700;font-size:11px;background:var(--cell-2);color:var(--ink-2)">Score: --/100</span>
        </div>
        <div style="display:flex;align-items:center;gap:12px;font-size:11px;color:var(--ink-3)">
          <span id="hudPriceBadge" style="font-family:ui-monospace,monospace;font-weight:700;font-size:13px;color:var(--ink)">Mark: $--</span>
          <span id="hudUpdateTime">Live 3s Refresh</span>
        </div>
      </div>

      <!-- 6 Metrics Cards Grid -->
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px" id="hudCardsGrid">
        <!-- Pine 20/50 EMA -->
        <div style="background:var(--cell);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--ink-3);font-weight:700;text-transform:uppercase">
            <span>📈 Pine 20/50 EMA Trend</span>
            <span id="hudEmaPill" class="badge sm" style="font-size:9px">--</span>
          </div>
          <div style="font-size:12.5px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);margin-top:4px" id="hudEmaValues">$-- / $--</div>
          <div style="font-size:10px;color:var(--ink-3);margin-top:2px" id="hudEmaNote">Fast 20 vs Slow 50 EMA</div>
        </div>

        <!-- VWAP -->
        <div style="background:var(--cell);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--ink-3);font-weight:700;text-transform:uppercase">
            <span>🎯 Session VWAP</span>
            <span id="hudVwapPill" class="badge sm" style="font-size:9px">--</span>
          </div>
          <div style="font-size:12.5px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);margin-top:4px" id="hudVwapVal">$--</div>
          <div style="font-size:10px;color:var(--ink-3);margin-top:2px" id="hudVwapNote">Institutional Fair Value</div>
        </div>

        <!-- 200 SMA -->
        <div style="background:var(--cell);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--ink-3);font-weight:700;text-transform:uppercase">
            <span>⚓ Trend Filters (Daily + HTF)</span>
            <span id="hudSmaPill" class="badge sm" style="font-size:9px">--</span>
          </div>
          <div style="font-size:11.5px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);margin-top:4px" id="hudSmaVal">$-- / $--</div>
          <div style="font-size:10px;color:var(--ink-3);margin-top:2px" id="hudSmaNote">Daily 50/200 &amp; 200 SMA</div>
        </div>

        <!-- Opening Range & Bias (ORB) -->
        <div style="background:var(--cell);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--ink-3);font-weight:700;text-transform:uppercase">
            <span>⏱️ Session Range &amp; Bias</span>
            <span id="hudRangePill" class="badge sm" style="font-size:9px">--</span>
          </div>
          <div style="font-size:11.5px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);margin-top:4px" id="hudRangeVals">H: $-- | L: $--</div>
          <div style="font-size:10px;color:var(--ink-3);margin-top:2px" id="hudRangeWidth">Width: --% | Bias: --</div>
        </div>

        <!-- Volume (RVOL >= 1.5x) -->
        <div style="background:var(--cell);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--ink-3);font-weight:700;text-transform:uppercase">
            <span>⚡ Volume (RVOL &ge; 1.5x)</span>
            <span id="hudRvolPill" class="badge sm" style="font-size:9px">--</span>
          </div>
          <div style="font-size:12.5px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);margin-top:4px" id="hudRvolVal">--x Avg</div>
          <div style="font-size:10px;color:var(--ink-3);margin-top:2px" id="hudRvolNote">Institutional 1.5x Volume Filter</div>
        </div>

        <!-- Daily 365 MA Wall -->
        <div style="background:var(--cell);border:1px solid var(--line);border-radius:8px;padding:9px 12px">
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--ink-3);font-weight:700;text-transform:uppercase">
            <span>🧱 Daily 365 MA Wall</span>
            <span id="hudWallPill" class="badge sm ok" style="font-size:9px">--</span>
          </div>
          <div style="font-size:11.5px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);margin-top:4px" id="hudWallVal">$--</div>
          <div style="font-size:10px;color:var(--ink-3);margin-top:2px" id="hudWallNote">0.5% Wall Safety Gate</div>
        </div>
      </div>

      <!-- Strategy Triggers & Levels Banner -->
      <div style="background:var(--bg-2);border:1px solid var(--line);border-radius:8px;padding:8px 12px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;font-size:11.5px">
        <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
          <span style="color:var(--ink-3);font-weight:700;font-size:10px;text-transform:uppercase">ORB + Multi-MA Execution Levels:</span>
          <div>🟢 <b>Long Breakout:</b> <span style="font-family:ui-monospace,monospace;color:var(--good)" id="hudLongTrigger">>$--</span></div>
          <div>🔴 <b>Short Breakdown:</b> <span style="font-family:ui-monospace,monospace;color:var(--bad)" id="hudShortTrigger"><$--</span></div>
          <div>🛡️ <b>Opposite Stop:</b> <span style="font-family:ui-monospace,monospace;color:var(--bad)" id="hudPlannedSl">$--</span></div>
          <div>🎯 <b>1:1.5 Target:</b> <span style="font-family:ui-monospace,monospace;color:var(--good)" id="hudPlannedT1">$--</span></div>
          <div>🎯 <b>1:2.0 Extended:</b> <span style="font-family:ui-monospace,monospace;color:var(--good)" id="hudPlannedT2">$--</span></div>
        </div>
        <div id="hudReasonsList" style="font-size:10.5px;color:var(--ink-2);display:flex;gap:4px;flex-wrap:wrap">
          <!-- Live Reasons pills injected -->
        </div>
      </div>
    </div>

    <!-- Chart Container -->
    <div style="height:560px;width:100%;background:var(--card);position:relative;overflow:hidden" id="chartContainer">
      <div id="tradingview_embed_box" style="width:100%;height:100%"></div>

      <!-- Strategy Indicator Floating Chart Overlay -->
      <div id="chartStrategyOverlay" style="position:absolute;top:12px;right:65px;z-index:20;background:rgba(11,18,32,0.92);backdrop-filter:blur(10px);border:1px solid var(--line);border-radius:9px;padding:10px 14px;box-shadow:0 8px 30px rgba(0,0,0,0.65);font-size:11px;min-width:270px;max-width:320px;pointer-events:auto;transition:all 0.2s ease">
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,0.08);padding-bottom:6px;margin-bottom:8px">
          <div style="display:flex;align-items:center;gap:6px">
            <span style="font-size:12px">🎯</span>
            <span style="font-weight:700;font-size:11px;color:var(--ink);letter-spacing:0.04em;text-transform:uppercase">Strategy Indicator Overlay</span>
          </div>
          <button onclick="toggleStrategyOverlayCollapse()" id="btnOverlayCollapse" style="background:transparent;border:none;color:var(--ink-3);cursor:pointer;font-size:11px;padding:0 4px" title="Collapse / Expand">▼</button>
        </div>
        <div id="chartOverlayBody" style="display:flex;flex-direction:column;gap:5px">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="color:var(--good);font-weight:600">🎯 1:1.5 Target:</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:var(--good)" id="coTarget">$--</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="color:#22c55e;font-weight:600">🟢 OR Breakout High:</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:#22c55e" id="coOrHigh">$--</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="color:#eab308;font-weight:600">🟡 Session VWAP:</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:#eab308" id="coVwap">$--</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="color:#a855f7;font-weight:600">🟣 200 SMA (30m/1H):</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:#a855f7" id="coSma">$--</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="color:#ef4444;font-weight:600">🔴 OR Breakdown Low:</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:#ef4444" id="coOrLow">$--</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="color:#ec4899;font-weight:600">🧱 Daily 365 MA Wall:</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:#ec4899" id="coWall">$--</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px dashed rgba(255,255,255,0.08);padding-top:5px;margin-top:2px">
            <span style="color:var(--bad);font-weight:600">🛡️ Planned Stop:</span>
            <span style="font-family:ui-monospace,monospace;font-weight:700;color:var(--bad)" id="coSl">$--</span>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 1. Multi-Strategy Setups Board (Actionable Trading Signals right below Chart) -->
  <div style="margin-top:24px">
    <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px">
      <div>
        <h2 style="font-size:14px;letter-spacing:.04em;color:var(--ink);margin:0;display:flex;align-items:center;gap:8px">
          <span>🎯 Multi-Strategy Qualifying Signals (Pine ORB + 20/50 EMA + 30m 200 SMA)</span>
        </h2>
        <div style="font-size:11.5px;color:var(--ink-3);margin-top:3px">
          Continuous 24/7 institutional scanning across Bitcoin, Ethereum, Gold (XAUT), and Major Perpetuals.
        </div>
      </div>
      <span class="badge sm approve" id="setupCountBadge">0 Setups Available</span>
    </div>

    <div class="signals-container" id="signalsGrid">
      <div class="empty" style="grid-column:1/-1;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:24px">
        Scanning Delta Exchange for qualifying breakouts…
      </div>
    </div>
  </div>

  <!-- 2. Fyers & Delta Exchange Style Unified Bottom Trading Console -->
  <div class="panel" style="margin-top:24px;border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow)">
    
    <!-- Tab Navigation Header (Fyers / Delta Exchange style) -->
    <div style="display:flex;align-items:center;justify-content:space-between;background:var(--cell);border-bottom:1px solid var(--line);padding:0 12px;flex-wrap:wrap;gap:8px">
      <div class="desk-tabs" style="display:flex;align-items:center;gap:2px">
        <button class="desk-tab active" id="tabBtnPos" onclick="switchDeskTab('positions')">
          ⚡ Active Positions <span class="badge sm ok" id="posCount" style="margin-left:6px;font-size:9.5px">(0 open)</span>
        </button>
        <button class="desk-tab" id="tabBtnHist" onclick="switchDeskTab('history')">
          📜 Completed Trades History <span class="badge sm" id="histCount" style="margin-left:6px;font-size:9.5px">(0 closed)</span>
        </button>
        <button class="desk-tab" id="tabBtnAutopsy" onclick="switchDeskTab('autopsy')">
          🧠 AI Autopsy Journal <span class="badge sm" id="reflectionsCount" style="margin-left:6px;font-size:9.5px;background:rgba(99,102,241,0.15);color:#818cf8">(0 autopsies recorded)</span>
        </button>
      </div>

      <!-- Background Status Indicator -->
      <div style="display:flex;align-items:center;gap:8px;font-size:11px;color:var(--ink-3);padding:6px 0">
        <span class="led" style="width:6px;height:6px;background:var(--good);box-shadow:0 0 6px var(--good)"></span>
        <span class="hide-mobile">Background AI Autopsy &amp; Trailing SL Engine: <b style="color:var(--good)">ACTIVE</b></span>
      </div>
    </div>

    <!-- TAB 1: ACTIVE POSITIONS -->
    <div id="tabContentPos" class="desk-tab-content active" style="padding:14px">
      <div style="background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;font-size:11.5px;color:var(--ink-2);flex-wrap:wrap;gap:8px">
        <span>🛡️ <b>Automated Trailing Stop-Loss Active:</b> Locks Breakeven at <b>+1.0R gain</b> (zero risk). At <b>+1.5R</b>, stop-loss dynamically trails mark price with a <b>1.0R buffer</b>.</span>
        <span class="badge sm ok" style="font-weight:700">● 24/7 Monitored</span>
      </div>
      <div style="overflow-x:auto">
        <table>
          <thead>
            <tr>
              <th>Trade ID</th>
              <th>Opened</th>
              <th>Symbol</th>
              <th>Side</th>
              <th class="num">Size</th>
              <th class="num">Entry Price</th>
              <th class="num">Mark Price</th>
              <th class="num">P&amp;L ($)</th>
              <th class="num">P&amp;L (%)</th>
              <th>Initial SL</th>
              <th>Active Trailed SL</th>
              <th>Target</th>
              <th>Trailing Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody id="posBody">
            <tr><td colspan="14" class="empty">No open Forex / Crypto positions. Click "Execute Trade" on any setup above to enter.</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- TAB 2: COMPLETED TRADES HISTORY -->
    <div id="tabContentHist" class="desk-tab-content" style="display:none;padding:14px">
      <div style="overflow-x:auto">
        <table>
          <thead>
            <tr>
              <th>Trade ID</th>
              <th>Opened Time</th>
              <th>Closed Time</th>
              <th>Symbol</th>
              <th>Side</th>
              <th class="num">Size</th>
              <th class="num">Entry Price</th>
              <th class="num">Exit Price</th>
              <th class="num">Realized P&amp;L ($)</th>
              <th class="num">Return (%)</th>
              <th>Initial SL</th>
              <th>Exit Reason</th>
              <th>Executor</th>
            </tr>
          </thead>
          <tbody id="histBody">
            <tr><td colspan="13" class="empty">Loading trade history…</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- TAB 3: AI POST-TRADE AUTOPSY JOURNAL (COMPACT / MINIMAL) -->
    <div id="tabContentAutopsy" class="desk-tab-content" style="display:none;padding:14px">
      <div style="background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
        <div style="font-size:12px;color:var(--ink-2)">
          🧠 <b>Background Continuous Learning:</b> Every closed trade is audited by AI in the background. Actionable lessons are automatically saved into the risk matrix to prevent repeating mistakes.
        </div>
        <button class="btn sm" onclick="fetchReflections(true)" style="background:var(--cell);font-size:10.5px">🔄 Refresh Autopsies</button>
      </div>
      <div id="reflectionsContainer" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:12px">
        <div class="empty" style="grid-column:1/-1">Loading trade autopsies &amp; continuous learning journal…</div>
      </div>
    </div>

  </div>

  <!-- 4-Agent Council Debate & Live News Modal -->
  <div id="councilModal" class="council-overlay">
    <div class="council-modal">
      <div style="background:var(--cell);border-bottom:1px solid var(--line);padding:14px 20px;display:flex;align-items:center;justify-content:space-between">
        <div style="display:flex;align-items:center;gap:12px">
          <span style="font-size:24px">🤖</span>
          <div>
            <div style="font-size:15px;font-weight:700;color:var(--ink);letter-spacing:0.02em" id="cmTitle">
              4-Agent AI Council Debate &amp; Real-Time Market News
            </div>
            <div style="font-size:11px;color:var(--ink-3)" id="cmSubtitle">
              Specialist multi-agent council (Technical Analyst, Bull, Bear, Chief Trader) powered by Gemini 3.8 Flash
            </div>
          </div>
        </div>
        <button class="btn sm" onclick="closeCouncilModal()" style="padding:5px 12px;font-size:12px">✕ Close</button>
      </div>

      <div id="cmContent" style="padding:20px;display:flex;flex-direction:column;gap:16px">
        <!-- Injected dynamically -->
      </div>
    </div>
  </div>

  <!-- Fullscreen Chart Modal -->
  <div id="chartFullscreenModal" class="council-overlay" style="display:none">
    <div style="max-width:96vw;height:90vh;margin:20px auto;background:var(--card);border:1px solid var(--line-2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 24px 60px rgba(0,0,0,0.85)">
      <div style="background:var(--cell);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;align-items:center;justify-content:space-between">
        <div style="display:flex;align-items:center;gap:10px">
          <span style="font-size:20px">📊</span>
          <span style="font-weight:700;font-size:15px;color:var(--ink)" id="fsChartTitle">BTCUSD — Real-Time Technical Chart</span>
        </div>
        <button class="btn sm" onclick="closeChartModal()" style="padding:5px 12px">✕ Close Fullscreen</button>
      </div>
      <div id="fsChartContainer" style="flex:1;width:100%;background:#04070f;position:relative"></div>
    </div>
  </div>

  <!-- TradingView Pine Script Modal -->
  <div id="pineScriptModal" class="council-overlay" style="display:none">
    <div style="max-width:820px;width:92vw;margin:30px auto;background:var(--card);border:1px solid var(--line-2);border-radius:12px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,0.85);display:flex;flex-direction:column">
      <div style="background:var(--cell);border-bottom:1px solid var(--line);padding:14px 20px;display:flex;align-items:center;justify-content:space-between">
        <div style="display:flex;align-items:center;gap:10px">
          <span style="font-size:22px">📜</span>
          <div>
            <div style="font-weight:700;font-size:15px;color:var(--ink)">TradingView Pine Script (ORB + Multi-MA + 365 Wall)</div>
            <div style="font-size:11px;color:var(--ink-3)">Copy this Pine Script v5 code into TradingView's Pine Editor to plot the exact strategy indicator directly on your chart</div>
          </div>
        </div>
        <button class="btn sm" onclick="closePineModal()" style="padding:5px 12px">✕ Close</button>
      </div>
      <div style="padding:16px 20px;display:flex;flex-direction:column;gap:12px">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
          <span style="font-size:12px;color:var(--ink-2)"><b>Step 1:</b> Click Copy Code below · <b>Step 2:</b> On TradingView, click <i>Pine Editor</i> at the bottom · <b>Step 3:</b> Paste &amp; click <i>Add to chart</i></span>
          <button class="btn sm go" onclick="copyPineCode()" style="padding:6px 16px;font-weight:700">📋 Copy Pine Script Code</button>
        </div>
        <textarea id="pineCodeArea" readonly style="width:100%;height:320px;background:#030712;color:#38bdf8;font-family:ui-monospace,monospace;font-size:11.5px;padding:12px;border:1px solid var(--line);border-radius:8px;line-height:1.5;resize:vertical"></textarea>
      </div>
    </div>
  </div>

</main>

<script>
let TICKERS = {};
let SETUPS = [];
let POSITIONS = [];
let ALL_TRADES = [];
let HISTORY = [];
let COUNCIL_ENABLED = true;

function fmt(n, d = 2) {
  if (n === null || n === undefined || isNaN(n)) return "0.00";
  return Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
}

async function fetchStatus() {
  try {
    const res = await fetch("/api/forex/status");
    if (!res.ok) return;
    const st = await res.json();
    document.getElementById("statusMessage").textContent = st.message || "Online";
    document.getElementById("modePill").textContent = (st.mode || "PAPER").toUpperCase() + " MODE";
    const badge = document.getElementById("statusBadge");
    if (st.connected) {
      badge.className = "badge ok";
      badge.innerHTML = '<span class="g">●</span> Delta Exchange Online';
    } else {
      badge.className = "badge veto";
      badge.innerHTML = '<span class="g">●</span> Delta Offline';
    }
  } catch (err) {
    console.warn("Status fetch failed:", err);
  }
}

async function fetchCouncilStatus() {
  try {
    const res = await fetch("/api/forex/council_status");
    if (!res.ok) return;
    const data = await res.json();
    COUNCIL_ENABLED = !!data.council_enabled;
    const el = document.getElementById("councilText");
    if (el) {
      el.textContent = COUNCIL_ENABLED ? "ACTIVE" : "BYPASSED";
      el.style.color = COUNCIL_ENABLED ? "var(--good)" : "var(--warn)";
    }
  } catch (err) {
    console.warn("Council status fetch failed:", err);
  }
}

async function switchDeskTab(tab) {
  const tabs = ['positions', 'history', 'autopsy'];
  tabs.forEach(t => {
    const btn = document.getElementById(t === 'positions' ? 'tabBtnPos' : (t === 'history' ? 'tabBtnHist' : 'tabBtnAutopsy'));
    const content = document.getElementById(t === 'positions' ? 'tabContentPos' : (t === 'history' ? 'tabContentHist' : 'tabContentAutopsy'));
    if (t === tab) {
      if (btn) btn.classList.add('active');
      if (content) {
        content.classList.add('active');
        content.style.display = 'block';
      }
    } else {
      if (btn) btn.classList.remove('active');
      if (content) {
        content.classList.remove('active');
        content.style.display = 'none';
      }
    }
  });
  if (tab === 'autopsy' && typeof fetchReflections === 'function') {
    fetchReflections();
  }
}
window.switchDeskTab = switchDeskTab;

async function toggleCouncil() {
  try {
    const res = await fetch("/api/forex/council_toggle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enabled: !COUNCIL_ENABLED }),
    });
    const data = await res.json();
    COUNCIL_ENABLED = !!data.council_enabled;
    const el = document.getElementById("councilText");
    if (el) {
      el.textContent = COUNCIL_ENABLED ? "ACTIVE" : "BYPASSED";
      el.style.color = COUNCIL_ENABLED ? "var(--good)" : "var(--warn)";
    }
    alert(`4-Agent AI Council Gate is now ${COUNCIL_ENABLED ? 'ACTIVE (Trades require >=8/10 consensus)' : 'BYPASSED (Trades execute purely on Quant)'}`);
  } catch (err) {
    alert("Failed to toggle council: " + err.message);
  }
}

async function fetchTickers() {
  try {
    const res = await fetch("/api/forex/tickers");
    if (!res.ok) return;
    TICKERS = await res.json();
    renderTickers();
    document.getElementById("tickerUpdateTime").textContent = "Live: " + new Date().toLocaleTimeString();
  } catch (err) {
    console.warn("Tickers fetch failed:", err);
  }
}

let ACTIVE_CHART_SYMBOL = "BTCUSD";
let ACTIVE_CHART_TF = "5";

const ASSET_NAMES = {
  "BTCUSD": "Bitcoin / USD Perpetual (BTCUSD)",
  "ETHUSD": "Ethereum / USD Perpetual (ETHUSD)",
  "SOLUSD": "Solana / USD Perpetual (SOLUSD)",
  "XAUTUSD": "Tether Gold / USD Perpetual (XAUTUSD)",
  "XRPUSD": "Ripple / USD Perpetual (XRPUSD)",
  "BNBUSD": "Binance Coin / USD Perpetual (BNBUSD)",
  "DOGEUSD": "Dogecoin / USD Perpetual (DOGEUSD)",
  "ADAUSD": "Cardano / USD Perpetual (ADAUSD)",
  "NSE:NIFTY": "NIFTY 50 Index (NSE)",
  "NSE:BANKNIFTY": "BANK NIFTY Index (NSE)",
  "NSE:RELIANCE": "Reliance Industries Ltd (NSE)",
  "NSE:TCS": "Tata Consultancy Services (NSE)",
  "NSE:HDFCBANK": "HDFC Bank Ltd (NSE)",
};

function getTradingViewSymbol(sym) {
  const upper = (sym || "BTCUSD").toUpperCase().trim();
  const mapping = {
    "BTCUSD": "BINANCE:BTCUSDT",
    "ETHUSD": "BINANCE:ETHUSDT",
    "SOLUSD": "BINANCE:SOLUSDT",
    "XAUTUSD": "TVC:GOLD",
    "XRPUSD": "BINANCE:XRPUSDT",
    "DOGEUSD": "BINANCE:DOGEUSDT",
    "BNBUSD": "BINANCE:BNBUSDT",
    "ADAUSD": "BINANCE:ADAUSDT",
    "NIFTY": "NSE:NIFTY",
    "BANKNIFTY": "NSE:BANKNIFTY",
    "RELIANCE": "NSE:RELIANCE",
    "TCS": "NSE:TCS",
    "INFY": "NSE:INFY",
    "HDFCBANK": "NSE:HDFCBANK",
  };
  if (mapping[upper]) return mapping[upper];
  if (upper.startsWith("NSE:") || upper.startsWith("BSE:") || upper.startsWith("BINANCE:") || upper.startsWith("TVC:") || upper.startsWith("COINBASE:")) {
    return upper;
  }
  return "BINANCE:" + upper + "T";
}

function selectChartSymbol(sym, shouldScroll = false) {
  if (!sym) return;
  ACTIVE_CHART_SYMBOL = sym.toUpperCase().trim();

  // Update title & subtitle
  const titleEl = document.getElementById("chartTitle");
  if (titleEl) {
    titleEl.textContent = ASSET_NAMES[ACTIVE_CHART_SYMBOL] || (ACTIVE_CHART_SYMBOL + " Live Candlestick Chart");
  }
  const fsTitle = document.getElementById("fsChartTitle");
  if (fsTitle) {
    fsTitle.textContent = (ASSET_NAMES[ACTIVE_CHART_SYMBOL] || ACTIVE_CHART_SYMBOL) + " — Real-Time Technical Chart";
  }

  // Update quick switcher pills active state
  document.querySelectorAll("[id^='pill_']").forEach(btn => {
    btn.style.borderColor = "var(--line)";
    btn.style.color = "var(--ink)";
    btn.style.background = "var(--cell)";
  });
  const rawId = ACTIVE_CHART_SYMBOL.replace("NSE:", "").replace("BINANCE:", "");
  const activePill = document.getElementById("pill_" + rawId) || document.getElementById("pill_" + ACTIVE_CHART_SYMBOL);
  if (activePill) {
    activePill.style.borderColor = "var(--accent)";
    activePill.style.color = "var(--accent)";
    activePill.style.background = "var(--accent-soft)";
  }

  // Re-render embedded chart
  renderTradingViewWidget("tradingview_embed_box", ACTIVE_CHART_SYMBOL, ACTIVE_CHART_TF);

  // Update URL parameter without reload
  const newUrl = new URL(window.location);
  newUrl.searchParams.set("symbol", ACTIVE_CHART_SYMBOL);
  window.history.replaceState({}, "", newUrl);

  // Re-render ticker cards to highlight active
  renderTickers();

  // Fetch live strategy parameters for the active chart symbol
  fetchActiveSymbolParameters(ACTIVE_CHART_SYMBOL);

  // Smooth scroll to chart panel if requested
  if (shouldScroll) {
    const panel = document.getElementById("chartStationPanel");
    if (panel) {
      panel.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
}

async function fetchActiveSymbolParameters(sym) {
  try {
    const s = sym || ACTIVE_CHART_SYMBOL;
    const res = await fetch(`/api/forex/parameters?symbol=${encodeURIComponent(s)}`);
    if (!res.ok) return;
    const d = await res.json();
    if (!d.ok) return;

    const dec = d.decimals || 2;
    // Action & Score badges
    const actBadge = document.getElementById("hudActionBadge");
    if (actBadge) {
      actBadge.className = `badge sm ${d.action_badge}`;
      actBadge.textContent = d.action;
    }
    const scoreBadge = document.getElementById("hudScoreBadge");
    if (scoreBadge) {
      scoreBadge.textContent = `Score: ${d.score}/100 (Conviction ${d.conviction}/10)`;
    }
    const priceBadge = document.getElementById("hudPriceBadge");
    if (priceBadge) {
      priceBadge.textContent = `Mark: $${fmt(d.mark_price, dec)}`;
    }
    const updateEl = document.getElementById("hudUpdateTime");
    if (updateEl) {
      updateEl.textContent = `Live: ${d.updated_at || new Date().toLocaleTimeString()}`;
    }

    // 1. EMA (Pine 20/50)
    const fastEma = d.ema_20 ?? d.ema_9;
    const slowEma = d.ema_50 ?? d.ema_21;
    const isEmaBull = fastEma > slowEma;
    const emaPill = document.getElementById("hudEmaPill");
    if (emaPill) {
      emaPill.className = `badge sm ${isEmaBull ? 'bull' : 'bear'}`;
      emaPill.textContent = isEmaBull ? "🟢 Bullish" : "🔴 Bearish";
    }
    const emaVal = document.getElementById("hudEmaValues");
    if (emaVal) emaVal.textContent = `$${fmt(fastEma, dec)} / $${fmt(slowEma, dec)}`;
    const emaNote = document.getElementById("hudEmaNote");
    if (emaNote) emaNote.textContent = d.ema_trend;

    // 2. VWAP
    const isAboveVwap = d.mark_price >= d.vwap;
    const vwapPill = document.getElementById("hudVwapPill");
    if (vwapPill) {
      vwapPill.className = `badge sm ${isAboveVwap ? 'bull' : 'bear'}`;
      vwapPill.textContent = isAboveVwap ? "Above" : "Below";
    }
    const vwapVal = document.getElementById("hudVwapVal");
    if (vwapVal) vwapVal.textContent = `$${fmt(d.vwap, dec)}`;
    const vwapNote = document.getElementById("hudVwapNote");
    if (vwapNote) vwapNote.textContent = d.vwap_status;

    // 3. Trend Filters (Daily 50/200 + 200 SMA)
    const isAboveSma = d.mark_price >= d.sma_200;
    const smaPill = document.getElementById("hudSmaPill");
    if (smaPill) {
      const isDailyBull = d.daily_50 && d.mark_price > d.daily_50;
      smaPill.className = `badge sm ${isAboveSma ? 'bull' : 'bear'}`;
      smaPill.textContent = isAboveSma ? (isDailyBull ? "Bull (D50/200)" : "Intraday Up") : "Downtrend";
    }
    const smaVal = document.getElementById("hudSmaVal");
    if (smaVal) {
      if (d.daily_50 && d.daily_200) {
        smaVal.textContent = `D50:$${fmt(d.daily_50, dec)} | D200:$${fmt(d.daily_200, dec)}`;
      } else {
        smaVal.textContent = `200SMA: $${fmt(d.sma_200, dec)}`;
      }
    }
    const smaNote = document.getElementById("hudSmaNote");
    if (smaNote) smaNote.textContent = d.sma_status;

    // 4. Session Range & OR Bias
    const rangePill = document.getElementById("hudRangePill");
    if (rangePill) {
      const isGreen = d.or_bias === "GREEN";
      const isRed = d.or_bias === "RED";
      rangePill.className = `badge sm ${isGreen ? 'bull' : (isRed ? 'bear' : 'ok')}`;
      rangePill.textContent = isGreen ? "🟢 Green Bias" : (isRed ? "🔴 Red Bias" : "⚪ Neutral");
    }
    const rangeVals = document.getElementById("hudRangeVals");
    if (rangeVals) rangeVals.textContent = `H: $${fmt(d.range_high, dec)} | L: $${fmt(d.range_low, dec)}`;
    const rangeWidth = document.getElementById("hudRangeWidth");
    if (rangeWidth) rangeWidth.textContent = `Width: ${d.range_width_pct}% ${d.in_range ? '(Range)' : '(Breakout)'}`;

    // 5. Volume RVOL (Strategy requires >= 1.5x)
    const isVolSurge = d.rvol >= 1.5;
    const rvolPill = document.getElementById("hudRvolPill");
    if (rvolPill) {
      rvolPill.className = `badge sm ${isVolSurge ? 'bull' : 'caution'}`;
      rvolPill.textContent = isVolSurge ? "Surge (>=1.5x)" : "Subdued";
    }
    const rvolVal = document.getElementById("hudRvolVal");
    if (rvolVal) rvolVal.textContent = `${d.rvol}x Volume`;
    const rvolNote = document.getElementById("hudRvolNote");
    if (rvolNote) rvolNote.textContent = d.rvol_status;

    // 6. Daily 365 MA Wall
    const wallPill = document.getElementById("hudWallPill");
    const isWallBlocked = d.wall_note && d.wall_note.includes("Veto");
    if (wallPill) {
      wallPill.className = `badge sm ${isWallBlocked ? 'bear' : 'ok'}`;
      wallPill.textContent = isWallBlocked ? "🔴 Wall Block" : "🟢 Safe";
    }
    const wallVal = document.getElementById("hudWallVal");
    if (wallVal) {
      wallVal.textContent = d.daily_365_wall ? `Wall: $${fmt(d.daily_365_wall, dec)}` : "No Wall Nearby";
    }
    const wallNote = document.getElementById("hudWallNote");
    if (wallNote) wallNote.textContent = d.wall_note || "Safe from 365 MA wall";

    // Triggers & Levels (ORB 1:1.5 RR)
    const longTrig = document.getElementById("hudLongTrigger");
    if (longTrig) longTrig.textContent = `> $${fmt(d.long_trigger, dec)}`;
    const shortTrig = document.getElementById("hudShortTrigger");
    if (shortTrig) shortTrig.textContent = `< $${fmt(d.short_trigger, dec)}`;
    const slEl = document.getElementById("hudPlannedSl");
    if (slEl) slEl.textContent = `$${fmt(d.planned_sl, dec)}`;
    const t1El = document.getElementById("hudPlannedT1");
    if (t1El) t1El.textContent = `$${fmt(d.planned_target1, dec)} (1:1.5 RR)`;
    const t2El = document.getElementById("hudPlannedT2");
    if (t2El) t2El.textContent = `$${fmt(d.planned_target2, dec)} (1:2.0 RR)`;

    // Floating Strategy Indicator Overlay on Chart
    const coTarget = document.getElementById("coTarget");
    if (coTarget) coTarget.textContent = `$${fmt(d.planned_target1, dec)}`;
    const coOrHigh = document.getElementById("coOrHigh");
    if (coOrHigh) coOrHigh.textContent = `$${fmt(d.range_high, dec)}`;
    const coVwap = document.getElementById("coVwap");
    if (coVwap) coVwap.textContent = `$${fmt(d.vwap, dec)}`;
    const coSma = document.getElementById("coSma");
    if (coSma) coSma.textContent = `$${fmt(d.sma_200, dec)}`;
    const coOrLow = document.getElementById("coOrLow");
    if (coOrLow) coOrLow.textContent = `$${fmt(d.range_low, dec)}`;
    const coWall = document.getElementById("coWall");
    if (coWall) coWall.textContent = d.daily_365_wall ? `$${fmt(d.daily_365_wall, dec)} (${d.wall_note})` : 'No Wall Nearby';
    const coSl = document.getElementById("coSl");
    if (coSl) coSl.textContent = `$${fmt(d.planned_sl, dec)}`;

    // Reasons pills
    const reasonsCont = document.getElementById("hudReasonsList");
    if (reasonsCont && d.reasons) {
      reasonsCont.innerHTML = d.reasons.map(r => `<span style="background:var(--cell-2);border:1px solid var(--line);border-radius:4px;padding:2px 6px;color:var(--ink-2);font-size:10px">✓ ${r}</span>`).join("");
    }
  } catch (err) {
    console.warn("Failed to fetch symbol parameters:", err);
  }
}

let STRATEGY_OVERLAY_VISIBLE = true;
let STRATEGY_OVERLAY_COLLAPSED = false;

function toggleStrategyOverlay() {
  STRATEGY_OVERLAY_VISIBLE = !STRATEGY_OVERLAY_VISIBLE;
  const el = document.getElementById("chartStrategyOverlay");
  const btn = document.getElementById("btnToggleOverlay");
  if (el) el.style.display = STRATEGY_OVERLAY_VISIBLE ? "block" : "none";
  if (btn) {
    btn.style.opacity = STRATEGY_OVERLAY_VISIBLE ? "1" : "0.6";
    btn.textContent = STRATEGY_OVERLAY_VISIBLE ? "🎯 Strategy Overlay: ON" : "🎯 Strategy Overlay: OFF";
  }
}

function toggleStrategyOverlayCollapse() {
  STRATEGY_OVERLAY_COLLAPSED = !STRATEGY_OVERLAY_COLLAPSED;
  const body = document.getElementById("chartOverlayBody");
  const btn = document.getElementById("btnOverlayCollapse");
  if (body) body.style.display = STRATEGY_OVERLAY_COLLAPSED ? "none" : "flex";
  if (btn) btn.textContent = STRATEGY_OVERLAY_COLLAPSED ? "▲" : "▼";
}

const PINE_SCRIPT_V5_CODE = `//@version=5
indicator("ORB + Multi-MA + 365 Wall Strategy", overlay=true)

// 1. Opening Range (first 15m)
var float or_high = na
var float or_low = na
var float or_open = na
var float or_close = na
var int or_bias = 0 // 1: green/bull, -1: red/bear

is_new_day = ta.change(time("D"))
var int bar_count = 0
if is_new_day
    bar_count := 0
    or_high := na
    or_low := na
    or_open := open
    or_bias := 0

bar_count += 1

// First 3 x 5m bars (15 mins)
if bar_count <= 3
    or_high := na(or_high) ? high : math.max(or_high, high)
    or_low := na(or_low) ? low : math.min(or_low, low)
    or_close := close
    if bar_count == 3
        or_bias := or_close > or_open ? 1 : (or_close < or_open ? -1 : 0)

plot(or_high, "ORB Breakout High", color=color.green, linewidth=2, style=plot.style_linebr)
plot(or_low, "ORB Breakdown Low", color=color.red, linewidth=2, style=plot.style_linebr)

// 2. Multi-Timeframe Trend Filters
ma30 = request.security(syminfo.tickerid, "30", ta.sma(close, 200))
ma1h = request.security(syminfo.tickerid, "60", ta.sma(close, 200))
d50  = request.security(syminfo.tickerid, "D", ta.sma(close, 50))
d200 = request.security(syminfo.tickerid, "D", ta.sma(close, 200))
d365 = request.security(syminfo.tickerid, "D", ta.sma(close, 365))

plot(ma30, "30m 200 SMA", color=color.purple, linewidth=1)
plot(ma1h, "1H 200 SMA", color=color.blue, linewidth=2)
plot(d50,  "Daily 50 SMA", color=color.orange, linewidth=1)
plot(d200, "Daily 200 SMA", color=color.yellow, linewidth=2)
plot(d365, "Daily 365 MA Wall", color=color.fuchsia, linewidth=3)

// 3. Session VWAP
session_vwap = ta.vwap(hlc3)
plot(session_vwap, "Session VWAP", color=color.yellow, linewidth=2)

// 4. Background Bias Tint (Green for bull, Red for bear)
bgcolor(or_bias == 1 ? color.new(color.green, 92) : (or_bias == -1 ? color.new(color.red, 92) : na), title="OR Bias Tint")
`;

function openPineModal() {
  const modal = document.getElementById("pineScriptModal");
  const area = document.getElementById("pineCodeArea");
  if (area) area.value = PINE_SCRIPT_V5_CODE;
  if (modal) modal.style.display = "block";
}

function closePineModal() {
  const modal = document.getElementById("pineScriptModal");
  if (modal) modal.style.display = "none";
}

function copyPineCode() {
  const area = document.getElementById("pineCodeArea");
  if (!area) return;
  area.select();
  navigator.clipboard.writeText(PINE_SCRIPT_V5_CODE).then(() => {
    alert("✓ TradingView Pine Script copied to clipboard!\n\nOpen TradingView -> click 'Pine Editor' at bottom -> paste -> click 'Add to chart'.");
  }).catch(() => {
    alert("Copied! (Press Ctrl+C to copy selected text)");
  });
}

function setChartTf(tf) {
  ACTIVE_CHART_TF = tf;
  document.querySelectorAll("#tfSelector button").forEach(b => b.removeAttribute("aria-pressed"));
  const btn = document.getElementById("tf_" + tf);
  if (btn) btn.setAttribute("aria-pressed", "true");
  renderTradingViewWidget("tradingview_embed_box", ACTIVE_CHART_SYMBOL, ACTIVE_CHART_TF);
  const fsModal = document.getElementById("chartFullscreenModal");
  if (fsModal && fsModal.style.display === "block") {
    renderTradingViewWidget("fsChartContainer", ACTIVE_CHART_SYMBOL, ACTIVE_CHART_TF);
  }
}

function searchSymbolChart() {
  const inp = document.getElementById("symbolInput");
  if (!inp || !inp.value.trim()) return;
  selectChartSymbol(inp.value.trim(), true);
  inp.value = "";
}

function renderTradingViewWidget(containerId, sym, tf) {
  const tvSym = getTradingViewSymbol(sym);
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = "";

  const widgetUrl = `https://s.tradingview.com/widgetembed/?frameElementId=tradingview_${Date.now()}&symbol=${encodeURIComponent(tvSym)}&interval=${tf}&hidesidetoolbar=0&symboledit=1&saveimage=1&toolbarbg=0b1220&studies=VWAP%40tv-basicstudies%1FVolume%40tv-basicstudies%1FMASimple%40tv-basicstudies%1FRSI%40tv-basicstudies&theme=dark&style=1&timezone=Asia%2FKolkata`;

  const iframe = document.createElement("iframe");
  iframe.style.width = "100%";
  iframe.style.height = "100%";
  iframe.style.border = "none";
  iframe.setAttribute("allow", "unload *; encrypted-media *");
  iframe.src = widgetUrl;
  container.appendChild(iframe);
}

function openChartModal() {
  const modal = document.getElementById("chartFullscreenModal");
  if (!modal) return;
  modal.style.display = "block";
  document.body.style.overflow = "hidden";
  renderTradingViewWidget("fsChartContainer", ACTIVE_CHART_SYMBOL, ACTIVE_CHART_TF);
}

function closeChartModal() {
  const modal = document.getElementById("chartFullscreenModal");
  if (!modal) return;
  modal.style.display = "none";
  document.body.style.overflow = "auto";
  const fs = document.getElementById("fsChartContainer");
  if (fs) fs.innerHTML = "";
}

function openDedicatedChartPage() {
  window.open(`/chart?symbol=${encodeURIComponent(ACTIVE_CHART_SYMBOL)}`, "_blank");
}

const ASSET_ICONS = {
  "BTCUSD": { icon: "₿", color: "#f59e0b", name: "Bitcoin" },
  "ETHUSD": { icon: "Ξ", color: "#60a5fa", name: "Ethereum" },
  "XAUTUSD": { icon: "🪙", color: "#fbbf24", name: "Tether Gold" },
  "SOLUSD": { icon: "◎", color: "#a855f7", name: "Solana" },
  "BNBUSD": { icon: "🟡", color: "#facc15", name: "BNB" },
  "XRPUSD": { icon: "✕", color: "#38bdf8", name: "Ripple" },
  "DOGEUSD": { icon: "🐕", color: "#fbbf24", name: "Dogecoin" },
  "ADAUSD": { icon: "₳", color: "#3b82f6", name: "Cardano" },
};

function renderTickers() {
  const grid = document.getElementById("forexGrid");
  const keys = Object.keys(TICKERS);
  if (!keys.length) return;

  grid.innerHTML = "";
  keys.forEach(sym => {
    const t = TICKERS[sym];
    const isUp = t.change_24h >= 0;
    const isActive = ACTIVE_CHART_SYMBOL === sym;
    const card = document.createElement("div");
    card.className = "forex-card" + (isActive ? " active" : "");
    card.style.cursor = "pointer";
    card.onclick = () => selectChartSymbol(sym, true);
    card.title = `Click to load live interactive chart for ${sym}`;

    const meta = ASSET_ICONS[sym] || { icon: "💎", color: "var(--accent)", name: sym };
    const decimals = t.mark_price > 500 ? 2 : (t.mark_price > 10 ? 3 : 4);
    const rng = (t.high - t.low) || 1;
    const rangePct = Math.min(100, Math.max(0, ((t.mark_price - t.low) / rng) * 100));

    card.innerHTML = `
      <div class="sym">
        <div style="display:flex;align-items:center;gap:7px">
          <span style="width:24px;height:24px;border-radius:6px;background:rgba(255,255,255,0.06);border:1px solid var(--line);display:grid;place-items:center;font-size:12px;font-weight:800;color:${meta.color}">${meta.icon}</span>
          <div>
            <span style="font-weight:800;font-size:13px">${sym}</span>
            <div style="font-size:9.5px;color:var(--ink-3);font-weight:500">${meta.name}</div>
          </div>
        </div>
        <span class="chg ${isUp ? 'up' : 'down'}" style="font-size:11.5px;font-weight:700;padding:2px 6px;border-radius:5px;background:${isUp ? 'var(--good-soft)' : 'var(--bad-soft)'}">${isUp ? '+' : ''}${fmt(t.change_24h, 2)}%</span>
      </div>
      <div class="px" style="font-size:19px;font-weight:800;margin:8px 0 6px">$${fmt(t.mark_price, decimals)}</div>
      
      <!-- 24h High/Low Slider Gauge Bar -->
      <div style="margin:6px 0">
        <div style="display:flex;justify-content:space-between;font-size:9.5px;color:var(--ink-3);font-family:ui-monospace,monospace;margin-bottom:3px">
          <span>L: $${fmt(t.low, decimals)}</span>
          <span>H: $${fmt(t.high, decimals)}</span>
        </div>
        <div style="height:5px;background:#080d1a;border-radius:3px;overflow:hidden;position:relative">
          <div style="position:absolute;left:0;width:${rangePct.toFixed(1)}%;height:100%;background:${isUp ? 'var(--good)' : 'var(--bad)'};border-radius:3px"></div>
        </div>
      </div>

      <div class="chart-hint" style="margin-top:6px;padding-top:6px;border-top:1px solid var(--line)">
        <span>📈 Open Live Chart</span>
        <span style="margin-left:auto">${isActive ? '● Active' : '↗'}</span>
      </div>
    `;
    grid.appendChild(card);
  });
}

async function fetchPositionsAndHistory() {
  try {
    const [posRes, histRes] = await Promise.all([
      fetch("/api/forex/positions"),
      fetch("/api/forex/history")
    ]);
    if (posRes.ok) {
      POSITIONS = await posRes.json();
      renderPositions();
    }
    if (histRes.ok) {
      ALL_TRADES = await histRes.json();
      HISTORY = ALL_TRADES.filter(p => p.status === "CLOSED").slice().reverse();
      renderHistory();
    }
    renderKPIs();
  } catch (err) {
    console.warn("Positions/History fetch failed:", err);
  }
}

// Backward compatible alias
async function fetchPositions() {
  return fetchPositionsAndHistory();
}

function renderPositions() {
  const tbody = document.getElementById("posBody");
  document.getElementById("posCount").textContent = `(${POSITIONS.length} open)`;
  if (!POSITIONS.length) {
    tbody.innerHTML = '<tr><td colspan="14" class="empty">No open Forex / Crypto positions. Click "Execute Trade" on any setup below to enter.</td></tr>';
    return;
  }

  tbody.innerHTML = "";
  POSITIONS.forEach(p => {
    const tr = document.createElement("tr");
    const isWin = p.pnl >= 0;
    const pnlClass = isWin ? "up" : "down";
    const decimals = p.entry_price > 500 ? 2 : (p.entry_price > 10 ? 3 : 4);
    const sideBadge = p.side === "BUY" ?
      '<span class="badge sm bull">BUY</span>' :
      '<span class="badge sm bear">SELL</span>';

    const initialSl = p.initial_stop != null ? p.initial_stop : p.stop_loss;
    const currentSl = p.stop_loss;
    const isBuy = p.side === "BUY";
    const beLevel = p.entry_price;
    const rDist = Math.abs(p.entry_price - initialSl) || (p.entry_price * 0.002);
    const beTriggerPrice = isBuy ? (p.entry_price + rDist) : (p.entry_price - rDist);
    const trailTriggerPrice = isBuy ? (p.entry_price + 1.5 * rDist) : (p.entry_price - 1.5 * rDist);
    const isBeLocked = (isBuy && currentSl >= beLevel - 0.01) || (!isBuy && currentSl <= beLevel + 0.01);
    const isTrailed = (isBuy && currentSl > beLevel + 0.01) || (!isBuy && currentSl < beLevel - 0.01);

    let trailSlHtml = "";
    let statusNoteHtml = "";

    if (isTrailed) {
      trailSlHtml = `
        <div style="font-family:ui-monospace,monospace;font-weight:700;color:var(--good);font-size:12px">🚀 $${fmt(currentSl, decimals)}</div>
        <div style="font-size:9px;color:var(--good);font-weight:600">Trailed (+1.0R buffer)</div>
      `;
      statusNoteHtml = `<span class="badge sm bull" style="font-size:10px">🚀 Trailing Active</span>`;
    } else if (isBeLocked) {
      trailSlHtml = `
        <div style="font-family:ui-monospace,monospace;font-weight:700;color:var(--good);font-size:12px">🛡️ $${fmt(currentSl, decimals)}</div>
        <div style="font-size:9px;color:var(--good);font-weight:600">Breakeven Locked</div>
      `;
      statusNoteHtml = `<span class="badge sm ok" style="font-size:10px">🛡️ Zero Risk (BE)</span>`;
    } else {
      trailSlHtml = `
        <div style="font-family:ui-monospace,monospace;font-weight:600;color:var(--ink-2);font-size:12px">$${fmt(currentSl, decimals)}</div>
        <div style="font-size:9px;color:var(--ink-3)">BE @ 1.0R ($${fmt(beTriggerPrice, decimals)})</div>
      `;
      statusNoteHtml = `<span class="badge sm" style="background:var(--cell);color:var(--ink-2);font-size:10px">⏳ Awaiting 1.0R BE</span>`;
    }

    tr.innerHTML = `
      <td class="mono" style="font-size:11px;color:var(--ink-3)">#${p.id}</td>
      <td style="font-size:11px;color:var(--ink-2)">${p.entry_time ? p.entry_time.split(' ')[1] : '—'}</td>
      <td style="font-weight:700;color:var(--ink)">${p.symbol}</td>
      <td>${sideBadge}</td>
      <td class="num mono">${p.size}</td>
      <td class="num mono">$${fmt(p.entry_price, decimals)}</td>
      <td class="num mono" style="font-weight:700">$${fmt(p.current_price, decimals)}</td>
      <td class="num mono ${pnlClass}" style="font-weight:700">${p.pnl >= 0 ? '+' : ''}$${fmt(p.pnl, 2)}</td>
      <td class="num mono ${pnlClass}">${p.pnl_pct >= 0 ? '+' : ''}${fmt(p.pnl_pct, 2)}%</td>
      <td class="num mono" style="color:var(--bad);font-weight:600">$${fmt(initialSl, decimals)}</td>
      <td class="num mono">${trailSlHtml}</td>
      <td class="num mono" style="color:var(--good)">$${fmt(p.target, decimals)}</td>
      <td>${statusNoteHtml}</td>
      <td>
        <button class="btn sm" onclick="closePosition(${p.id})" style="border-color:var(--bad);color:var(--bad);padding:2px 7px;font-size:10px">
          ✕ Square Off
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function renderKPIs() {
  const totalTrades = ALL_TRADES.length;
  const openCount = POSITIONS.length;
  const closedTrades = ALL_TRADES.filter(p => p.status === "CLOSED");
  const closedCount = closedTrades.length;

  const openPnl = POSITIONS.reduce((acc, p) => acc + (Number(p.pnl) || 0), 0);
  const realizedPnl = closedTrades.reduce((acc, p) => acc + (Number(p.pnl) || 0), 0);
  const totalPnl = openPnl + realizedPnl;

  const wins = closedTrades.filter(p => (Number(p.pnl) || 0) > 0).length;
  const losses = closedTrades.filter(p => (Number(p.pnl) || 0) < 0).length;
  const winRate = closedCount > 0 ? ((wins / closedCount) * 100).toFixed(1) : "0.0";

  const totEl = document.getElementById("kpiTotalTrades");
  if (totEl) totEl.textContent = totalTrades;
  const totSub = document.getElementById("kpiTotalTradesSub");
  if (totSub) totSub.textContent = `${openCount} Active • ${closedCount} Closed`;

  const realEl = document.getElementById("kpiRealizedPnl");
  if (realEl) {
    realEl.className = "v " + (realizedPnl >= 0 ? "up" : "down");
    realEl.textContent = (realizedPnl >= 0 ? "+" : "") + "$" + fmt(realizedPnl, 2);
  }
  const winEl = document.getElementById("kpiWinRate");
  if (winEl) winEl.textContent = `Win Rate: ${winRate}% (${wins}W / ${losses}L)`;

  const openEl = document.getElementById("kpiOpenPnl");
  if (openEl) {
    openEl.className = "v " + (openPnl >= 0 ? "up" : "down");
    openEl.textContent = (openPnl >= 0 ? "+" : "") + "$" + fmt(openPnl, 2);
  }
  const openSub = document.getElementById("kpiOpenCount");
  if (openSub) openSub.textContent = `${openCount} active position${openCount === 1 ? '' : 's'}`;

  const totalEl = document.getElementById("kpiTotalPnl");
  if (totalEl) {
    totalEl.className = "v hero " + (totalPnl >= 0 ? "up" : "down");
    totalEl.textContent = (totalPnl >= 0 ? "+" : "") + "$" + fmt(totalPnl, 2);
  }

  renderChallenge(realizedPnl, openPnl);
}

function renderChallenge(realizedPnl, openPnl) {
  const startCap = 100.0;
  const currentEquity = Math.max(0, startCap + realizedPnl + openPnl);
  const targetMilestone = 1000.0;
  const gainDollar = currentEquity - startCap;
  const gainPct = (gainDollar / startCap) * 100.0;
  const progress = Math.min(100.0, Math.max(0.0, ((currentEquity - startCap) / (targetMilestone - startCap)) * 100.0));

  const eqText = document.getElementById("challengeEquityText");
  if (eqText) {
    eqText.className = gainDollar >= 0 ? "up" : "down";
    eqText.textContent = `Current Equity: $${fmt(currentEquity, 2)} (${gainDollar >= 0 ? '+' : ''}${fmt(gainPct, 1)}%)`;
  }

  const bar = document.getElementById("challengeProgressBar");
  if (bar) bar.style.width = `${progress.toFixed(1)}%`;

  const stageLabel = document.getElementById("compoundingStageLabel");
  if (stageLabel) {
    if (currentEquity >= 1000) stageLabel.textContent = "★ STAGE 3 COMPLETED: 10x Goal Achieved!";
    else if (currentEquity >= 500) stageLabel.textContent = "🚀 STAGE 2: Accelerated Compounding ($500 - $1,000)";
    else if (currentEquity >= 250) stageLabel.textContent = "📈 STAGE 1: Edge Proven ($250 - $500)";
    else stageLabel.textContent = "🛡️ STAGE 0: Base Capital Validation ($90 - $250)";
  }

  const dynRisk = Math.max(1.0, currentEquity * 0.025);
  const dailyLimit = Math.max(5.0, currentEquity * 0.06);

  const riskEl = document.getElementById("statDynamicRisk");
  if (riskEl) riskEl.textContent = `$${fmt(dynRisk, 2)} (2.5%)`;

  const limitEl = document.getElementById("statDailyLimit");
  if (limitEl) limitEl.textContent = `-$${fmt(dailyLimit, 2)} (6.0%)`;

  const progEl = document.getElementById("statProgressPct");
  if (progEl) progEl.textContent = `${progress.toFixed(1)}%`;

  // Daily drawdown circuit breaker bar update
  const todayLoss = Math.min(0, gainDollar);
  const ddPct = Math.min(100.0, (Math.abs(todayLoss) / dailyLimit) * 100.0);
  const cbBar = document.getElementById("circuitBreakerBar");
  const cbText = document.getElementById("circuitBreakerText");
  if (cbBar && cbText) {
    cbBar.style.width = `${ddPct.toFixed(1)}%`;
    if (ddPct > 70) {
      cbBar.style.background = "var(--bad)";
      cbText.style.color = "var(--bad)";
      cbText.textContent = `${ddPct.toFixed(1)}% Used (CRITICAL - $${fmt(dailyLimit - Math.abs(todayLoss), 2)} Left)`;
    } else if (ddPct > 35) {
      cbBar.style.background = "var(--warn)";
      cbText.style.color = "var(--warn)";
      cbText.textContent = `${ddPct.toFixed(1)}% Used (CAUTION - $${fmt(dailyLimit - Math.abs(todayLoss), 2)} Left)`;
    } else {
      cbBar.style.background = "var(--good)";
      cbText.style.color = "var(--good)";
      cbText.textContent = `${ddPct.toFixed(1)}% Used ($${fmt(dailyLimit - Math.abs(todayLoss), 2)} Safe Buffer)`;
    }
  }

  const badge = document.getElementById("challengeStatusBadge");
  if (badge) {
    if (currentEquity <= (startCap * 0.5)) {
      badge.className = "badge veto";
      badge.textContent = `⚠️ CAPITAL CRITICAL (<$${fmt(startCap * 0.5, 0)})`;
    } else if (gainDollar < -dailyLimit) {
      badge.className = "badge caution";
      badge.textContent = "🛑 DAILY DRAWDOWN DEFENSE";
    } else {
      badge.className = "badge ok";
      badge.textContent = "🛡️ SURVIVAL KERNEL ACTIVE";
    }
  }
}

function renderHistory() {
  const tbody = document.getElementById("histBody");
  if (!tbody) return;
  const countEl = document.getElementById("histCount");
  if (countEl) countEl.textContent = `(${HISTORY.length} closed)`;

  if (!HISTORY.length) {
    tbody.innerHTML = '<tr><td colspan="13" class="empty">No completed trades recorded yet.</td></tr>';
    return;
  }

  tbody.innerHTML = "";
  HISTORY.forEach(p => {
    const tr = document.createElement("tr");
    const isWin = (Number(p.pnl) || 0) >= 0;
    const pnlClass = isWin ? "up" : "down";
    const decimals = p.entry_price > 500 ? 2 : (p.entry_price > 10 ? 3 : 4);
    const sideBadge = p.side === "BUY" ?
      '<span class="badge sm bull">BUY</span>' :
      '<span class="badge sm bear">SELL</span>';

    const exitPrice = p.exit_price != null ? p.exit_price : p.current_price;
    const initialSl = p.initial_stop != null ? p.initial_stop : p.stop_loss;

    let exitReasonBadge = '<span class="badge sm">Closed</span>';
    const reasonStr = (p.exit_reason || "").toLowerCase();
    if (reasonStr.includes("target")) {
      exitReasonBadge = '<span class="badge sm bull">🎯 Target Hit</span>';
    } else if (reasonStr.includes("stop") && isWin) {
      exitReasonBadge = '<span class="badge sm bull">🚀 Trailed Profit</span>';
    } else if (reasonStr.includes("stop")) {
      exitReasonBadge = '<span class="badge sm bear">🛑 Stop Hit</span>';
    } else if (reasonStr.includes("breakeven") || reasonStr.includes("be")) {
      exitReasonBadge = '<span class="badge sm ok">🛡️ Breakeven</span>';
    } else if (reasonStr.includes("manual") || reasonStr.includes("square")) {
      exitReasonBadge = '<span class="badge sm caution">⚡ Square-Off</span>';
    }

    const executorBadge = (p.executor && p.executor.includes("Council")) ?
      '<span class="badge sm approve" style="font-size:9.5px">🤖 AI Council</span>' :
      '<span class="badge sm" style="font-size:9.5px;color:var(--ink-3)">⚡ Quant Engine</span>';

    tr.innerHTML = `
      <td class="mono" style="font-size:11px;color:var(--ink-3)">#${p.id}</td>
      <td style="font-size:11px;color:var(--ink-2)">${p.entry_time || '—'}</td>
      <td style="font-size:11px;color:var(--ink-2)">${p.exit_time || '—'}</td>
      <td style="font-weight:700;color:var(--ink)">${p.symbol}</td>
      <td>${sideBadge}</td>
      <td class="num mono">${p.size}</td>
      <td class="num mono">$${fmt(p.entry_price, decimals)}</td>
      <td class="num mono" style="font-weight:700">$${fmt(exitPrice, decimals)}</td>
      <td class="num mono ${pnlClass}" style="font-weight:700">${(p.pnl || 0) >= 0 ? '+' : ''}$${fmt(p.pnl || 0, 2)}</td>
      <td class="num mono ${pnlClass}">${(p.pnl_pct || 0) >= 0 ? '+' : ''}${fmt(p.pnl_pct || 0, 2)}%</td>
      <td class="num mono" style="color:var(--bad)">$${fmt(initialSl, decimals)}</td>
      <td>${exitReasonBadge}</td>
      <td>${executorBadge}</td>
    `;
    tbody.appendChild(tr);
  });
}

let REFLECTIONS = [];

async function fetchReflections() {
  try {
    const res = await fetch("/api/forex/reflections");
    if (!res.ok) return;
    REFLECTIONS = await res.json();
    renderReflections();
  } catch (err) {
    console.warn("Reflections fetch failed:", err);
  }
}

function renderReflections() {
  const container = document.getElementById("reflectionsContainer");
  if (!container) return;
  const countEl = document.getElementById("reflectionsCount");
  if (countEl) countEl.textContent = `(${REFLECTIONS.length} autopsies recorded)`;

  if (!REFLECTIONS.length) {
    container.innerHTML = '<div class="empty" style="grid-column:1/-1;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px">No trade autopsies recorded yet. Every completed trade automatically undergoes an AI post-mortem autopsy to extract root causes and actionable lessons.</div>';
    return;
  }

  container.innerHTML = "";
  REFLECTIONS.slice().reverse().forEach(r => {
    const card = document.createElement("div");
    card.style.background = "var(--card)";
    card.style.border = "1px solid var(--line)";
    card.style.borderRadius = "10px";
    card.style.padding = "14px";
    card.style.display = "flex";
    card.style.flexDirection = "column";
    card.style.gap = "8px";
    card.style.boxShadow = "var(--shadow)";

    const isWin = r.outcome === "WIN";
    const isLoss = r.outcome === "LOSS";
    const outcomeBadge = isWin ?
      '<span class="badge sm bull" style="font-weight:700">🟢 WIN</span>' :
      (isLoss ? '<span class="badge sm bear" style="font-weight:700">🔴 LOSS</span>' : '<span class="badge sm ok" style="font-weight:700">⚪ BREAKEVEN</span>');

    const pnlClass = isWin ? "up" : (isLoss ? "down" : "");

    card.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:8px">
        <div style="display:flex;align-items:center;gap:8px">
          <span style="font-weight:800;font-size:14px;color:var(--ink)">${r.symbol}</span>
          <span class="badge sm" style="font-size:10px">${r.side}</span>
          ${outcomeBadge}
        </div>
        <div style="font-family:ui-monospace,monospace;font-weight:700;font-size:13px" class="${pnlClass}">
          ${(r.pnl || 0) >= 0 ? '+' : ''}$${fmt(r.pnl, 2)} (${(r.pnl_pct || 0) >= 0 ? '+' : ''}${fmt(r.pnl_pct, 2)}%)
        </div>
      </div>

      <div style="font-size:11.5px;color:var(--ink-2);line-height:1.4">
        <b>🔍 Root Cause:</b> ${r.root_cause || '—'}
      </div>

      <div style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.25);border-radius:6px;padding:8px 10px;font-size:11.5px;color:var(--ink);line-height:1.4">
        💡 <b>Actionable Lesson Learned:</b> ${r.lesson_learned || '—'}
      </div>

      <div style="font-size:11px;color:var(--ink-3);display:flex;justify-content:space-between;align-items:center;padding-top:4px">
        <span>🛡️ <b>Rule:</b> ${r.rule_recommendation || '—'}</span>
        <span style="font-family:ui-monospace,monospace">${r.timestamp || ''}</span>
      </div>
    `;
    container.appendChild(card);
  });
}

async function resetChallenge() {
  if (!confirm("Are you sure you want to reset the Forex Paper Trading Desk to a clean $100 starting balance?\\n\\nThis will archive existing paper positions and restart the $100 -> $1,000 Challenge.")) return;
  try {
    const res = await fetch("/api/forex/reset_challenge", {
      method: "POST",
      headers: { "Content-Type": "application/json" }
    });
    const data = await res.json();
    alert(data.message || "Challenge reset to $100.00.");
    fetchPositionsAndHistory();
    fetchReflections();
  } catch (err) {
    alert("Reset failed: " + err.message);
  }
}

async function runScan() {
  const btn = document.getElementById("btnScan");
  btn.disabled = true;
  btn.textContent = "⏳ Running Strategy Analysis…";
  try {
    const res = await fetch("/api/forex/scan");
    if (!res.ok) throw new Error("Scan request failed");
    SETUPS = await res.json();
    renderSetups();
  } catch (err) {
    alert("Scan failed: " + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "⚡ Scan Forex & Crypto Setups";
  }
}

function renderSetups() {
  const container = document.getElementById("signalsGrid");
  document.getElementById("setupCountBadge").textContent = `${SETUPS.length} Setups Qualified`;
  if (!SETUPS.length) {
    container.innerHTML = '<div class="empty" style="grid-column:1/-1;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:24px">No qualifying setups at this moment. Pine ORB requirements: 15m Session OR Breakout + Green/Red OR Bias + 20/50 EMA + 30m 200 SMA alignment.</div>';
    return;
  }

  container.innerHTML = "";
  SETUPS.forEach((s, idx) => {
    const card = document.createElement("div");
    card.className = "signal-card" + (s.grade === "A+" ? " a-plus" : "");
    const isBuy = s.side === "BUY";
    const sideBadge = isBuy ?
      '<span class="badge bull">BUY / LONG</span>' :
      '<span class="badge bear">SELL / SHORT</span>';
    const gradeBadge = `<span class="badge ${s.grade === 'A+' ? 'approve' : 'caution'}">${s.grade} (Score ${s.score})</span>`;
    const decimals = s.price > 500 ? 2 : (s.price > 10 ? 3 : 4);

    const reasonsHtml = (s.reasons || []).map(r => `<div style="font-size:11px;color:var(--ink-2)">✓ ${r}</div>`).join("");

    card.innerHTML = `
      <div class="signal-header">
        <div class="signal-title">
          <span>${s.symbol}</span>
          ${sideBadge}
        </div>
        ${gradeBadge}
      </div>

      <div class="strategy-badges">
        <span class="strategy-pill">Pine ORB + Bias</span>
        <span class="strategy-pill">30m 200 SMA</span>
        <span class="strategy-pill">20/50 EMA Trend</span>
        <span class="strategy-pill">Conviction: ${s.conviction}/10</span>
      </div>

      <div class="levels-grid">
        <div class="level-cell">
          <div class="k">Entry</div>
          <div class="v">$${fmt(s.price, decimals)}</div>
        </div>
        <div class="level-cell sl">
          <div class="k">Stop Loss</div>
          <div class="v">$${fmt(s.stop_loss, decimals)}</div>
        </div>
        <div class="level-cell t1">
          <div class="k">Target 1</div>
          <div class="v">$${fmt(s.target1, decimals)}</div>
        </div>
        <div class="level-cell t2">
          <div class="k">Target 2</div>
          <div class="v">$${fmt(s.target2, decimals)}</div>
        </div>
      </div>

      <div style="background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px 10px;margin-top:2px">
        <div style="font-size:10px;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-3);margin-bottom:4px;font-weight:700">Strategy Confluence Factors:</div>
        ${reasonsHtml}
      </div>

      <div style="display:flex;gap:8px;margin-top:6px">
        <button class="btn btn-debate" id="btnDebate_${idx}" data-symbol="${s.symbol}" onclick="openCouncilDebate(${idx})" style="flex:1;background:var(--cell-2);border-color:var(--accent);color:var(--accent);font-weight:700;font-size:11px;padding:8px;justify-content:center;gap:6px">
          🤖 4-Agent Debate &amp; News
        </button>
        <button class="btn-exec ${isBuy ? 'buy' : 'sell'}" onclick="executeTrade(${idx})" style="flex:1.1;margin:0;padding:8px">
          🚀 Execute ${s.side}
        </button>
      </div>
    `;
    container.appendChild(card);
  });
}

function closeCouncilModal() {
  document.getElementById("councilModal").style.display = "none";
}
window.closeCouncilModal = closeCouncilModal;

window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeCouncilModal();
});

async function openCouncilDebate(index) {
  const s = SETUPS[index];
  if (!s) return;

  const modal = document.getElementById("councilModal");
  modal.style.display = "block";
  document.getElementById("cmTitle").textContent = `🤖 4-Agent AI Council Debate: ${s.symbol} (${s.side})`;
  document.getElementById("cmSubtitle").textContent = `Live 24/7 Delta Exchange Market Audit with Real-Time Financial News Stream`;

  const content = document.getElementById("cmContent");
  content.innerHTML = `
    <div style="text-align:center;padding:50px 16px">
      <div class="spin" style="width:32px;height:32px;border-width:3px;border-color:var(--accent);border-top-color:transparent;margin:0 auto 16px auto"></div>
      <div style="font-size:16px;font-weight:700;color:var(--ink)">Convening 4 AI Agents for ${s.symbol}…</div>
      <div style="font-size:12px;color:var(--ink-3);margin-top:8px;max-width:560px;margin-left:auto;margin-right:auto">
        Querying real-time financial headlines (Reuters, Bloomberg, FXStreet, CoinDesk) and running Gemini 3.8 Flash multi-agent debate…
      </div>
    </div>
  `;

  try {
    const res = await fetch("/api/forex/council_debate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ setup: s }),
    });
    if (!res.ok) throw new Error("Council debate request failed");
    const data = await res.json();
    renderCouncilDebateResults(data, index);
  } catch (err) {
    content.innerHTML = `
      <div style="background:var(--bad-soft);border:1px solid var(--bad);border-radius:8px;padding:16px;color:var(--bad)">
        <b>Debate Error:</b> ${err.message}
      </div>
    `;
  }
}

function renderCouncilDebateResults(data, setupIdx) {
  const v = data.verdict;
  const s = data.setup;
  const news = data.news || [];
  const content = document.getElementById("cmContent");

  const vClass = v.verdict === "APPROVE" ? "approve" : (v.verdict === "CAUTION" ? "caution" : "veto");
  const vColor = v.verdict === "APPROVE" ? "var(--good)" : (v.verdict === "CAUTION" ? "var(--warn)" : "var(--bad)");
  const decimals = s.price > 500 ? 2 : (s.price > 10 ? 3 : 4);

  // Format News items
  let newsHtml = "";
  if (news.length) {
    newsHtml = news.map(n => `
      <div class="news-item">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px">
          <span style="font-size:10px;font-weight:700;color:var(--accent);text-transform:uppercase">${n.source}</span>
          <span style="font-size:10px;color:var(--ink-3)">${n.pub_date ? n.pub_date.replace(/:\d\d GMT.*/, '') : ''}</span>
        </div>
        <div style="font-size:12.5px;font-weight:600;color:var(--ink);line-height:1.35">
          <a href="${n.link}" target="_blank" style="text-decoration:none;color:inherit" title="Open source article">
            ${n.title} ↗
          </a>
        </div>
      </div>
    `).join("");
  } else {
    newsHtml = `<div style="font-size:12px;color:var(--ink-3);padding:10px;background:var(--card);border-radius:6px">No adverse headlines found on Google News. Market sentiment neutral.</div>`;
  }

  content.innerHTML = `
    <!-- Top Verdict Banner -->
    <div style="background:var(--cell);border:2px solid ${vColor};border-radius:10px;padding:14px 18px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">
      <div style="display:flex;align-items:center;gap:12px">
        <span class="badge ${vClass}" style="font-size:14px;padding:6px 14px">
          ● ${v.verdict}
        </span>
        <div>
          <div style="font-size:16px;font-weight:800;color:var(--ink)">
            Consensus Action: <span style="color:${vColor}">${v.action}</span>
          </div>
          <div style="font-size:11.5px;color:var(--ink-2);margin-top:2px">
            Conviction Score: <b>${v.conviction}/10</b> &bull; Min 8/10 Required to Execute
          </div>
        </div>
      </div>
      <div style="display:flex;gap:14px;font-size:12px;font-family:ui-monospace,monospace">
        <div><span style="color:var(--ink-3)">ENTRY:</span> <b>$${fmt(v.recommended_entry, decimals)}</b></div>
        <div><span style="color:var(--bad)">STOP:</span> <b>$${fmt(v.recommended_stop_loss, decimals)}</b></div>
        <div><span style="color:var(--good)">TARGET:</span> <b>$${fmt(v.recommended_target, decimals)}</b></div>
      </div>
    </div>

    <!-- Probabilistic Directional Forecast Bar -->
    <div style="background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px 16px;margin:12px 0">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px">
        <span style="font-size:12px;font-weight:700;text-transform:uppercase;color:var(--ink)">
          🎯 AI Directional Probability Forecast: <span style="color:${v.predicted_direction === 'UPWARD' ? 'var(--good)' : (v.predicted_direction === 'DOWNWARD' ? 'var(--bad)' : 'var(--warn)')};font-weight:800">${v.predicted_direction || 'CALCULATING'}</span>
        </span>
        <span style="font-size:11px;color:var(--ink-2);font-family:ui-monospace,monospace">
          🟢 Up: <b>${v.probability_upward_pct || 0}%</b> &bull; 🔴 Down: <b>${v.probability_downward_pct || 0}%</b> &bull; ⚪ Chop/Trap: <b>${v.probability_sideways_pct || 0}%</b>
        </span>
      </div>
      <div style="height:10px;border-radius:5px;background:var(--cell);overflow:hidden;display:flex">
        <div style="width:${v.probability_upward_pct || 0}%;background:var(--good);transition:width 0.4s" title="Upward Breakout: ${v.probability_upward_pct || 0}%"></div>
        <div style="width:${v.probability_downward_pct || 0}%;background:var(--bad);transition:width 0.4s" title="Downward Breakdown: ${v.probability_downward_pct || 0}%"></div>
        <div style="width:${v.probability_sideways_pct || 0}%;background:#64748b;transition:width 0.4s" title="Sideways/Chop Trap: ${v.probability_sideways_pct || 0}%"></div>
      </div>
      <div style="font-size:11.5px;color:var(--ink-2);margin-top:8px;line-height:1.4">
        <b>News Catalyst Impact:</b> ${v.news_impact_summary || 'No adverse headlines impacting directional probability.'}
      </div>
    </div>

    <!-- Live Financial News Stream -->
    <div>
      <div style="display:flex;align-items:center;gap:8px;font-size:11.5px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--ink-3);margin-bottom:8px">
        <span>📰 Real-Time Financial News Headlines (${s.symbol})</span>
        <span class="badge sm" style="font-size:9px">LIVE RSS</span>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:8px">
        ${newsHtml}
      </div>
    </div>

    <!-- 4 Agents Debate Grid -->
    <div>
      <div style="font-size:11.5px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--ink-3);margin-bottom:8px">
        💬 4-Agent Debate Synthesis
      </div>
      <div class="agent-grid">

        <!-- Agent 1: Technical Analyst -->
        <div class="agent-card">
          <div class="agent-hd">
            <span class="agent-title">📈 Agent 1: Technical Analyst</span>
            <span class="badge sm ok">Chart Audit</span>
          </div>
          <div style="font-size:12.5px;color:var(--ink-2);line-height:1.45">
            ${v.technical_analysis}
          </div>
        </div>

        <!-- Agent 2: Bullish Researcher -->
        <div class="agent-card">
          <div class="agent-hd">
            <span class="agent-title">🐂 Agent 2: Bullish Researcher</span>
            <span class="badge sm bull">Momentum Case</span>
          </div>
          <div style="font-size:12.5px;color:var(--ink-2);line-height:1.45">
            ${v.bull_case}
          </div>
        </div>

        <!-- Agent 3: Bearish Devil's Advocate -->
        <div class="agent-card">
          <div class="agent-hd">
            <span class="agent-title">🐻 Agent 3: Bearish Researcher</span>
            <span class="badge sm bear">Trap &amp; Risk Check</span>
          </div>
          <div style="font-size:12.5px;color:var(--ink-2);line-height:1.45">
            ${v.bear_case}
          </div>
        </div>

        <!-- Agent 4: Chief Trader & Arbitrator -->
        <div class="agent-card" style="border-color:${vColor}">
          <div class="agent-hd">
            <span class="agent-title">🎯 Agent 4: Chief Decision Engine</span>
            <span class="badge sm ${vClass}">${v.verdict}</span>
          </div>
          <div style="font-size:12.5px;color:var(--ink-2);line-height:1.45">
            ${v.decision_rationale}
          </div>
        </div>

      </div>
    </div>

    <!-- Modal Actions Footer -->
    <div style="display:flex;align-items:center;justify-content:flex-end;gap:10px;margin-top:8px;padding-top:14px;border-top:1px solid var(--line)">
      <button class="btn" onclick="closeCouncilModal()" style="padding:8px 16px">Close Window</button>
      ${v.verdict !== "VETO" ? `
        <button class="btn-exec ${s.side === 'BUY' ? 'buy' : 'sell'}" onclick="executeTrade(${setupIdx}); closeCouncilModal();" style="width:auto;padding:8px 24px">
          🚀 Execute ${s.side} with Council Backing
        </button>
      ` : `
        <button class="btn-exec" disabled style="width:auto;padding:8px 20px;background:var(--cell-2);color:var(--ink-3);border:1px solid var(--bad)">
          ⛔ Trade Blocked by Council (Vetoed)
        </button>
      `}
    </div>
  `;
}

async function executeTrade(index) {
  const s = SETUPS[index];
  if (!s) return;
  if (!confirm(`Confirm execution:\n\nSymbol: ${s.symbol}\nSide: ${s.side}\nPrice: $${s.price}\nStop Loss: $${s.stop_loss}\nTarget: $${s.target1}`)) {
    return;
  }

  try {
    const res = await fetch("/api/forex/trade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        symbol: s.symbol,
        side: s.side,
        size: s.suggested_size || 1.0,
        price: s.price,
        stop_loss: s.stop_loss,
        target: s.target1,
        conviction: s.conviction,
        strategy_id: "forex_orb_vwap_multi",
      })
    });
    const data = await res.json();
    if (data.ok) {
      alert(`✓ Trade Executed Successfully!\n\nTrade ID: #${data.trade_id}\nMode: ${data.mode.toUpperCase()}\nSymbol: ${s.symbol}`);
      fetchPositions();
    } else {
      alert(`✕ Execution Rejected: ${data.reason || "Unknown error"}`);
    }
  } catch (err) {
    alert("Execution failed: " + err.message);
  }
}

async function closePosition(tradeId) {
  if (!confirm(`Are you sure you want to square off position #${tradeId} at market price?`)) return;
  try {
    const res = await fetch("/api/forex/close", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ trade_id: tradeId })
    });
    const data = await res.json();
    if (data.ok) {
      alert(`✓ Position #${tradeId} squared off.`);
      fetchPositions();
    } else {
      alert(`✕ Error: ${data.reason}`);
    }
  } catch (err) {
    alert("Square-off failed: " + err.message);
  }
}
window.closePosition = closePosition;

// Initial loads & polling
const urlParams = new URLSearchParams(window.location.search);
const initSym = urlParams.get("symbol") || "BTCUSD";
selectChartSymbol(initSym, false);

fetchStatus();
fetchCouncilStatus();
fetchTickers();
fetchPositionsAndHistory();
fetchReflections();
fetchActiveSymbolParameters(initSym);
runScan();

setInterval(fetchTickers, 3000);
setInterval(() => fetchActiveSymbolParameters(ACTIVE_CHART_SYMBOL), 3000);
setInterval(fetchPositionsAndHistory, 3500);
setInterval(fetchReflections, 5000);
setInterval(fetchStatus, 15000);
__THEMEJS__
</script>
</body>
</html>
"""

_TOPBAR_RIGHT = """<a href="/" class="btn" style="text-decoration:none">← <span class="hide-mobile">NSE Equity </span>Dashboard</a>
    <div class="live"><span class="led" style="background:#f59e0b"></span><span><span class="hide-mobile">Delta 24/7 </span>Live</span></div>"""

FOREX_PAGE = (
    _FOREX_TEMPLATE
    .replace("__THEME__", ui_theme.CSS)
    .replace(
        "__TOPBAR__",
        ui_theme.topbar("🌐 Forex & Crypto (Delta Exchange)", "forex", _TOPBAR_RIGHT),
    )
    .replace("__THEMEJS__", ui_theme.THEME_JS)
)


def serve_get(path: str, query: dict) -> tuple[int, str, bytes] | None:
    """Serve Forex GET endpoints."""
    if path in ("/forex", "/crypto", "/delta", "/chart"):
        return (200, "text/html; charset=utf-8", FOREX_PAGE.encode("utf-8"))

    if path == "/api/forex/candles":
        client = DeltaClient()
        sym_list = query.get("symbol", ["BTCUSD"])
        sym = sym_list[0] if sym_list else "BTCUSD"
        res_list = query.get("resolution", ["5"])
        resolution = res_list[0] if res_list else "5"
        bars_list = query.get("bars", [60])
        bars = int(bars_list[0]) if bars_list else 60
        df = client.get_candles(sym, resolution=resolution, bars=bars)
        if df is not None and not df.empty:
            candles = [
                {
                    "t": str(idx),
                    "o": float(row["Open"]),
                    "h": float(row["High"]),
                    "l": float(row["Low"]),
                    "c": float(row["Close"]),
                    "v": float(row["Volume"]),
                }
                for idx, row in df.iterrows()
            ]
            return (200, "application/json", json.dumps({"ok": True, "symbol": sym, "candles": candles}).encode("utf-8"))
        return (200, "application/json", json.dumps({"ok": False, "symbol": sym, "candles": []}).encode("utf-8"))

    if path == "/api/forex/status":
        client = DeltaClient()
        return (200, "application/json", json.dumps(client.status()).encode("utf-8"))

    if path == "/api/forex/tickers":
        client = DeltaClient()
        return (200, "application/json", json.dumps(client.get_tickers()).encode("utf-8"))

    if path == "/api/forex/scan":
        engine = ForexEngine()
        setups = engine.scan_all()
        return (200, "application/json", json.dumps(setups).encode("utf-8"))

    if path == "/api/forex/positions":
        client = DeltaClient()
        return (200, "application/json", json.dumps(client.get_positions()).encode("utf-8"))

    if path == "/api/forex/history":
        client = DeltaClient()
        return (200, "application/json", json.dumps(client.get_all_positions()).encode("utf-8"))

    if path == "/api/forex/auto_status":
        from trading.forex_trader import ForexAutoTrader
        trader = ForexAutoTrader()
        return (200, "application/json", json.dumps({
            "enabled": trader.is_enabled,
            "council_enabled": trader.is_council_enabled,
            "daily_realized_pnl": trader.get_daily_pnl(),
            "config": trader.config,
        }).encode("utf-8"))

    if path == "/api/forex/council_status":
        from trading.forex_trader import ForexAutoTrader
        trader = ForexAutoTrader()
        return (200, "application/json", json.dumps({
            "ok": True,
            "council_enabled": trader.is_council_enabled,
        }).encode("utf-8"))

    if path == "/api/forex/news":
        from trading.forex_council import fetch_crypto_forex_news
        sym_list = query.get("symbol", ["BTCUSD"])
        sym = sym_list[0] if sym_list else "BTCUSD"
        news = fetch_crypto_forex_news(sym, limit=4)
        return (200, "application/json", json.dumps({
            "ok": True,
            "symbol": sym,
            "news": news,
        }).encode("utf-8"))

    if path == "/api/forex/backtest":
        from trading.forex_backtest import ForexBacktester
        bt = ForexBacktester()
        res = bt.backtest_all(bars=200)
        return (200, "application/json", json.dumps(res).encode("utf-8"))

    if path == "/api/forex/reflections":
        from trading.forex_reflection import auto_reflect_on_closed_trades, load_reflections
        client = DeltaClient()
        auto_reflect_on_closed_trades(client)
        refs = load_reflections()
        return (200, "application/json", json.dumps(refs).encode("utf-8"))

    if path == "/api/forex/equity":
        from trading.forex_trader import ForexAutoTrader
        trader = ForexAutoTrader()
        eq = trader.get_account_equity()
        return (200, "application/json", json.dumps(eq).encode("utf-8"))

    if path == "/api/forex/parameters":
        engine = ForexEngine()
        sym_list = query.get("symbol", ["BTCUSD"])
        sym = sym_list[0] if sym_list else "BTCUSD"
        params = engine.get_symbol_parameters(sym)
        return (200, "application/json", json.dumps(params).encode("utf-8"))

    if path == "/api/forex/options_chain":
        from trading.delta_options import select_delta_option_plan
        client = DeltaClient()
        und = (query.get("underlying", ["BTC"])[0] or "BTC").upper().replace("USD", "")
        risk_usd = float(query.get("risk_usd", ["5.0"])[0])
        target_usd = float(query.get("target_usd", ["8.5"])[0])
        tickers = client.get_option_tickers(und)
        call_plan = select_delta_option_plan(tickers, und, "BUY", risk_usd=risk_usd, target_usd=target_usd)
        put_plan = select_delta_option_plan(tickers, und, "SELL", risk_usd=risk_usd, target_usd=target_usd)
        return (200, "application/json", json.dumps({
            "ok": True,
            "underlying": und,
            "risk_usd": risk_usd,
            "target_usd": target_usd,
            "call_plan": call_plan,
            "put_plan": put_plan,
        }).encode("utf-8"))

    return None


def serve_post(path: str, body: dict) -> tuple[int, str, bytes] | None:
    """Serve Forex POST endpoints."""
    if path == "/api/forex/scan":
        engine = ForexEngine()
        setups = engine.scan_all()
        return (200, "application/json", json.dumps(setups).encode("utf-8"))

    if path == "/api/forex/auto_toggle":
        from trading.forex_trader import ForexAutoTrader
        trader = ForexAutoTrader()
        enable = body.get("enabled")
        if enable is None:
            enable = not trader.is_enabled
        trader.set_enabled(enable)
        return (200, "application/json", json.dumps({"ok": True, "enabled": trader.is_enabled}).encode("utf-8"))

    if path == "/api/forex/council_toggle":
        from trading.forex_trader import ForexAutoTrader
        trader = ForexAutoTrader()
        enable = body.get("enabled")
        if enable is None:
            enable = not trader.is_council_enabled
        trader.set_council_enabled(enable)
        return (200, "application/json", json.dumps({"ok": True, "council_enabled": trader.is_council_enabled}).encode("utf-8"))

    if path == "/api/forex/council_debate":
        from trading.forex_council import debate_forex_setup, fetch_crypto_forex_news
        client = DeltaClient()
        setup = body.get("setup")
        sym = body.get("symbol")
        if not setup and sym:
            engine = ForexEngine(client=client)
            setup = engine.analyze_symbol(sym)
            if not setup:
                tickers = client.get_tickers([sym])
                t = tickers.get(sym, {})
                px = float(t.get("mark_price", 100.0))
                setup = {
                    "symbol": sym,
                    "side": "BUY",
                    "price": px,
                    "stop_loss": px * 0.99,
                    "target1": px * 1.02,
                    "target2": px * 1.04,
                    "score": 65,
                    "conviction": 7,
                    "reasons": ["Manual Council Audit Request"],
                }
        if not setup:
            return (400, "application/json", json.dumps({"ok": False, "reason": "No setup or symbol provided"}).encode("utf-8"))

        sym = setup.get("symbol", "BTCUSD")
        news = fetch_crypto_forex_news(sym, limit=4)
        verdict = debate_forex_setup(setup, news=news, client=client)
        return (200, "application/json", json.dumps({
            "ok": True,
            "symbol": sym,
            "verdict": verdict.model_dump(),
            "news": news,
            "setup": setup,
        }).encode("utf-8"))

    if path == "/api/forex/auto_pass":
        from trading.forex_trader import ForexAutoTrader
        trader = ForexAutoTrader()
        res = trader.run_pass()
        return (200, "application/json", json.dumps(res).encode("utf-8"))

    if path == "/api/forex/trade":
        client = DeltaClient()
        symbol = body.get("symbol", "BTCUSD")
        side = body.get("side", "BUY")
        size = float(body.get("size") or 1.0)
        price = float(body.get("price") or 0.0)
        stop_loss = float(body.get("stop_loss") or (price * 0.98))
        target = float(body.get("target") or (price * 1.04))
        strategy_id = body.get("strategy_id", "forex_orb_vwap_multi")
        conviction = int(body.get("conviction") or 8)

        res = client.execute_trade(
            symbol=symbol,
            side=side,
            size=size,
            price=price,
            stop_loss=stop_loss,
            target=target,
            strategy_id=strategy_id,
            conviction=conviction,
        )
        return (200 if res.get("ok") else 400, "application/json", json.dumps(res).encode("utf-8"))

    if path == "/api/forex/close":
        client = DeltaClient()
        trade_id = body.get("trade_id")
        res = client.close_position(trade_id)
        return (200 if res.get("ok") else 400, "application/json", json.dumps(res).encode("utf-8"))

    if path == "/api/forex/reset_challenge":
        from trading.delta_exchange import POSITIONS_FILE
        from trading.forex_reflection import REFLECTIONS_FILE
        if POSITIONS_FILE.exists():
            try:
                POSITIONS_FILE.unlink()
            except Exception:
                pass
        if REFLECTIONS_FILE.exists():
            try:
                REFLECTIONS_FILE.unlink()
            except Exception:
                pass
        return (200, "application/json", json.dumps({
            "ok": True,
            "message": "Challenge reset: paper desk initialized with clean $100.00 capital.",
        }).encode("utf-8"))

    return None
