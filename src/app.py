import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

from strategy import load_aapl_15m, build_long_setups, build_short_setups
from backtest import check_exit, COST_BPS_PER_SIDE


st.set_page_config(page_title="AAPL Strategy Backtest", layout="wide")
st.title("AAPL 15-minute Strategy Backtest")
st.caption("Educational simulation only. Not financial advice.")

@st.cache_data(ttl=3600)
def get_bars():
    return load_aapl_15m()


def run_side(bars, side):
    setups = (
        build_long_setups(bars) if side == "long"
        else build_short_setups(bars)
    )

    if side == "long":
        signal_col, entry_col, stop_col, target_col, shares_col = (
            "long_signal", "entry", "stop", "target", "shares"
        )
    else:
        signal_col, entry_col, stop_col, target_col, shares_col = (
            "short_signal", "short_entry", "short_stop",
            "short_target", "short_shares"
        )

    trades = []
    next_available_pos = 0

    for pos in range(len(setups)):
        if pos < next_available_pos or not bool(setups[signal_col].iloc[pos]):
            continue

        row = setups.iloc[pos]
        entry = float(row[entry_col])
        stop = float(row[stop_col])
        target = float(row[target_col])
        shares = int(row[shares_col])

        result = check_exit(
            setups, pos, entry, stop, target, side=side, max_bars=26
        )
        if result["outcome"] == "incomplete":
            continue

        exit_price = float(result["exit_price"])
        gross = (
            (exit_price - entry) * shares if side == "long"
            else (entry - exit_price) * shares
        )
        costs = (entry + exit_price) * shares * COST_BPS_PER_SIDE / 10_000

        trades.append({
            "signal_time": setups.index[pos],
            "outcome": result["outcome"],
            "entry": entry,
            "exit": exit_price,
            "shares": shares,
            "estimated_costs": costs,
            "net_pnl": gross - costs,
        })

        next_available_pos = setups.index.get_loc(result["exit_time"]) + 1

    return pd.DataFrame(trades)


try:
    bars = get_bars()
    if bars.empty:
        st.error("No price data was returned. Try again later.")
        st.stop()

    st.write(
        f"Loaded {len(bars)} bars, from "
        f"{bars.index.min()} to {bars.index.max()}."
    )
    st.line_chart(bars["Close"])

    long_trades = run_side(bars, "long")
    short_trades = run_side(bars, "short")

    for title, trades in [
        ("Long results", long_trades),
        ("Short results", short_trades),
    ]:
        st.subheader(title)
        if trades.empty:
            st.write("No completed trades for this side.")
            continue

        wins = (trades["outcome"] == "win").sum()
        losses = (trades["outcome"] == "loss").sum()
        timeouts = (trades["outcome"] == "timeout").sum()
        resolved = wins + losses

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Trades", len(trades))
        c2.metric("Wins / losses", f"{wins} / {losses}")
        c3.metric("Timeouts", timeouts)
        c4.metric(
            "Resolved win rate",
            f"{wins / resolved:.1%}" if resolved else "N/A"
        )

        st.metric("Net simulated P&L after estimated costs",
                  f"${trades['net_pnl'].sum():.2f}")
        st.dataframe(trades, use_container_width=True)

except Exception as error:
    st.error(f"Could not load or process the data: {error}")
