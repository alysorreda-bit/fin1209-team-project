# Run the TrendLens browser dashboard

This app uses the AAPL 15-minute strategy from the shared repository's PR #16. It runs locally on your computer and opens in your browser. It is not hosted on GitHub.

## Windows

From the repository root in PowerShell, create an environment with Python 3.13, install the dashboard requirements, then launch Streamlit:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r src\requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run src\streamlit_app.py
```

Streamlit prints a local URL (usually http://localhost:8501) and opens it in your browser. Keep the PowerShell window open while viewing the dashboard. Press Ctrl+C in that window to stop it.

Python 3.13 is recommended here because Python 3.15 did not have a compatible pandas wheel in the installation attempt described in the project discussion.

## Dashboard data

The chart and current setup counts are fetched from Yahoo Finance when the dashboard runs. The backtest summary is a fixed snapshot copied from PR #16's `RESULTS.md` (run date 8 Dec 2026), not a fresh backtest of the displayed chart. It reports only eight trades and does not establish profitability. The simulation uses AAPL stock prices with futures-style rules; it does not model actual futures contracts.

Educational project, not financial advice.
