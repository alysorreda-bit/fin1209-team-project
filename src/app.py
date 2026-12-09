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

import json
import math
import tempfile
from datetime import datetime, timezone

CACHE_DIR = Path(tempfile.gettempdir()) / "trendlens-aapl-cache"
CACHE_CSV = CACHE_DIR / "bars.csv"
CACHE_META = CACHE_DIR / "metadata.json"
CACHE_TTL = 15 * 60
NY = "America/New_York"


class DataUnavailable(Exception):
    pass


def _read_cache():
    try:
        frame = pd.read_csv(CACHE_CSV, index_col=0, parse_dates=True)
        with CACHE_META.open(encoding="utf-8") as handle:
            fetched = datetime.fromisoformat(json.load(handle)["fetched_at"])
        if fetched.tzinfo is None:
            fetched = fetched.replace(tzinfo=timezone.utc)
        return frame, fetched.astimezone(timezone.utc)
    except (OSError, ValueError, KeyError):
        return None


def _save_cache(frame, fetched):
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        frame.to_csv(CACHE_CSV, index_label="Datetime")
        with CACHE_META.open("w", encoding="utf-8") as handle:
            json.dump({"fetched_at": fetched.isoformat()}, handle)
    except OSError:
        pass


def get_dashboard_bars(force=False):
    cached = _read_cache()
    now = datetime.now(timezone.utc)
    if cached and not force:
        frame, fetched = cached
        if 0 <= (now - fetched).total_seconds() < CACHE_TTL:
            return frame, fetched, "CACHED", "Using the local 15-minute cache."
    try:
        frame = load_aapl_15m()
        if frame.empty or not {"Open", "High", "Low", "Close"}.issubset(frame.columns):
            raise DataUnavailable("Yahoo Finance returned no usable 15-minute OHLC history.")
        fetched = datetime.now(timezone.utc)
        _save_cache(frame, fetched)
        return frame, fetched, "FETCHED", "Prices downloaded from Yahoo Finance."
    except Exception as error:
        if cached:
            frame, fetched = cached
            return frame, fetched, "STALE CACHE", f"Refresh failed; showing saved data. {error}"
        if isinstance(error, DataUnavailable):
            raise
        raise RuntimeError(f"Price request failed and no saved cache is available: {error}") from error


def _completed_bars(frame):
    result = frame.copy()
    index = pd.DatetimeIndex(result.index)
    result.index = index.tz_localize(NY) if index.tz is None else index.tz_convert(NY)
    cutoff = pd.Timestamp.now(tz=NY) - pd.Timedelta(minutes=1)
    return result.sort_index().loc[result.index + pd.Timedelta(minutes=15) <= cutoff]


