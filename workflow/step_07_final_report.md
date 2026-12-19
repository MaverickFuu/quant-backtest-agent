# Step 7: Final report and portfolio

**Goal:** Turn the winning strategy into a portfolio we can submit, and explain the decision honestly.
**Input:** Every scorecard from Step 5 and every exit record from Step 6.
**Output:** `submission/portfolio_submission.json` and a one-page report.

## Rules for the agent

1. Only a strategy with verdict FUND or PILOT can become the portfolio. If none qualifies, say so. Holding SHY (cash) is an acceptable answer.
2. If more than one strategy qualifies, pick the one with the higher DSR. If DSRs are close (within 0.02), pick the one with the smaller max drawdown, because our investor fears large losses.
3. Every number comes from the Step 5 scorecard. Do not add new numbers here.
4. Run `python scripts/validate_submission.py` and fix any error before calling the report done.

## The portfolio file

`submission/portfolio_submission.json` holds the latest target weights from the chosen strategy (tickers from the 130-asset file, adding up to 1), the kill switch (sell into SHY if the portfolio falls 12% from its peak), and a short, honest thesis.

## One-page report (in this order)

1. **Decision:** the strategy name and FUND or PILOT, in one line.
2. **Holdings:** tickers and weights.
3. **Why it should work:** one or two sentences of economic reason.
4. **Scorecard:** the Step 5 table (G1-G5, T1-T5), with values and ✓/✗.
5. **Risks and limits:** what could go wrong. Always include: the data is partly synthetic or adjusted; the signal date of the latest holdings; and that a backtest is not a promise.
6. **Kill switch and review:** sell into SHY at -12% from peak; re-check the strategy if its live Sharpe stays below 0 for 3 months.
7. **What we rejected:** every other strategy tested, with its verdict and the one check that failed it. This shows the workflow working, not just the winner.
8. **Trials:** the total N used and where it is logged.
