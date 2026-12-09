# TrendLens Strategy

## Objective

Evaluate whether a rules-based momentum signal can identify profitable AAPL trades in a historical simulation. The project measures strategy accuracy and simulated results; it does not give financial advice.

<!-- Add more rules as needed, same shape. -->
## Initial strategy idea

- **Focus**: AAPL momentum.
- **Output**: Buy/sell signals for a simulated futures-style position, based on AAPL stock prices.
- **Data**: Yahoo Finance through yfinance.
- **Win condition**: The simulation gains capital while applying stop-loss and take-profit rules.
- **Momentum indicator and exact entry/exit rules**: Use MACD (12, 26, 9) on 15-minute closing prices. Calculate support and resistance from the previous 26 completed bars, excluding the signal bar. A long setup requires the bar’s low to reach within 0.25 ATR of support, close above support, MACD line above its signal line, and a rising MACD histogram. A short setup requires the bar’s high to reach within 0.25 ATR of resistance, close below resistance, MACD line below its signal line, and a falling histogram. Enter at the next bar’s open. Exit at the stop or target, or at the close of the 26th available bar after entry. If stop and target are both reached in the same bar, count the stop first. The short-side rule is specified but still needs Python implementation.
- **Stop-loss and take-profit levels**: Use ATR(14) on 15-minute bars. For long trades, set the stop one ATR below support and the target at resistance. For short trades, set the stop one ATR above resistance and the target at support. Take a setup only when the planned reward is at least twice the risk.
- **Test scope**: This is a simulation based on AAPL stock data, not actual futures-contract performance.
- **Momentum indicator**: Daily MACD (12, 26, 9); RSI is not used.
- **Long confirmation**: MACD line is above its signal line, and the MACD histogram is higher than the previous session.
- **Evaluation**: Treat these settings as a starting hypothesis. Compare results on a chronological holdout period to measure whether MACD confirmation improves accuracy.
- **Support/resistance**: Consider these as optional confirmation if levels can be defined consistently from past price data. Support and resistance must be calculated from earlier price bars only. Generate the signal after the close and simulate entry at the next session's open
- **Indicator settings, signal thresholds, support/resistance rules, and stop/take-profit levels**: To be decided and documented before the final test.
- **Planned risk-to-reward ratio**: 1:2, meaning the take-profit distance is twice the stop-loss distance for each simulated trade. Exact stop and target levels are still to be defined.

## Scope and data

This is an **educational AAPL stock-price simulation** with **futures-style risk rules**. The current implementation produces **long setups and short setups**, and it does not model actual futures contracts.

**Data source**: AAPL 15-minute OHLCV bars from `yfinance`, with pre-market and after-hours excluded. The current `yfinance` documentation limits intraday history to the most recent 60 days, which limits the backtest sample. [yfinance history documentation](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)

The rules below are the initial hypothesis. MACD and ATR are established indicators; the support bounce, thresholds, stop, target, and holding period are our own choices. We will record them before the final test and will not tune them against the holdout results.

### Rule: MACD momentum confirmation

**Rationale**: MACD compares short- and longer-period exponential moving averages. We use it as confirmation that recent momentum is positive and strengthening before accepting a long setup. This is a hypothesis to test, not evidence that future price will rise.

**Source**: MACD indicator, using the common 12, 26, 9 settings. [StockCharts MACD reference](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/macd-moving-average-convergence-divergence-oscillator)

**Parameters**: Calculate MACD from 15-minute closing prices with fast EMA = 12 bars, slow EMA = 26 bars, and signal EMA = 9 bars. Histogram = MACD line minus signal line.

**Example trigger**: At the close of a bar, MACD line > signal line and current histogram > previous bar's histogram. This confirms a long setup; otherwise, no long signal.

### Rule: Support and resistance levels

**Rationale**: Recent highs and lows provide reproducible price levels for testing whether price reacts near a prior range boundary. This does not establish that those levels predict a bounce.

**Source**: Price-channel / Donchian-channel method. The 26-bar window is our own intraday parameter choice. [StockCharts price-channel reference](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/price-channels)

**Parameters**: For each signal bar, calculate support as the lowest low and resistance as the highest high of the **26 completed 15-minute bars before it**. Exclude the signal bar from both calculations.

**Example trigger**: If the prior 26 bars have a lowest low of $200 and highest high of $210, support is $200 and resistance is $210 for the current signal bar.

### Rule: Support-bounce setup

**Rationale**: A price bar that approaches a recent low and closes back above it may show a short-term rebound. This is our own idea; we will test whether it adds useful signal information.

**Source**: Our own idea. The reasoning is to require both proximity to a recent price floor and a close back above that floor, rather than treating every touch as a bounce.

