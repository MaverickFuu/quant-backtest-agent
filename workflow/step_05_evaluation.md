# Step 5: Evaluate the strategy (scorecard)

**Goal:** Decide FUND, PILOT or PASS for one strategy, using fixed numeric criteria.
**Input:** A strategy card from Step 3 (see the template at the end) plus its backtest output.
**Output:** One scorecard table and one verdict line.

## Rules for the agent

1. Every number in the scorecard must come from a script's printed output (`scripts/quantit_gate.py` or the `quantit_audit` functions). Quote the number exactly. Never estimate a number in your head.
2. Run every check, even if an earlier check already failed. The full scorecard tells Step 6 what to fix.
3. Use the criteria below exactly as written. They were set before testing. Do not change a threshold after seeing a result.
4. Set N (the number of trials) by counting every variant in `logs/strategy_trials.jsonl` for this idea, including failed ones and the teammate's own earlier tries. If unsure, use the larger N.
5. Do not run `scripts/evaluate_custom_portfolio.py`. Each run uses a sandbox try, and only the team may approve one.

## A. Official gates (course bar; all four must pass for FUND or PILOT)

| ID | Check | How to measure | Pass if |
|---|---|---|---|
| G1 | Timing (no look-ahead) | Re-run with a 1-day execution lag: the signal uses data up to day t, and the trade happens on day t+1. For filings, use only data public on that date. | Net Sharpe with the lag > 0, and no input uses future data |
| G2 | Costs | Charge 10 bps per unit of turnover | Net Sharpe at 10 bps > 0 |
| G3 | Multiple testing | `deflated_sharpe_ratio(sharpe, n_trials=N, n_obs)` | DSR ≥ 0.95 |
| G4 | Luck vs skill | Random portfolios drawn from the **same universe**, with the same number of holdings and the same rebalance schedule | Net Sharpe at 10 bps > random-portfolio p99 |
| G5 | Survivorship (single stocks only) | Universe includes delisted names (`DELIST_` tickers) for the whole test period | Net Sharpe stays > 0 with delisted names included |

G5 applies only when the strategy picks single stocks. For ETF-only strategies, mark it "n/a".

## B. Team guardrails (our own safety margins, set Nov 16 before testing)

| ID | Check | Pass if | Why we chose it |
|---|---|---|---|
| T1 | Cost safety margin | Breakeven cost ≥ 30 bps | 3× our assumed 10 bps, so real-world slippage won't kill it |
| T2 | Cost stress | Net Sharpe at 20 bps > 0 | Still works if costs double |
| T3 | Worst loss | Max drawdown no worse than -25% | A $2,000 account should not lose more than about $500 at the worst point |
| T4 | Concentration | No single holding > 30% | One bad asset can't sink the portfolio |
| T5 | Enough history | At least 3 years of daily data (756 days) | Fewer days make Sharpe and DSR unreliable |

## C. Verdict rule

| Verdict | When |
|---|---|
| **FUND** | All official gates pass and all team guardrails pass |
| **PILOT** | All official gates pass, but exactly one team guardrail fails. Invest a smaller amount and keep the kill switch |
| **PASS** | Any official gate fails, or two or more team guardrails fail |

## D. Output format

```
Strategy: <name>   Trials counted (N): <N>   Data: <start>-<end>, <n_obs> days

| ID | Check | Value | Threshold | Result | Source |
|----|-------|-------|-----------|--------|--------|
| G1 | Timing, 1-day lag | ... | > 0 | ✓ / ✗ | quantit_gate.py |
| ...                                                            |

Verdict: FUND / PILOT / PASS
Reason (one sentence): ...
Failed checks sent to Step 6: <IDs or "none">
```

## Strategy card template (teammates fill this in for each strategy)

- Name:
- Idea in one sentence (why should it make money?):
- Universe (which tickers):
- Signal (what is measured, over what look-back window):
- Rebalance frequency:
- Weighting rule and maximum weight:
- Risk rule (kill switch, cash asset):
- How many versions did you try before this one? (be honest; this is N)
- Data dates used to design it:
