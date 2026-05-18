import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import requests
import json
import time
from datetime import datetime, timedelta
import pytz

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Market Sentinel | 危機預警系統",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600;700&family=Noto+Sans+TC:wght@300;400;500;700&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

    :root {
        --bg:        #0a0c0f;
        --bg2:       #0f1318;
        --bg3:       #141920;
        --border:    #1e2630;
        --border2:   #2a3442;
        --cream:     #e8e0d0;
        --cream2:    #c8bfaa;
        --dim:       #5a6070;
        --green:     #2dcc70;
        --green-dim: #1a5c38;
        --yellow:    #f0c040;
        --yellow-dim:#5c4a10;
        --orange:    #f07030;
        --orange-dim:#5c2a10;
        --red:       #e83050;
        --red-dim:   #5c1020;
        --blue:      #4090f0;
        --mono:      'IBM Plex Mono', monospace;
        --sans:      'Space Grotesk', 'Noto Sans TC', sans-serif;
    }

    html, body, [class*="css"] {
        font-family: var(--sans);
        background-color: var(--bg);
        color: var(--cream);
    }

    .stApp { background: var(--bg); }

    /* hide streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 1.5rem 2rem 2rem; max-width: 1600px; }

    /* ── Header ── */
    .sentinel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 1px solid var(--border2);
        padding-bottom: 1rem;
        margin-bottom: 1.5rem;
    }
    .sentinel-title {
        font-family: var(--mono);
        font-size: 1.1rem;
        font-weight: 600;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--cream);
    }
    .sentinel-sub {
        font-family: var(--mono);
        font-size: 0.65rem;
        color: var(--dim);
        letter-spacing: 0.15em;
        margin-top: 0.2rem;
    }
    .sentinel-time {
        font-family: var(--mono);
        font-size: 0.75rem;
        color: var(--dim);
        text-align: right;
    }

    /* ── Alert Banner ── */
    .alert-banner {
        border-radius: 4px;
        padding: 1.2rem 1.8rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 1.2rem;
        border: 1px solid;
        position: relative;
        overflow: hidden;
    }
    .alert-banner::before {
        content: '';
        position: absolute;
        left: 0; top: 0; bottom: 0;
        width: 4px;
    }
    .alert-green  { background: rgba(45,204,112,0.05); border-color: var(--green-dim); }
    .alert-green::before { background: var(--green); }
    .alert-yellow { background: rgba(240,192,64,0.05); border-color: var(--yellow-dim); }
    .alert-yellow::before { background: var(--yellow); }
    .alert-orange { background: rgba(240,112,48,0.07); border-color: var(--orange-dim); }
    .alert-orange::before { background: var(--orange); }
    .alert-red    { background: rgba(232,48,80,0.08); border-color: var(--red-dim); animation: pulse-red 2s ease-in-out infinite; }
    .alert-red::before { background: var(--red); }

    @keyframes pulse-red {
        0%, 100% { box-shadow: 0 0 0 0 rgba(232,48,80,0); }
        50%       { box-shadow: 0 0 20px 4px rgba(232,48,80,0.2); }
    }

    .alert-icon  { font-size: 2rem; }
    .alert-level { font-family: var(--mono); font-size: 0.65rem; letter-spacing: 0.2em; color: var(--dim); text-transform: uppercase; }
    .alert-msg   { font-size: 1rem; font-weight: 600; margin-top: 0.15rem; }
    .alert-count { font-family: var(--mono); font-size: 0.75rem; color: var(--dim); margin-top: 0.2rem; }

    /* ── Score Ring ── */
    .score-wrap {
        text-align: center;
        padding: 1.5rem;
    }
    .score-label {
        font-family: var(--mono);
        font-size: 0.6rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--dim);
        margin-bottom: 0.5rem;
    }
    .score-num {
        font-family: var(--mono);
        font-size: 3.5rem;
        font-weight: 700;
        line-height: 1;
    }
    .score-max { font-size: 1.2rem; color: var(--dim); }

    /* ── Section Title ── */
    .section-title {
        font-family: var(--mono);
        font-size: 0.6rem;
        letter-spacing: 0.25em;
        text-transform: uppercase;
        color: var(--dim);
        border-bottom: 1px solid var(--border);
        padding-bottom: 0.4rem;
        margin-bottom: 0.8rem;
    }

    /* ── Indicator Card ── */
    .ind-card {
        background: var(--bg2);
        border: 1px solid var(--border);
        border-radius: 4px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.8rem;
        transition: border-color 0.3s;
    }
    .ind-card:hover { border-color: var(--border2); }
    .ind-dot {
        width: 8px; height: 8px;
        border-radius: 50%;
        flex-shrink: 0;
    }
    .ind-name {
        font-size: 0.8rem;
        font-weight: 500;
        flex: 1;
        color: var(--cream2);
    }
    .ind-val {
        font-family: var(--mono);
        font-size: 0.85rem;
        font-weight: 600;
        text-align: right;
        min-width: 70px;
    }
    .ind-status {
        font-family: var(--mono);
        font-size: 0.6rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        min-width: 55px;
        text-align: right;
        color: var(--dim);
    }
    .ind-chg {
        font-family: var(--mono);
        font-size: 0.7rem;
        min-width: 60px;
        text-align: right;
    }

    /* status colors */
    .c-green  { color: var(--green); }
    .c-yellow { color: var(--yellow); }
    .c-orange { color: var(--orange); }
    .c-red    { color: var(--red); }
    .c-dim    { color: var(--dim); }

    .dot-green  { background: var(--green); }
    .dot-yellow { background: var(--yellow); }
    .dot-orange { background: var(--orange); }
    .dot-red    { background: var(--red); }
    .dot-dim    { background: var(--dim); }

    /* ── Mini Stat ── */
    .mini-stat {
        background: var(--bg2);
        border: 1px solid var(--border);
        border-radius: 4px;
        padding: 0.8rem 1rem;
        text-align: center;
    }
    .mini-stat-label {
        font-family: var(--mono);
        font-size: 0.55rem;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: var(--dim);
        margin-bottom: 0.3rem;
    }
    .mini-stat-val {
        font-family: var(--mono);
        font-size: 1.3rem;
        font-weight: 700;
    }
    .mini-stat-sub {
        font-family: var(--mono);
        font-size: 0.6rem;
        color: var(--dim);
        margin-top: 0.2rem;
    }

    /* ── Log ── */
    .log-entry {
        font-family: var(--mono);
        font-size: 0.7rem;
        padding: 0.4rem 0;
        border-bottom: 1px solid var(--border);
        display: flex;
        gap: 1rem;
        color: var(--cream2);
    }
    .log-time { color: var(--dim); min-width: 130px; }
    .log-level-G { color: var(--green); min-width: 55px; }
    .log-level-Y { color: var(--yellow); min-width: 55px; }
    .log-level-O { color: var(--orange); min-width: 55px; }
    .log-level-R { color: var(--red); min-width: 55px; }

    /* ── Sidebar Telegram ── */
    .tg-section {
        background: var(--bg2);
        border: 1px solid var(--border);
        border-radius: 4px;
        padding: 1rem;
        margin-bottom: 1rem;
    }

    /* ── Streamlit overrides ── */
    .stButton > button {
        background: var(--bg3);
        color: var(--cream2);
        border: 1px solid var(--border2);
        border-radius: 3px;
        font-family: var(--mono);
        font-size: 0.75rem;
        letter-spacing: 0.1em;
        padding: 0.4rem 1rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        border-color: var(--blue);
        color: var(--cream);
    }
    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input {
        background: var(--bg3);
        border: 1px solid var(--border2);
        color: var(--cream);
        font-family: var(--mono);
        font-size: 0.8rem;
        border-radius: 3px;
    }
    div[data-testid="stSelectbox"] > div {
        background: var(--bg3);
        border: 1px solid var(--border2);
    }
    .stSlider > div > div > div { background: var(--blue); }
    label, .stMarkdown p { color: var(--cream2); font-size: 0.85rem; }

    /* divider */
    hr { border-color: var(--border); margin: 1rem 0; }
    </style>
    """, unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
def safe_download(ticker, period="5d", interval="1d"):
    try:
        df = yf.download(ticker, period=period, interval=interval,
                         progress=False, auto_adjust=True)
        if df.empty:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception:
        return None

def latest_close(df):
    if df is None or df.empty:
        return None
    return float(df["Close"].dropna().iloc[-1])

def pct_change_1d(df):
    if df is None or len(df) < 2:
        return None
    closes = df["Close"].dropna()
    if len(closes) < 2:
        return None
    return float((closes.iloc[-1] - closes.iloc[-2]) / closes.iloc[-2] * 100)

def above_ma(df, period=200):
    if df is None or len(df) < period:
        return None
    closes = df["Close"].dropna()
    if len(closes) < period:
        return None
    ma = closes.rolling(period).mean().iloc[-1]
    return float(closes.iloc[-1]) > float(ma)

def compute_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1/period, min_periods=period).mean()
    avg_loss = loss.ewm(alpha=1/period, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)

def send_telegram(bot_token, chat_id, message):
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
        r = requests.post(url, json=payload, timeout=10)
        return r.status_code == 200
    except Exception:
        return False

def color_class(level):
    return {"🟢 正常": "green", "🟡 留意": "yellow",
            "🟠 警告": "orange", "🔴 危機": "red"}.get(level, "dim")

def dot_class(level):
    return f"dot-{color_class(level)}"

def val_color(level):
    return f"c-{color_class(level)}"

# ── Data fetching ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def fetch_all_data():
    tickers = {
        "SPY": "5d", "QQQ": "5d", "VIX": "5d",
        "TLT": "5d", "GLD": "5d", "DXY": "5d",
        "XLK": "5d", "XLU": "5d", "XLP": "5d",
        "SMH": "5d", "VVIX": "5d",
        "SPY_1Y": ("1y", "1d"),
        "QQQ_1Y": ("1y", "1d"),
    }
    data = {}
    for key, val in tickers.items():
        if isinstance(val, tuple):
            ticker_sym = key.replace("_1Y", "")
            df = safe_download(ticker_sym, period=val[0], interval=val[1])
        elif key == "VIX":
            df = safe_download("^VIX", period=val)
        elif key == "VVIX":
            df = safe_download("^VVIX", period=val)
        elif key == "DXY":
            df = safe_download("DX-Y.NYB", period=val)
        else:
            df = safe_download(key, period=val)
        data[key] = df
    return data

# ── Indicator evaluation ──────────────────────────────────────────────────────
def evaluate_indicators(data, cfg):
    results = []

    # ── Layer 1: Fear & Panic ──────────────────────────────────────────────
    vix_val = latest_close(data.get("VIX"))
    if vix_val is not None:
        if vix_val >= cfg["vix_red"]:      lvl, pts = "🔴 危機", 3
        elif vix_val >= cfg["vix_orange"]: lvl, pts = "🟠 警告", 2
        elif vix_val >= cfg["vix_yellow"]: lvl, pts = "🟡 留意", 1
        else:                              lvl, pts = "🟢 正常", 0
        results.append({"layer": "恐慌情緒", "name": "VIX 波動率指數",
                        "val": f"{vix_val:.2f}", "chg": pct_change_1d(data.get("VIX")),
                        "level": lvl, "pts": pts,
                        "note": f"閾值: 留意>{cfg['vix_yellow']} / 警告>{cfg['vix_orange']} / 危機>{cfg['vix_red']}"})

    vvix_val = latest_close(data.get("VVIX"))
    if vvix_val is not None:
        if vvix_val >= 130:    lvl, pts = "🔴 危機", 3
        elif vvix_val >= 110:  lvl, pts = "🟠 警告", 2
        elif vvix_val >= 95:   lvl, pts = "🟡 留意", 1
        else:                  lvl, pts = "🟢 正常", 0
        results.append({"layer": "恐慌情緒", "name": "VVIX（恐慌的恐慌）",
                        "val": f"{vvix_val:.1f}", "chg": pct_change_1d(data.get("VVIX")),
                        "level": lvl, "pts": pts, "note": "閾值: 留意>95 / 警告>110 / 危機>130"})

    # ── Layer 2: Capital Flight ────────────────────────────────────────────
    tlt_chg = pct_change_1d(data.get("TLT"))
    spy_chg = pct_change_1d(data.get("SPY"))
    if tlt_chg is not None and spy_chg is not None:
        spread = tlt_chg - spy_chg
        if spread > 3:       lvl, pts = "🔴 危機", 3
        elif spread > 1.5:   lvl, pts = "🟠 警告", 2
        elif spread > 0.5:   lvl, pts = "🟡 留意", 1
        else:                lvl, pts = "🟢 正常", 0
        results.append({"layer": "資金流向", "name": "債券vs股票 (TLT-SPY 日變化)",
                        "val": f"{spread:+.2f}%", "chg": None,
                        "level": lvl, "pts": pts, "note": "正值＝資金由股轉債，潛在危機信號"})

    gld_chg = pct_change_1d(data.get("GLD"))
    if gld_chg is not None:
        if gld_chg > 2:      lvl, pts = "🔴 危機", 3
        elif gld_chg > 1.2:  lvl, pts = "🟠 警告", 2
        elif gld_chg > 0.6:  lvl, pts = "🟡 留意", 1
        else:                 lvl, pts = "🟢 正常", 0
        results.append({"layer": "資金流向", "name": "黃金 GLD 日漲幅（避險需求）",
                        "val": f"{gld_chg:+.2f}%", "chg": gld_chg,
                        "level": lvl, "pts": pts, "note": "避險資金大規模流入黃金為警示"})

    dxy_val = latest_close(data.get("DXY"))
    dxy_chg = pct_change_1d(data.get("DXY"))
    if dxy_chg is not None:
        if dxy_chg > 1.2:    lvl, pts = "🔴 危機", 3
        elif dxy_chg > 0.7:  lvl, pts = "🟠 警告", 2
        elif dxy_chg > 0.3:  lvl, pts = "🟡 留意", 1
        else:                 lvl, pts = "🟢 正常", 0
        results.append({"layer": "資金流向", "name": "美元指數 DXY 急升",
                        "val": f"{dxy_val:.2f}" if dxy_val else "N/A",
                        "chg": dxy_chg,
                        "level": lvl, "pts": pts, "note": "美元急升往往伴隨全球流動性收緊"})

    # ── Layer 3: Sector Rotation ───────────────────────────────────────────
    xlk_chg = pct_change_1d(data.get("XLK"))
    xlu_chg = pct_change_1d(data.get("XLU"))
    if xlk_chg is not None and xlu_chg is not None:
        rot = xlu_chg - xlk_chg  # positive = defensives outperforming
        if rot > 3:       lvl, pts = "🔴 危機", 3
        elif rot > 1.5:   lvl, pts = "🟠 警告", 2
        elif rot > 0.5:   lvl, pts = "🟡 留意", 1
        else:             lvl, pts = "🟢 正常", 0
        results.append({"layer": "板塊輪動", "name": "防守vs科技 (XLU-XLK 日變化)",
                        "val": f"{rot:+.2f}%", "chg": None,
                        "level": lvl, "pts": pts, "note": "正值＝資金逃向防守板塊"})

    smh_chg = pct_change_1d(data.get("SMH"))
    if smh_chg is not None and spy_chg is not None:
        semi_rel = smh_chg - spy_chg
        if semi_rel < -3:    lvl, pts = "🔴 危機", 3
        elif semi_rel < -1.5:lvl, pts = "🟠 警告", 2
        elif semi_rel < -0.5:lvl, pts = "🟡 留意", 1
        else:                lvl, pts = "🟢 正常", 0
        results.append({"layer": "板塊輪動", "name": "半導體 SMH vs 大市 SPY",
                        "val": f"{semi_rel:+.2f}%", "chg": None,
                        "level": lvl, "pts": pts, "note": "半導體大幅跑輸大市為AI泡沫破裂信號"})

    # ── Layer 4: Technical Breakdown ──────────────────────────────────────
    spy_1y = data.get("SPY_1Y")
    if spy_1y is not None and not spy_1y.empty:
        spy_above_50  = above_ma(spy_1y, 50)
        spy_above_200 = above_ma(spy_1y, 200)
        if spy_above_200 is not None:
            if not spy_above_200:  lvl, pts = "🔴 危機", 3
            elif not spy_above_50: lvl, pts = "🟠 警告", 2
            else:                  lvl, pts = "🟢 正常", 0
            status_txt = "上方" if spy_above_200 else "下方（危機）"
            results.append({"layer": "技術面", "name": "SPY vs 200日均線",
                            "val": status_txt, "chg": None,
                            "level": lvl, "pts": pts, "note": "跌穿200MA為長期趨勢轉壞信號"})

        # RSI overbought/oversold
        closes = spy_1y["Close"].dropna()
        if len(closes) >= 20:
            rsi_series = compute_rsi(closes, 14)
            rsi_val = float(rsi_series.dropna().iloc[-1])
            if rsi_val < 30:     lvl, pts = "🔴 危機", 3   # oversold = crash
            elif rsi_val < 40:   lvl, pts = "🟠 警告", 2
            elif rsi_val > 80:   lvl, pts = "🟡 留意", 1   # overbought risk
            else:                lvl, pts = "🟢 正常", 0
            results.append({"layer": "技術面", "name": "SPY RSI(14)",
                            "val": f"{rsi_val:.1f}", "chg": None,
                            "level": lvl, "pts": pts,
                            "note": "超買>80(回調風險) / 超賣<30(急跌信號)"})

        # MACD
        if len(closes) >= 35:
            ema12 = closes.ewm(span=12, adjust=False).mean()
            ema26 = closes.ewm(span=26, adjust=False).mean()
            macd  = ema12 - ema26
            signal = macd.ewm(span=9, adjust=False).mean()
            histogram = macd - signal
            last_hist = float(histogram.dropna().iloc[-1])
            prev_hist = float(histogram.dropna().iloc[-2]) if len(histogram.dropna()) >= 2 else last_hist
            if last_hist < 0 and prev_hist > 0: lvl, pts = "🔴 危機", 3   # death cross
            elif last_hist < 0:                 lvl, pts = "🟠 警告", 2
            elif last_hist < prev_hist * 0.3:   lvl, pts = "🟡 留意", 1
            else:                               lvl, pts = "🟢 正常", 0
            results.append({"layer": "技術面", "name": "SPY MACD 柱狀圖",
                            "val": f"{last_hist:+.4f}", "chg": None,
                            "level": lvl, "pts": pts, "note": "柱狀圖由正轉負＝MACD死叉"})

    # ── Layer 5: SPY & QQQ intraday drop ──────────────────────────────────
    if spy_chg is not None:
        if spy_chg < -3:     lvl, pts = "🔴 危機", 3
        elif spy_chg < -2:   lvl, pts = "🟠 警告", 2
        elif spy_chg < -1:   lvl, pts = "🟡 留意", 1
        else:                lvl, pts = "🟢 正常", 0
        results.append({"layer": "市場廣度", "name": "SPY 日變化",
                        "val": f"{spy_chg:+.2f}%", "chg": spy_chg,
                        "level": lvl, "pts": pts, "note": "單日大跌為即時警示"})

    qqq_chg = pct_change_1d(data.get("QQQ"))
    if qqq_chg is not None:
        if qqq_chg < -4:     lvl, pts = "🔴 危機", 3
        elif qqq_chg < -2.5: lvl, pts = "🟠 警告", 2
        elif qqq_chg < -1.2: lvl, pts = "🟡 留意", 1
        else:                 lvl, pts = "🟢 正常", 0
        results.append({"layer": "市場廣度", "name": "QQQ 日變化（科技/NASDAQ）",
                        "val": f"{qqq_chg:+.2f}%", "chg": qqq_chg,
                        "level": lvl, "pts": pts, "note": "QQQ跌幅往往大於SPY，更敏感"})

    return results

def compute_alert_level(results):
    total_pts = sum(r["pts"] for r in results)
    red_count    = sum(1 for r in results if r["level"] == "🔴 危機")
    orange_count = sum(1 for r in results if r["level"] == "🟠 警告")
    warn_count   = red_count + orange_count

    if red_count >= 2 or total_pts >= 12:
        level = "🔴 危機"
        msg = "多項核心指標觸發危機警報，建議立即檢視倉位，考慮對沖"
    elif red_count >= 1 or total_pts >= 7:
        level = "🟠 警告"
        msg = "警示信號明顯，市場出現壓力，密切關注並準備應對方案"
    elif warn_count >= 2 or total_pts >= 3:
        level = "🟡 留意"
        msg = "部分指標偏離正常，市場情緒轉弱，保持警惕"
    else:
        level = "🟢 正常"
        msg = "各項指標正常，市場暫無明顯危機信號"

    return level, msg, total_pts, warn_count

# ── Session state ─────────────────────────────────────────────────────────────
if "alert_log" not in st.session_state:
    st.session_state.alert_log = []
if "last_tg_level" not in st.session_state:
    st.session_state.last_tg_level = ""

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ 設定")
    st.markdown("---")
    st.markdown("**VIX 閾值**")
    vix_yellow = st.slider("留意 (黃)", 15, 30, 20)
    vix_orange = st.slider("警告 (橙)", 25, 45, 30)
    vix_red    = st.slider("危機 (紅)", 35, 80, 40)

    st.markdown("---")
    st.markdown("**Telegram 通知**")
    tg_min_level = st.selectbox("最低推送級別", ["🟡 留意", "🟠 警告", "🔴 危機"], index=1)

    st.markdown("---")
    auto_refresh = st.checkbox("自動刷新（每5分鐘）", value=True)
    if st.button("🔄 立即刷新"):
        st.cache_data.clear()
        st.rerun()

cfg = {"vix_yellow": vix_yellow, "vix_orange": vix_orange, "vix_red": vix_red}

# ── Telegram credentials from Streamlit Secrets ───────────────────────────────
tg_token   = st.secrets.get("TELEGRAM_BOT_TOKEN", "")
tg_chat_id = st.secrets.get("TELEGRAM_CHAT_ID", "")

# ── Main ──────────────────────────────────────────────────────────────────────
inject_css()

# Header
now_et = datetime.now(pytz.timezone("America/New_York"))
now_hk = datetime.now(pytz.timezone("Asia/Hong_Kong"))
st.markdown(f"""
<div class="sentinel-header">
  <div>
    <div class="sentinel-title">🛡️ Market Sentinel</div>
    <div class="sentinel-sub">美股危機預警系統 · US MARKET CRISIS MONITOR</div>
  </div>
  <div class="sentinel-time">
    🗽 {now_et.strftime('%Y-%m-%d %H:%M')} ET<br>
    🇭🇰 {now_hk.strftime('%Y-%m-%d %H:%M')} HKT<br>
    <span style="color:#2a3442">刷新週期: 5分鐘</span>
  </div>
