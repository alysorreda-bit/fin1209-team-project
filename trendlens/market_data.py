"""Free daily price retrieval and a small, disposable local CSV cache."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf

CACHE_TTL_SECONDS = 60 * 60
NEW_YORK = ZoneInfo("America/New_York")
ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT / ".cache" / "trendlens"
CACHE_CSV = CACHE_DIR / "daily_adjusted_prices.csv"
CACHE_META = CACHE_DIR / "metadata.json"


@dataclass(frozen=True)
class MarketSnapshot:
    prices: pd.DataFrame
    fetched_at: datetime
    stale: bool = False
    note: str = ""


def _new_york_now(now: datetime | None = None) -> datetime:
    value = now or datetime.now(UTC)
    if value.tzinfo is None:
        value = value.replace(tzinfo=NEW_YORK)
    return value.astimezone(NEW_YORK)


def completed_sessions(prices: pd.DataFrame, now: datetime | None = None) -> pd.DataFrame:
    """Drop today's daily bar until 4:15 p.m. New York time.

    The 15-minute buffer avoids using an unfinished regular-session bar. On
    early-close days this rule is deliberately conservative: today's row is
    simply deferred until the buffer has passed.
    """
    result = prices.sort_index().copy()
    local_now = _new_york_now(now)
    if local_now.time() < time(16, 15):
        today = local_now.date()
        dates = pd.Index(pd.to_datetime(result.index).date)
        result = result.loc[dates < today]
    return result


def _fetch_history(ticker: str) -> pd.DataFrame:
    history = yf.Ticker(ticker).history(
        period="1y",
        interval="1d",
        auto_adjust=True,
        actions=False,
        timeout=20,
    )
    if history.empty or not {"Open", "Close"}.issubset(history.columns):
        raise ValueError(f"Yahoo Finance returned no usable daily prices for {ticker}.")

    index = pd.DatetimeIndex(history.index)
    if index.tz is not None:
        index = index.tz_convert(NEW_YORK).tz_localize(None)
    frame = history.loc[:, ["Open", "Close"]].copy()
    frame.index = index.normalize()
    frame = frame[~frame.index.duplicated(keep="last")]
    return frame.astype(float).rename(
        columns={"Open": f"{ticker}_Open", "Close": f"{ticker}_Close"}
    )


def fetch_prices(now: datetime | None = None) -> pd.DataFrame:
    """Fetch adjusted AAPL/SPY prices and keep shared completed sessions only."""
    aapl = _fetch_history("AAPL")
    spy = _fetch_history("SPY")
    prices = aapl.join(spy, how="inner").sort_index()
    prices.index.name = "Date"
    prices = completed_sessions(prices.dropna(), now)
    if len(prices) < 20:
        raise ValueError("Fewer than 20 shared completed sessions were returned.")
    return prices


def _read_cache() -> tuple[pd.DataFrame, datetime] | None:
    try:
        prices = pd.read_csv(CACHE_CSV, index_col="Date", parse_dates=True)
        with CACHE_META.open(encoding="utf-8") as file:
            metadata = json.load(file)
        fetched_at = datetime.fromisoformat(metadata["fetched_at"])
        if fetched_at.tzinfo is None:
            fetched_at = fetched_at.replace(tzinfo=UTC)
        expected = {"AAPL_Open", "AAPL_Close", "SPY_Open", "SPY_Close"}
        if prices.empty or not expected.issubset(prices.columns):
            return None
        prices.index = pd.DatetimeIndex(prices.index).normalize()
        return prices.sort_index(), fetched_at.astimezone(UTC)
    except (OSError, ValueError, KeyError):
        return None


def _write_cache(prices: pd.DataFrame, fetched_at: datetime) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    prices.to_csv(CACHE_CSV, index_label="Date", float_format="%.8f")
    with CACHE_META.open("w", encoding="utf-8") as file:
        json.dump({"fetched_at": fetched_at.isoformat()}, file, indent=2)


def load_market_data(
    force_refresh: bool = False,
    now: datetime | None = None,
) -> MarketSnapshot:
    """Use a one-hour cache, refresh from Yahoo, or fall back to stale cache."""
    current = now or datetime.now(UTC)
    if current.tzinfo is None:
        current = current.replace(tzinfo=UTC)
    current = current.astimezone(UTC)
    cached = _read_cache()

    if cached and not force_refresh:
        cached_prices, cached_at = cached
        age = (current - cached_at).total_seconds()
        if 0 <= age < CACHE_TTL_SECONDS:
            return MarketSnapshot(
                prices=completed_sessions(cached_prices, current),
                fetched_at=cached_at,
                note="Using the local one-hour cache.",
            )

    try:
        prices = fetch_prices(current)
        fetched_at = datetime.now(UTC)
        try:
            _write_cache(prices, fetched_at)
            note = "Fresh data fetched from Yahoo Finance and saved to the local cache."
        except OSError as error:
            note = f"Fresh data fetched; local caching was unavailable ({error})."
        return MarketSnapshot(prices=prices, fetched_at=fetched_at, note=note)
    except Exception as error:
        if cached:
            cached_prices, cached_at = cached
            return MarketSnapshot(
                prices=completed_sessions(cached_prices, current),
                fetched_at=cached_at,
                stale=True,
                note=f"Refresh failed; showing the saved cache instead. {error}",
            )
        if isinstance(error, ValueError):
            raise ValueError(
                "Yahoo Finance returned invalid or insufficient price history, "
                "and no local cache is available. Details: "
                f"{error}"
            ) from error
        raise RuntimeError(
            "Could not download AAPL/SPY prices and no local cache is available. "
            f"Check internet access, then try Refresh again. Details: {error}"
        ) from error
