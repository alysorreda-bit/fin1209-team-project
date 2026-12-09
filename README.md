# TrendLens

**Candle Crew · FIN1209 final project**

TrendLens is an educational AAPL next-session signal monitor. After a completed US trading session, it calls **UP / BUY** only when AAPL's trailing 10-session adjusted return is strictly above SPY's and AAPL's adjusted close is above its 20-session simple moving average. Otherwise it calls **NOT UP / NO BUY**. The decision is for the next US trading session and uses completed daily data only.

> Educational project, not financial advice or a real-trading instruction. The signal is a hypothesis, not a claim of predictive accuracy or profitability. This first version does not show backtest results; `RESULTS.md` stays blank until the honest test is run.

## Run on Windows (PowerShell)

Install Python 3.11 or newer from [python.org](https://www.python.org/downloads/windows/) and leave **Tcl/Tk and IDLE** selected in the installer. Open PowerShell in this repository folder, then run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

The app opens in its own desktop window. On later runs, just run the final command. The first run needs internet access to download free adjusted daily prices from Yahoo Finance. No API key or account is needed. If Python is installed under another version, replace `3.11` with that version.

If `py` is not recognized, reinstall Python with the **Python Launcher** option selected, or use `python` in place of `py` in the first command.

## Run from RStudio

RStudio is the launch environment; the dashboard itself is a Python desktop app (not an R/Shiny project). Open the repository folder in RStudio, choose **Terminal → New Terminal**, and run the same four PowerShell commands above. The TrendLens window opens separately from RStudio. For later runs, enter:

```powershell
.\.venv\Scripts\python.exe app.py
```

If you prefer the R Console, first set its working directory to the repository and run:

```r
system2("py", c("-3.11", "-m", "venv", ".venv"))
python <- file.path(".venv", "Scripts", "python.exe")
system2(python, c("-m", "pip", "install", "--upgrade", "pip"))
system2(python, c("-m", "pip", "install", "-r", "requirements.txt"))
system2(normalizePath(python, winslash = "\\"), "app.py", wait = FALSE)
```

## Check the signal logic

The signal engine has offline unit tests; they do not request market data or report simulated performance. From PowerShell or the RStudio Terminal:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## What the window shows

- The latest call, its completed-session date, and separate PASS/NOT MET results for each pre-set filter.
- AAPL and SPY trailing 10-session adjusted returns, AAPL's gap versus its 20-session average, and a recent adjusted-close chart.
- The time data was fetched, the number of common completed sessions, and whether saved data was used.

The app uses `yfinance` with `auto_adjust=True`. Daily rows dated today are excluded until 4:15 p.m. New York time to avoid consuming an unfinished session bar; this is intentionally conservative on early-close days. A one-hour CSV cache is stored locally in `.cache/trendlens/` and is ignored by Git. **Refresh prices** requests fresh data; if that request fails but a local cache exists, the UI labels the displayed data as potentially stale.

For a plain-language explanation of the signal, metrics, and data freshness states, see [the dashboard guide](docs/dashboard-guide.md).

## Project files

- `app.py` — local desktop dashboard.
- `trendlens/signal.py` — pure, tested implementation of the documented signal.
- `trendlens/market_data.py` — adjusted Yahoo Finance data and local cache.
- `tests/` — offline rule and incomplete-session tests.
- `STRATEGY.md` — pre-registered strategy and scoring conventions.

Next: produce and review a real next-session signal under issue [#3](https://github.com/cjcatanguii/fin1209-team-project/issues/3), then implement the leakage-free honest backtest under issue [#4](https://github.com/cjcatanguii/fin1209-team-project/issues/4). Do not fill `RESULTS.md` until the backtest is actually run.