**Parameters**: Use ATR(14), calculated on 15-minute bars. A bar qualifies when its low is no more than 0.25 ATR above support and it closes above support. ATR(14) is a conventional default, not a setting established as best for AAPL. [ATR reference](https://toslc.thinkorswim.com/center/reference/Tech-Indicators/studies-library/A-B/ATR.html)

**Example trigger**: With support at $200 and ATR at $1, the bar's low must be at or below $200.25 and its close must be above $200. This produces a potential long setup, pending MACD confirmation.

### Rule: Short resistance rejection

**Rationale**: A move up to a recent resistance level that closes back below it may indicate weakening upward momentum. This is our own hypothesis; the backtest will evaluate whether it helps identify downward price moves.

**Source**: Our own idea for the resistance-rejection setup. The MACD-below-signal condition follows a common bearish MACD interpretation. [MACD reference](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/macd-moving-average-convergence-divergence-oscillator)

**Parameters**: Use resistance from the highest high of the previous 26 completed 15-minute bars and ATR(14). The bar’s high must reach within 0.25 ATR of resistance, and it must close below resistance. Require MACD line below its signal line and the MACD histogram lower than on the previous bar. Simulate entry at the next bar’s open. Set the stop one ATR above resistance and the target at support, accepting the setup only if planned reward is at least twice the risk. Use the same $100 maximum simulated risk per trade as the long-side code, unless the team changes that setting.

**Example trigger**: With resistance at $210 and ATR at $1, the bar’s high must be at least $209.75 and its close below $210. MACD must also meet the bearish conditions. If the next bar opens at $208, the stop is $211; only take the setup if support provides a target at or below $202.

**Exit and scoring**: Apply the same 26-bar evaluation window and same-bar stop-first rule as the long strategy. Report short-side results separately.

### Rule: Stop and target

**Rationale**: A stop below support defines the planned loss if the support-bounce idea fails. Requiring at least twice as much potential reward as risk sets a consistent trade filter; it does not ensure the trade will win.

**Source**: Our own risk-management rule.

**Parameters**: Stop = support − 1 × ATR(14). Target = resistance. Accept a setup only if risk per share is positive and `(target − entry) / (entry − stop) >= 2.0`. Skip it otherwise.

**Example trigger**: If simulated entry is $202, stop is $200, and resistance is $206, risk is $2 and reward is $4, so the setup meets the minimum 1:2 ratio.

### Rule: Signal timing and position size

**Rationale**: Using the next bar's open avoids assuming we could trade at a closing price that was only known after the signal bar finished. Fixed-dollar risk sizing makes simulated exposure consistent across setups.

Source: Our own backtest protocol and the initial implementation.

Parameters: Generate the signal after a 15-minute bar closes; simulate entry at the next bar's open. The starter code uses a provisional maximum risk of $100 per trade. Shares = floor($100 / risk per share). This is a stock-share simulation, not futures-contract sizing.

Example trigger: If risk per share is $2, the $100 cap allows 50 shares. If the next bar's open makes the reward-to-risk ratio less than 2.0, skip the trade.

### Rule: Exit and outcome scoring

**Rationale**: A fixed evaluation window and a predeclared rule for ambiguous bars reduce discretionary scoring after seeing results.

**Source**: Our own backtest protocol.

**Parameters**: Evaluate the 26 available 15-minute bars after entry. A win occurs if target is reached before stop; a loss occurs if stop is reached first. If both fall within the same bar, count the stop first. If neither is reached within 26 bars, exit at the final bar's close and label the trade a timeout.

**Example trigger**: If the target is reached on bar 8 before the stop, score a win. If both target and stop fall within bar 8, score a loss. If neither is reached by bar 26, record a timeout and include its simulated profit or loss.

Report target-before-stop win rate, timeout count, and net simulated profit after estimated trading costs. Report timeouts separately from wins and losses.

## Combining rules (if more than one)

- How do the rules combine into a single call? (a vote, a weighted score, a priority order)

**Yes. The signal is a combined rule**: the price setup and its MACD confirmation must both be true, then the risk/reward filter must pass.

- **Long:** support-bounce condition AND bullish MACD confirmation AND at least 1:2 planned reward-to-risk → LONG.
- **Short:** resistance-rejection condition AND bearish MACD confirmation AND at least 1:2 planned reward-to-risk → SHORT. This rule is drafted in STRATEGY.md but still needs to be implemented in Python.
- **Otherwise:** NO_TRADE. If both sides somehow qualify on the same bar, define the call as NO_TRADE to avoid an ambiguous signal.

Signals are determined at the 15-minute bar close; entry is simulated at the next bar’s open.

## Fundamentals caution

- Does this strategy use fundamentals data (earnings, revenue, ratios)? If yes, how did you avoid using today's restated figures to predict a past date?

**No.** The strategy **uses AAPL price bars and indicators** derived from them; it **does not use earnings, revenue, or valuation ratios**. So the restated-fundamentals look-ahead issue does not apply. The documented rules should continue to calculate levels and signals from information available by the signal bar’s close.

## Simple Example

### Long

Support is $200, resistance is $210, and ATR is $1. A 15-minute bar bounces from support, closes above $200, and MACD confirms upward momentum. The next bar opens at $201.60.

- Stop: $199
- Target: $210
- Reward is more than twice the risk, so the strategy signals LONG.

### Short

A 15-minute bar reaches resistance at $210, closes below it, and MACD confirms downward momentum. The next bar opens at $208.50.

- Stop: $211
- Target: $200
- Reward is more than twice the risk, so the strategy signals SHORT.
