import pandas as pd
def check_exit(bars, signal_pos, entry, stop, target,
               side="long", max_bars=26):
    first_bar = signal_pos + 1
    end_bar = first_bar + max_bars  # exclusive

    # Don't score a trade unless all 26 future bars are available.
    if end_bar > len(bars):
        return {"outcome": "incomplete"}

    for pos in range(first_bar, end_bar):
        high = float(bars["High"].iloc[pos])
        low = float(bars["Low"].iloc[pos])

        if side == "long":
            stop_hit = low <= stop
            target_hit = high >= target
        else:  # short
            stop_hit = high >= stop
            target_hit = low <= target

        # If both were touched in the same bar, use the conservative result.
        if stop_hit:
            return {
                "outcome": "loss",
                "exit_time": bars.index[pos],
                "exit_price": stop,
                "bars_held": pos - first_bar + 1,
            }
        if target_hit:
            return {
                "outcome": "win",
                "exit_time": bars.index[pos],
                "exit_price": target,
                "bars_held": pos - first_bar + 1,
            }

    last_pos = end_bar - 1
    return {
        "outcome": "timeout",
        "exit_time": bars.index[last_pos],
        "exit_price": float(bars["Close"].iloc[last_pos]),
        "bars_held": max_bars,
    }
from strategy import load_aapl_15m, build_long_setups, build_short_setups

COST_BPS_PER_SIDE = 5.0


def run_long_backtest():
    bars = load_aapl_15m()
    setups = build_long_setups(bars)

    trades = []
    next_available_pos = 0

    for pos in range(len(setups)):
        if pos < next_available_pos:
            continue
        if not bool(setups["long_signal"].iloc[pos]):
            continue

        row = setups.iloc[pos]
        result = check_exit(
            setups,
            signal_pos=pos,
            entry=float(row["entry"]),
            stop=float(row["stop"]),
            target=float(row["target"]),
            side="long",
            max_bars=26,
        )

        if result["outcome"] == "incomplete":
            continue

        entry = float(row["entry"])
        exit_price = float(result["exit_price"])
        shares = int(row["shares"])
        gross_pnl = (exit_price - entry) * shares
        costs = (entry + exit_price) * shares * COST_BPS_PER_SIDE / 10_000

        trades.append({
            "signal_time": setups.index[pos],
            "outcome": result["outcome"],
            "entry": entry,
            "exit": exit_price,
            "shares": shares,
            "estimated_costs": costs,
            "net_pnl": gross_pnl - costs,
        })

        next_available_pos = setups.index.get_loc(result["exit_time"]) + 1

    wins = sum(t["outcome"] == "win" for t in trades)
    losses = sum(t["outcome"] == "loss" for t in trades)
    timeouts = sum(t["outcome"] == "timeout" for t in trades)
    resolved = wins + losses

    print("LONG BACKTEST")
    print("Trades:", len(trades))
    print("Wins:", wins, "Losses:", losses, "Timeouts:", timeouts)
    if resolved:
        print(f"Win rate on resolved trades: {wins / resolved:.1%}")
    print(f"Net simulated P&L after estimated costs: ${sum(t['net_pnl'] for t in trades):.2f}")

    if trades:
        print(pd.DataFrame(trades).to_string(index=False))

def run_short_backtest():
    bars = load_aapl_15m()
    setups = build_short_setups(bars)

    trades = []
    next_available_pos = 0

    for pos in range(len(setups)):
        if pos < next_available_pos:
            continue
        if not bool(setups["short_signal"].iloc[pos]):
            continue

        row = setups.iloc[pos]
        result = check_exit(
            setups,
            signal_pos=pos,
            entry=float(row["short_entry"]),
            stop=float(row["short_stop"]),
            target=float(row["short_target"]),
            side="short",
            max_bars=26,
        )

        if result["outcome"] == "incomplete":
            continue

        entry = float(row["short_entry"])
        exit_price = float(result["exit_price"])
        shares = int(row["short_shares"])

        # A short profits when the exit price is below the entry price.
        gross_pnl = (entry - exit_price) * shares
        costs = (entry + exit_price) * shares * COST_BPS_PER_SIDE / 10_000

        trades.append({
            "signal_time": setups.index[pos],
            "outcome": result["outcome"],
            "entry": entry,
            "exit": exit_price,
            "shares": shares,
            "estimated_costs": costs,
            "net_pnl": gross_pnl - costs,
        })

        next_available_pos = setups.index.get_loc(result["exit_time"]) + 1

    wins = sum(t["outcome"] == "win" for t in trades)
    losses = sum(t["outcome"] == "loss" for t in trades)
    timeouts = sum(t["outcome"] == "timeout" for t in trades)
    resolved = wins + losses

    print("SHORT BACKTEST")
    print("Trades:", len(trades))
    print("Wins:", wins, "Losses:", losses, "Timeouts:", timeouts)
    if resolved:
        print(f"Win rate on resolved trades: {wins / resolved:.1%}")
    print(
        "Net simulated P&L after estimated costs: "
        f"${sum(t['net_pnl'] for t in trades):.2f}"
    )

    if trades:
        print(pd.DataFrame(trades).to_string(index=False))

if __name__ == "__main__":
    run_long_backtest()
    print()
    run_short_backtest()

