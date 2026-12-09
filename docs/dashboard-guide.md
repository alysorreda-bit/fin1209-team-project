# Reading the TrendLens dashboard

The dashboard follows the team's AAPL 15-minute strategy. It is a stock-price simulation with futures-style risk rules, not actual futures-contract performance.

## Session timing

The app identifies the latest completed 15-minute bar and states that the setup applies to the next regular-session 15-minute bar. A simulated entry uses that next bar's open. An unfinished bar is excluded from the signal checks.

## Indicator checks

The UI shows separate PASS / NOT MET labels for both directions:

- Long support bounce: the bar reaches within 0.25 ATR of support and closes above support.
- Long MACD: MACD(12, 26) is above its signal EMA(9), and the histogram is rising.
- Short resistance rejection: the bar reaches within 0.25 ATR of resistance and closes below resistance.
- Short MACD: MACD is below its signal and the histogram is falling.
- Risk and reward: stop is one ATR beyond support or resistance; target is the opposite prior range level; planned reward/risk must be at least 2:1.
- Position size uses the strategy's $100 maximum simulated risk and estimated transaction costs.

Support and resistance use the prior 26 bars and exclude the signal bar. The dashboard displays the relevant support, resistance, ATR, and MACD values. Entry-dependent checks wait until the next bar's open is available.

## Data states

- FETCHED (green): prices downloaded from Yahoo Finance for this refresh.
- CACHED (blue): local data less than 15 minutes old is reused.
- STALE CACHE (gold): refresh failed and older saved data is shown; treat the setup as stale.
- UNAVAILABLE (gold): no usable history or completed bar is available, so no signal is calculated.
- ERROR (red): the request failed with no saved cache, so no signal is calculated.

The local cache is stored in the system temporary folder and is not committed to the repository.

## Historical results

Long and short tables show completed simulated trades from the available 60-day intraday window. A small sample does not establish that the strategy is profitable.