</div>
""", unsafe_allow_html=True)

# Fetch data
with st.spinner("載入市場數據..."):
    data = fetch_all_data()

results = evaluate_indicators(data, cfg)
alert_level, alert_msg, total_pts, warn_count = compute_alert_level(results)
alert_color = color_class(alert_level)

icons = {"🟢 正常": "✅", "🟡 留意": "⚠️", "🟠 警告": "🚨", "🔴 危機": "🔴"}
alert_icon = icons.get(alert_level, "❓")

# Log alert
log_entry = {
    "time": now_hk.strftime("%Y-%m-%d %H:%M"),
    "level": alert_level,
    "pts": total_pts,
    "msg": alert_msg
}
if not st.session_state.alert_log or st.session_state.alert_log[-1]["level"] != alert_level:
    st.session_state.alert_log.insert(0, log_entry)
    st.session_state.alert_log = st.session_state.alert_log[:50]

# Telegram push
level_order = {"🟢 正常": 0, "🟡 留意": 1, "🟠 警告": 2, "🔴 危機": 3}
if tg_token and tg_chat_id:
    should_push = level_order.get(alert_level, 0) >= level_order.get(tg_min_level, 1)
    if should_push and st.session_state.last_tg_level != alert_level:
        tg_msg = (
            f"🛡️ <b>Market Sentinel 警報</b>\n\n"
            f"級別: <b>{alert_level}</b>\n"
            f"信號分數: {total_pts}\n"
            f"觸發指標: {warn_count} 個\n\n"
            f"📊 {alert_msg}\n\n"
            f"🕐 {now_hk.strftime('%Y-%m-%d %H:%M')} HKT"
        )
        if send_telegram(tg_token, tg_chat_id, tg_msg):
            st.session_state.last_tg_level = alert_level

# ── Alert Banner ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="alert-banner alert-{alert_color}">
  <div class="alert-icon">{alert_icon}</div>
  <div>
    <div class="alert-level">系統警報級別</div>
    <div class="alert-msg c-{alert_color}">{alert_level}</div>
    <div class="alert-count">{alert_msg}</div>
  </div>
  <div style="margin-left:auto; text-align:right;">
    <div class="alert-level">信號分數</div>
    <div style="font-family:var(--mono); font-size:2rem; font-weight:700;" class="c-{alert_color}">{total_pts}</div>
    <div class="alert-level">觸發指標 {warn_count} 個</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Top mini stats ────────────────────────────────────────────────────────────
spy_price = latest_close(data.get("SPY"))
qqq_price = latest_close(data.get("QQQ"))
vix_price = latest_close(data.get("VIX"))
tlt_price = latest_close(data.get("TLT"))
gld_price = latest_close(data.get("GLD"))
dxy_price = latest_close(data.get("DXY"))
smh_price = latest_close(data.get("SMH"))

spy_c = pct_change_1d(data.get("SPY"))
qqq_c = pct_change_1d(data.get("QQQ"))
vix_c = pct_change_1d(data.get("VIX"))
tlt_c = pct_change_1d(data.get("TLT"))
gld_c = pct_change_1d(data.get("GLD"))
smh_c = pct_change_1d(data.get("SMH"))

def chg_color(v):
    if v is None: return "c-dim"
    return "c-green" if v >= 0 else "c-red"

def fmt_chg(v):
    if v is None: return "N/A"
    return f"{v:+.2f}%"

def fmt_price(v, dec=2):
    if v is None: return "N/A"
    return f"{v:.{dec}f}"

cols = st.columns(7)
stats = [
    ("SPY", fmt_price(spy_price), fmt_chg(spy_c), chg_color(spy_c)),
    ("QQQ", fmt_price(qqq_price), fmt_chg(qqq_c), chg_color(qqq_c)),
    ("VIX", fmt_price(vix_price), fmt_chg(vix_c), chg_color(vix_c) if vix_c is not None and vix_c < 0 else ("c-red" if vix_c and vix_c > 0 else "c-dim")),
    ("TLT", fmt_price(tlt_price), fmt_chg(tlt_c), chg_color(tlt_c)),
    ("GLD", fmt_price(gld_price), fmt_chg(gld_c), chg_color(gld_c)),
    ("SMH", fmt_price(smh_price), fmt_chg(smh_c), chg_color(smh_c)),
    ("DXY", fmt_price(dxy_price), "即時" if dxy_price else "N/A", "c-dim"),
]
for col, (label, price, chg, cc) in zip(cols, stats):
    col.markdown(f"""
    <div class="mini-stat">
      <div class="mini-stat-label">{label}</div>
      <div class="mini-stat-val">{price}</div>
      <div class="mini-stat-sub {cc}">{chg}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Indicators by layer ───────────────────────────────────────────────────────
