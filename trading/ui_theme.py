"""One design system for both local pages — the dashboard and the F&O scanner.

Kept in a single module so the two views cannot drift apart: a token added here
appears on both, and neither page carries its own copy of the palette.

The colours were checked with a palette validator against the real card
surfaces rather than by eye. Two results are load-bearing:

  * every status step clears 4.5:1 as text, because these colours label actual
    prices (a stop, a target), not just marks;
  * the stop/target pair is separated by LIGHTNESS as well as hue, because
    red-vs-green is the pair colour-blind readers lose and mistaking a stop for
    a target is the costliest error these pages can cause. On the near-black
    surface that pushes the green above the categorical lightness band — a
    deliberate trade, since the contrast floor and that ceiling cannot both
    hold while keeping the pair separable.

Dark is the designed default (a desk runs dark); light is a fully worked
alternate, not an inverted afterthought.
"""
from __future__ import annotations

CSS = r"""
:root{
  --bg:#0b0e12; --bg-2:#101419; --card:#13181e; --cell:#181e25; --cell-2:#202830;
  --line:#272f38; --line-2:#35414c;
  --ink:#e8edf1; --ink-2:#a6b0b9; --ink-3:#77838e;
  --accent:#79a9b5; --good:#7cc6a1; --warn:#d4ad69; --bad:#d78083;
  --good-soft:rgba(124,198,161,.12); --bad-soft:rgba(215,128,131,.12);
  --warn-soft:rgba(212,173,105,.12); --accent-soft:rgba(121,169,181,.12);
  --track:#252d35; --link:#9ac4ce;
  --up:#7cc6a1; --down:#d78083;
  --shadow:0 1px 2px rgba(0,0,0,.18);
  color-scheme:dark;
}
:root[data-theme="light"]{
  --bg:#f3f5f6; --bg-2:#fbfcfc; --card:#ffffff; --cell:#f6f8f8; --cell-2:#edf1f2;
  --line:#e1e6e8; --line-2:#cbd4d8;
  --ink:#172126; --ink-2:#526169; --ink-3:#74828a;
  --accent:#356e7b; --good:#287c57; --warn:#8e6722; --bad:#a34f55;
  --good-soft:rgba(40,124,87,.09); --bad-soft:rgba(163,79,85,.09);
  --warn-soft:rgba(142,103,34,.09); --accent-soft:rgba(53,110,123,.09);
  --track:#e7ecee; --link:#285f6b;
  --up:#287c57; --down:#a34f55;
  --shadow:0 1px 3px rgba(23,33,38,.045);
  color-scheme:light;
}
*{box-sizing:border-box}
a{color:var(--link)}
body{margin:0;background:var(--bg);color:var(--ink);
  font:13px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  -webkit-font-smoothing:antialiased}
/* A faint grid gives the console depth without competing with the data. */
body::before{display:none}
.mono{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  font-variant-numeric:tabular-nums}
.wrap{position:relative;z-index:1;max-width:1480px;margin:0 auto;padding:0 28px 64px}
.muted{color:var(--ink-3)}
.up{color:var(--up)} .down{color:var(--down)}
.scroll{overflow-x:auto}

/* ---------- top bar ---------- */
.top{position:sticky;top:0;z-index:50;margin:0 -28px;padding:13px 28px 0;
  background:color-mix(in srgb,var(--bg-2) 97%,transparent);
  backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
  border-bottom:1px solid var(--line);
  display:flex;flex-direction:column;gap:8px}
.top-bar{display:flex;align-items:center;justify-content:space-between;width:100%;gap:10px}
.brand{display:flex;align-items:center;gap:10px;min-width:0;flex-shrink:0}
.mark{width:30px;height:30px;border-radius:8px;flex:none;display:grid;place-items:center;
  background:var(--accent);color:#0b0e12;
  font-weight:800;font-size:11px;letter-spacing:-.5px}
.brand-text h1{margin:0;font-size:13px;font-weight:700;letter-spacing:.08em;
  text-transform:uppercase;white-space:nowrap}
.brand-name{font-size:14px;font-weight:750;letter-spacing:.055em;color:var(--ink)}
.brand-text .win{color:var(--ink-3);font-size:10.5px;letter-spacing:.04em}
.top-actions{display:flex;align-items:center;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.nav{display:flex;align-items:center;gap:5px;border:0;border-radius:0;overflow:hidden;
  background:transparent;width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;white-space:nowrap;
  padding:12px 0 0;margin-top:11px;border-top:1px solid var(--line)}
.nav::-webkit-scrollbar{display:none}
.nav a{padding:7px 11px;font-size:12px;font-weight:550;letter-spacing:0;
  text-transform:none;color:var(--ink-2);text-decoration:none;white-space:nowrap;flex-shrink:0;border-radius:7px}
.nav a+a{border-left:0}
.nav a:hover{background:var(--cell);color:var(--ink)}
.nav a[aria-current=page]{background:var(--cell-2);color:var(--ink)}
.live{display:inline-flex;align-items:center;gap:7px;font-size:11px;color:var(--ink-2);
  letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.led{width:7px;height:7px;border-radius:50%;background:var(--good);flex:none}
.led.busy{background:var(--accent);animation:pulse 1.1s ease-in-out infinite}
.led.stale{background:var(--bad)}
@keyframes pulse{50%{opacity:.25}}
.spin{width:10px;height:10px;border:2px solid currentColor;border-top-color:transparent;
  border-radius:50%;animation:sp .7s linear infinite;display:inline-block}
@keyframes sp{to{transform:rotate(360deg)}}

/* ---------- controls ---------- */
.btn,select.btn{background:var(--cell);color:var(--ink);border:1px solid var(--line);
  border-radius:8px;padding:6px 11px;font:inherit;font-size:11px;font-weight:600;
  letter-spacing:.06em;text-transform:uppercase;cursor:pointer;
  display:inline-flex;align-items:center;gap:6px}
.btn:hover{background:var(--cell-2);border-color:var(--line-2)}
.btn[disabled]{opacity:.5;cursor:default}
.btn.go{border-color:color-mix(in srgb,var(--accent) 45%,var(--line));color:var(--accent)}
select.btn{text-transform:none;letter-spacing:0;font-weight:500}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;
  background:var(--cell)}
.seg button{background:transparent;color:var(--ink-3);border:0;padding:6px 11px;
  font:inherit;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;
  cursor:pointer}
.seg button+button{border-left:1px solid var(--line)}
.seg button[aria-pressed=true]{background:var(--accent-soft);color:var(--accent)}
.seg button .n{color:var(--ink-3);margin-left:5px;font-weight:500}
.seg button[aria-pressed=true] .n{color:inherit;opacity:.75}
.chk{display:inline-flex;align-items:center;gap:6px;font-size:11px;color:var(--ink-2);
  letter-spacing:.05em;text-transform:uppercase;cursor:pointer}

/* ---------- surfaces ---------- */
section{margin-top:18px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:10px;
  box-shadow:var(--shadow);overflow:hidden}
.panel > h2{margin:0;padding:12px 16px;font-size:11px;letter-spacing:.035em;
  text-transform:none;color:var(--ink-2);border-bottom:1px solid var(--line);
  background:var(--cell);font-weight:600;display:flex;align-items:center;gap:8px}
.panel > h2 .sub{color:var(--ink-3);font-weight:400;letter-spacing:.03em;
  text-transform:none;font-size:11px}
.panel .body{padding:12px 13px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
  gap:10px;margin-top:14px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:9px;
  padding:15px 16px;box-shadow:none}
.kpi .k{font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-3)}
.kpi .v{font-size:23px;font-weight:620;margin-top:5px;letter-spacing:-.025em}
.kpi .v.hero{font-size:40px;line-height:1.05;font-weight:700}
.kpi .f{font-size:11px;color:var(--ink-3);margin-top:3px}

/* ---------- badges: glyph + word carry the state, colour reinforces ------- */
.badge{display:inline-flex;align-items:center;gap:6px;border-radius:7px;padding:4px 10px;
  font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;
  border:1px solid var(--line-2);background:var(--cell);color:var(--ink)}
.badge .g{font-size:12px;line-height:1}
.badge.sm{padding:3px 8px;font-size:10px}
.badge.v-buy,.badge.ok,.badge.approve,.badge.buy{border-color:var(--good);background:var(--good-soft)}
.badge.v-buy .g,.badge.ok .g,.badge.approve .g,.badge.buy .g{color:var(--good)}
.badge.v-watch,.badge.caution,.badge.hold{border-color:var(--warn);background:var(--warn-soft)}
.badge.v-watch .g,.badge.caution .g,.badge.hold .g{color:var(--warn)}
.badge.v-avoid .g{color:var(--ink-3)}
.badge.veto,.badge.err,.badge.sell{border-color:var(--bad);background:var(--bad-soft)}
.badge.veto .g,.badge.err .g,.badge.sell .g{color:var(--bad)}
.badge.bull{border-color:var(--good);background:var(--good-soft)}
.badge.bull .g{color:var(--good)}
.badge.bear{border-color:var(--bad);background:var(--bad-soft)}
.badge.bear .g{color:var(--bad)}

/* ---------- tables ---------- */
table{width:100%;border-collapse:collapse;font-size:12px}
th{background:var(--cell);color:var(--ink-3);font-weight:600;text-align:left;
  padding:7px 10px;border-bottom:1px solid var(--line);white-space:nowrap;
  font-size:10px;letter-spacing:.09em;text-transform:uppercase}
td{padding:7px 10px;border-bottom:1px solid var(--line);color:var(--ink-2);
  white-space:nowrap;vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
td.strong{color:var(--ink);font-weight:600}
tbody tr:hover td{background:var(--cell)}
.empty{padding:16px;color:var(--ink-3);font-size:12.5px;text-align:center}

/* ---------- NIFTY 50 index-option panel (shared by both pages) ---------- */
.nfx .hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:11px 13px}
.nfx .spot{font-size:20px;font-weight:700;font-variant-numeric:tabular-nums}
.nfx .st{font-size:11px;color:var(--ink-2);letter-spacing:.04em}
.nfx .call{display:flex;align-items:baseline;gap:9px;flex-wrap:wrap;
  padding:0 13px 11px}
.nfx .strike{font-size:18px;font-weight:700;font-variant-numeric:tabular-nums}
.nfx .nocall{color:var(--bad);font-weight:700;letter-spacing:.06em;font-size:11px}
.nfx .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));
  gap:1px;background:var(--line);border-top:1px solid var(--line)}
.nfx .grid div{background:var(--cell);padding:8px 11px}
.nfx .grid .k{font-size:9px;letter-spacing:.10em;text-transform:uppercase;color:var(--ink-3)}
.nfx .grid .v{font-size:14px;font-weight:650;margin-top:2px;font-variant-numeric:tabular-nums}
.nfx .grid .v.bad{color:var(--bad)} .nfx .grid .v.good{color:var(--good)}
.nfx .grid .n{font-size:10px;color:var(--ink-3);margin-top:1px}
.nfx .lvl{padding:9px 13px;font-size:12px;color:var(--ink-2);
  border-top:1px solid var(--line);display:flex;gap:8px 16px;flex-wrap:wrap}
.nfx .lvl b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}
.nfx ul{margin:0;padding:9px 13px 9px 30px;font-size:12px;color:var(--ink-2);
  border-top:1px solid var(--line)}
.nfx ul.bad li{color:var(--bad)}
.nfx .decay{display:flex;gap:8px 14px;flex-wrap:wrap;align-items:baseline;
  padding:9px 13px;border-top:1px solid var(--line);font-size:12px;
  color:var(--ink-2);font-variant-numeric:tabular-nums}
.nfx .decay .k{font-size:9px;letter-spacing:.10em;text-transform:uppercase;
  color:var(--ink-3)}
.nfx .cav{padding:8px 13px;font-size:10.5px;color:var(--ink-3);
  border-top:1px solid var(--line)}

/* ---------- chain positioning & levels ---------- */
.ctxp .ctx{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));
  gap:1px;background:var(--line)}
.ctxp .ctx > div{background:var(--card);padding:9px 12px}
.ctxp .ctx .k{font-size:9px;letter-spacing:.10em;text-transform:uppercase;color:var(--ink-3)}
.ctxp .ctx .v{font-size:15px;font-weight:650;margin-top:2px}
.ctxp .ctx .n{font-size:10px;color:var(--ink-3);margin-top:1px}
.ctxp .cav{padding:8px 12px;font-size:10.5px;color:var(--ink-3);
  border-top:1px solid var(--line)}

/* ---------- 4 AI Agents Council styles ---------- */
.agent-card{background:var(--cell);border:1px solid var(--line);border-radius:10px;padding:14px;transition:all .2s ease;display:flex;flex-direction:column;gap:10px;box-shadow:var(--shadow)}
.agent-card:hover{border-color:var(--line-2);transform:translateY(-2px)}
.agent-header{display:flex;align-items:center;gap:10px}
.agent-avatar{width:34px;height:34px;border-radius:9px;display:grid;place-items:center;font-size:17px;flex:none}
.agent-tech .agent-avatar{background:linear-gradient(135deg,#0284c7,#38bdf8);box-shadow:0 0 10px rgba(56,189,248,.3)}
.agent-bull .agent-avatar{background:linear-gradient(135deg,#059669,#34d399);box-shadow:0 0 10px rgba(52,211,153,.3)}
.agent-bear .agent-avatar{background:linear-gradient(135deg,#e11d48,#fb7185);box-shadow:0 0 10px rgba(251,113,133,.3)}
.agent-trader .agent-avatar{background:linear-gradient(135deg,#d97706,#fbbf24);box-shadow:0 0 10px rgba(251,191,36,.3)}
.agent-name{font-weight:700;font-size:13px;color:var(--ink);letter-spacing:.02em}
.agent-role{font-size:10.5px;color:var(--ink-3);letter-spacing:.04em;text-transform:uppercase}
.agent-status-pill{margin-left:auto;font-size:10px;font-weight:600;padding:2px 7px;border-radius:999px;display:inline-flex;align-items:center;gap:4px}
.agent-body{background:var(--card);border:1px solid var(--line);border-radius:7px;padding:10px;font-size:12px;color:var(--ink-2);line-height:1.55;min-height:90px;flex:1}
.conviction-meter{background:var(--track);height:8px;border-radius:999px;overflow:hidden;margin:6px 0;position:relative}
.conviction-fill{height:100%;border-radius:999px;transition:width .4s ease}

/* ---------- banner + footer ---------- */
.banner{margin-top:14px;border:1px solid var(--bad);background:var(--bad-soft);
  border-radius:10px;padding:11px 14px;font-size:12.5px;color:var(--ink)}
.banner b{display:block;color:var(--bad);letter-spacing:.05em;text-transform:uppercase;
  font-size:11px;margin-bottom:3px}
.foot{margin-top:18px;padding-top:12px;border-top:1px solid var(--line);
  font-size:11px;color:var(--ink-3);line-height:1.6}
@keyframes slideIn{from{opacity:0;transform:translateY(-12px) scale(0.96)}to{opacity:1;transform:translateY(0) scale(1)}}

/* ---------- Responsive Mobile & Tablet Optimization ---------- */
.hide-mobile{display:inline}
@media (max-width: 900px){
  html, body{overflow-x:hidden;width:100%;-webkit-text-size-adjust:100%}
  .wrap{padding:0 10px 48px;max-width:100%;overflow-x:hidden}
  .top{margin:0 -10px;padding:8px 10px;flex-direction:column;align-items:stretch;gap:6px}
  .top-bar{display:flex;align-items:center;justify-content:space-between;width:100%;gap:6px}
  .brand{gap:6px;min-width:0;flex-shrink:1}
  .brand-text h1{font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:140px}
  .brand-text .win{font-size:10px}
  .top-actions{display:flex;align-items:center;gap:4px;flex-shrink:0;margin-left:0;flex-wrap:nowrap}
  .top-actions .btn{padding:4px 6px;font-size:10px;white-space:nowrap;height:28px}
  #alertLabel{display:none}
  .nav{display:flex;width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;
    white-space:nowrap;gap:4px;padding:2px 0 4px;border:none;background:transparent}
  .nav::-webkit-scrollbar{display:none}
  .nav a{padding:6px 11px;font-size:11px;border-radius:7px;border:1px solid var(--line);
    background:var(--cell);flex-shrink:0}
  .nav a+a{border-left:1px solid var(--line)}
  .nav-sub{display:none}

  /* Universal Panels & KPI Grids */
  .panel{border-radius:9px}
  .panel .body{padding:10px}
  .kpis{grid-template-columns:repeat(2,1fr) !important;gap:8px !important;margin-top:10px;padding:8px !important}
  .kpi,.kpi-tile{padding:9px 10px !important;border-radius:8px}
  .kpi .v,.kpi-value{font-size:18px !important}
  .kpi .v.hero{font-size:24px !important}
  .kpi .k,.kpi-label{font-size:9.5px !important}
  .kpi .f,.kpi-subtext{font-size:9.5px !important}

  /* Universal Touch-Friendly Responsive Tables */
  .scroll,.table-responsive{overflow-x:auto;-webkit-overflow-scrolling:touch;width:100%;max-width:100%;
    display:block;margin-bottom:8px;scrollbar-width:thin}
  .scroll::-webkit-scrollbar{height:4px}
  .scroll::-webkit-scrollbar-thumb{background:var(--line-2);border-radius:4px}
  table{font-size:11px !important;min-width:580px}
  th,td{padding:6px 8px !important}
  table td:first-child,table th:first-child{position:sticky;left:0;z-index:2;background:var(--card);box-shadow:2px 0 6px rgba(0,0,0,0.3)}
  table th:first-child{background:var(--cell);z-index:3}

  /* Universal Options & Levels Cards */
  .nfx .grid,.bn-levels,.ctxp .ctx{grid-template-columns:repeat(2,1fr) !important}
  .nfx .lvl{padding:8px 10px;font-size:11px;gap:6px 10px}
  .btn,select.btn{padding:5px 9px;font-size:10.5px}
  .seg button{padding:5px 8px;font-size:10px}
}
@media (max-width: 768px){
  .hide-mobile{display:none !important}
  .brand-text .win{display:none !important}
  .brand-text h1{font-size:11px;max-width:115px}
  .top-actions #deltaPill{display:none !important}
  .top-actions .btn, .top-actions select.btn{padding:3px 6px;font-size:10px;height:26px}
  .live{font-size:10px;gap:4px}
  .live .led{width:6px;height:6px}
}
@media (max-width: 480px){
  .brand-text h1{font-size:10.5px;max-width:95px}
  .top-actions{gap:3px}
  .top-actions .btn, .top-actions select.btn{padding:3px 5px;font-size:9.5px;height:25px}
  .kpi .v,.kpi-value{font-size:16px !important}
  .kpi .v.hero{font-size:21px !important}
}

/* Desktop app shell: fixed navigation rail with a fluid work area. */
@media (min-width:900px){
  .wrap{max-width:none;margin:0 20px 0 248px;padding:22px 18px 64px 0}
  .top{position:fixed;inset:0 auto 0 0;width:236px;height:100vh;margin:0;padding:22px 14px 18px;
    background:var(--bg-2);border-right:1px solid var(--line);border-bottom:0;
    display:flex;flex-direction:column;align-items:stretch;gap:22px;overflow-y:auto;overflow-x:hidden}
  .top-bar{display:flex;flex-direction:column;align-items:stretch;gap:18px}
  .brand{width:100%;padding:0 4px}
  .brand > a{width:100%;gap:10px !important}
  .brand-text{min-width:0}
  .brand-text .win{display:block;font-size:10px;white-space:nowrap}
  .top-actions{display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:7px}
  .top-clock{order:0;justify-content:center;padding:8px 7px !important;font-size:10px !important}
  .top-actions > .btn,.top-actions > a.btn,.top-actions > select.btn{width:100%;justify-content:flex-start;min-height:34px}
  .top-actions #dateSel{order:1}
  .top-actions #btnAlertToggle{order:2}
  .top-actions #deltaPill{order:3}
  .top-actions #fyersPill{order:4}
  .top-actions #theme{order:5}
  .nav{display:flex;flex-direction:column;align-items:stretch;gap:4px;width:100%;margin:0;padding:16px 0 0;
    border-top:1px solid var(--line);overflow:visible;white-space:normal}
  .nav::before{content:"WORKSPACE";padding:0 10px 7px;color:var(--ink-3);font-size:10px;
    font-weight:650;letter-spacing:.09em}
  .nav a{display:flex;align-items:center;gap:10px;position:relative;width:100%;padding:10px 11px;
    font-size:12.5px;color:var(--ink-2);border-radius:7px}
  .nav a::before{content:"";width:6px;height:6px;border:1px solid var(--ink-3);border-radius:2px;flex:none}
  .nav a:hover{background:var(--cell);color:var(--ink)}
  .nav a[aria-current=page]{background:var(--cell);color:var(--ink);font-weight:650}
  .nav a[aria-current=page]::before{background:var(--accent);border-color:var(--accent)}
  body.sidebar-layout{display:block !important;min-height:100vh;margin:0 !important;width:100% !important}
  .page-main{box-sizing:border-box;width:auto;max-width:none;min-width:0;margin:0 20px 0 248px;padding:24px 18px 40px 0}
}
@media (max-width:899px){
  .wrap{margin-left:auto;margin-right:auto}
  .top{position:sticky;inset:auto;width:auto;height:auto;overflow:visible}
  .nav{flex-direction:row;align-items:center;gap:5px}
  body.sidebar-layout{display:block !important;margin:0 !important;width:100% !important}
  body.sidebar-layout > header.top{position:sticky !important;inset:auto !important;top:0;
    width:auto !important;height:auto;margin:0 !important}
  body.sidebar-layout > main{width:auto !important;max-width:1600px !important;
    margin:0 auto !important;padding:16px 20px 40px}
  .page-main{width:auto;max-width:1600px;margin:0 auto;padding:16px 20px 40px}
}
@media (min-width:900px){
  button.sidebar-toggle{position:fixed!important;top:12px!important;left:188px!important;z-index:1000!important;
    display:grid!important;place-items:center;width:40px!important;height:40px!important;padding:0!important;
    border:1px solid var(--line-2)!important;border-radius:9px!important;background:var(--cell-2)!important;
    color:var(--ink)!important;font-size:20px!important;line-height:1!important;cursor:pointer!important}
  .sidebar-toggle:hover{background:var(--cell-2)}
  body.nav-collapsed .top{position:fixed!important;inset:0 auto auto 0!important;width:0!important;
    min-width:0!important;height:0!important;margin:0!important;padding:0!important;
    overflow:visible!important;border:0!important;gap:0!important}
  body.nav-collapsed .top > :not(.sidebar-toggle){display:none!important}
  body.nav-collapsed button.sidebar-toggle{left:12px!important}
  body.nav-collapsed .wrap{max-width:none!important;margin:0!important;
    padding:58px 18px 48px!important}
  body.nav-collapsed main{box-sizing:border-box;width:100%!important;max-width:none!important;
    margin:0!important;padding:58px 18px 40px!important}
}
@media (max-width:899px){.sidebar-toggle{display:none!important}}
"""


