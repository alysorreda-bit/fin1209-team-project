"""Intraday AAPL strategy helpers adapted from shared PR #16."""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf

NEW_YORK = ZoneInfo("America/New_York")


def load_aapl_15m() -> pd.DataFrame:
    """Fetch up to 60 days of regular-session, adjusted AAPL 15-minute bars."""
    bars = yf.Ticker("AAPL").history(
        period="60d",
        interval="15m",
        prepost=False,
        auto_adjust=True,
    )
    if bars.empty:
        raise RuntimeError("Yahoo Finance returned no AAPL 15-minute data.")
    return bars.dropna(subset=["Open", "High", "Low", "Close"]).sort_index()


def completed_bars(bars: pd.DataFrame, now: datetime | None = None) -> pd.DataFrame:
    """Exclude the latest bar if its 15-minute interval has not finished."""
    result = bars.sort_index().copy()
    if result.empty:
        return result

    current = now or datetime.now(NEW_YORK)
    if current.tzinfo is None:
        current = current.replace(tzinfo=NEW_YORK)
    current = current.astimezone(NEW_YORK)

    last = pd.Timestamp(result.index[-1])
    if last.tzinfo is None:
        last = last.tz_localize(NEW_YORK)
    else:
        last = last.tz_convert(NEW_YORK)

    if last.to_pydatetime() + timedelta(minutes=15) > current:
        result = result.iloc[:-1]
    return result


def build_setups(bars: pd.DataFrame, max_risk: float = 100.0) -> pd.DataFrame:
    """Calculate the PR #16 MACD/ATR support-bounce long and short setups."""
    required = {"Open", "High", "Low", "Close"}
    if not required.issubset(bars.columns):
        raise ValueError(f"Price history must include {sorted(required)}.")

    df = bars.dropna(subset=["Open", "High", "Low", "Close"]).copy()
    high, low, close = df["High"], df["Low"], df["Close"]

    macd = close.ewm(span=12, adjust=False).mean() - close.ewm(
        span=26, adjust=False
    ).mean()
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    histogram = macd - macd_signal

    previous_close = close.shift(1)
    true_range = pd.concat(
        [high - low, (high - previous_close).abs(), (low - previous_close).abs()],
        axis=1,
    ).max(axis=1)
    atr = true_range.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()

    support = low.rolling(26, min_periods=26).min().shift(1)
    resistance = high.rolling(26, min_periods=26).max().shift(1)
    next_open = df["Open"].shift(-1)
    cost_bps = 5.0

    long_stop = support - atr
    long_risk = next_open - long_stop
    long_target = resistance
    long_reward = long_target - next_open
    long_rr = long_reward / long_risk.where(long_risk > 0)
    long_risk_cost = long_risk + (next_open + long_stop) * cost_bps / 10_000
    long_shares = (max_risk / long_risk_cost.where(long_risk_cost > 0)).fillna(0).astype(int)
    long_signal = (
        (low <= support + 0.25 * atr)
        & (close > support)
        & (macd > macd_signal)
        & (histogram > histogram.shift(1))
        & (long_risk > 0)
        & (long_rr >= 2.0)
        & (long_shares >= 1)
        & next_open.notna()
    ).fillna(False)

    short_stop = resistance + atr
    short_risk = short_stop - next_open
    short_target = support
    short_reward = next_open - short_target
    short_rr = short_reward / short_risk.where(short_risk > 0)
    short_risk_cost = short_risk + (next_open + short_stop) * cost_bps / 10_000
    short_shares = (max_risk / short_risk_cost.where(short_risk_cost > 0)).fillna(0).astype(int)
    short_signal = (
        (high >= resistance - 0.25 * atr)
        & (close < resistance)
        & (macd < macd_signal)
        & (histogram < histogram.shift(1))
        & (short_risk > 0)
        & (short_reward > 0)
        & (short_rr >= 2.0)
        & (short_shares >= 1)
        & next_open.notna()
    ).fillna(False)

    df["MACD"] = macd
    df["MACD signal"] = macd_signal
    df["ATR14"] = atr
    df["Support"] = support
    df["Resistance"] = resistance
    df["Long setup"] = long_signal
    df["Short setup"] = short_signal
    df["20-bar mean"] = close.rolling(20, min_periods=1).mean()
    return df
