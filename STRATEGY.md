# Strategy card

Documented before the final test. This is a hypothesis to evaluate, not a claim that the rule is profitable.

## Rule 1 — AAPL relative strength versus SPY

- Rationale: If AAPL has outperformed the broad-market proxy over the recent lookback, that relative leadership may persist briefly. This is a momentum hypothesis, not a guarantee.
- Source: Our own idea, based on conventional relative-strength/momentum reasoning. No external empirical claim is being made; see `docs/strategy.md` for the documentation standard.
- Parameters: Compare 10-session adjusted close-to-close returns for AAPL and SPY, calculated as `adjusted_close[t] / adjusted_close[t-10] - 1`. Require AAPL's return to be strictly greater than SPY's. A decision is unavailable until the full lookback exists.
- Example trigger: If AAPL's trailing 10-session return is +4.0% and SPY's is +2.5%, this rule passes. If AAPL's return is equal to or below SPY's, it fails.

## Rule 2 — AAPL 20-session trend filter

- Rationale: Requiring price above its recent average is intended to avoid taking the long signal when AAPL is in a weaker short/intermediate trend. It may also filter out some false momentum signals; this is a hypothesis to test.
- Source: Our own idea using the standard simple-moving-average definition as a trend filter; this is not presented as a validated edge.
- Parameters: Compare AAPL's completed-session adjusted close at `t` with the arithmetic mean of its latest 20 completed adjusted closes, including `t`. Require `adjusted_close[t] > SMA20[t]`. Equal to or below the average fails. Do not emit a signal until 20 complete sessions are available.
- Example trigger: If AAPL closes at $200 adjusted and its 20-session SMA is $196, the filter passes; at $196 or less, it fails.

## Combining rules and prediction timing

- Combine with logical AND: call **Up/Buy** only if Rule 1 and Rule 2 both pass; otherwise call **Not up/No Buy**. “No Buy” is not a short-sale recommendation.
- Compute the signal only after session `t` has completed, using information available through that close. Use no future or incomplete bars. The forecast target is the next US trading session (`t+1`).
- Use free daily adjusted OHLCV from Yahoo Finance through `yfinance` (`auto_adjust=True`), with cached responses. SPY is the benchmark series; it is not a second tradable signal.
- Intended hypothetical exposure: for each Up/Buy call, hold AAPL only from the next session's open through that session's close; otherwise remain in cash. For direction accuracy, the realized label is positive adjusted open-to-close return for Up, and zero or negative adjusted open-to-close return for Not up.

## Backtest and cost conventions to report

- Use a chronological train/test or walk-forward design, US trading sessions only, and no parameter tuning on the final test window. The required “past month” window is the last 21 US trading days before the final run; also use a longer walk-forward window if available because one ticker over one month may produce fewer than 30 calls.
- Report accuracy, number of calls, exact test dates, data retrieval date, the strategy's cumulative net return, and AAPL buy-and-hold over the same test dates. Do not omit or spin an unfavorable result.
- Predeclare an assumed round-trip friction of 20 basis points per completed Buy session (10 bps at entry and 10 bps at exit) for the strategy and the same 20 bps round-trip cost for buy-and-hold. Treat cash return as 0%; do not assume borrowing, leverage, or interest. State these are simplifying estimates, not observed broker costs. If practical, include a zero-cost sensitivity.
- Define the buy-and-hold comparison interval precisely in `RESULTS.md` (recommended: adjusted first test-session open to adjusted final test-session close, with the same round-trip friction). Clearly note that this interval includes overnight exposure, while the signal strategy is only exposed open-to-close on Buy calls.

## Fundamentals caution

- Does this strategy use fundamentals data? No. It uses only adjusted daily price data, so no historical fundamentals or restatement look-ahead issue is introduced.