def topbar(title: str, active: str, right: str = "", subtitle_id: str = "win") -> str:
    """The shared institutional header. `active` is "dashboard", "scanner", "forex", "charts", or "target"."""
    def cur(name: str) -> str:
        return ' aria-current="page"' if name == active else ""
    return f"""  <header class="top">
    <button type="button" class="sidebar-toggle" id="sidebarToggle" aria-label="Minimize navigation"
      aria-expanded="true" title="Minimize navigation"
      onclick="var c=document.body.classList.toggle('nav-collapsed');this.textContent=c?'›':'☰';this.setAttribute('aria-label',c?'Expand navigation':'Minimize navigation');this.setAttribute('aria-expanded',String(!c));this.title=c?'Expand navigation':'Minimize navigation';try{{localStorage.setItem('sidebar-collapsed',c?'1':'0')}}catch(e){{}}">☰</button>
    <div class="top-bar">
      <div class="brand">
        <a href="/" style="text-decoration:none;display:flex;align-items:center;gap:11px">
          <div class="mark" aria-hidden="true">S</div>
          <div class="brand-text">
            <div style="display:flex;align-items:center;gap:6px">
              <span class="brand-name">SHUBYA AI</span>
            </div>
            <div style="font-size:10.5px;color:var(--ink-3);display:flex;align-items:center;gap:6px;margin-top:1px">
              <span style="color:var(--ink-2);font-weight:600">{title}</span>
              <span style="opacity:0.4">•</span>
              <span class="win mono" id="{subtitle_id}">…</span>
            </div>
          </div>
        </a>
      </div>
      <div class="top-actions">
        <div class="top-clock hide-mobile" style="display:flex;align-items:center;gap:7px;padding:5px 10px;background:var(--cell);border:1px solid var(--line);border-radius:8px;font-size:11px;font-family:ui-monospace,monospace">
          <span style="color:var(--good);display:flex;align-items:center;gap:5px;font-weight:700">
            <span class="led" style="width:6px;height:6px;background:var(--good);box-shadow:0 0 6px var(--good)"></span>
            <span id="topClockIST">--:--:-- IST</span>
          </span>
          <span style="color:var(--ink-3);opacity:0.5">|</span>
          <span style="color:var(--ink-2)" id="topClockUTC">--:--:-- UTC</span>
        </div>
        <button class="btn" id="btnAlertToggle" title="Toggle Audio Chimes &amp; Desktop Alerts" onclick="window.ScannerAlerts &amp;&amp; window.ScannerAlerts.toggle()">
          <span id="alertIcon">🔔</span><span class="hide-mobile" id="alertLabel"> Alerts ON</span>
        </button>
        <a id="deltaPill" class="btn" style="border-color:var(--warn);background:var(--warn-soft);color:var(--warn)" href="/forex">🌐 Delta…</a>
        <a id="fyersPill" class="btn" target="_blank" href="/api/fyers/login">Fyers…</a>
{right}
        <button class="btn" id="theme" title="Switch dark / light / system">Dark</button>
      </div>
    </div>
    <nav class="nav">
      <a href="/"{cur("dashboard")}>Overview</a>
      <a href="/charts"{cur("charts")}>Charts</a>
      <a href="/forex"{cur("forex")}>Forex &amp; Crypto</a>
      <a href="/target"{cur("target")}>Goals</a>
      <a href="/#agents-desk">AI Council</a>
      <a href="/fno"{cur("scanner")}>Options</a>
    </nav>
  </header>"""


