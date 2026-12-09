# Run the TrendLens dashboards

This branch contains two dashboards based on different shared-repository work:

- **Browser dashboard**: Streamlit, using the 15-minute AAPL strategy adapted from PR #16.
- **Desktop dashboard**: Tkinter, using the daily AAPL/SPY signal and refreshed UI from PR #17 (which builds on PR #7).

Both run locally from your computer; GitHub does not host them.

## Windows setup

Download and extract the latest PR branch ZIP. Open PowerShell in the repository root, the folder containing this file. Python 3.13 is recommended.

Create an environment and install the combined dependencies:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Open the browser dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run src\streamlit_app.py
```

Open the Local URL printed in PowerShell, usually http://localhost:8501. Keep that window open while using it; press Ctrl+C to stop the server.

## Open the PR #17 desktop dashboard

Open a second PowerShell window in the repository root and run:

```powershell
.\.venv\Scripts\python.exe app.py
```

This opens a separate desktop window. It is not a browser page. The dashboard uses adjusted daily AAPL and SPY prices from Yahoo Finance and may take a moment to load.

## Data and limitations

The Streamlit chart and setup counts fetch AAPL 15-minute data from Yahoo Finance. Its backtest summary is a fixed snapshot from PR #16's `RESULTS.md` (run date 8 Dec 2026), not recomputed from the displayed chart. It reports only eight trades and does not establish profitability; it simulates stock shares with futures-style rules rather than actual futures contracts.

The Tkinter app uses the daily AAPL/SPY signal from PR #7, with UI changes from PR #17. These are two separate strategies and their outputs should not be compared as if they were the same model.

Educational project, not financial advice.
