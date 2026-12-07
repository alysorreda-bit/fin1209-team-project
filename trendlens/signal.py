"""Pure, testable calculations for the pre-registered TrendLens signal."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

LOOKBACK_SESSIONS = 10
SMA_SESSIONS = 20
REQUIRED_COLUMNS = ("AAPL_Open", "AAPL_Close", "SPY_Close")


@dataclass(frozen=True)
class Signal:
    """One decision made after the latest completed US session."""

    as_of: date
    buy: bool
    aapl_return_10: float
    spy_return_10: float
    aapl_close: float
    sma20: float
    relative_strength_pass: bool
    trend_filter_pass: bool

    @property
    def label(self) -> str:
        return "UP / BUY" if self.buy else "NOT UP / NO BUY"

    @property
    def explanation(self) -> str:
        if self.buy:
            return "Both pre-set filters passed at the latest completed close."
        failed = []
        if not self.relative_strength_pass:
            failed.append("AAPL did not beat SPY over the last 10 sessions")
        if not self.trend_filter_pass:
            failed.append("AAPL closed at or below its 20-session average")
        return "; ".join(failed) + ". No Buy is not a short-sale call."


def compute_signal(prices: pd.DataFrame) -> Signal:
    """Apply the documented rule to price rows through the latest completed close.

    `prices` must have one row per common trading session, sorted by date, and
    adjusted Open/Close columns produced with yfinance ``auto_adjust=True``.
    """
    missing = sorted(set(REQUIRED_COLUMNS) - set(prices.columns))
    if missing:
        raise ValueError(f"Missing required adjusted-price columns: {', '.join(missing)}")

    clean = prices.loc[:, REQUIRED_COLUMNS].dropna().sort_index()
    if len(clean) < SMA_SESSIONS:
        raise ValueError(
            f"Need at least {SMA_SESSIONS} completed sessions; found {len(clean)}."
        )

    aapl_close = clean["AAPL_Close"].astype(float)
    spy_close = clean["SPY_Close"].astype(float)
    if (aapl_close <= 0).any() or (spy_close <= 0).any():
        raise ValueError("Adjusted closing prices must be positive.")

    aapl_return = aapl_close.pct_change(LOOKBACK_SESSIONS, fill_method=None).iloc[-1]
    spy_return = spy_close.pct_change(LOOKBACK_SESSIONS, fill_method=None).iloc[-1]
    latest_close = float(aapl_close.iloc[-1])
    sma20 = float(aapl_close.tail(SMA_SESSIONS).mean())
    rs_pass = bool(aapl_return > spy_return)
    trend_pass = bool(latest_close > sma20)

    as_of_value = clean.index[-1]
    if isinstance(as_of_value, pd.Timestamp):
        as_of = as_of_value.date()
    else:
        as_of = pd.Timestamp(as_of_value).date()

    return Signal(
        as_of=as_of,
        buy=rs_pass and trend_pass,
        aapl_return_10=float(aapl_return),
        spy_return_10=float(spy_return),
        aapl_close=latest_close,
        sma20=sma20,
        relative_strength_pass=rs_pass,
        trend_filter_pass=trend_pass,
    )


def add_indicators(prices: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with the display-only 20-session SMA appended."""
    result = prices.copy().sort_index()
    result["AAPL_SMA20"] = result["AAPL_Close"].rolling(SMA_SESSIONS).mean()
    return result
