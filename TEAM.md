# Team file

This file is the single source of truth for onboarding answers and current project status.

## Team

- Team name: Candle Crew
- Repository link: https://github.com/cjcatanguii/fin1209-team-project
- Project name: TrendLens

## Members and roles

| Member | Primary role | Secondary role (if any) |
|---|---|---|
| sophiamariareyes14-arch | Coder (technical focus to confirm) | — |
| MavenBustria | Coder (technical focus to confirm) | — |
| alysorreda-bit | Coder (technical focus to confirm) | — |
| johnapelagio | Coder (technical focus to confirm) | — |
| brianjeffersonyamamoto25-ship-it | Video/presentation (presenter) | — |

The four coder specializations and a PR reviewer/QA owner still need to be agreed by the team. Keep `ROLES.md` current as work is divided and completed.

## Idea

- One-sentence summary: Forecast whether AAPL will finish the next trading session up, using 10-session AAPL relative strength versus SPY and a 20-session trend filter.
- What the program calls: After a completed session, call Up/Buy AAPL if its trailing 10-session adjusted return exceeds SPY's and AAPL's adjusted close is above its 20-session simple moving average; otherwise call Not up/No Buy. Make the decision after the close and assume entry no earlier than the next session's open. This is not an instruction to place a real trade.
- What counts as a win: A Buy/Up call is correct if AAPL's next-session adjusted open-to-close return is positive; a No-Buy/Not-up call is correct if that return is zero or negative. Report accuracy over all calls. Separately report the hypothetical strategy's net return (AAPL held only for the next session's open-to-close interval on Buy calls, otherwise cash) against AAPL buy-and-hold over the same test dates, with costs and return conventions stated.

## Data

- Stocks tracked: AAPL (Apple); SPY is the market benchmark.
- Data source: `yfinance`, using free daily adjusted OHLCV (`auto_adjust=True`); cache responses and use only completed US trading sessions. Record retrieval dates and exact test dates in the results.

## Current checkpoint

- Last completed checkpoint: 3 Dec 2026 — team onboarded and idea locked.
- Next step: The 5 Dec first-prediction checkpoint is overdue. Build the data loader and produce a real next-session signal immediately, then complete the leakage-free honest test for the 8 Dec checkpoint.

## Onboarding status

- [x] Public team repository created; invitations sent to all five members and pending acceptance
- [x] Team and project named
- [x] Members and roles recorded (coder specializations and PR reviewer/QA owner remain to be agreed)
- [x] Idea chosen (AAPL relative strength vs. SPY with a 20-session trend filter)
- [x] Win definition decided (next-session direction; accuracy plus strategy net return vs. AAPL buy-and-hold)
- [x] Stocks and free data source chosen (AAPL; SPY benchmark; yfinance)
- [x] Root onboarding files in place: `TEAM.md`, `STRATEGY.md`, `ROLES.md`, `RESULTS.md` (results template intentionally awaits the honest test)
- [x] `docs/` copied from the starter pack
- [x] `.agents/skills/` copied from the starter pack
- [x] `.github/` templates and CI workflow copied from the starter pack
- [x] First commit on `main`: README with the educational disclaimer
- [x] `main` branch protection verified: PR required, one independent approval, no admin bypass
- [x] GitHub Project board created: [TrendLens tasks](https://github.com/users/cjcatanguii/projects/1/views/1)
- [x] Onboarding issue published: [Issue #2](https://github.com/cjcatanguii/fin1209-team-project/issues/2)
- [x] Starter tasks opened: [first real signal #3](https://github.com/cjcatanguii/fin1209-team-project/issues/3), [honest backtest #4](https://github.com/cjcatanguii/fin1209-team-project/issues/4), [usable app #5](https://github.com/cjcatanguii/fin1209-team-project/issues/5), and [video/submission #6](https://github.com/cjcatanguii/fin1209-team-project/issues/6)
- [x] Setup PR [#1](https://github.com/cjcatanguii/fin1209-team-project/pull/1) is open against `main`; CI passed. One independent team approval is still required, and it must not be merged beforehand.

The optional toolbox is not included in the setup PR; the team can adopt it later, but any sample strategy must be replaced before submission.