# One implementation of the NIFTY panel, injected into both pages, so the
# dashboard and the scanner cannot drift on how an index trade is presented.
# `nf` is the host page's number formatter — the two pages name theirs
# differently, so it is passed in rather than assumed.
NIFTY_JS = r"""
function niftyPanel(ix, nf){
  const mk = (t,c,x) => { const n=document.createElement(t); if(c) n.className=c;
    if(x!==undefined) n.textContent=x; return n; };
  const box = mk("section","panel nfx");
  const h2 = mk("h2");
  const titleName = (ix && ix.name) ? ix.name : "NIFTY 50";
  h2.append(document.createTextNode(titleName + " option"));
  if(!ix){
    box.append(h2);
    box.append(mk("div","empty","No index read this scan."));
    return box;
  }
  const buyable = ix.tradeable && ix.option && ix.option.quote;
  const kind = (ix.direction === "PUT" || (ix.option && ix.option.quote && ix.option.quote.option_type === "Put")) ? "PE" : "CE";
  const badge = mk("span","badge sm " + (buyable ? "v-buy" : "v-avoid"));
  badge.append(mk("span","g", buyable ? "\u2713" : "\u2715"));
  badge.append(document.createTextNode(buyable ? ("BUY " + kind) : "NO TRADE"));
  h2.append(badge);
  box.append(h2);

  const hd = mk("div","hd");
  hd.append(mk("span","spot mono", nf(ix.spot)));
  hd.append(mk("span","st", ix.status));
  hd.append(mk("span","st", "range " + nf(ix.or_low) + " – " + nf(ix.or_high)));
  box.append(hd);

  const o = ix.option;
  const call = mk("div","call");
  if(o && o.quote){
    const q = o.quote;
    call.append(mk("span","strike mono", q.strike + " " + kind + " @ " + nf(q.ltp)));
    call.append(mk("span","chip", q.expiry));
    call.append(mk("span","chip", q.moneyness));
    call.append(mk("span","st", "OI " + (q.open_interest||0).toLocaleString("en-IN")));

    const lotSize = q.lot_size || (titleName.includes("BANK") ? 30 : 65);
    const buyBtn = mk("button", "btn sm go", "Paper Buy " + kind + " (Lot: " + lotSize + ")");
    buyBtn.style.marginLeft = "auto";
    buyBtn.onclick = async () => {
      buyBtn.disabled = true;
      buyBtn.textContent = "Executing…";
      try {
        const res = await fetch("/api/trade", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({
            symbol: q.identifier || q.symbol || (titleName.replace(/\s+/g, "")) + q.strike + kind,
            underlying: titleName,
            side: "BUY",
            qty: lotSize,
            is_option: true,
            option_type: kind,
            price: q.ltp,
            stop_loss: o.premium_at_stop || (q.ltp * 0.7),
            target: o.premium_at_t1 || (q.ltp * 1.5),
            strategy_id: "index_orb_option"
          })
        });
        const j = await res.json();
        if(j.ok) {
          buyBtn.textContent = "✓ Trade #" + j.trade_id;
          buyBtn.style.background = "var(--good)";
        } else {
          buyBtn.textContent = "✗ Rejected";
          buyBtn.title = j.reason || j.error || "Order rejected";
          setTimeout(() => { buyBtn.disabled = false; buyBtn.textContent = "Paper Buy " + kind; }, 3000);
        }
      } catch(err) {
        buyBtn.textContent = "✗ Error";
        setTimeout(() => { buyBtn.disabled = false; buyBtn.textContent = "Paper Buy " + kind; }, 3000);
      }
    };
    call.append(buyBtn);
  } else {
    call.append(mk("span","nocall","NO CALL"));
    call.append(mk("span","st", (o && o.rejections && o.rejections[0]) ||
      (ix.rejections && ix.rejections[0]) || "no candidate strike"));
  }
  box.append(call);

  if(o && o.quote && o.premium_at_t1 !== null && o.premium_at_t1 !== undefined){
    const g = mk("div","grid");
    const cell=(k,v,cls,n)=>{const d=mk("div"); d.append(mk("div","k",k));
      d.append(mk("div","v "+(cls||""),v)); if(n) d.append(mk("div","n",n)); g.append(d);};
    const pct = p => o.quote.ltp>0 ? ((p-o.quote.ltp)/o.quote.ltp*100).toFixed(0)+"%" : "";
    cell("Pay now","\u20b9"+nf(o.quote.ltp));
    if(o.premium_at_stop!==null && o.premium_at_stop!==undefined)
      cell("At index stop","\u20b9"+nf(o.premium_at_stop),"bad",pct(o.premium_at_stop));
    cell("At target 1","\u20b9"+nf(o.premium_at_t1),"good",pct(o.premium_at_t1));
    cell("At target 2","\u20b9"+nf(o.premium_at_t2),"good",pct(o.premium_at_t2));
    if(o.option_rr!==null && o.option_rr!==undefined)
      cell("Option R:R", o.option_rr.toFixed(2)+":1", o.option_rr>=1?"good":"bad");
    box.append(g);
  }

  if(ix.target1){
    const l = mk("div","lvl");
    const kv=(k,v)=>{const s=mk("span"); s.append(document.createTextNode(k+" "));
      s.append(mk("b",null,nf(v))); l.append(s);};
    kv("index entry", ix.entry_low); kv("–", ix.entry_high);
    kv("stop", ix.stop); kv("T1", ix.target1); kv("T2", ix.target2);
    box.append(l);
  }

  const list = (items, cls) => {
    if(!items || !items.length) return;
    const ul = mk("ul", cls);
    items.forEach(x => ul.append(mk("li", null, x)));
    box.append(ul);
  };
  list(buyable ? ix.reasons : ix.rejections, buyable ? null : "bad");
  if(o && o.warnings && o.warnings.length) list(o.warnings, "bad");
  if(o && o.decay && o.decay.length){
    const d = mk("div","decay");
    d.append(mk("span","k","If NIFTY does not move"));
    o.decay.forEach(x => {
      const s2 = mk("span","st");
      s2.textContent = (x.days < 1 ? "tonight" : "+" + x.days + "d") + " "
        + nf(x.premium) + (x.pct_left !== null ? " (" + Math.round(x.pct_left) + "%)" : "");
      d.append(s2);
    });
    box.append(d);
  }
  if(ix.caveats && ix.caveats.length)
    box.append(mk("div","cav","\u26a0 " + ix.caveats[0]));
  return box;
}
"""

