import pandas as pd
import yfinance as yf


def load_aapl_15m():
    # yfinance intraday history is limited to the most recent 60 days.
    return yf.Ticker("AAPL").history(
        period="60d",
        interval="15m",
        prepost=False,
        auto_adjust=True,
    )


def build_long_setups(bars, max_risk=100.0, atr_period=14):
    """Create long setup candidates; this does not calculate trade outcomes."""
    df = bars.copy().dropna(subset=["Open", "High", "Low", "Close"])

    close = df["Close"]
    high = df["High"]
    low = df["Low"]

    # MACD (12, 26, 9), calculated from 15-minute closes.
    macd = (
        close.ewm(span=12, adjust=False).mean()
        - close.ewm(span=26, adjust=False).mean()
    )
    signal = macd.ewm(span=9, adjust=False).mean()
    histogram = macd - signal

    # ATR (14) is a provisional baseline: 14 fifteen-minute bars.
    previous_close = close.shift(1)
    true_range = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    atr = true_range.ewm(
        alpha=1 / atr_period,
        adjust=False,
        min_periods=atr_period,
    ).mean()

    # Exclude the signal bar from support and resistance calculations.
    support = low.rolling(26, min_periods=26).min().shift(1)
    resistance = high.rolling(26, min_periods=26).max().shift(1)

    # Entry is simulated at the next bar's open, after the signal is known.
    entry = df["Open"].shift(-1)
    stop = support - atr
    target = resistance
    risk = entry - stop
    reward = target - entry

    support_bounce = (low <= support + 0.25 * atr) & (close > support)
    macd_confirmation = (macd > signal) & (histogram > histogram.shift(1))
    planned_rr = reward / risk
    shares = (max_risk / risk.where(risk > 0)).fillna(0).astype(int)

    valid = (
        support_bounce
        & macd_confirmation
        & (risk > 0)
        & (planned_rr >= 2.0)
        & (shares >= 1)
        & entry.notna()
    )

    df["support"] = support
    df["resistance"] = resistance
    df["atr"] = atr
    df["macd"] = macd
    df["macd_signal"] = signal
    df["macd_histogram"] = histogram
    df["long_signal"] = valid
    df["entry"] = entry.where(valid)
    df["stop"] = stop.where(valid)
    df["target"] = target.where(valid)
    df["shares"] = shares.where(valid, 0)
    df["planned_rr"] = planned_rr.where(valid)

    return df


if __name__ == "__main__":
    bars = load_aapl_15m()
    setups = build_long_setups(bars)
    print(setups.loc[setups["long_signal"]])
