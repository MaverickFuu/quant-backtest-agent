# rule-v1 strategy card (from teammate, as received Nov 16)

Agreed change before testing: all weight caps 0.30 instead of 0.40 (team guardrail T4).

### The strategy (label: rule-v1, file: my_weights.csv)
On each rebalance date t (first trading day of each quarter, 2021-01-04 to 2026-04-01), using only returns before t:

1. Eligible universe: every stock still trading on the day before t, with at least 90% non-missing returns over the last 756 trading days. DELIST_ stocks are included whenever they meet this.

2. Distress screen: remove any stock where ANY of these is true:
   - return over the last 63 trading days ≤ 0
   - fell more than 50% from its highest compounded close over the last 252 trading days
   - 63-day volatility above the 90th percentile of eligible stocks
   (Definitions follow Campbell, Hilscher & Szilagyi 2008 and Shumway 2001.)

3. Value score: G = stock's cumulative return from 756 to 252 trading days before t, minus the average of the same measure across its peers (its sector; whole market for DELIST_ stocks), excluding itself. Lower G = cheaper vs. comps.

4. Selection: from stocks that passed the screen, hold the 10 lowest-G at 0.10 each, max 3 per sector (each DELIST_ stock is its own group). Ties broken alphabetically.

5. If fewer than 10 qualify: each qualifier gets 0.10 and the leftover goes to SHY (max 0.40). If the leftover would exceed 0.40, SHY gets 0.40 and the rest is split equally among qualifiers (max 0.40 each). Fewer than 2 qualifiers → stop with an error.

### Testing rules
- ONE evaluator run: label rule-v1, output saved to results/rule-v1.json.
- Never change the rule after seeing results. Bug fixes are allowed; logic changes become a new, counted version.
- Report results from 2021-01-04 onward.
- Diagnostics (not candidates, not run through the evaluator): (a) survivors-only version with DELIST_ stocks removed; (b) delisting stress test: −55% return the day after the last trading day for any DELIST_ stock held then (Shumway & Warther 1999).

### Gates (one fail → PASS)
1. Honesty: no future data; DELIST_ names in the universe while trading.
2. Costs: breakeven < 10 bps → FAIL; 10–15 bps → at most PILOT; ≥ 15 bps → pass.
3. Luck: DSR ≥ 0.95.
4. Random: Sharpe > null_sharpe_p95.
5. Benchmarks: beats buy-and-hold SPY and equal weight of eligible stocks after 10 bps (beats only one → at most PILOT).
All pass → FUND or PILOT, kill switch −0.10 → move everything to SHY.