CONTEXT_JS = r"""
// Chain positioning and yesterday's levels. Context for every candidate, so it
// lives in one panel rather than being repeated on each card.
function contextPanel(chain, piv, nf){
  const mk = (t,c,x) => { const n=document.createElement(t); if(c) n.className=c;
    if(x!==undefined) n.textContent=x; return n; };
  if(!chain && !piv) return null;
  const box = mk("section","panel ctxp");
  box.append(mk("h2","", "Chain positioning & levels"));
  const body = mk("div","ctx");

  const cell = (k, v, note) => {
    const d = mk("div");
    d.append(mk("div","k",k));
    d.append(mk("div","v mono",v));
    if(note) d.append(mk("div","n",note));
    body.append(d);
  };
  if(chain){
    if(chain.pcr !== null && chain.pcr !== undefined)
      cell("PCR", chain.pcr.toFixed(2), chain.pcr_label);
    if(chain.max_pain !== null && chain.max_pain !== undefined)
      cell("Max pain", nf(chain.max_pain),
           chain.max_pain_useful ? chain.expiry
             : (chain.days_to_expiry + "d out — not an intraday level"));
    if(chain.resistance_strike)
      cell("OI resistance", chain.resistance_strike + " CE",
           Math.round(chain.resistance_oi).toLocaleString("en-IN") + " OI");
    if(chain.support_strike)
      cell("OI support", chain.support_strike + " PE",
           Math.round(chain.support_oi).toLocaleString("en-IN") + " OI");
  }
  if(piv){
    cell("Pivot", nf(piv.pivot),
         "CPR " + nf(piv.bc) + "–" + nf(piv.tc));
    cell("CPR width", piv.cpr_width_pct.toFixed(2) + "%", piv.cpr_label);
    cell("R1 / S1", nf(piv.r1) + " / " + nf(piv.s1),
         "R2 " + nf(piv.r2) + " · S2 " + nf(piv.s2));
    if(piv.gap) cell("Open", nf(piv.gap.open), piv.gap.label);
  }
  box.append(body);
  box.append(mk("div","cav","\u26a0 positioning and levels are context, not "
    + "signals — open interest is not directional, and pivots work largely "
    + "because many traders watch the same ones"));
  return box;
}
"""