col_left, col_right = st.columns([3, 2])

with col_left:
    layers = ["恐慌情緒", "資金流向", "板塊輪動", "技術面", "市場廣度"]
    for layer in layers:
        layer_results = [r for r in results if r["layer"] == layer]
        if not layer_results:
            continue
        layer_icons = {"恐慌情緒": "😱", "資金流向": "💰", "板塊輪動": "🔄", "技術面": "📊", "市場廣度": "📈"}
        st.markdown(f'<div class="section-title">{layer_icons.get(layer,"")} 第{layers.index(layer)+1}層 · {layer}</div>', unsafe_allow_html=True)
        for r in layer_results:
            dc = dot_class(r["level"])
            vc = val_color(r["level"])
            chg_str = ""
            if r["chg"] is not None:
                cc = "c-green" if r["chg"] >= 0 else "c-red"
                chg_str = f'<div class="ind-chg {cc}">{r["chg"]:+.2f}%</div>'
            else:
                chg_str = '<div class="ind-chg c-dim">—</div>'
            st.markdown(f"""
            <div class="ind-card" title="{r['note']}">
              <div class="ind-dot {dc}"></div>
              <div class="ind-name">{r['name']}</div>
              {chg_str}
              <div class="ind-val {vc}">{r['val']}</div>
              <div class="ind-status c-{color_class(r['level'])}">{r['level'].split()[0]}</div>
            </div>
            """, unsafe_allow_html=True)

