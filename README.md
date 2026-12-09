# TrendLens by the Candle Crew

**FIN1209 final project**

TrendLens evaluates the team's AAPL 15-minute momentum strategy using support and resistance, MACD (12, 26, 9), ATR(14), and a minimum 2:1 planned reward-to-risk rule. It is an educational stock-price simulation with futures-style risk rules, not actual futures trading or financial advice.

## Run the dashboard

From the repository root, install the requirements and launch Streamlit:

    py -m pip install -r requirements.txt
    py -m streamlit run src/app.py

The dashboard shows the latest completed 15-minute bar, which next bar the setup applies to, data freshness, and the strategy's indicator checks. See [the dashboard guide](docs/dashboard-guide.md) for the status labels and rule explanations.

> Educational project, not financial advice.
