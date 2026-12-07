import math
import pandas as pd


def add_macd(close: pd.Series) -> pd.DataFrame:
    """Calculate standard daily MACD (12, 26, 9) from closing prices."""
    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    histogram = macd_line - signal_line

    return pd.DataFrame({
        "macd": macd_line,
        "signal": signal_line,
        "histogram": histogram,
    })


def check_aapl_trade(
    close,
    low,
    support,
    resistance,
    atr,
    macd_line,
    macd_signal,
    previous_histogram,
    next_open,
    max_risk=100.0,
    rr_ratio=2.0,
):
    """Return a long stock-share setup after a support bounce and MACD confirmation."""
    values = (
        close, low, support, resistance, atr, macd_line,
        macd_signal, previous_histogram, next_open, max_risk,
    )
    if not all(math.isfinite(value) for value in values) or atr <= 0:
        return None

    current_histogram = macd_line - macd_signal

    # Support bounce plus positive and strengthening MACD momentum.
    if low > support + 0.25 * atr or close <= support:
        return None
    if macd_line <= macd_signal or current_histogram <= previous_histogram:
        return None

    # Signal is known after today's close; simulate entry at the next open.
    entry = round(next_open, 2)
    stop = round(support - atr, 2)
    target = round(resistance, 2)

    risk_per_share = entry - stop
    reward_per_share = target - entry
    if risk_per_share <= 0 or reward_per_share / risk_per_share < rr_ratio:
        return None

    shares = int(max_risk // risk_per_share)
    if shares < 1:
        return None

    return {
        "entry": entry,
        "stop": stop,
        "target": target,
        "shares": shares,
        "rr": round(reward_per_share / risk_per_share, 2),
    }