THEME_JS = r"""
const THEMES=["dark","light","system"];
function applyTheme(t){
  if(t==="system") document.documentElement.removeAttribute("data-theme");
  else document.documentElement.setAttribute("data-theme",t);
  const b=document.getElementById("theme");
  if(b) b.textContent = t.charAt(0).toUpperCase()+t.slice(1);
  try{ localStorage.setItem("fno-theme",t); }catch(e){}
}

window.ScannerAlerts = (function(){
  let audioCtx = null;
  let soundEnabled = localStorage.getItem("fno-sound-alerts") !== "false";
  let desktopEnabled = localStorage.getItem("fno-desktop-alerts") !== "false";
  let seenAlerts = new Set();
  let flashInterval = null;
  let originalTitle = document.title;

  function initAudio(){
    if(!audioCtx){
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if(AudioContext) audioCtx = new AudioContext();
    }
    if(audioCtx && audioCtx.state === 'suspended'){
      audioCtx.resume();
    }
  }

  function playSound(type){
    if(!soundEnabled) return;
    try{
      initAudio();
      if(!audioCtx) return;
      const now = audioCtx.currentTime;

      if(type === 'buy'){
        const notes = [523.25, 659.25, 783.99, 1046.50];
        notes.forEach((freq, idx) => {
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = 'triangle';
          osc.frequency.setValueAtTime(freq, now + idx * 0.08);
          gain.gain.setValueAtTime(0.25, now + idx * 0.08);
          gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.08 + 0.35);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start(now + idx * 0.08);
          osc.stop(now + idx * 0.08 + 0.4);
        });
      } else if(type === 'watch'){
        const notes = [587.33, 880.00];
        notes.forEach((freq, idx) => {
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, now + idx * 0.12);
          gain.gain.setValueAtTime(0.2, now + idx * 0.12);
          gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.12 + 0.3);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start(now + idx * 0.12);
          osc.stop(now + idx * 0.12 + 0.35);
        });
      } else {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(800, now);
        osc.frequency.exponentialRampToValueAtTime(1200, now + 0.15);
        gain.gain.setValueAtTime(0.2, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now);
        osc.stop(now + 0.3);
      }
    }catch(e){
      console.warn("Audio error:", e);
    }
  }

  function notifyDesktop(title, body, sym){
    if(!desktopEnabled || !("Notification" in window)) return;
    if(Notification.permission === "granted"){
      try{
        const n = new Notification(title, {
          body: body,
          icon: "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⚡</text></svg>",
          tag: "fno-" + sym,
          requireInteraction: false
        });
        n.onclick = function(){
          window.focus();
          focusStock(sym);
        };
      }catch(e){}
    } else if(Notification.permission !== "denied"){
      Notification.requestPermission();
    }
  }

  function showToast(opt){
    let container = document.getElementById("toastContainer");
    if(!container){
      container = document.createElement("div");
      container.id = "toastContainer";
      container.style.cssText = "position:fixed;top:60px;right:18px;z-index:99999;display:flex;flex-direction:column;gap:10px;pointer-events:none;max-width:380px;width:calc(100% - 36px);";
      document.body.appendChild(container);
    }

    const toast = document.createElement("div");
    toast.className = "alert-toast";
    toast.style.cssText = "pointer-events:auto;background:color-mix(in srgb, var(--card) 92%, transparent);backdrop-filter:blur(16px);border:1px solid var(--line-2);border-left:4px solid " + (opt.type==='BUY'?'var(--good)':'var(--warn)') + ";border-radius:10px;padding:12px 14px;box-shadow:0 12px 36px rgba(0,0,0,0.5);display:flex;flex-direction:column;gap:6px;animation:slideIn 0.3s cubic-bezier(0.16,1,0.3,1);transition:all 0.3s ease;";

    const isBuy = opt.type === 'BUY';
    toast.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div style="display:flex;align-items:center;gap:6px;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:${isBuy?'var(--good)':'var(--warn)'}">
          <span>${isBuy?'⚡ NEW BUY SETUP':'◔ WATCH BREAKOUT'}</span>
        </div>
        <button style="background:none;border:none;color:var(--ink-3);cursor:pointer;font-size:14px;padding:0 4px;" onclick="this.closest('.alert-toast').remove()">✕</button>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:2px;">
        <span style="font-size:18px;font-weight:700;color:var(--ink);">${opt.symbol}</span>
        <span style="font-size:16px;font-weight:700;font-family:ui-monospace,monospace;color:var(--ink);">₹${opt.price}</span>
      </div>
      <div style="font-size:11.5px;color:var(--ink-2);line-height:1.4;">
        ${opt.details || ''}
      </div>
      <div style="display:flex;gap:8px;margin-top:4px;">
        <button class="btn go" style="flex:1;padding:4px 8px;font-size:11px;" onclick="window.ScannerAlerts.focusStock('${opt.symbol}'); this.closest('.alert-toast').remove();">View Setup →</button>
      </div>
    `;

    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateX(20px)';
      setTimeout(() => toast.remove(), 350);
    }, 8000);
  }

  function flashTitle(msg){
    if(flashInterval) clearInterval(flashInterval);
    let toggle = false;
    flashInterval = setInterval(() => {
      if(!document.hidden){
        clearInterval(flashInterval);
        flashInterval = null;
        document.title = originalTitle;
        return;
      }
      document.title = toggle ? `🔔 ${msg}` : originalTitle;
      toggle = !toggle;
    }, 1000);
  }

  window.addEventListener("focus", () => {
    if(flashInterval){
      clearInterval(flashInterval);
      flashInterval = null;
      document.title = originalTitle;
    }
  });

  function focusStock(sym){
    const el = document.querySelector(`[data-card-sym="${sym}"]`) || document.getElementById("buynow");
    if(el){
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      el.style.outline = '2px solid var(--accent)';
      setTimeout(() => { el.style.outline = ''; }, 3000);
    }
  }

  function checkAndAlert(item, type){
    if(!item || !item.symbol) return;
    const key = `${item.symbol}_${type}_${item.structure?.status || item.score || ''}`;
    if(seenAlerts.has(key)) return;
    seenAlerts.add(key);

    const isBuy = type === 'BUY';
    const title = isBuy ? `⚡ BUY Signal: ${item.symbol}` : `◔ Watch Alert: ${item.symbol}`;
    const scoreStr = item.score ? `Score: ${Math.round(item.score)}/100 · ${item.grade || ''}` : '';
    const pxStr = item.price ? `₹${Number(item.price).toLocaleString('en-IN')}` : '';
    const details = `${scoreStr} ${item.reasons && item.reasons[0] ? '· ' + item.reasons[0] : ''}`;

    playSound(isBuy ? 'buy' : 'watch');
    notifyDesktop(title, `${pxStr} | ${details}`, item.symbol);
    showToast({
      symbol: item.symbol,
      type: type,
      price: pxStr.replace('₹',''),
      details: details
    });
    flashTitle(`${type}: ${item.symbol} (${pxStr})`);
  }

  function toggleAlerts(){
    initAudio();
    soundEnabled = !soundEnabled;
    desktopEnabled = soundEnabled;
    localStorage.setItem("fno-sound-alerts", soundEnabled);
    localStorage.setItem("fno-desktop-alerts", desktopEnabled);
    updateButtonUI();

    if(soundEnabled){
      playSound('buy');
      showToast({
        symbol: "SYSTEM TEST",
        type: "BUY",
        price: "READY",
        details: "✓ Alerts and Audio Chimes are now active for all new scanner signals."
      });
      if("Notification" in window && Notification.permission !== "granted"){
        Notification.requestPermission();
      }
    }
  }

  function updateButtonUI(){
    const btn = document.getElementById("btnAlertToggle");
    const icon = document.getElementById("alertIcon");
    const label = document.getElementById("alertLabel");
    if(btn && icon && label){
      if(soundEnabled){
        btn.style.borderColor = "var(--good)";
        btn.style.background = "var(--good-soft)";
        btn.style.color = "var(--good)";
        icon.textContent = "🔔";
        label.textContent = "Alerts ON";
      } else {
        btn.style.borderColor = "var(--line)";
        btn.style.background = "var(--cell)";
        btn.style.color = "var(--ink-3)";
        icon.textContent = "🔕";
        label.textContent = "Alerts OFF";
      }
    }
  }

  return {
    init: function(){
      updateButtonUI();
      document.addEventListener("click", initAudio, { once: true });
    },
    toggle: toggleAlerts,
    playSound: playSound,
    showToast: showToast,
    checkAndAlert: checkAndAlert,
    focusStock: focusStock
  };
})();

(function(){
  const sidebarButton=document.getElementById("sidebarToggle");
  if(sidebarButton){
    const setCollapsed=(collapsed)=>{
      document.body.classList.toggle("nav-collapsed",collapsed);
      sidebarButton.textContent=collapsed?"›":"☰";
      sidebarButton.setAttribute("aria-label",collapsed?"Expand navigation":"Minimize navigation");
      sidebarButton.setAttribute("aria-expanded",String(!collapsed));
      sidebarButton.title=collapsed?"Expand navigation":"Minimize navigation";
      try{localStorage.setItem("sidebar-collapsed",collapsed?"1":"0");}catch(e){}
    };
    let isCollapsed=false;
    try{isCollapsed=localStorage.getItem("sidebar-collapsed")==="1";}catch(e){}
    setCollapsed(isCollapsed);
  }
  const btn=document.getElementById("theme");
  if(btn) btn.addEventListener("click", ()=>{
    let t="dark"; try{ t=localStorage.getItem("fno-theme")||"dark"; }catch(e){}
    applyTheme(THEMES[(THEMES.indexOf(t)+1)%THEMES.length]);
  });
  const q=new URLSearchParams(location.search).get("theme");
  let t=THEMES.includes(q)?q:null;
  if(!t){ try{ t=localStorage.getItem("fno-theme"); }catch(e){} }
  applyTheme(t||"dark");

  if(window.ScannerAlerts) window.ScannerAlerts.init();

  function updateClocks(){
    const now = new Date();
    const ist = now.toLocaleTimeString('en-IN', { timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false });
    const utc = now.toLocaleTimeString('en-GB', { timeZone: 'UTC', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false });
    const elI = document.getElementById('topClockIST');
    const elU = document.getElementById('topClockUTC');
    if(elI) elI.textContent = ist + ' IST';
    if(elU) elU.textContent = utc + ' UTC';
  }
  updateClocks();
  setInterval(updateClocks, 1000);

  async function checkFyers(){
    try{
      const r = await fetch("/api/fyers/status");
      const st = await r.json();
      const p = document.getElementById("fyersPill");
      if(p){
        if(st.connected){
          p.style.borderColor = "var(--good)";
          p.style.background = "var(--good-soft)";
          p.style.color = "var(--good)";
          const uName = (st.profile && st.profile.name) ? st.profile.name : "Connected";
          p.innerHTML = '⚡ Fyers<span class="hide-mobile"> (' + uName + ')</span>';
          p.href = "#";
          p.onclick = (e)=>{ e.preventDefault(); alert("Fyers API v3 is Connected and Streaming Real-Time Candles!"); };
        } else {
          p.style.borderColor = "var(--warn)";
          p.style.background = "var(--warn-soft)";
          p.style.color = "var(--warn)";
          p.innerHTML = '🔑 <span class="hide-mobile">Connect </span>Fyers';
          p.href = st.auth_url || "/api/fyers/login";
          p.onclick = null;
        }
      }
    }catch(e){}
  }
  async function checkDelta(){
    try{
      const r = await fetch("/api/forex/status");
      const st = await r.json();
      const p = document.getElementById("deltaPill");
      if(p && st){
        if(st.connected){
          p.style.borderColor = "var(--good)";
          p.style.background = "var(--good-soft)";
          p.style.color = "var(--good)";
          const balStr = (st.balance && st.balance > 0) ? (" ₹" + Number(st.balance).toLocaleString("en-IN")) : "";
          const modeStr = st.mode ? st.mode.toUpperCase() : "LIVE";
          p.innerHTML = '🌐 Delta<span class="hide-mobile"> (' + modeStr + balStr + ')</span>';
        }
      }
    }catch(e){}
  }
  checkFyers();
  setInterval(checkFyers, 10000);
  checkDelta();
  setInterval(checkDelta, 12000);
})();
"""
