"""Streamlit dashboard for the AAPL 15-minute strategy from shared PR #16."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intraday_strategy as strategy  # noqa: E402

st.set_page_config(
    page_title="TrendLens · AAPL",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { color-scheme: light; }
    .stApp { background: #f4f7fb; color: #14233b; }
    [data-testid="stHeader"] { background: rgba(244,247,251,.92); }
    [data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #dce4ef; }
    [data-testid="stMetric"] { background: #ffffff; border: 1px solid #dce4ef; padding: 16px 18px; border-radius: 12px; box-shadow: 0 5px 18px rgba(15,35,66,.05); }
    [data-testid="stMetricLabel"] { color: #64748b; }
    [data-testid="stMetricValue"] { color: #14233b; }
    div.stButton > button { background: #2563eb; color: white; border: 0; border-radius: 8px; font-weight: 600; }
    div.stButton > button:hover { background: #1d4ed8; color: white; border: 0; }
    h1, h2, h3 { color: #14233b; }
    .caption { color: #64748b; }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(ttl=3600, show_spinner=False)
def get_market_frame() -> pd.DataFrame:
    raw = strategy.load_aapl_15m()
    closed = strategy.completed_bars(raw)
    if closed.empty:
        raise RuntimeError("No completed 15-minute bars are available yet.")
    return strategy.build_setups(closed)

with st.sidebar:
    st.markdown("### TrendLens")
    st.caption("FIN1209 · Candle Crew")
    st.markdown("**Market data**")
    st.write("Yahoo Finance · AAPL · 15-minute bars")
    st.caption("Adjusted stock prices. The simulation does not model actual futures contracts.")
    if st.button("Refresh prices", use_container_width=True):
        get_market_frame.clear()
        st.rerun()
    st.divider()
    st.caption("Educational project, not financial advice.")

st.title("AAPL strategy dashboard")
st.write("A 15-minute support and momentum study adapted from shared repository PR #16.")

try:
    with st.spinner("Loading completed AAPL bars from Yahoo Finance…"):
        frame = get_market_frame()
except Exception as exc:  # Show download and data errors in the app.
    st.error(f"Could not load market data: {exc}")
    st.info("Check your internet connection and use Refresh prices to retry.")
    st.stop()

latest = frame.iloc[-1]
last_price = float(latest["Close"])
latest_time = pd.Timestamp(frame.index[-1])
latest_setup_rows = frame.loc[frame["Long setup"] | frame["Short setup"]]
if latest_setup_rows.empty:
    latest_setup = "No setup in sample"
    setup_detail = "No qualifying long or short setup was found in the downloaded bars."
else:
    found = latest_setup_rows.iloc[-1]
    latest_setup = "Long setup" if bool(found["Long setup"]) else "Short setup"
    setup_time = pd.Timestamp(latest_setup_rows.index[-1])
    setup_detail = f"Most recent qualifying setup: {setup_time.strftime('%b %d, %Y %H:%M')}."

m1, m2, m3, m4 = st.columns(4)
m1.metric("Latest completed close", f"${last_price:,.2f}", help=latest_time.strftime("%b %d, %Y %H:%M"))
m2.metric("Most recent setup", latest_setup)
m3.metric("Long setups", f"{int(frame['Long setup'].sum())}")
m4.metric("Short setups", f"{int(frame['Short setup'].sum())}")

st.caption(f"Latest completed bar: {latest_time.strftime('%b %d, %Y %H:%M')} · {len(frame):,} bars loaded · {setup_detail}")

left, right = st.columns([1.7, 1], gap="large")
with left:
    st.subheader("AAPL price and strategy levels")
    st.caption("Last 300 completed bars · 20-bar average and prior-bar support/resistance")
    chart = frame.tail(300)[["Close", "20-bar mean", "Support", "Resistance"]].rename(
        columns={
            "Close": "AAPL close",
            "20-bar mean": "20-bar average",
            "Support": "26-bar support",
            "Resistance": "26-bar resistance",
        }
    )
    st.line_chart(chart, color=["#2563eb", "#0f766e", "#94a3b8", "#cbd5e1"], height=390)

with right:
    st.subheader("Strategy rules")
    st.markdown(
        """
        **Long:** price bounces near support, closes above it, and MACD is
        above its signal line with a rising histogram.

        **Short:** price rejects resistance, closes below it, and MACD is
        below its signal line with a falling histogram.

        **Risk plan:** ATR(14) stop, target at the opposite level, at least
        2:1 planned reward-to-risk, and up to $100 planned risk per trade.
        """
    )
    st.info("Signals use a bar close and plan entry at the next 15-minute open. This monitor is a research aid, not a trade instruction.")

st.subheader("Preliminary backtest snapshot")
st.caption("Values transcribed from PR #16's RESULTS.md (run 8 Dec 2026); they are not recomputed from the chart above.")
b1, b2 = st.columns(2)
with b1:
    st.markdown("#### Long side")
    st.metric("Trades", "3")
    st.write("1 win · 2 losses · 33.3% resolved-trade win rate")
    st.write("Net simulated P&L after estimated costs: **+$17.04**")
with b2:
    st.markdown("#### Short side")
    st.metric("Trades", "5")
    st.write("1 win · 2 losses · 2 timeouts · 33.3% resolved-trade win rate")
    st.write("Net simulated P&L after estimated costs: **+$43.61**")
st.warning("Only eight trades are reported. This small historical sample does not establish profitability. The report models stock shares with futures-style rules; it is not actual futures performance.")
with st.expander("Recent qualifying setups"):
    signals = frame.loc[frame["Long setup"] | frame["Short setup"], ["Close", "Support", "Resistance", "ATR14", "MACD", "MACD signal", "Long setup", "Short setup"]].tail(20).sort_index(ascending=False)
    if signals.empty:
        st.write("No qualifying setups in the downloaded period.")
    else:
        st.dataframe(signals, use_container_width=True)

st.divider()
st.caption("Data source: Yahoo Finance through yfinance. Fifteen-minute history is limited by the provider and may be delayed or unavailable. Educational project, not financial advice.")
