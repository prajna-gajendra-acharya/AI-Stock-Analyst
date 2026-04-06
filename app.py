import os
import re
from datetime import datetime

import anthropic
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Equity Research Terminal",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }
    .stApp { background-color: #05090f; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 0; padding-bottom: 4rem; max-width: 1440px; }

    .terminal-topbar {
        background: #05090f;
        border-bottom: 1px solid #0f1a2e;
        padding: 0.9rem 0;
        margin-bottom: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .terminal-wordmark {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.25em;
        text-transform: uppercase;
        color: #cbd5e1;
    }
    .terminal-meta {
        font-size: 0.65rem;
        color: #2d3d55;
        letter-spacing: 0.1em;
        text-transform: uppercase;
    }
    .live-dot {
        display: inline-block;
        width: 5px; height: 5px;
        border-radius: 50%;
        background: #10b981;
        margin-right: 0.45rem;
        vertical-align: middle;
        animation: blink 2.4s ease-in-out infinite;
    }
    @keyframes blink { 0%,100%{opacity:1;} 50%{opacity:0.25;} }

    .search-wrap {
        background: linear-gradient(180deg, #080d17 0%, #05090f 100%);
        border-bottom: 1px solid #0f1a2e;
        padding: 2.8rem 0 2.4rem 0;
        text-align: center;
    }
    .search-eyebrow {
        font-size: 0.6rem;
        font-weight: 700;
        letter-spacing: 0.22em;
        text-transform: uppercase;
        color: #1e3a5f;
        margin-bottom: 0.5rem;
    }
    .search-headline {
        font-size: 1.55rem;
        font-weight: 700;
        color: #e2e8f0;
        letter-spacing: -0.02em;
        margin-bottom: 0.3rem;
    }
    .search-sub {
        font-size: 0.78rem;
        color: #2d3d55;
        margin-bottom: 1.6rem;
    }
    .stTextInput > div > div > input {
        background: #0a1120 !important;
        border: 1px solid #132035 !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.9rem !important;
        padding: 0.7rem 1.1rem !important;
        letter-spacing: 0.06em;
        transition: border-color 0.15s ease !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.12) !important;
    }
    .stTextInput > div > div > input::placeholder { color: #1e3a5f !important; }
    .stButton > button {
        background: #1d4ed8 !important;
        color: #fff !important;
        border: none !important;
        border-radius: 8px !important;
        font-size: 0.7rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.18em !important;
        text-transform: uppercase !important;
        padding: 0.7rem 2.2rem !important;
        transition: all 0.15s ease !important;
        box-shadow: 0 2px 12px rgba(29,78,216,0.35) !important;
    }
    .stButton > button:hover {
        background: #1e40af !important;
        box-shadow: 0 4px 20px rgba(29,78,216,0.5) !important;
        transform: translateY(-1px) !important;
    }

    .company-hero {
        padding: 1.8rem 0 0 0;
        border-bottom: 1px solid #0f1a2e;
        margin-bottom: 1.8rem;
    }
    .hero-eyebrow {
        font-size: 0.6rem;
        font-weight: 700;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: #2563eb;
        margin-bottom: 0.5rem;
    }
    .hero-name {
        font-size: 1.7rem;
        font-weight: 700;
        color: #f1f5f9;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .hero-ticker {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 600;
        color: #2563eb;
        background: #0d1e38;
        border: 1px solid #1e3a6e;
        border-radius: 4px;
        padding: 0.2rem 0.65rem;
        margin-left: 0.7rem;
        vertical-align: middle;
        letter-spacing: 0.08em;
    }
    .hero-meta {
        font-size: 0.68rem;
        color: #334d6e;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-top: 0.35rem;
        padding-bottom: 1.4rem;
    }
    .hero-price {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.4rem;
        font-weight: 600;
        color: #f1f5f9;
        letter-spacing: -0.02em;
        line-height: 1;
    }
    .hero-change-pos {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88rem;
        color: #10b981;
        margin-left: 0.6rem;
        vertical-align: middle;
    }
    .hero-change-neg {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88rem;
        color: #ef4444;
        margin-left: 0.6rem;
        vertical-align: middle;
    }
    .hero-label {
        font-size: 0.6rem;
        font-weight: 600;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: #2d3d55;
        margin-top: 0.3rem;
    }

    .kpi-grid { display: grid; grid-template-columns: repeat(5,1fr); gap: 0.6rem; margin-bottom: 0.6rem; }
    .kpi-card {
        background: #080f1d;
        border: 1px solid #0f1a2e;
        border-top: 2px solid #132035;
        border-radius: 0 0 6px 6px;
        padding: 0.9rem 1.1rem 0.85rem 1.1rem;
        transition: border-top-color 0.2s;
    }
    .kpi-card:hover { border-top-color: #2563eb; }
    .kpi-label {
        font-size: 0.58rem;
        font-weight: 700;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        color: #2d3d55;
        margin-bottom: 0.5rem;
    }
    .kpi-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.0rem;
        font-weight: 500;
        color: #cbd5e1;
        line-height: 1.2;
    }
    .kpi-sub {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        color: #2d3d55;
        margin-top: 0.2rem;
    }

    .perf-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 0.6rem; margin-bottom: 1.2rem; }
    .perf-card {
        background: #080f1d;
        border: 1px solid #0f1a2e;
        border-radius: 6px;
        padding: 0.85rem 1.1rem;
    }
    .perf-label { font-size: 0.58rem; font-weight: 700; letter-spacing: 0.15em; text-transform: uppercase; color: #2d3d55; margin-bottom: 0.4rem; }
    .perf-value { font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; font-weight: 500; color: #94a3b8; }
    .perf-delta-pos { font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; font-weight: 600; color: #10b981; margin-top: 0.2rem; }
    .perf-delta-neg { font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; font-weight: 600; color: #ef4444; margin-top: 0.2rem; }
    .perf-delta-nil { font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; color: #2d3d55; margin-top: 0.2rem; }

    .section-eyebrow {
        font-size: 0.58rem;
        font-weight: 700;
        letter-spacing: 0.22em;
        text-transform: uppercase;
        color: #2563eb;
        margin-bottom: 1rem;
        padding-top: 0.2rem;
    }

    hr { border: none; border-top: 1px solid #0f1a2e; margin: 2rem 0; }

    .news-card {
        display: flex;
        gap: 1rem;
        padding: 1rem 0;
        border-bottom: 1px solid #0a1120;
    }
    .news-card:last-child { border-bottom: none; }
    .news-index {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.65rem;
        color: #1e3a5f;
        font-weight: 700;
        width: 1.2rem;
        flex-shrink: 0;
        padding-top: 0.15rem;
    }
    .news-body { flex: 1; min-width: 0; }
    .news-headline {
        font-size: 0.85rem;
        font-weight: 600;
        color: #94a3b8;
        line-height: 1.45;
        margin-bottom: 0.3rem;
        text-decoration: none;
    }
    .news-headline:hover { color: #cbd5e1; }
    .news-byline { font-size: 0.63rem; color: #1e3a5f; letter-spacing: 0.08em; text-transform: uppercase; }
    .news-summary-text { font-size: 0.75rem; color: #334d6e; line-height: 1.55; margin-top: 0.35rem; }

    .verdict-box {
        background: #080f1d;
        border: 1px solid #0f1a2e;
        border-radius: 8px;
        padding: 1.6rem 2rem;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    .verdict-box::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, #2563eb, #06b6d4, transparent);
    }
    .verdict-rating-ow  { display:inline-block; background:#064e3b; color:#10b981; border:1px solid #065f46; font-family:'JetBrains Mono',monospace; font-size:0.7rem; font-weight:700; letter-spacing:0.12em; padding:0.3rem 0.9rem; border-radius:4px; margin-right:0.75rem; }
    .verdict-rating-uw  { display:inline-block; background:#450a0a; color:#ef4444; border:1px solid #7f1d1d; font-family:'JetBrains Mono',monospace; font-size:0.7rem; font-weight:700; letter-spacing:0.12em; padding:0.3rem 0.9rem; border-radius:4px; margin-right:0.75rem; }
    .verdict-rating-n   { display:inline-block; background:#451a03; color:#f59e0b; border:1px solid #78350f; font-family:'JetBrains Mono',monospace; font-size:0.7rem; font-weight:700; letter-spacing:0.12em; padding:0.3rem 0.9rem; border-radius:4px; margin-right:0.75rem; }
    .verdict-rating-def { display:inline-block; background:#0d1e38; color:#2563eb; border:1px solid #1e3a6e; font-family:'JetBrains Mono',monospace; font-size:0.7rem; font-weight:700; letter-spacing:0.12em; padding:0.3rem 0.9rem; border-radius:4px; margin-right:0.75rem; }
    .verdict-content { font-size:0.85rem; color:#64748b; line-height:1.7; margin-top:0.9rem; }
    .verdict-content strong { color:#94a3b8; font-weight:600; }

    .stTabs [data-baseweb="tab-list"] {
        background: transparent !important;
        border-bottom: 1px solid #0f1a2e !important;
        gap: 0 !important;
        padding: 0 !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: #2d3d55 !important;
        font-size: 0.62rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.15em !important;
        text-transform: uppercase !important;
        padding: 0.75rem 1.3rem !important;
        border-bottom: 2px solid transparent !important;
        border-radius: 0 !important;
    }
    .stTabs [data-baseweb="tab"]:hover { color: #64748b !important; }
    .stTabs [aria-selected="true"] {
        color: #3b82f6 !important;
        border-bottom-color: #3b82f6 !important;
    }
    .stTabs [data-baseweb="tab-panel"] {
        background: #080f1d !important;
        border: 1px solid #0f1a2e !important;
        border-top: none !important;
        padding: 1.6rem 2rem !important;
        border-radius: 0 0 8px 8px !important;
    }
    .stTabs [data-baseweb="tab-panel"] p { font-size: 0.85rem; color: #64748b; line-height: 1.75; }
    .stTabs [data-baseweb="tab-panel"] li { font-size: 0.85rem; color: #64748b; line-height: 1.75; margin-bottom: 0.3rem; }
    .stTabs [data-baseweb="tab-panel"] strong { color: #94a3b8; font-weight: 600; }
    .stTabs [data-baseweb="tab-panel"] h3 { font-size: 0.65rem; font-weight: 700; letter-spacing: 0.15em; text-transform: uppercase; color: #334d6e; margin-top: 1.2rem; margin-bottom: 0.5rem; }

    .stream-container {
        background: #080f1d;
        border: 1px solid #0f1a2e;
        border-radius: 8px;
        padding: 1.6rem 2rem;
        font-size: 0.85rem;
        line-height: 1.75;
        color: #64748b;
        min-height: 120px;
    }
    .stream-container h2 { font-size: 0.62rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; color: #2563eb; border-bottom: 1px solid #0f1a2e; padding-bottom: 0.4rem; margin-top: 1.8rem; margin-bottom: 0.7rem; }
    .stream-container h2:first-child { margin-top: 0; }
    .stream-container ul { padding-left: 1.1rem; }
    .stream-container li { margin-bottom: 0.35rem; }
    .stream-container strong { color: #94a3b8; font-weight: 600; }

    .expander-wrap [data-testid="stExpander"] {
        background: #080f1d;
        border: 1px solid #0f1a2e;
        border-radius: 6px;
    }
    .stSpinner > div { border-top-color: #2563eb !important; }

    .disclaimer {
        font-size: 0.6rem;
        color: #1e3a5f;
        letter-spacing: 0.06em;
        text-align: right;
        margin-top: 0.6rem;
    }

    .suggested-tickers { margin-top: 0.9rem; display: flex; gap: 0.5rem; justify-content: center; flex-wrap: wrap; }
    .ticker-chip {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.65rem;
        font-weight: 600;
        color: #334d6e;
        background: #080f1d;
        border: 1px solid #0f1a2e;
        border-radius: 4px;
        padding: 0.25rem 0.7rem;
        letter-spacing: 0.08em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_num(val) -> str:
    if val in (None, "N/A", ""):
        return "—"
    try:
        n = float(val)
        if n >= 1e12:
            return f"${n/1e12:.2f}T"
        if n >= 1e9:
            return f"${n/1e9:.2f}B"
        if n >= 1e6:
            return f"${n/1e6:.2f}M"
        return f"${n:,.2f}"
    except (TypeError, ValueError):
        return str(val)


def fmt_pct(val) -> str:
    if val in (None, "N/A", ""):
        return "—"
    try:
        return f"{float(val) * 100:.2f}%"
    except (TypeError, ValueError):
        return str(val)


def fmt_float(val, prefix="", decimals=2) -> str:
    if val in (None, "N/A", ""):
        return "—"
    try:
        return f"{prefix}{float(val):,.{decimals}f}"
    except (TypeError, ValueError):
        return str(val)


def pct_change(current, start) -> str:
    if current is None or start is None:
        return "—"
    try:
        pct = (float(current) - float(start)) / float(start) * 100
        sign = "+" if pct >= 0 else ""
        return f"{sign}{pct:.2f}%"
    except (TypeError, ValueError, ZeroDivisionError):
        return "—"


def pct_raw(current, start):
    if current is None or start is None:
        return None
    try:
        return (float(current) - float(start)) / float(start) * 100
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def _parse_news(raw: list) -> list:
    items = []
    for n in raw[:8]:
        if "content" in n:
            c = n["content"]
            title     = c.get("title", "")
            publisher = (c.get("provider") or {}).get("displayName", "")
            link      = (c.get("clickThroughUrl") or {}).get("url", "") or (c.get("canonicalUrl") or {}).get("url", "")
            pub_raw   = c.get("pubDate", "")
            try:
                published = datetime.fromisoformat(pub_raw.replace("Z", "+00:00")).strftime("%b %d, %Y") if pub_raw else "—"
            except Exception:
                published = pub_raw[:10] if pub_raw else "—"
            summary = c.get("description", "") or c.get("summary", "")
        else:
            title     = n.get("title", "")
            publisher = n.get("publisher", "")
            link      = n.get("link", "")
            ts        = n.get("providerPublishTime") or 0
            try:
                published = datetime.fromtimestamp(int(ts)).strftime("%b %d, %Y") if ts else "—"
            except Exception:
                published = "—"
            summary = n.get("summary", "")
        if title:
            items.append({"title": title, "publisher": publisher, "link": link, "published": published, "summary": summary})
    return items


@st.cache_data(ttl=300, show_spinner=False)
def fetch_stock(ticker: str) -> dict | None:
    try:
        stk  = yf.Ticker(ticker)
        fast = stk.fast_info

        current  = getattr(fast, "last_price", None)
        mkt_cap  = getattr(fast, "market_cap", None)
        w52_high = getattr(fast, "fifty_two_week_high", None)
        w52_low  = getattr(fast, "fifty_two_week_low", None)
        prev_close = getattr(fast, "previous_close", None)

        if not current:
            return None

        try:
            info = stk.info or {}
        except Exception:
            info = {}

        if not mkt_cap:  mkt_cap  = info.get("marketCap")
        if not w52_high: w52_high = info.get("fiftyTwoWeekHigh")
        if not w52_low:  w52_low  = info.get("fiftyTwoWeekLow")

        revenue       = info.get("totalRevenue")
        profit_margin = info.get("profitMargins")
        free_cashflow = info.get("freeCashflow")

        if not revenue or not profit_margin:
            try:
                inc = stk.income_stmt
                if inc is not None and not inc.empty:
                    if "Total Revenue" in inc.index and revenue is None:
                        revenue = float(inc.loc["Total Revenue"].iloc[0])
                    if "Net Income" in inc.index and "Total Revenue" in inc.index and profit_margin is None:
                        rv = float(inc.loc["Total Revenue"].iloc[0])
                        nv = float(inc.loc["Net Income"].iloc[0])
                        if rv:
                            profit_margin = nv / rv
            except Exception:
                pass

        if not free_cashflow:
            try:
                cf = stk.cash_flow
                if cf is not None and not cf.empty:
                    for lbl in ("Free Cash Flow", "FreeCashFlow"):
                        if lbl in cf.index:
                            free_cashflow = float(cf.loc[lbl].iloc[0])
                            break
            except Exception:
                pass

        def _start(h):
            return float(h["Close"].iloc[0]) if h is not None and not h.empty else None

        h1y = stk.history(period="1y")
        h6m = stk.history(period="6mo")
        h1m = stk.history(period="1mo")
        h1w = stk.history(period="5d")

        try:
            news_items = _parse_news(stk.news or [])
        except Exception:
            news_items = []

        return {
            "ticker":       ticker.upper(),
            "name":         info.get("longName") or ticker,
            "sector":       info.get("sector", "N/A"),
            "industry":     info.get("industry", "N/A"),
            "description":  info.get("longBusinessSummary", "N/A"),
            "current_price": current,
            "prev_close":   prev_close,
            "52w_high":     w52_high,
            "52w_low":      w52_low,
            "market_cap":   mkt_cap,
            "pe_ratio":     info.get("trailingPE"),
            "forward_pe":   info.get("forwardPE"),
            "eps":          info.get("trailingEps"),
            "revenue":      revenue,
            "profit_margin": profit_margin,
            "revenue_growth": info.get("revenueGrowth"),
            "earnings_growth": info.get("earningsGrowth"),
            "dividend_yield": info.get("dividendYield"),
            "beta":         info.get("beta"),
            "debt_to_equity": info.get("debtToEquity"),
            "roe":          info.get("returnOnEquity"),
            "free_cashflow": free_cashflow,
            "target_price": info.get("targetMeanPrice"),
            "recommendation": info.get("recommendationKey", "N/A"),
            "volume":       getattr(fast, "three_month_average_volume", None) or info.get("volume"),
            "employees":    info.get("fullTimeEmployees"),
            "start_1w": _start(h1w),
            "start_1m": _start(h1m),
            "start_6m": _start(h6m),
            "start_1y": _start(h1y),
            "history_1y": h1y,
            "news": news_items,
        }
    except Exception as exc:
        st.error(f"Data error: {exc}")
        return None


def build_chart(hist: pd.DataFrame, ticker: str) -> go.Figure:
    if hist is None or hist.empty:
        return go.Figure()

    first = float(hist["Close"].iloc[0])
    last  = float(hist["Close"].iloc[-1])
    is_up = last >= first
    line_color = "#10b981" if is_up else "#ef4444"
    fill_color = "rgba(16,185,129,0.05)" if is_up else "rgba(239,68,68,0.05)"

    sma50  = hist["Close"].rolling(50).mean()
    sma200 = hist["Close"].rolling(200).mean()

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=hist.index, y=hist["Close"],
        mode="lines", name="Price",
        line=dict(color=line_color, width=1.6),
        fill="tozeroy", fillcolor=fill_color,
        hovertemplate="<b>$%{y:.2f}</b><br>%{x|%b %d, %Y}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=hist.index, y=sma50,
        mode="lines", name="50D SMA",
        line=dict(color="#22d3ee", width=1, dash="dot"),
        hovertemplate="50D: $%{y:.2f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=hist.index, y=sma200,
        mode="lines", name="200D SMA",
        line=dict(color="#f59e0b", width=1, dash="dot"),
        hovertemplate="200D: $%{y:.2f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=hist.index, y=hist["Volume"],
        name="Volume",
        marker_color="rgba(37,99,235,0.12)",
        yaxis="y2",
        hovertemplate="%{y:,.0f}<extra>Volume</extra>",
    ))

    fig.update_layout(
        title=dict(text=f"{ticker}  ·  12-Month Price & Volume", font=dict(size=10, color="#334d6e", family="Inter")),
        xaxis=dict(showgrid=False, rangeslider=dict(visible=False), tickfont=dict(size=9, color="#2d3d55"), linecolor="#0f1a2e"),
        yaxis=dict(showgrid=True, gridcolor="#0a1120", tickfont=dict(size=9, color="#2d3d55", family="JetBrains Mono"), tickprefix="$", linecolor="#0f1a2e"),
        yaxis2=dict(overlaying="y", side="right", showgrid=False, showticklabels=False),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=360,
        showlegend=True,
        legend=dict(
            orientation="h", x=0, y=1.06,
            font=dict(size=9, color="#2d3d55"),
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=0, r=0, t=42, b=0),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#080f1d", bordercolor="#0f1a2e", font=dict(size=11, color="#cbd5e1")),
    )
    return fig


def build_prompt(d: dict) -> str:
    news_block = ""
    for i, n in enumerate(d["news"][:6], 1):
        news_block += f"{i}. {n['title']} — {n['publisher']} ({n['published']})\n"
        if n["summary"]:
            news_block += f"   {n['summary'][:220]}\n\n"
        else:
            news_block += "\n"

    cp = d["current_price"]
    return f"""You are a senior equity research analyst at a top-tier investment bank. Analyse the following data and produce a structured, professional investment research report. Write in a formal, precise tone — no casual language, no filler phrases.

---
COMPANY: {d['ticker']} | {d['name']}
Sector: {d['sector']} | Industry: {d['industry']}
Business: {str(d['description'])[:600]}

KEY METRICS
| Metric | Value |
|---|---|
| Current Price | ${cp} |
| 52-Week High | {fmt_float(d['52w_high'], prefix='$')} |
| 52-Week Low | {fmt_float(d['52w_low'], prefix='$')} |
| Market Cap | {fmt_num(d['market_cap'])} |
| P/E (Trailing) | {fmt_float(d['pe_ratio'])} |
| P/E (Forward) | {fmt_float(d['forward_pe'])} |
| EPS | {fmt_float(d['eps'], prefix='$')} |
| Revenue | {fmt_num(d['revenue'])} |
| Profit Margin | {fmt_pct(d['profit_margin'])} |
| Revenue Growth (YoY) | {fmt_pct(d['revenue_growth'])} |
| Earnings Growth (YoY) | {fmt_pct(d['earnings_growth'])} |
| Return on Equity | {fmt_pct(d['roe'])} |
| Debt / Equity | {fmt_float(d['debt_to_equity'])} |
| Free Cash Flow | {fmt_num(d['free_cashflow'])} |
| Dividend Yield | {fmt_pct(d['dividend_yield'])} |
| Beta | {fmt_float(d['beta'])} |
| Analyst Consensus | {d['recommendation'].upper()} |
| Mean Price Target | {fmt_float(d['target_price'], prefix='$')} |

PRICE PERFORMANCE
| Period | Return |
|---|---|
| 1 Week | {pct_change(cp, d['start_1w'])} |
| 1 Month | {pct_change(cp, d['start_1m'])} |
| 6 Months | {pct_change(cp, d['start_6m'])} |
| 1 Year | {pct_change(cp, d['start_1y'])} |

RECENT NEWS
{news_block if news_block.strip() else "No recent news available."}
---

Write the following five sections. Use formal investment bank language. Back every claim with data. Do not use emojis.

## INVESTMENT THESIS — UPSIDE DRIVERS
3–4 specific, data-backed reasons the stock may outperform. Reference metrics directly.

## INVESTMENT THESIS — RISK FACTORS
3–4 material risks that could impair returns. Be candid about weaknesses in the data.

## NEWS & CATALYST ANALYSIS
For each of the top 3–5 news items, provide:
- A one-sentence summary of the event
- Assessment: POSITIVE / NEGATIVE / NEUTRAL
- Materiality: why this matters to the investment case

## RELATIVE VALUATION & PEER COMPARISON
Using your knowledge of the {d['sector']} sector, identify 2–3 direct peers. Compare {d['ticker']} against them on P/E, revenue growth, and profit margin. State clearly which company holds the strongest competitive position and why.

## ANALYST VERDICT
- Rating: OVERWEIGHT / NEUTRAL / UNDERWEIGHT
- 12-Month Price Target Range: (low) — (high)
- Key conviction driver: (one sentence)
- Primary tail risk: (one sentence)
- Summary: (one plain-language sentence suitable for a non-professional investor)
"""


def stream_report(prompt: str, placeholder) -> str:
    api_key = st.secrets.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        st.error("ANTHROPIC_API_KEY not found. Add it to your .env file.")
        return ""

    client = anthropic.Anthropic(api_key=api_key)
    full = ""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            full += text
            placeholder.markdown(
                f'<div class="stream-container">{full}▌</div>',
                unsafe_allow_html=True,
            )

    placeholder.empty()
    return full


def parse_report_sections(text: str) -> list[tuple[str, str]]:
    sections = []
    parts = re.split(r'\n(?=## )', "\n" + text)
    for part in parts:
        part = part.strip()
        if not part:
            continue
        match = re.match(r'## (.+)', part)
        if match:
            title   = match.group(1).strip()
            content = part[match.end():].strip()
            sections.append((title, content))
    return sections


TAB_LABELS = {
    "INVESTMENT THESIS — UPSIDE DRIVERS": "Upside Drivers",
    "INVESTMENT THESIS — RISK FACTORS":   "Risk Factors",
    "NEWS & CATALYST ANALYSIS":           "News & Catalysts",
    "RELATIVE VALUATION & PEER COMPARISON": "Peer Comparison",
    "ANALYST VERDICT":                    "Analyst Verdict",
}


def _kpi(label: str, value: str, sub: str = "") -> str:
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{sub_html}</div>'
    )


def _perf_card(label: str, price: str, delta: str | None) -> str:
    if delta is None or delta == "—":
        delta_html = f'<div class="perf-delta-nil">—</div>'
    elif delta.startswith("+"):
        delta_html = f'<div class="perf-delta-pos">{delta}</div>'
    else:
        delta_html = f'<div class="perf-delta-neg">{delta}</div>'
    return (
        f'<div class="perf-card">'
        f'<div class="perf-label">{label}</div>'
        f'<div class="perf-value">{price}</div>'
        f'{delta_html}</div>'
    )


def render_topbar():
    st.markdown(
        '<div class="terminal-topbar">'
        '<div class="terminal-wordmark">Equity Research Terminal</div>'
        '<div class="terminal-meta"><span class="live-dot"></span>Market Data Live</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_search():
    st.markdown(
        '<div class="search-wrap">'
        '<div class="search-eyebrow">Institutional-Grade Analysis</div>'
        '<div class="search-headline">Enter a ticker to begin</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    _, col_m, _ = st.columns([1, 2, 1])
    with col_m:
        ticker_input = st.text_input(
            "ticker",
            placeholder="e.g.  AAPL  ·  NVDA  ·  MSFT  ·  TSLA  ·  AMZN",
            label_visibility="collapsed",
        )
        _, col_btn, _ = st.columns([1, 1, 1])
        with col_btn:
            analyze = st.button("Run Analysis", type="primary")

        st.markdown(
            '<div class="suggested-tickers">'
            + "".join(f'<span class="ticker-chip">{t}</span>' for t in ["AAPL","NVDA","MSFT","TSLA","AMZN","GOOGL","META","JPM"])
            + "</div>",
            unsafe_allow_html=True,
        )
    return ticker_input, analyze


def render_company_hero(d: dict):
    cp = d["current_price"]
    prev = d.get("prev_close")
    day_chg = pct_raw(cp, prev)

    if day_chg is not None:
        sign = "+" if day_chg >= 0 else ""
        chg_class = "hero-change-pos" if day_chg >= 0 else "hero-change-neg"
        chg_html = f'<span class="{chg_class}">{sign}{day_chg:.2f}% today</span>'
    else:
        chg_html = ""

    st.markdown(
        f'<div class="company-hero">'
        f'<div class="hero-eyebrow">Company Overview</div>'
        f'<div class="hero-name">{d["name"]}<span class="hero-ticker">{d["ticker"]}</span></div>'
        f'<div class="hero-meta">{d["sector"]}&nbsp;&nbsp;/&nbsp;&nbsp;{d["industry"]}</div>'
        f'<div style="margin-top:0.5rem;padding-bottom:1.4rem;">'
        f'<span class="hero-price">${cp:,.2f}</span>{chg_html}'
        f'<div class="hero-label">Last Price  ·  USD</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )


def render_kpi_grid(d: dict):
    row1 = "".join([
        _kpi("Market Cap",    fmt_num(d["market_cap"])),
        _kpi("P / E  (TTM)",  fmt_float(d["pe_ratio"])),
        _kpi("P / E  (Fwd)",  fmt_float(d["forward_pe"])),
        _kpi("EPS  (TTM)",    fmt_float(d["eps"], prefix="$")),
        _kpi("Dividend Yield", fmt_pct(d["dividend_yield"])),
    ])
    row2 = "".join([
        _kpi("52-Week High",   fmt_float(d["52w_high"], prefix="$")),
        _kpi("52-Week Low",    fmt_float(d["52w_low"],  prefix="$")),
        _kpi("Revenue (TTM)",  fmt_num(d["revenue"])),
        _kpi("Profit Margin",  fmt_pct(d["profit_margin"])),
        _kpi("Beta",           fmt_float(d["beta"])),
    ])
    st.markdown(
        f'<div class="kpi-grid">{row1}</div>'
        f'<div class="kpi-grid">{row2}</div>',
        unsafe_allow_html=True,
    )

    if d["description"] != "N/A":
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("Business Description"):
            st.markdown(
                f'<p style="font-size:0.82rem;color:#334d6e;line-height:1.75;">{d["description"]}</p>',
                unsafe_allow_html=True,
            )


def render_performance(d: dict):
    st.markdown('<div class="section-eyebrow">Price Performance</div>', unsafe_allow_html=True)

    cp = d["current_price"]
    price_str = f"${cp:,.2f}"
    cards = "".join([
        _perf_card("1 Week",    price_str, pct_change(cp, d["start_1w"])),
        _perf_card("1 Month",   price_str, pct_change(cp, d["start_1m"])),
        _perf_card("6 Months",  price_str, pct_change(cp, d["start_6m"])),
        _perf_card("1 Year",    price_str, pct_change(cp, d["start_1y"])),
    ])
    st.markdown(f'<div class="perf-grid">{cards}</div>', unsafe_allow_html=True)
    st.plotly_chart(build_chart(d["history_1y"], d["ticker"]), use_container_width=True)


def render_news_feed(d: dict):
    if not d["news"]:
        return
    with st.expander("Recent News Feed"):
        for i, n in enumerate(d["news"][:6], 1):
            summary_html = f'<div class="news-summary-text">{n["summary"][:220]}</div>' if n["summary"] else ""
            st.markdown(
                f'<div class="news-card">'
                f'<div class="news-index">{i:02d}</div>'
                f'<div class="news-body">'
                f'<a href="{n["link"]}" target="_blank" class="news-headline">{n["title"]}</a>'
                f'<div class="news-byline">{n["publisher"]}  ·  {n["published"]}</div>'
                f'{summary_html}'
                f'</div></div>',
                unsafe_allow_html=True,
            )


def render_verdict(content: str):
    text_upper = content.upper()
    if "OVERWEIGHT" in text_upper:
        rating, badge_cls = "OVERWEIGHT", "verdict-rating-ow"
    elif "UNDERWEIGHT" in text_upper:
        rating, badge_cls = "UNDERWEIGHT", "verdict-rating-uw"
    elif "NEUTRAL" in text_upper:
        rating, badge_cls = "NEUTRAL", "verdict-rating-n"
    else:
        rating, badge_cls = "SEE REPORT", "verdict-rating-def"

    st.markdown(
        f'<div class="verdict-box">'
        f'<div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.2rem;">'
        f'<span class="section-eyebrow" style="margin-bottom:0;">Analyst Verdict</span>'
        f'<span class="{badge_cls}">{rating}</span>'
        f'</div>'
        f'<div class="verdict-content">{content.replace(chr(10), "<br>")}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_ai_report(data: dict):
    st.markdown('<div class="section-eyebrow">AI Research Report</div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="font-size:0.6rem;color:#1e3a5f;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:1rem;">'
        'Claude Opus 4.6 &nbsp;·&nbsp; Adaptive Thinking &nbsp;·&nbsp; Live Stream</div>',
        unsafe_allow_html=True,
    )

    stream_placeholder = st.empty()

    with st.spinner("Generating institutional research report"):
        full_text = stream_report(build_prompt(data), stream_placeholder)

    if not full_text:
        return

    sections = parse_report_sections(full_text)

    verdict_section = next(((t, c) for t, c in sections if "VERDICT" in t.upper()), None)
    other_sections  = [(t, c) for t, c in sections if "VERDICT" not in t.upper()]

    if verdict_section:
        render_verdict(verdict_section[1])

    if other_sections:
        tab_labels = [TAB_LABELS.get(t, t[:28]) for t, _ in other_sections]
        tabs = st.tabs(tab_labels)
        for tab, (_, content) in zip(tabs, other_sections):
            with tab:
                st.markdown(content)
    elif not verdict_section:
        st.markdown(full_text)

    st.markdown('<div class="disclaimer">For informational purposes only &nbsp;·&nbsp; Not investment advice &nbsp;·&nbsp; Data sourced from public markets</div>', unsafe_allow_html=True)


def main():
    render_topbar()
    ticker_input, analyze = render_search()

    if not analyze or not ticker_input.strip():
        return

    ticker = ticker_input.strip().upper()

    with st.spinner(f"Fetching market data for {ticker}"):
        data = fetch_stock(ticker)

    if data is None:
        st.error(f"No data found for '{ticker}'. Verify the ticker symbol and try again.")
        return

    st.markdown("---")
    render_company_hero(data)
    render_kpi_grid(data)
    st.markdown("---")
    render_performance(data)
    render_news_feed(data)
    st.markdown("---")
    render_ai_report(data)


if __name__ == "__main__":
    main()
