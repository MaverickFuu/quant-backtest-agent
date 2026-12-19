# Step 4: Run the checks (compute the numbers)

**Goal:** Produce every number Step 5 needs, using code only.
**Input:** The strategy's daily target weights from Step 3, and the trial count from `logs/strategy_trials.jsonl`.
**Output:** The raw numbers for the scorecard. **Step 4 only measures. Step 5 decides pass or fail.**

## Rules for the agent

1. Use the course library `quantit_audit` for every number. Do not compute Sharpe, DSR or drawdown in your head.
2. Before running, append one line to `logs/strategy_trials.jsonl` for this version (id, date, author, what changed). Never edit or delete old lines.
3. N = the number of lines in `logs/strategy_trials.jsonl` for this idea, plus any versions the author tried before sending it. When unsure, use the larger N.
4. Do not run `scripts/evaluate_custom_portfolio.py`. That is the course sandbox, and each run uses a try. Only the team may approve one.

## Input format

`weights`: a table with one row per trading day and one column per ticker, where each row adds up to 1. The weight on day t may only use data up to day t; the library trades it on day t+1 (`lag=1`).

## What to run

```python
import pandas as pd
from quantit_audit.backtest import run_weights_backtest, cost_sensitivity_curve, matched_null_benchmark
from quantit_audit.statistics import deflated_sharpe_ratio

returns = pd.read_csv("data/market_sandbox/multi_asset_universe_130_returns_2018_2026.csv",
                      index_col="date", parse_dates=True)
# weights = <built by the strategy in Step 3>, same dates as returns

r10 = run_weights_backtest(weights, returns, cost_bps=10, lag=1).summary_dict()   # G1, G2, T1, T3
r20 = run_weights_backtest(weights, returns, cost_bps=20, lag=1).summary_dict()   # T2
curve = cost_sensitivity_curve(weights, returns, lag=1)                            # shows the cost cliff
null = matched_null_benchmark(returns[universe], n_held=K, rebalance_every_n_days=R, cost_bps=10)  # G4
dsr = deflated_sharpe_ratio(r10["sharpe"], n_trials=N, n_obs=r10["n_obs"], skew=r10["skew"])        # G3
```

- `universe` = the same pool of tickers the strategy picks from (not all 130 assets).
- `K` = how many assets the strategy holds; `R` = how often it rebalances, in trading days.
- Also run the same backtest on **2024-01-02 to 2026-06-30 only** and report that Sharpe as extra information.

## Numbers to hand to Step 5

| For check | Number | Field |
|---|---|---|
| G1, G2 | Net Sharpe at 10 bps, 1-day lag | `r10["sharpe"]` |
| G3 | DSR at N trials | `dsr` |
| G4 | Random-portfolio p99 | `null["null_sharpe_p99"]` |
| G5 | Net Sharpe with `DELIST_` stocks kept in (stock strategies only) | `r10["sharpe"]` |
| T1 | Breakeven cost | `r10["breakeven_bps"]` |
| T2 | Net Sharpe at 20 bps | `r20["sharpe"]` |
| T3 | Max drawdown | `r10["max_drawdown"]` |
| T4 | Largest single weight | `weights.max().max()` |
| T5 | Days of data | `r10["n_obs"]` |
| info | Annual return, volatility, turnover, check-period Sharpe | `r10` fields |

Copy each number exactly as printed. If a run errors, report the error; never guess the number.
