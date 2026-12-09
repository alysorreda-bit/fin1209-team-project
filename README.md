# TrendLens



**Candle Crew · FIN1209 final project**



TrendLens is an educational forecasting project that tests a simple next-session AAPL signal using recent relative strength versus SPY and a 20-session trend filter. The approach is a hypothesis and must be evaluated with a pre-specified, leakage-free backtest before any performance claim is made.



> Educational project, not financial advice.
>

## Run the daily desktop dashboard (Windows)

With Python 3.13 installed, open PowerShell in the repository root and run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

The app opens in a Tkinter desktop window and fetches adjusted AAPL and SPY daily prices from Yahoo Finance.

For a plain-language guide to the call, metrics, and data status labels, see [the dashboard guide](docs/dashboard-guide.md).
