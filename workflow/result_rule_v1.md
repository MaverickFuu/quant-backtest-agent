# Result: rule-v1 (long-term reversal + distress screen, 10 stocks, quarterly)

Run Nov 16, 2026 with `python workflow/strategy_rule_v1.py`. Raw output: `results/rule-v1.json`. No sandbox try used.
Change agreed before testing: weight caps 0.30 instead of 0.40 (it never mattered: all 22 rebalances found 10 stocks, so SHY was never held).

## Step 1: Data report
File: multi_asset_universe_130 (stocks from us_equity file, 88 incl. 8 DELIST_). Dates 2018-01-02 to 2026-06-30; strategy period 2021-01-04 to 2026-06-30, 1,377 days, 22 rebalances.
D1 ✓ tickers exist · D2 ✓ dates sorted and unique · D3 3.96% missing in stocks (pre-listing / post-delisting; never filled with made-up returns, held dead stocks earn 0) · D4 ✓ 8 DELIST_ stocks in pool · D5 ✓ signals use rows before t only · D6 the rule was designed on the full 2018-2026 history (no untouched period); 2024+ reported below as information.

## Step 5: Scorecard (N = 1; author's earlier versions not yet reported)

| ID | Check | Value | Threshold | Result |
|---|---|---|---|---|
| G1 | Timing, 1-day lag, net Sharpe | 0.234 | > 0 | ✓ |
| G2 | Net Sharpe at 10 bps | 0.234 | > 0 | ✓ |
| G3 | DSR (N=1) | 0.708 | ≥ 0.95 | ✗ |
| G4 | Beats random 10-stock baskets p99 | 0.234 vs 1.144 (p95 1.007) | > p99 | ✗ |
| G5 | Survivorship: Sharpe with DELIST_ kept | 0.234 (survivors-only 0.218; -55% delist stress 0.234) | > 0 | ✓ |
| T1 | Breakeven cost | 91.6 bps | ≥ 30 | ✓ |
| T2 | Net Sharpe at 20 bps | 0.205 | > 0 | ✓ |
| T3 | Max drawdown | -27.7% | ≥ -25% | ✗ |
| T4 | Largest single weight | 0.10 | ≤ 0.30 | ✓ |
| T5 | Days of data | 1,377 | ≥ 756 | ✓ |

Extra information: annual return 4.2%, volatility 18.0%, turnover 5.2x/yr. 2024+ Sharpe 0.039.
Author's benchmark gate: buy-and-hold SPY Sharpe 0.852 (14.9%/yr); equal weight of eligible stocks Sharpe 0.757 (12.1%/yr). The strategy beats neither.
DSR at larger N: 5 → 0.259, 10 → 0.152.

**Verdict: PASS.** It survives costs and survivorship, but its Sharpe of 0.23 is far below what random 10-stock baskets earn (p99 1.14), and below simply holding all eligible stocks equally (0.76).

## Step 6: Exit record
Failed: G3, G4 (official), T3 (team). A DSR failure ends the loop, and a G4 failure means the selection rule adds no edge: the picks did worse than random picks from the same pool. No revision is allowed for this idea. Next step is a new idea (back to Step 0/2), which counts as a new trial.
Path: v1 failed G3 (0.708), G4 (0.234 vs 1.144) → stop. Revisions used: 0. Trials counted: 1.

## Caveats
Single-stock returns in this repo are synthetic, so this result says the rule fails on this data, not that long-term reversal never works. Held delisted names (DELIST_06, DELIST_08) were not held on their delisting day, so the -55% stress had no effect.
