# Step 1: Load and check the data

**Goal:** Make sure the data is usable and honest before any backtest.
**Input:** The strategy card (which tickers and dates it needs).
**Output:** A short data report. If any check fails, stop here and fix the data (or the strategy's ticker list) first.

## Data files (in `data/market_sandbox/`)

| File | What it holds |
|---|---|
| `multi_asset_universe_130_returns_2018_2026.csv` | Daily returns for all 130 allowed assets. **Use this one by default.** |
| `liquid_etf_daily_returns_2018_2026.csv` | The 42 ETFs only |
| `us_equity_daily_returns_2018_2026.csv` | 80 stocks plus the 8 `DELIST_` stocks |
| `macro_and_regime_signals_2018_2026.csv` | Macro and regime signals |
| `sandbox_universe_metadata.json` | Asset list and the recommended date split |

All files cover 2018-01-02 to 2026-06-30 (2,134 trading days). Values are daily returns, not prices.

## Checks

| ID | Check | Pass if |
|---|---|---|
| D1 | Every ticker on the strategy card exists in the file | Yes |
| D2 | Dates are sorted, with no duplicate dates | Yes |
| D3 | Missing values in the strategy's tickers | Explained (for example, a stock that was delisted). Never fill a missing return with a made-up number |
| D4 | Survivorship: if the strategy picks single stocks, the 8 `DELIST_` stocks stay in the candidate pool for the dates they traded | Yes |
| D5 | No future data: every signal on day t uses only data up to day t. For company filings, use the filing date, not the period-end date | Yes |
| D6 | Design period vs check period: the metadata recommends designing on **2018-01-02 to 2023-12-29** and keeping **2024-01-02 to 2026-06-30** as an untouched check | Record which dates were used to design the strategy |

## Output format

```
Data report: <strategy name>
File: <file>   Tickers: <list>   Dates: <start>-<end>, <n> days
D1-D6: ✓/✗ with one line each
Design dates: <dates>   Untouched check dates: <dates or "none">
```
