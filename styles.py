"""
Brute Force Simulator — CSS Theme (v2)
New design: JetBrains Mono, dark green terminal aesthetic.
"""

THEME_CSS = """
<style>
/* ── Fonts ─────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&family=Major+Mono+Display&display=swap');

/* ── Variables ──────────────────────────────────────────────────────── */
:root {
  --bg-0:       #060807;
  --panel:      rgba(14,18,14,0.85);
  --line:       rgba(120,255,160,0.10);
  --line-2:     rgba(120,255,160,0.18);
  --text:       #d8e7d8;
  --text-dim:   #6a7a6a;
  --text-mid:   #9aae9a;
  --acc-1:      #4ade80;
  --acc-1-soft: rgba(74,222,128,0.12);
  --acc-1-glow: rgba(74,222,128,0.45);
  --acc-2:      #67e8f9;
  --acc-2-glow: rgba(103,232,249,0.45);
  --acc-3:      #facc15;
  --acc-danger: #f43f5e;
}

/* ── Global ─────────────────────────────────────────────────────────── */
html, body, .stApp {
  background-color: var(--bg-0) !important;
  font-family: 'JetBrains Mono', ui-monospace, monospace !important;
  color: var(--text) !important;
}

[data-testid="stAppViewContainer"] > .main {
  background:
    radial-gradient(1200px 700px at 80% -10%, rgba(74,222,128,0.05), transparent 60%),
    radial-gradient(900px 600px at -10% 110%, rgba(103,232,249,0.03), transparent 60%) !important;
}

[data-testid="stAppViewContainer"] > .main > .block-container {
  max-width: 100% !important;
  padding: 1.8rem 2.2rem 4rem !important;
}

/* Scanlines */
.stApp::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 9999;
  background: repeating-linear-gradient(
    0deg, transparent 0, transparent 2px,
    rgba(255,255,255,0.012) 2px, rgba(255,255,255,0.012) 3px
  );
  mix-blend-mode: overlay;
}

/* Vignette */
.stApp::after {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 9998;
  box-shadow: inset 0 0 220px rgba(0,0,0,0.45);
}

/* ── Sidebar ────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(10,14,10,0.97) 0%, rgba(8,11,8,0.97) 100%) !important;
  border-right: 1px solid var(--line) !important;
}
[data-testid="stSidebarContent"] { padding: 1.2rem 1rem 1.8rem !important; }

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
  color: var(--text-mid) !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 11.5px !important;
}

/* Password input */
[data-testid="stSidebar"] input[type="password"],
[data-testid="stSidebar"] input[type="text"] {
  background: rgba(0,0,0,0.4) !important;
  border: 1px solid var(--line-2) !important;
  border-radius: 0 !important;
  color: var(--text) !important;
  font-family: 'Major Mono Display', monospace !important;
  letter-spacing: 4px !important;
  font-size: 13px !important;
  padding: 10px 12px !important;
}
[data-testid="stSidebar"] input:focus {
  border-color: var(--acc-1) !important;
  box-shadow: 0 0 0 3px var(--acc-1-soft) !important;
}

/* Selectbox */
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
  background: rgba(0,0,0,0.4) !important;
  border: 1px solid var(--line-2) !important;
  border-radius: 0 !important;
  color: var(--text) !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 12px !important;
}

/* Multiselect */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] > div > div {
  background: rgba(0,0,0,0.4) !important;
  border: 1px solid var(--line-2) !important;
  border-radius: 0 !important;
  color: var(--text) !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] span[data-baseweb="tag"] {
  background: var(--acc-1-soft) !important;
  border: 1px solid var(--acc-1-glow) !important;
  border-radius: 0 !important;
  color: var(--acc-1) !important;
  font-size: 10px !important;
}

/* Buttons */
[data-testid="stSidebar"] [data-testid="stButton"] > button {
  font-family: 'Space Grotesk', sans-serif !important;
  font-weight: 600 !important;
  letter-spacing: 2px !important;
  text-transform: uppercase !important;
  font-size: 11.5px !important;
  padding: 12px 12px !important;
  border-radius: 0 !important;
  transition: all 0.15s !important;
  width: 100% !important;
}
/* Start (first) button */
[data-testid="stSidebar"] [data-testid="column"]:first-child [data-testid="stButton"] > button {
  background: linear-gradient(180deg, var(--acc-1-soft), transparent) !important;
  border: 1px solid var(--acc-1) !important;
  color: var(--acc-1) !important;
}
[data-testid="stSidebar"] [data-testid="column"]:first-child [data-testid="stButton"] > button:hover {
  background: var(--acc-1-soft) !important;
  box-shadow: 0 0 20px -4px var(--acc-1-glow) !important;
}
/* Stop (second) button */
[data-testid="stSidebar"] [data-testid="column"]:last-child [data-testid="stButton"] > button {
  background: transparent !important;
  border: 1px solid rgba(244,63,94,0.6) !important;
  color: var(--acc-danger) !important;
}
[data-testid="stSidebar"] [data-testid="column"]:last-child [data-testid="stButton"] > button:hover {
  background: rgba(244,63,94,0.1) !important;
}

/* ── Dividers ────────────────────────────────────────────────────────── */
hr {
  border: none !important;
  height: 1px !important;
  background: linear-gradient(90deg, transparent, var(--line), transparent) !important;
  margin: 10px 0 !important;
}

/* ── Scrollbar ───────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--line-2); }
::-webkit-scrollbar-thumb:hover { background: var(--acc-1-soft); }

/* ── Hide Streamlit chrome ───────────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Animations ─────────────────────────────────────────────────────── */
@keyframes pulse    { 0%,100%{opacity:1} 50%{opacity:0.3} }
@keyframes shimmer  { 0%{transform:translateX(-100%)} 100%{transform:translateX(calc(100vw))} }
@keyframes ticker-scroll { 0%{transform:translateX(0)} 100%{transform:translateX(-50%)} }

/* ── Sidebar custom components ───────────────────────────────────────── */
.brand-bar  { display:flex; align-items:center; gap:10px; margin-bottom:4px; }
.brand-mark {
  width:32px; height:32px; border:1px solid var(--acc-1); background:var(--acc-1-soft);
  display:grid; place-items:center; color:var(--acc-1); font-weight:700; font-size:14px;
  box-shadow:0 0 18px var(--acc-1-glow),inset 0 0 8px rgba(0,0,0,0.6);
  font-family:'Major Mono Display',monospace; flex-shrink:0;
}
.brand-name { font-family:'Space Grotesk',sans-serif; font-weight:600; font-size:13px; letter-spacing:1.5px; color:var(--text); }
.brand-sub  { font-size:9.5px; letter-spacing:2px; color:var(--text-dim); text-transform:uppercase; }

.sec-label {
  font-size:9.5px; letter-spacing:2px; text-transform:uppercase; color:var(--text-dim);
  display:flex; align-items:center; gap:8px; margin-bottom:6px; margin-top:2px;
}
.sec-label::before {
  content:""; width:4px; height:4px; background:var(--acc-1);
  display:inline-block; box-shadow:0 0 6px var(--acc-1-glow); flex-shrink:0;
}
.sec-label .num { margin-left:auto; opacity:0.5; }

.info-card  { background:var(--panel); border:1px solid var(--line); padding:14px; display:grid; gap:10px; }
.info-row   { display:flex; justify-content:space-between; font-size:11px; }
.info-row .k { color:var(--text-dim); letter-spacing:1px; }
.info-row .v { color:var(--acc-1); font-weight:600; text-shadow:0 0 8px var(--acc-1-glow); }
.info-row .v.cyan { color:var(--acc-2); text-shadow:0 0 8px var(--acc-2-glow); }

/* ── Main title ──────────────────────────────────────────────────────── */
.main-title {
  font-family:'Major Mono Display',monospace !important;
  font-weight:400 !important; font-size:2.1rem !important; letter-spacing:4px !important;
  background:linear-gradient(180deg,var(--text) 0%,var(--text-mid) 100%) !important;
  -webkit-background-clip:text !important; -webkit-text-fill-color:transparent !important;
  margin:0 !important; line-height:1.2 !important;
}
.tag-line {
  font-size:10.5px; letter-spacing:2px; color:var(--text-dim);
  text-transform:uppercase; display:flex; align-items:center; gap:14px; margin-top:5px;
}
.pip {
  width:6px; height:6px; background:var(--acc-1); border-radius:50%;
  box-shadow:0 0 10px var(--acc-1-glow); animation:pulse 1.4s infinite;
  display:inline-block; flex-shrink:0;
}

/* Status pill */
.status-pill {
  display:inline-flex; align-items:center; gap:10px; padding:8px 14px;
  background:rgba(0,0,0,0.4); border:1px solid var(--line-2);
  font-size:11px; letter-spacing:1.5px; text-transform:uppercase; color:var(--text-mid);
  float:right;
}
.sdot { width:8px; height:8px; border-radius:50%; background:var(--text-dim); display:inline-block; flex-shrink:0; }
.status-pill.running .sdot { background:var(--acc-1); box-shadow:0 0 12px var(--acc-1-glow); animation:pulse 1s infinite; }
.status-pill.found   .sdot { background:var(--acc-1); box-shadow:0 0 12px var(--acc-1-glow); }
.status-pill.failed  .sdot { background:var(--acc-danger); box-shadow:0 0 12px rgba(244,63,94,0.6); }

/* Hash strip */
.hash-strip {
  background:linear-gradient(180deg,rgba(0,0,0,0.5),rgba(0,0,0,0.2));
  border:1px solid var(--line-2); padding:14px 18px;
  display:grid; grid-template-columns:auto 1fr auto; align-items:center; gap:18px;
}
.hs-label { font-size:9.5px; letter-spacing:2.5px; color:var(--text-dim); text-transform:uppercase; }
.hs-alg   { color:var(--acc-2); text-shadow:0 0 8px var(--acc-2-glow); margin-top:4px; }
.hs-hash  { font-size:13px; color:var(--acc-2); letter-spacing:0.5px; word-break:break-all; text-shadow:0 0 8px var(--acc-2-glow); line-height:1.4; }
.hs-hash .dim { color:var(--text-dim); }
.hs-meta  { font-size:10px; color:var(--text-dim); letter-spacing:1.5px; text-align:right; }
.hs-meta .v { color:var(--text); font-size:12px; display:block; margin-top:2px; font-weight:600; }

/* Stat card */
.stat-card {
  background:var(--panel); border:1px solid var(--line); padding:16px 18px;
  position:relative; overflow:hidden; height:100%;
}
.stat-card::before { content:""; position:absolute; left:0; top:0; bottom:0; width:2px; background:var(--acc-1); opacity:0.4; }
.sc-lab { font-size:9.5px; letter-spacing:2px; color:var(--text-dim); text-transform:uppercase; }
.sc-val { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:26px; color:var(--text); margin-top:8px; font-variant-numeric:tabular-nums; line-height:1.1; }
.sc-val.a1 { color:var(--acc-1); text-shadow:0 0 14px var(--acc-1-glow); }
.sc-val.a2 { color:var(--acc-2); text-shadow:0 0 14px var(--acc-2-glow); }
.sc-val.a3 { color:var(--acc-3); }
.sc-sub { font-size:10px; color:var(--text-dim); letter-spacing:1px; margin-top:4px; }
.spark-svg { width:100%; height:28px; margin-top:8px; display:block; }

/* Progress */
.progress-card { background:var(--panel); border:1px solid var(--line); padding:18px 20px; }
.progress-head { display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px; }
.ph-ttl { font-size:10px; letter-spacing:2px; color:var(--text-dim); text-transform:uppercase; }
.ph-pct { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:22px; color:var(--acc-1); text-shadow:0 0 12px var(--acc-1-glow); }
.progress-bar  { height:14px; background:rgba(0,0,0,0.5); border:1px solid var(--line-2); position:relative; overflow:hidden; }
.progress-fill { position:absolute; left:0; top:0; bottom:0; background:linear-gradient(90deg,var(--acc-1) 0%,var(--acc-2) 100%); box-shadow:0 0 12px var(--acc-1-glow); transition:width 0.25s; }
.progress-bar::after {
  content:""; position:absolute; top:0; bottom:0; left:0; width:30%;
  background:linear-gradient(90deg,transparent 0%,rgba(255,255,255,0.22) 50%,transparent 100%);
  animation:shimmer 1.8s linear infinite; pointer-events:none;
}
.progress-foot { display:flex; justify-content:space-between; margin-top:8px; font-size:10px; color:var(--text-dim); letter-spacing:1px; }

/* Panels */
.vis-panel { background:var(--panel); border:1px solid var(--line); padding:16px 18px; }
.panel-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }
.ph-title { font-size:10px; letter-spacing:2px; color:var(--text-dim); text-transform:uppercase; display:flex; align-items:center; gap:8px; }
.ph-title::before { content:""; width:4px; height:4px; background:var(--acc-1); box-shadow:0 0 6px var(--acc-1-glow); flex-shrink:0; }
.ph-meta { font-size:10px; color:var(--text-dim); letter-spacing:1px; }

/* Ticker */
.ticker { height:36px; overflow:hidden; position:relative; background:rgba(0,0,0,0.4); border:1px solid var(--line); margin-bottom:12px; }
.ticker-track { display:flex; gap:28px; align-items:center; height:100%; padding:0 16px; white-space:nowrap; animation:ticker-scroll 30s linear infinite; font-size:12px; }
.ticker.paused .ticker-track { animation-play-state:paused; }
.ti { color:var(--text-mid); }
.ti .pre { color:var(--text-dim); margin-right:6px; }
.ti.hit { color:var(--acc-1); text-shadow:0 0 6px var(--acc-1-glow); }

/* Terminal */
.terminal {
  background:rgba(0,0,0,0.55); border:1px solid var(--line);
  padding:14px 16px; font-size:12px; line-height:1.7;
  height:220px; overflow-y:auto; overflow-x:hidden;
}
.tl     { color:var(--text-mid); display:flex; gap:10px; margin-bottom:1px; }
.tl .tt { color:var(--text-dim); flex-shrink:0; font-size:10.5px; padding-top:1px; min-width:44px; }
.tl .tp { color:var(--acc-2); opacity:0.65; flex-shrink:0; }
.tl .tv { color:var(--text); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; flex:1; }
.tl.hit .tv { color:var(--acc-1); text-shadow:0 0 8px var(--acc-1-glow); font-weight:600; }

/* Current candidate */
.current-card {
  background:linear-gradient(180deg,rgba(0,0,0,0.5),var(--panel));
  border:1px solid var(--acc-1-soft); padding:18px;
  display:flex; flex-direction:column; gap:10px; align-items:center;
  position:relative; overflow:hidden;
}
.current-card::after { content:""; position:absolute; inset:0; background:radial-gradient(circle at 50% 30%,var(--acc-1-soft),transparent 70%); pointer-events:none; }
.cc-lab { font-size:9.5px; letter-spacing:2.5px; color:var(--text-dim); text-transform:uppercase; z-index:1; }
.cc-val { font-family:'Major Mono Display',monospace; font-size:26px; letter-spacing:6px; color:var(--acc-1); text-shadow:0 0 18px var(--acc-1-glow); z-index:1; min-height:32px; }
.cc-len { display:flex; gap:4px; z-index:1; }
.len-cell    { width:14px; height:14px; border:1px solid var(--line-2); font-size:9px; display:grid; place-items:center; color:var(--text-dim); font-family:'Space Grotesk'; font-weight:600; }
.len-cell.on { border-color:var(--acc-1); color:var(--acc-1); background:var(--acc-1-soft); box-shadow:0 0 8px var(--acc-1-glow); }

/* Heatmap */
.heatmap   { display:grid; gap:3px; }
.hc        { aspect-ratio:1; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.04); display:grid; place-items:center; font-size:9px; color:var(--text-dim); transition:all 0.2s; }
.hc.cur    { border-color:var(--acc-1); color:#060807; background:var(--acc-1); box-shadow:0 0 12px var(--acc-1-glow); }
.hm-legend { display:flex; justify-content:space-between; align-items:center; margin-top:10px; font-size:9.5px; color:var(--text-dim); letter-spacing:1px; }
.hm-grad   { width:120px; height:6px; background:linear-gradient(90deg,rgba(255,255,255,0.05),var(--acc-1)); }

/* Predict card */
.predict-card  { background:var(--panel); border:1px solid var(--line); padding:16px 18px; display:grid; grid-template-columns:1fr auto; gap:16px; align-items:center; }
.pc-lab        { font-size:9.5px; letter-spacing:2px; color:var(--text-dim); text-transform:uppercase; }
.pc-val        { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:21px; color:var(--text); margin-top:4px; font-variant-numeric:tabular-nums; }
.pc-unit       { color:var(--text-dim); font-size:13px; font-weight:400; margin-left:4px; }
.pc-sub        { font-size:10px; color:var(--text-mid); margin-top:6px; letter-spacing:0.5px; }

/* Alerts */
.alert         { border:1px solid; padding:24px 28px; display:grid; gap:14px; position:relative; overflow:hidden; }
.alert.success { border-color:var(--acc-1); background:linear-gradient(180deg,var(--acc-1-soft),rgba(0,0,0,0.4)); box-shadow:0 0 32px -8px var(--acc-1-glow),inset 0 0 60px -20px var(--acc-1-glow); }
.alert.fail    { border-color:rgba(244,63,94,0.5); background:linear-gradient(180deg,rgba(244,63,94,0.08),rgba(0,0,0,0.4)); }
.al-head       { display:flex; align-items:center; gap:12px; font-family:'Space Grotesk',sans-serif; font-weight:700; letter-spacing:4px; text-transform:uppercase; font-size:14px; }
.alert.success .al-head { color:var(--acc-1); text-shadow:0 0 12px var(--acc-1-glow); }
.alert.fail    .al-head { color:var(--acc-danger); }
.al-cracked    { font-family:'Major Mono Display',monospace; font-size:44px; letter-spacing:12px; text-align:center; background:linear-gradient(135deg,var(--acc-1),var(--acc-2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; padding:8px 0; }
.al-summary    { display:grid; grid-template-columns:repeat(4,1fr); gap:16px; border-top:1px solid var(--line); padding-top:14px; }
.al-it         { text-align:center; }
.al-l          { font-size:9.5px; letter-spacing:2px; color:var(--text-dim); text-transform:uppercase; }
.al-v          { font-family:'Space Grotesk',sans-serif; font-weight:600; color:var(--acc-2); margin-top:4px; font-size:14px; }

/* Welcome screen */
.welcome-wrap  { text-align:center; padding:60px 20px; }
.welcome-icon  { font-size:3.5rem; margin-bottom:16px; }
.welcome-ready { font-family:'Major Mono Display',monospace; font-size:1.3rem; color:var(--acc-1); letter-spacing:3px; text-shadow:0 0 14px rgba(74,222,128,0.3); margin-bottom:12px; }
.welcome-desc  { color:var(--text-dim); font-size:0.82rem; max-width:460px; margin:0 auto; line-height:1.8; }
.welcome-steps { display:flex; justify-content:center; gap:30px; margin-top:30px; flex-wrap:wrap; }
.welcome-step  { background:var(--panel); border:1px solid var(--line); padding:20px 24px; text-align:center; min-width:140px; }
.ws-icon       { font-size:1.5rem; margin-bottom:4px; }
.ws-num        { font-family:'Major Mono Display',monospace; font-size:0.75rem; margin-bottom:4px; }
.ws-desc       { color:var(--text-dim); font-size:0.72rem; }
</style>
"""