def _finite(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _latest_checks(frame, setups, pos, side):
    row = setups.iloc[pos]
    prev_hist = setups["macd_histogram"].iloc[pos - 1] if pos else float("nan")
    support, resistance, atr = row["support"], row["resistance"], row["atr"]
    macd, sig, hist = row["macd"], row["macd_signal"], row["macd_histogram"]
    ready = all(_finite(v) for v in (support, resistance, atr, macd, sig, hist, prev_hist))
    next_open = frame["Open"].iloc[pos + 1] if pos + 1 < len(frame) else float("nan")
    entry_ready = _finite(next_open)
    if side == "long":
        touch = ready and row["Low"] <= support + 0.25 * atr and row["Close"] > support
        momentum = ready and macd > sig and hist > prev_hist
        stop, target = (support - atr, resistance) if ready else (float("nan"), float("nan"))
        risk = next_open - stop if entry_ready and ready else float("nan")
        reward = target - next_open if entry_ready and ready else float("nan")
        touch_name, macd_name = "Support bounce", "MACD above signal; histogram rising"
    else:
        touch = ready and row["High"] >= resistance - 0.25 * atr and row["Close"] < resistance
        momentum = ready and macd < sig and hist < prev_hist
        stop, target = (resistance + atr, support) if ready else (float("nan"), float("nan"))
        risk = stop - next_open if entry_ready and ready else float("nan")
        reward = next_open - target if entry_ready and ready else float("nan")
        touch_name, macd_name = "Resistance rejection", "MACD below signal; histogram falling"
    rr = reward / risk if _finite(reward) and _finite(risk) and risk > 0 else float("nan")
    cost_risk = risk + (next_open + stop) * COST_BPS_PER_SIDE / 10000 if entry_ready and _finite(risk) and risk > 0 else float("nan")
    shares = int(100 / cost_risk) if _finite(cost_risk) and cost_risk > 0 else 0
    checks = [
        (touch_name, bool(touch), f"Support {support:.2f}" if _finite(support) else "N/A"),
        (macd_name, bool(momentum), f"MACD {macd:.4f} / signal {sig:.4f}" if ready else "N/A"),
        ("Positive risk per share", _finite(risk) and risk > 0, f"{risk:.2f}" if _finite(risk) else "Waiting for next bar"),
        ("Planned reward/risk at least 2:1", _finite(rr) and rr >= 2, f"{rr:.2f}:1" if _finite(rr) else "N/A"),
        ("Position size at $100 maximum risk", shares >= 1, f"{shares} shares" if entry_ready else "Waiting for next bar"),
    ]
    return checks, support, resistance, atr, macd, sig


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


force_refresh = st.button("Refresh prices", type="primary")
try:
    with st.spinner("Loading AAPL 15-minute prices…"):
        bars, fetched_at, data_state, data_note = get_dashboard_bars(force_refresh)
except DataUnavailable as error:
    st.warning(f"DATA STATUS · UNAVAILABLE · {error} No signal was calculated.")
    st.stop()
except Exception as error:
    st.error(f"DATA STATUS · ERROR · {error} No signal was calculated.")
    st.stop()

completed = _completed_bars(bars)
if completed.empty:
    st.warning("DATA STATUS · UNAVAILABLE · No completed 15-minute bar is available.")
    st.stop()
if data_state == "FETCHED":
    st.success(f"DATA STATUS · FETCHED · Yahoo Finance · retrieved {fetched_at.astimezone().strftime('%d %b %Y %I:%M %p %Z')}. {data_note}")
elif data_state == "CACHED":
    st.info(f"DATA STATUS · CACHED · Yahoo Finance · {data_note}")
else:
    st.warning(f"DATA STATUS · STALE CACHE · Treat the setup as stale. {data_note}")

bars.index = pd.DatetimeIndex(bars.index)
if bars.index.tz is None:
    bars.index = bars.index.tz_localize(NY)
else:
    bars.index = bars.index.tz_convert(NY)
long_setups = build_long_setups(bars)
short_setups = build_short_setups(bars)
latest_time = completed.index[-1]
pos = long_setups.index.get_loc(latest_time)
st.subheader("Latest completed 15-minute bar")
st.markdown(
    f"**Signal bar:** {latest_time.strftime('%A, %d %b %Y · %I:%M %p %Z')}  \\n"
    "**Applies to:** the next regular-session 15-minute bar; a simulated entry uses that bar's open."
)
if data_state == "STALE CACHE":
    st.warning("This setup is based on stale saved prices.")
latest_long = _latest_checks(bars, long_setups, pos, "long")
latest_short = _latest_checks(bars, short_setups, pos, "short")
a, b, c, d = st.columns(4)
a.metric("Latest AAPL close", f"${completed.iloc[-1]['Close']:.2f}")
b.metric("Support / resistance", f"${latest_long[1]:.2f} / ${latest_long[2]:.2f}" if _finite(latest_long[1]) else "N/A")
c.metric("ATR(14)", f"${latest_long[3]:.2f}" if _finite(latest_long[3]) else "N/A")
d.metric("MACD / signal", f"{latest_long[4]:.4f} / {latest_long[5]:.4f}" if _finite(latest_long[4]) else "N/A")
st.caption("PASS means the condition is met; NOT MET means the setup is filtered out. Entry and reward/risk checks wait for the next bar's open.")
for label, checks in (("Long setup checks", latest_long[0]), ("Short setup checks", latest_short[0])):
    st.markdown(f"#### {label}")
    table = pd.DataFrame(checks, columns=["Rule / indicator", "Pass", "Value"])
    table["Status"] = table["Pass"].map({True: "PASS", False: "NOT MET"})
    st.dataframe(table[["Rule / indicator", "Value", "Status"]], hide_index=True, use_container_width=True)

st.write(f"Loaded {len(bars)} bars, from {bars.index.min()} to {bars.index.max()}.")
st.line_chart(completed["Close"])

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
