import pandas as pd
import yfinance as yf


def load_aapl_15m():
    return yf.Ticker("AAPL").history(
        period="60d",
        interval="15m",
        prepost=False,
        auto_adjust=True,
    )


def build_long_setups(bars, max_risk=100.0):
    df = bars.dropna(subset=["Open", "High", "Low", "Close"]).copy()

    high = df["High"]
    low = df["Low"]
    close = df["Close"]

    # MACD (12, 26, 9) on 15-minute closes.
    macd = (
        close.ewm(span=12, adjust=False).mean()
        - close.ewm(span=26, adjust=False).mean()
    )
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    histogram = macd - macd_signal

    # ATR(14), using 15-minute bars.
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
        alpha=1 / 14,
        adjust=False,
        min_periods=14,
    ).mean()

    # Use only the 26 completed bars before the signal bar.
    support = low.rolling(26, min_periods=26).min().shift(1)
    resistance = high.rolling(26, min_periods=26).max().shift(1)

    # Signal is at this bar's close; entry is the next bar's open.
    entry = df["Open"].shift(-1)
    stop = support - atr
    target = resistance
    risk = entry - stop
    reward = target - entry
    planned_rr = reward / risk.where(risk > 0)
    cost_bps_per_side = 5.0
    risk_after_cost = risk + (entry + stop) *     cost_bps_per_side / 10_000
    shares = (max_risk / risk_after_cost.where    (risk_after_cost > 0)).fillna(0).astype(int)

    support_bounce = (
        (low <= support + 0.25 * atr)
        & (close > support)
    )
    bullish_macd = (
        (macd > macd_signal)
        & (histogram > histogram.shift(1))
    )

    valid = (
        support_bounce
        & bullish_macd
        & (risk > 0)
        & (planned_rr >= 2.0)
        & (shares >= 1)
        & entry.notna()
    ).fillna(False)

    df["support"] = support
    df["resistance"] = resistance
    df["atr"] = atr
    df["macd"] = macd
    df["macd_signal"] = macd_signal
    df["macd_histogram"] = histogram
    df["long_signal"] = valid
    df["entry"] = entry.where(valid)
    df["stop"] = stop.where(valid)
    df["target"] = target.where(valid)
    df["shares"] = shares.where(valid, 0)
    df["planned_rr"] = planned_rr.where(valid)

    return df

def build_short_setups(bars, max_risk=100.0):
    # Reuse the MACD, ATR, support, and resistance calculations.
    df = build_long_setups(bars).copy()

    high = df["High"]
    close = df["Close"]
    support = df["support"]
    resistance = df["resistance"]
    atr = df["atr"]
    macd = df["macd"]
    macd_signal = df["macd_signal"]
    histogram = df["macd_histogram"]

    # Signal is at this bar's close; entry is the next bar's open.
    entry = df["Open"].shift(-1)
    stop = resistance + atr
    target = support

    # A short loses if price rises from entry to stop.
    risk = stop - entry
    reward = entry - target
    planned_rr = reward / risk.where(risk > 0)

    cost_bps_per_side = 5.0
    risk_after_cost = (
        risk + (entry + stop) * cost_bps_per_side / 10_000
    )
    shares = (
        max_risk / risk_after_cost.where(risk_after_cost > 0)
    ).fillna(0).astype(int)

    resistance_rejection = (
        (high >= resistance - 0.25 * atr)
        & (close < resistance)
    )
    bearish_macd = (
        (macd < macd_signal)
        & (histogram < histogram.shift(1))
    )

    valid = (
        resistance_rejection
        & bearish_macd
        & (risk > 0)
        & (reward > 0)
        & (planned_rr >= 2.0)
        & (shares >= 1)
        & entry.notna()
    ).fillna(False)

    df["short_signal"] = valid
    df["short_entry"] = entry.where(valid)
    df["short_stop"] = stop.where(valid)
    df["short_target"] = target.where(valid)
    df["short_shares"] = shares.where(valid, 0)
    df["short_planned_rr"] = planned_rr.where(valid)

    return df

if __name__ == "__main__":
    bars = load_aapl_15m()
    print("Fetched bars:", len(bars))

    setups = build_long_setups(bars)
    candidates = setups.loc[setups["long_signal"]]

    print("Long setup candidates:", len(candidates))
    print(
        candidates[
            ["entry", "stop", "target", "shares", "planned_rr"]
        ].tail().to_string()
    )