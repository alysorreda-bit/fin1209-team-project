# Reading the TrendLens dashboard

This guide explains the labels and numbers in the desktop dashboard so reviewers and teammates can interpret the same output consistently.

## What the signal means

TrendLens evaluates the latest completed U.S. trading session and applies its call to the next U.S. trading session.

- **UP / BUY**: both pre-set conditions passed:
  1. AAPL's adjusted return across the latest 10-session window is greater than SPY's.
  2. AAPL's adjusted close is above its 20-session simple moving average.
- **NOT UP / NO BUY**: one or both conditions failed. It does not predict that AAPL will fall and is not a short-sale signal.

The call is a rules-based hypothesis, not a forecast with proven accuracy and not a trade instruction.

## What each number shows

- **AAPL · last 10 sessions**: AAPL adjusted-price percent change over 10 completed sessions.
- **SPY · last 10 sessions**: SPY adjusted-price percent change over the same 10-session window.
- **AAPL close vs. SMA20**: percent distance between the latest AAPL adjusted close and the mean of the last 20 completed AAPL closes. The detail below the percentage shows both prices.
- **AAPL adjusted close chart**: the most recent 90 completed sessions of adjusted closing prices, with the 20-session mean.

The rule panel marks each condition **PASS** or **NOT MET**. The signal explanation names the condition(s) that failed. Today's unfinished daily row is excluded until after the 4:15 p.m. New York cutoff described in `trendlens/market_data.py`.

## Data status labels

| Label | Meaning |
|---|---|
| **FETCHED** | The app successfully downloaded prices from Yahoo Finance for this refresh. |
| **CACHED** | The app is using its local cache, which is less than one hour old. It is not a live quote. |
| **STALE CACHE** | A refresh failed, so the app is showing an older saved cache. The signal is colored gold and marked stale; check the session date before interpreting it. |
| **ERROR** | The price request failed and no saved cache could be used. The app shows a red **DATA ERROR** state and clears the signal, metrics, and chart. |
| **UNAVAILABLE** | The returned price history was invalid or too short to calculate a signal. The app shows a gold **DATA UNAVAILABLE** state and clears the signal, metrics, and chart. |
| **FETCHING / UPDATING** | A refresh is still in progress. Wait for the status to change. |

The data source is Yahoo Finance, accessed through `yfinance`; no API key is required. Prices are adjusted, and a local one-hour cache is saved under `.cache/trendlens/`.

## Manual review checklist

1. Launch `python app.py` from the repository root with internet access. Confirm a signal date, both rule statuses, metrics, chart, and a **FETCHED** data status appear.
2. Click **Refresh prices**. Confirm the app shows **UPDATING** and disables the refresh button until the request finishes.
3. Refresh again within an hour. If the cache is used, the footer should say **CACHED**.
4. If Yahoo Finance is unavailable and an old cache exists, confirm the app says **STALE CACHE** and does not color the signal as a fresh BUY / NO BUY.
5. With no cache, simulate a failed provider/network request and confirm **DATA ERROR** appears in red; provide invalid or insufficient price history and confirm **DATA UNAVAILABLE** appears in gold. Both should clear the metrics and chart.
6. Confirm the disclaimer remains visible and the chart legend identifies adjusted close and the 20-session mean.

## Run the app

See the Windows and RStudio launch commands in the project README. The app is a Python/Tkinter desktop window; it is not a browser or Streamlit app.