with col_right:
    # Score gauge
    max_pts = len(results) * 3
    st.markdown('<div class="section-title">📊 風險評分儀表板</div>', unsafe_allow_html=True)

    pct = (total_pts / max_pts * 100) if max_pts > 0 else 0
    gauge_color = {"🟢 正常": "#2dcc70", "🟡 留意": "#f0c040",
                   "🟠 警告": "#f07030", "🔴 危機": "#e83050"}.get(alert_level, "#5a6070")

    st.markdown(f"""
    <div style="background:#0f1318; border:1px solid #1e2630; border-radius:4px; padding:1.5rem; text-align:center; margin-bottom:0.8rem;">
      <div class="score-label">綜合風險評分</div>
      <div style="position:relative; margin:1rem auto; width:140px; height:140px;">
        <svg viewBox="0 0 140 140" style="transform:rotate(-90deg); width:140px; height:140px;">
          <circle cx="70" cy="70" r="60" fill="none" stroke="#1e2630" stroke-width="12"/>
          <circle cx="70" cy="70" r="60" fill="none" stroke="{gauge_color}" stroke-width="12"
            stroke-dasharray="{pct * 3.77:.1f} 377"
            stroke-linecap="round"/>
        </svg>
        <div style="position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); text-align:center;">
          <div style="font-family:var(--mono); font-size:2rem; font-weight:700; color:{gauge_color};">{total_pts}</div>
          <div style="font-family:var(--mono); font-size:0.65rem; color:#5a6070;">/ {max_pts}</div>
        </div>
      </div>
      <div style="font-size:1.1rem; font-weight:600; color:{gauge_color};">{alert_level}</div>
    </div>
    """, unsafe_allow_html=True)

    # Breakdown bar
    st.markdown('<div class="section-title">🧮 指標狀態分佈</div>', unsafe_allow_html=True)
    counts = {
        "🟢 正常": sum(1 for r in results if r["level"] == "🟢 正常"),
        "🟡 留意": sum(1 for r in results if r["level"] == "🟡 留意"),
        "🟠 警告": sum(1 for r in results if r["level"] == "🟠 警告"),
        "🔴 危機": sum(1 for r in results if r["level"] == "🔴 危機"),
    }
    total_ind = len(results)
    for lvl, cnt in counts.items():
        if cnt == 0:
            continue
        cc = color_class(lvl)
        bar_pct = (cnt / total_ind * 100) if total_ind > 0 else 0
        bar_color = {"green": "#2dcc70", "yellow": "#f0c040",
                     "orange": "#f07030", "red": "#e83050"}.get(cc, "#5a6070")
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.4rem;">
          <div style="font-size:0.75rem; min-width:70px; font-family:var(--mono); color:{bar_color};">{lvl}</div>
          <div style="flex:1; background:#1e2630; border-radius:2px; height:8px; overflow:hidden;">
            <div style="width:{bar_pct:.0f}%; height:100%; background:{bar_color}; border-radius:2px;"></div>
          </div>
          <div style="font-family:var(--mono); font-size:0.75rem; color:{bar_color}; min-width:20px;">{cnt}</div>
        </div>
        """, unsafe_allow_html=True)

    # Alert log
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 警報日誌</div>', unsafe_allow_html=True)
    if st.session_state.alert_log:
        log_html = ""
        for entry in st.session_state.alert_log[:10]:
            lc = {"🟢 正常": "G", "🟡 留意": "Y", "🟠 警告": "O", "🔴 危機": "R"}.get(entry["level"], "G")
            log_html += f"""
            <div class="log-entry">
              <span class="log-time">{entry['time']}</span>
              <span class="log-level-{lc}">{entry['level']}</span>
              <span>分:{entry['pts']}</span>
            </div>"""
        st.markdown(log_html, unsafe_allow_html=True)
    else:
        st.markdown('<div class="c-dim" style="font-family:var(--mono); font-size:0.7rem;">暫無記錄</div>', unsafe_allow_html=True)

    # Telegram status
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">📲 Telegram 狀態</div>', unsafe_allow_html=True)
    if tg_token and tg_chat_id:
        st.markdown('<div style="font-family:var(--mono); font-size:0.7rem; color:#2dcc70;">✅ Secrets 已配置，推送啟用中</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="font-family:var(--mono); font-size:0.65rem; color:#5a6070;">最低推送: {tg_min_level}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-family:var(--mono); font-size:0.7rem; color:#f07030;">⚠️ 未偵測到 Secrets</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-family:var(--mono); font-size:0.6rem; color:#5a6070;">請在 Streamlit Cloud → Settings → Secrets 加入<br>TELEGRAM_BOT_TOKEN<br>TELEGRAM_CHAT_ID</div>', unsafe_allow_html=True)

# ── Auto-refresh ──────────────────────────────────────────────────────────────
if auto_refresh:
    st.markdown("""
    <script>
    setTimeout(function(){ window.location.reload(); }, 300000);
    </script>
    """, unsafe_allow_html=True)

# Footer
st.markdown(f"""
<div style="margin-top:2rem; padding-top:1rem; border-top:1px solid #1e2630;
     font-family:var(--mono); font-size:0.6rem; color:#2a3442;
     display:flex; justify-content:space-between;">
  <span>MARKET SENTINEL v1.0 · 數據來源: yfinance · 僅供參考，非投資建議</span>
  <span>最後更新: {now_hk.strftime('%H:%M:%S')} HKT</span>
</div>
""", unsafe_allow_html=True)
