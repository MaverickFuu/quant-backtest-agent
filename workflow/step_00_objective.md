# Step 0: Investment objective

**Goal:** Fix what we are trying to achieve before any strategy is built or tested.
**Input:** This file. It stays the same for every strategy.
**Output:** A yes/no check that a proposed strategy fits the objective. A strategy that does not fit goes back to its author before any testing.

## Our investor

- **Who:** A student account of **$2,000** (the course portfolio).
- **Goal:** Grow steadily and beat simply holding cash, without large crashes.
- **Risk tolerance:** Low to medium. The worst acceptable loss from a peak is about 25% (about $500).
- **Horizon:** Months, not days. We are not day trading.

## What a strategy may use

- **Assets:** Only tickers in `data/market_sandbox/multi_asset_universe_130_returns_2018_2026.csv` (42 ETFs, 80 stocks, 8 delisted stocks).
- **Long-only** (our choice, not a course rule), weights add up to 1. Cash means holding SHY (short-term Treasuries).
- **Data honesty:** SPY, VTI, QQQ, IWM and RSP are real data. The sector ETFs were adjusted by Quantit, and single stocks, bonds and commodities are synthetic. A strategy's story must not depend on what a real company did in the news.

## Fit check (answer before Step 1)

| Question | Must be |
|---|---|
| Does it use only allowed tickers? | Yes |
| Is it long-only with weights adding up to 1? | Yes |
| Can it be written as a clear rule (signal, rebalance, weights)? | Yes |
| Does it have a one-sentence economic reason to make money? | Yes |
| Does it trade daily or more often? | No (too costly for this account) |

If any answer is wrong, send the strategy card back to its author with the reason. This does not count as a trial, because nothing was backtested.
