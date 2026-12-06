# Repository rubric (out of 100)

This project is the second exam for the course and counts 25% of the course grade. The repository and the video are each half of the project grade.

Grading favors honest, careful measurement over a high profit number. One month of profit is mostly luck.

| Criterion | Points | Excellent | Good | Weak | Missing |
|---|---|---|---|---|---|
| Honest test (backtest rigor) | 20 | **(17-20)** No look-ahead leakage, correct trading-day handling, a real train/test or walk-forward split, a naive baseline reported, sample size 30+ with dates printed, or a smaller sample with a clear explanation. | **(12-16)** Mostly correct, one minor gap (for example sample size below 30 without explanation, or a baseline present but not clearly compared). | **(6-11)** A real backtest exists but has a meaningful flaw, for example partial look-ahead leakage or no walk-forward structure. | **(0-5)** No real backtest, or the test is invalidated by leakage. |
| Originality and ambition | 15 | **(12-15)** A clearly thought-through idea, not a copy of the sample rule, with a scope the team actually finished. | **(8-11)** A reasonable, somewhat generic idea, finished. | **(4-7)** A thin or barely-changed idea. | **(0-3)** The sample strategy submitted unchanged, or no real idea present. |
| Strategy grounding | 15 | **(12-15)** Every rule is written down with rationale, source, and parameters, including rules the team invented. | **(8-11)** Rules are documented but thin on rationale or source for one or more rules. | **(4-7)** Rules exist in code but are not documented, or documentation does not match the code. | **(0-3)** No documented rules. |
| Results (prediction quality) | 15 | **(12-15)** The strategy's calls clearly beat the buy-and-hold baseline over the tested days, with full context (sample size, dates, the baseline figure shown alongside it). | **(8-11)** Calls roughly in line with, or modestly ahead of or behind, the baseline, reported with full context. | **(4-7)** Calls clearly lag the baseline, or the comparison is missing some context (for example sample size or the baseline figure not shown), but what is reported is honest. | **(0-3)** No results reported, or results presented without the backtest behind them. |
| Working program and code quality | 10 | **(8-10)** The program runs end to end, reasonably organized, reasonably tested. | **(6-7)** Runs with minor rough edges. | **(3-5)** Runs only partially or with real friction. | **(0-2)** Does not run. |
| Pull request discipline | 10 | **(8-10)** Branch protection in place, every merge went through a reviewed pull request, clear branch naming and commit messages. | **(6-7)** Mostly followed, a small number of exceptions. | **(3-5)** Pull requests used inconsistently, direct pushes to `main` happened. | **(0-2)** No real pull request workflow. |
| Work division evidence | 10 | **(8-10)** `ROLES.md` matches commit and pull request history, every member visibly contributed. | **(6-7)** Roles mostly match, one member's contribution is thin. | **(3-5)** Uneven contribution, one or more members barely present in history. | **(0-2)** No evidence of divided work. |
| Documentation | 5 | **(4-5)** README, strategy card, and results file are clear, accurate, and brief. | **(3)** Present and mostly accurate. | **(1-2)** Thin or out of date. | **(0)** Absent. |

## Notes

- Results (prediction quality) is about how the calls actually did, not whether the test was built honestly, that is scored separately above under Honest test. A loss, reported with full context, still earns the Good or Weak band here, not zero: the grading rewards careful, honest measurement, not a flashy number.
