"""
Brute Force Simulator — Streamlit Dashboard (v2)
New design: JetBrains Mono terminal aesthetic matching the HTML prototype.
Run with:  streamlit run app.py
"""

import math
import queue
import time

import streamlit as st

from backend import (
    SUPPORTED_ALGORITHMS,
    BruteForceEngine,
    BruteForceProgress,
    hash_password,
    total_combinations,
)
from styles import THEME_CSS

# ─── Page Config ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Brute Force Simulator",
    page_icon="🔓",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(THEME_CSS, unsafe_allow_html=True)

# ─── Session State ────────────────────────────────────────────────────
DEFAULTS = {
    "engine":             None,
    "progress_queue":     None,
    "running":            False,
    "last_progress":      None,
    "final_result":       None,
    "target_hash":        "",
    "log_lines":          [],   # list of {"t": str, "v": str, "hit": bool}
    "ticker_items":       [],   # list of {"n": int, "v": str, "hit": bool}
    "speed_history":      [],   # list of floats
    "peak_speed":         0.0,
    "simulation_started": False,
    "auto_required":      {"lower": False, "upper": False, "digits": False, "special": False},
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── CHARSET_MAP (not using backend's CHARSETS to allow free charset building) ─
CHARSET_MAP = {
    "lower":   "abcdefghijklmnopqrstuvwxyz",
    "upper":   "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "digits":  "0123456789",
    "special": "!@#$%^&*-_+=?",
}
CHARSET_DEFAULTS = {"lower": True, "upper": False, "digits": True, "special": False}


def detect_required(password: str) -> dict:
    req = {k: False for k in CHARSET_MAP}
    for c in password:
        for key, chars in CHARSET_MAP.items():
            if c in chars:
                req[key] = True
    return req


# ─── Helpers ──────────────────────────────────────────────────────────
def fmt_number(n: int | float) -> str:
    if not math.isfinite(n):
        return "—"
    if n >= 1_000_000_000:
        return f"{n/1e9:.2f}B"
    if n >= 1_000_000:
        return f"{n/1e6:.2f}M"
    if n >= 1_000:
        return f"{n/1e3:.1f}K"
    return f"{int(n):,}"


def fmt_time(s: float) -> str:
    if not math.isfinite(s) or s < 0:
        return "—"
    if s < 60:
        return f"{s:.2f}s"
    m, sec = divmod(int(s), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{sec:02d}"
    return f"{m:02d}:{sec:02d}"


def make_sparkline(data: list, color: str = "var(--acc-1)", height: int = 28) -> str:
    if not data or len(data) < 2:
        return f'<svg class="spark-svg" height="{height}"></svg>'
    W, H = 200, height
    max_v = max(data) or 1
    min_v = min(data)
    span = max_v - min_v or 1
    step = W / (len(data) - 1)
    pts = " ".join(
        f"{i*step:.1f},{H - ((v - min_v) / span) * H:.1f}"
        for i, v in enumerate(data)
    )
    area = f"0,{H} {pts} {W},{H}"
    gid = color.replace("(", "").replace(")", "").replace(",", "").replace(" ", "")[:8]
    return f"""<svg class="spark-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="none">
  <defs><linearGradient id="sg{gid}" x1="0" x2="0" y1="0" y2="1">
    <stop offset="0%" stop-color="{color}" stop-opacity="0.5"/>
    <stop offset="100%" stop-color="{color}" stop-opacity="0"/>
  </linearGradient></defs>
  <polygon points="{area}" fill="url(#sg{gid})"/>
  <polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.4"/>
</svg>"""


def make_heatmap(charset: str, current: str) -> str:
    chars = list(charset)
    cur_char = current[-1] if current else None
    n = len(chars)
    cols = min(13, max(8, math.ceil(math.sqrt(n * 1.5))))
    cells = ""
    for i, c in enumerate(chars):
        is_cur = c == cur_char
        bucket = int((i / max(n, 1)) * 4)
        op = 1.0 if is_cur else 0.04 + bucket * 0.04
        cls = "hc cur" if is_cur else "hc"
        style = "" if is_cur else f"background:rgba(255,255,255,{op:.2f})"
        cells += f'<div class="{cls}" style="{style}">{c}</div>'
    return f"""<div class="heatmap" style="grid-template-columns:repeat({cols},1fr)">{cells}</div>
<div class="hm-legend">
  <span>KEYSPACE COVERAGE</span>
  <div style="display:flex;gap:8px;align-items:center">
    <span>cold</span><div class="hm-grad"></div><span>hot</span>
  </div>
</div>"""


def make_ticker(items: list, paused: bool = False) -> str:
    if not items:
        items = [{"n": 0, "v": "awaiting…", "hit": False}]
    dup = items + items
    inner = ""
    for it in dup:
        cls = "ti hit" if it.get("hit") else "ti"
        pre = "MATCH" if it.get("hit") else str(it["n"]).zfill(7)
        inner += f'<span class="{cls}"><span class="pre">{pre}</span>{it["v"]}</span> '
    paused_cls = " paused" if paused else ""
    return f'<div class="ticker{paused_cls}"><div class="ticker-track">{inner}</div></div>'


def make_terminal(lines: list) -> str:
    if not lines:
        return (
            '<div class="terminal">'
            '<div class="tl"><span class="tp">$</span>'
            '<span class="tv" style="color:var(--text-dim)">awaiting target hash …</span>'
            "</div></div>"
        )
    rows = ""
    for line in lines[-18:]:
        cls = "tl hit" if line.get("hit") else "tl"
        p = "✓" if line.get("hit") else "›"
        rows += (
            f'<div class="{cls}">'
            f'<span class="tt">{line["t"]}</span>'
            f'<span class="tp">{p}</span>'
            f'<span class="tv">{line["v"]}</span>'
            f"</div>"
        )
    return f'<div class="terminal">{rows}</div>'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SIDEBAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with st.sidebar:
    # Brand
    st.markdown(
        """<div class="brand-bar">
          <div class="brand-mark">B</div>
          <div>
            <div class="brand-name">BRUTEFORCE</div>
            <div class="brand-sub">v3.0 · ops console</div>
          </div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # 01 Target
    st.markdown('<div class="sec-label">Target<span class="num">01</span></div>', unsafe_allow_html=True)
    target_password = st.text_input(
        "password",
        max_chars=6,
        type="password",
        placeholder="enter target…",
        label_visibility="collapsed",
        disabled=st.session_state.running,
    )
    st.markdown(
        f'<div style="font-size:10px;color:var(--text-dim);letter-spacing:.5px;margin-top:3px">'
        f'{"locked while attacking" if st.session_state.running else "max 6 characters"}'
        f"</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # 02 Algorithm
    st.markdown('<div class="sec-label">Algorithm<span class="num">02</span></div>', unsafe_allow_html=True)
    algorithm = st.selectbox(
        "algo",
        SUPPORTED_ALGORITHMS,
        index=1,
        label_visibility="collapsed",
        disabled=st.session_state.running,
    )
    st.markdown("---")

    # 03 Charset
    st.markdown('<div class="sec-label">Charset<span class="num">03</span></div>', unsafe_allow_html=True)

    # Auto-detect required charsets from the password
    new_required = detect_required(target_password) if target_password else {k: False for k in CHARSET_MAP}
    for key in CHARSET_MAP:
        was_req = st.session_state.auto_required.get(key, False)
        is_req  = new_required.get(key, False)
        if is_req and not was_req:
            st.session_state[f"cs_{key}"] = True
        elif not is_req and was_req:
            st.session_state[f"cs_{key}"] = CHARSET_DEFAULTS[key]
    st.session_state.auto_required = new_required

    for key, label, size in [
        ("lower",   "lowercase a–z", 26),
        ("upper",   "uppercase A–Z", 26),
        ("digits",  "digits 0–9",    10),
        ("special", "special !@#$…", 13),
    ]:
        is_req     = new_required.get(key, False)
        full_label = f"{label}  ({size})" + ("  · auto" if is_req else "")
        st.checkbox(
            full_label,
            key=f"cs_{key}",
            value=CHARSET_DEFAULTS[key],
            disabled=is_req or st.session_state.running,
        )

    cs_lower   = st.session_state.get("cs_lower",   True)
    cs_upper   = st.session_state.get("cs_upper",   False)
    cs_digits  = st.session_state.get("cs_digits",  True)
    cs_special = st.session_state.get("cs_special", False)

    # Build effective charset
    charset_str = ""
    if cs_lower:   charset_str += CHARSET_MAP["lower"]
    if cs_upper:   charset_str += CHARSET_MAP["upper"]
    if cs_digits:  charset_str += CHARSET_MAP["digits"]
    if cs_special: charset_str += CHARSET_MAP["special"]
    if not charset_str:
        charset_str = CHARSET_MAP["lower"]

    st.markdown("---")

    # 04 Search space
    pw_len  = len(target_password) if target_password else 4
    space   = total_combinations(len(charset_str), pw_len) if charset_str else 0
    st.markdown('<div class="sec-label">Search Space<span class="num">04</span></div>', unsafe_allow_html=True)
    st.markdown(
        f"""<div class="info-card">
          <div class="info-row"><span class="k">CHARSET</span><span class="v">{len(charset_str)}</span></div>
          <div class="info-row"><span class="k">MAX LEN</span><span class="v">{pw_len}</span></div>
          <div class="info-row"><span class="k">COMBOS</span><span class="v cyan">{fmt_number(space)}</span></div>
          <div class="info-row"><span class="k">HASH FN</span><span class="v">{algorithm}</span></div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # Buttons
    col_start, col_stop = st.columns(2)
    with col_start:
        start_clicked = st.button("▶ START", use_container_width=True)
    with col_stop:
        stop_clicked = st.button("⏹ STOP", use_container_width=True)

    # ── Button Logic ──
    if start_clicked:
        if not target_password:
            st.error("Enter a target password first.")
        else:
            st.session_state.final_result  = None
            st.session_state.last_progress = None
            st.session_state.log_lines     = []
            st.session_state.ticker_items  = []
            st.session_state.speed_history = []
            st.session_state.peak_speed    = 0.0
            st.session_state.target_hash   = hash_password(target_password, algorithm)
            st.session_state.simulation_started = True

            pq = queue.Queue()
            st.session_state.progress_queue = pq
            engine = BruteForceEngine(
                target_hash=st.session_state.target_hash,
                charset=charset_str,
                max_length=len(target_password),
                algorithm=algorithm,
                progress_queue=pq,
            )
            st.session_state.engine  = engine
            st.session_state.running = True
            engine.start()
            st.rerun()

    if stop_clicked and st.session_state.engine is not None:
        st.session_state.engine.stop()
        st.session_state.running = False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  LIVE MONITOR FRAGMENT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@st.fragment(run_every=0.35 if st.session_state.running else None)
def live_monitor():
    progress: BruteForceProgress | None = st.session_state.last_progress

    # Drain progress queue
    if st.session_state.progress_queue is not None:
        try:
            while True:
                progress = st.session_state.progress_queue.get_nowait()
                st.session_state.last_progress = progress
                if progress.current_attempt:
                    elapsed = progress.elapsed
                    ts = f"{elapsed:.2f}s"
                    st.session_state.log_lines.append(
                        {"t": ts, "v": progress.current_attempt, "hit": False}
                    )
                    st.session_state.log_lines = st.session_state.log_lines[-40:]
                    st.session_state.ticker_items.append(
                        {"n": progress.attempts, "v": progress.current_attempt, "hit": False}
                    )
                    st.session_state.ticker_items = st.session_state.ticker_items[-40:]
                    st.session_state.speed_history.append(progress.speed)
                    st.session_state.speed_history = st.session_state.speed_history[-40:]
                    if progress.speed > st.session_state.peak_speed:
                        st.session_state.peak_speed = progress.speed
        except queue.Empty:
            pass

    # Check finished
    if progress and progress.finished:
        st.session_state.running = False
        if progress.found:
            elapsed = progress.elapsed
            ts = f"{elapsed:.2f}s"
            st.session_state.log_lines.append(
                {"t": ts, "v": progress.result, "hit": True}
            )
            st.session_state.ticker_items.append(
                {"n": progress.attempts, "v": progress.result, "hit": True}
            )
            st.session_state.final_result = progress

    # ── Derived values ──
    running  = st.session_state.running
    found    = st.session_state.final_result is not None
    finished = progress.finished if progress else False

    attempts    = progress.attempts    if progress else 0
    spd         = progress.speed       if progress else 0.0
    elapsed     = progress.elapsed     if progress else 0.0
    total_space = progress.total_space if progress else space
    current     = progress.current_attempt if progress else ""

    pct       = min(100, (attempts / total_space * 100)) if total_space else 0
    remaining = max(0, total_space - attempts)
    eta       = remaining / spd if spd > 0 else float("inf")

    if running:
        status, status_label = "running", "ATTACKING"
    elif found:
        status, status_label = "found",   "MATCH FOUND"
    elif finished:
        status, status_label = "failed",  "TERMINATED"
    else:
        status, status_label = "ready",   "STANDBY"

    # ── Topbar ──
    col_title, col_status = st.columns([3, 1])
    with col_title:
        pip = '<span class="pip"></span>' if running else ''
        st.markdown(
            f'<h1 class="main-title">brute force</h1>'
            f'<div class="tag-line">{pip}'
            f'<span>HASH-COMPARISON CRYPTOGRAPHY ENGINE</span>'
            f'<span style="color:var(--text-mid)">·</span>'
            f'<span>NODE // EU-WEST-2</span></div>',
            unsafe_allow_html=True,
        )
    with col_status:
        st.markdown(
            f'<div class="status-pill {status}">'
            f'<span class="sdot"></span><span>{status_label}</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top:10px'></div>", unsafe_allow_html=True)

    # ── Hash strip ──
    tgt_hash = st.session_state.target_hash
    hash_display = ""
    if tgt_hash:
        chunks = [tgt_hash[i:i+8] for i in range(0, len(tgt_hash), 8)]
        hash_display = "".join(
            f'<span class="{"dim" if i % 2 else ""}">{g} </span>'
            for i, g in enumerate(chunks)
        )
    bits = "128 BIT" if algorithm == "MD5" else "256 BIT"
    st.markdown(
        f"""<div class="hash-strip">
          <div class="hs-label">TARGET<div class="hs-alg">{algorithm}</div></div>
          <div class="hs-hash">{hash_display or '<span style="color:var(--text-dim)">enter a password →</span>'}</div>
          <div class="hs-meta">FINGERPRINT<span class="v">{bits}</span></div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)

    # ── 4 Stat cards ──
    spark_html = make_sparkline(
        st.session_state.speed_history if st.session_state.speed_history else [0, 0]
    )
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="stat-card">'
            f'<div class="sc-lab">⚡ HASH RATE</div>'
            f'<div class="sc-val a1">{fmt_number(spd)}'
            f'<span style="font-size:13px;color:var(--text-dim);margin-left:4px">H/s</span></div>'
            f'{spark_html}</div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="stat-card">'
            f'<div class="sc-lab">⏱ ELAPSED</div>'
            f'<div class="sc-val a2">{fmt_time(elapsed)}</div>'
            f'<div class="sc-sub">since {"start" if running or finished else "—"}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="stat-card">'
            f'<div class="sc-lab">∑ ATTEMPTS</div>'
            f'<div class="sc-val a3">{fmt_number(attempts)}</div>'
            f'<div class="sc-sub">of {fmt_number(total_space)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f'<div class="stat-card">'
            f'<div class="sc-lab">◑ COVERAGE</div>'
            f'<div class="sc-val">{pct:.2f}%</div>'
            f'<div class="sc-sub">{fmt_number(remaining)} left</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)

    # ── Progress ──
    pct_cl = min(pct, 100)
    st.markdown(
        f"""<div class="progress-card">
          <div class="progress-head">
            <div class="ph-ttl">SEARCH SPACE TRAVERSAL</div>
            <div class="ph-pct">{pct_cl:.2f}%</div>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" style="width:{pct_cl}%"></div>
          </div>
          <div class="progress-foot">
            <span>{fmt_number(attempts)} / {fmt_number(total_space)} combinations</span>
            <span>ETA <strong style="color:var(--acc-2)">{fmt_time(eta)}</strong> at current rate</span>
          </div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)

    # ── Visuals: left panel + right column ──
    left, right = st.columns([3, 2])

    with left:
        ticker_html   = make_ticker(st.session_state.ticker_items[-40:], paused=not running)
        terminal_html = make_terminal(st.session_state.log_lines)
        st.markdown(
            f"""<div class="vis-panel" style="padding:14px">
              <div class="panel-head">
                <div class="ph-title">LIVE ATTEMPT STREAM</div>
                <div class="ph-meta">{len(st.session_state.log_lines)} entries · {fmt_number(spd)} H/s</div>
              </div>
              {ticker_html}
              {terminal_html}
            </div>""",
            unsafe_allow_html=True,
        )

    with right:
        # Current candidate card
        active_len = len(current) if current else 1
        len_cells = "".join(
            f'<div class="len-cell{"  on" if i < active_len and (running or finished) else ""}">{i+1}</div>'
            for i in range(6)
        )
        st.markdown(
            f"""<div class="current-card">
              <div class="cc-lab">CURRENT CANDIDATE</div>
              <div class="cc-val">{current or "······"}</div>
              <div class="cc-len">{len_cells}</div>
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)

        # Keyspace heatmap
        eff_charset = charset_str  # charset_str from sidebar scope is still accessible
        heatmap_html = make_heatmap(eff_charset, current)
        st.markdown(
            f"""<div class="vis-panel">
              <div class="panel-head">
                <div class="ph-title">KEYSPACE HEATMAP</div>
                <div class="ph-meta">{len(eff_charset)} chars</div>
              </div>
              {heatmap_html}
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)

        # Predict card
        spark2 = make_sparkline(
            st.session_state.speed_history if st.session_state.speed_history else [0, 0],
            color="var(--acc-2)",
            height=42,
        )
        st.markdown(
            f"""<div class="predict-card">
              <div>
                <div class="pc-lab">TIME-TO-CRACK PREDICTION</div>
                <div class="pc-val">{fmt_time(eta)}<span class="pc-unit">remaining</span></div>
                <div class="pc-sub">based on {fmt_number(spd)} H/s rolling avg</div>
              </div>
              {spark2}
            </div>""",
            unsafe_allow_html=True,
        )

    # ── Result alerts ──
    r = st.session_state.final_result
    if r is not None:
        import time as _time
        seq = hex(int(_time.time()))[2:].upper()
        st.markdown(
            f"""<div class="alert success">
              <div class="al-head">
                <span>⬢</span><span>PASSWORD CRACKED</span>
                <span style="margin-left:auto;color:var(--text-dim);font-size:10px">seq · {seq}</span>
              </div>
              <div class="al-cracked">{r.result}</div>
              <div class="al-summary">
                <div class="al-it"><div class="al-l">algorithm</div><div class="al-v">{algorithm}</div></div>
                <div class="al-it"><div class="al-l">elapsed</div><div class="al-v">{fmt_time(r.elapsed)}</div></div>
                <div class="al-it"><div class="al-l">attempts</div><div class="al-v">{fmt_number(r.attempts)}</div></div>
                <div class="al-it"><div class="al-l">peak rate</div><div class="al-v">{fmt_number(st.session_state.peak_speed)} H/s</div></div>
              </div>
            </div>""",
            unsafe_allow_html=True,
        )
    elif progress and progress.finished and not progress.found:
        st.markdown(
            f"""<div class="alert fail">
              <div class="al-head"><span>⨯</span><span>OPERATION ABORTED</span></div>
              <div style="color:var(--text-mid);font-size:12px;letter-spacing:.5px">
                Search terminated · {fmt_number(attempts)} of {fmt_number(total_space)} candidates tested.
              </div>
            </div>""",
            unsafe_allow_html=True,
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  RENDER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if st.session_state.simulation_started:
    live_monitor()
else:
    # ── Welcome / idle screen ──
    col_t, _ = st.columns([3, 1])
    with col_t:
        st.markdown(
            '<h1 class="main-title">brute force</h1>'
            '<div class="tag-line">'
            '<span>HASH-COMPARISON CRYPTOGRAPHY ENGINE</span>'
            '<span style="color:var(--text-mid)">·</span>'
            '<span>NODE // EU-WEST-2</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top:20px'></div>", unsafe_allow_html=True)

    st.markdown(
        """<div class="welcome-wrap">
          <div class="welcome-icon">🔐</div>
          <div class="welcome-ready">SYSTEM READY</div>
          <div class="welcome-desc">
            Enter a target password in the
            <span style="color:var(--acc-2)">Control Panel</span>,
            select your hash algorithm and character sets, then hit
            <span style="color:var(--acc-1)">▶ START</span> to begin.
          </div>
          <div class="welcome-steps">
            <div class="welcome-step">
              <div class="ws-icon">🔑</div>
              <div class="ws-num" style="color:var(--acc-1)">STEP 1</div>
              <div class="ws-desc">Enter a password</div>
            </div>
            <div class="welcome-step">
              <div class="ws-icon">⚙️</div>
              <div class="ws-num" style="color:var(--acc-2)">STEP 2</div>
              <div class="ws-desc">Configure settings</div>
            </div>
            <div class="welcome-step">
              <div class="ws-icon">🚀</div>
              <div class="ws-num" style="color:var(--acc-3)">STEP 3</div>
              <div class="ws-desc">Launch the attack</div>
            </div>
          </div>
        </div>""",
        unsafe_allow_html=True,
    )
