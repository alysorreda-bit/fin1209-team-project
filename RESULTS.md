# Preliminary Backtest Results

## Test setup

- Run date: 2026-12-09.
- Symbol: AAPL.
- Data: 15-minute OHLCV from Yahoo Finance using yfinance.
- Download settings: requested 60 days, regular-session bars only, auto-adjusted prices.
- Loaded data range: 2026-09-16 09:30 ET to 2026-12-09 10:30 ET (1,527 bars).
- Reported signal dates: 2026-09-21 to 2026-11-30. This is the span of completed trades shown below, not the full downloaded data range.
- Market: Stock prices were used for an educational stock-share simulation inspired by futures-style risk rules. Actual futures contracts, margin, expiration, and contract costs were not modeled.
- Fundamentals: Not used. Signals use price data and indicators derived from those prices.

## Long results

| Measure | Result |
|---|---:|
| Trades | 2 |
| Wins | 1 |
| Losses | 1 |
| Timeouts | 0 |
| Win rate on resolved trades | 50.0% |
| Estimated costs | $37.41 |
| Net simulated P&L after estimated costs | +$129.31 |

| Signal time | Outcome | Entry | Exit | Shares | Estimated costs | Net P&L |
|---|---|---:|---:|---:|---:|---:|
| 2026-09-23 15:45 ET | Loss | $336.3200 | $335.0342 | 61 | $20.48 | -$98.91 |
| 2026-11-17 15:00 ET | Win | $350.2526 | $355.3600 | 48 | $16.93 | +$228.22 |

## Short results

| Measure | Result |
|---|---:|
| Trades | 5 |
| Wins | 1 |
| Losses | 2 |
| Timeouts | 2 |
| Win rate on resolved trades | 33.3% (1 win out of 3 resolved trades) |
| Estimated costs | $74.90 |
| Net simulated P&L after estimated costs | +$133.07 |

| Signal time | Outcome | Entry | Exit | Shares | Estimated costs | Net P&L |
|---|---|---:|---:|---:|---:|---:|
| 2026-09-21 14:45 ET | Loss | $338.6900 | $340.1446 | 55 | $18.67 | -$98.67 |
| 2026-11-04 13:15 ET | Timeout | $352.7900 | $342.8150 | 25 | $8.70 | +$240.68 |
| 2026-11-10 09:30 ET | Timeout | $351.0000 | $353.3900 | 34 | $11.97 | -$93.24 |
| 2026-11-11 13:45 ET | Loss | $354.9800 | $356.1542 | 65 | $23.11 | -$99.43 |
| 2026-11-30 09:30 ET | Win | $358.4550 | $352.8500 | 35 | $12.45 | +$183.73 |

## Sample size and limitations

Each side had fewer than 30 trades: 2 long and 5 short. The code requested 60 days of 15-minute data, and the support/resistance, MACD confirmation, and minimum 2:1 planned reward-to-risk conditions produced few signals. This is a small sample and does not establish that either strategy is profitable.
