# Sector Shield v3: full version

**Verdict: FUND.** Sharpe 1.289 · 21.75% a year · worst drop −24.45% · 9/9 checks pass.
Reproduced identically in Anthony's Icecube cube on Nov 17 (`python workflow/v3_check.py`).

## 1. The strategy
Every week, own the 4 strongest sectors, put more money in the calmer ones, and move 30% into government bonds when the market panics.

| Layer | Rule | Why | Source |
|---|---|---|---|
| 1. Pick sectors | Every 5 trading days, hold the top 4 of 12 sector ETFs by trend score | Momentum | Quantit's blind_04 / case_06 trend score |
| 2. Crash shield | Stress days: 30% SHY, sectors share 70% | Softens crashes | blind_04 used 50%; capped at 30% by our rule |
| 3. Calm sectors get more | Inside the 4, weight ∝ 1 / 3-month volatility, max 30% | One wild sector can't drive the risk | **Ours** |

Holdings now (June 30, 2026 signal): XLF 27.6% · XLV 24.4% · XLC 24.3% · XLY 23.7% · SHY 0%.

## 2. One test: no peeking at the future
- **How:** scramble all returns after 2022-07-01, rebuild, and compare holdings before that date.
- **Result:** identical, so there's no future data. With a 2-day delay the Sharpe is still 1.263.
- **AI mistake caught:** the first code let one sector reach 30.15%. It was fixed before v3 ran.

## 3. The workflow (Maverick's 8 steps)
| Step | Result |
|---|---|
| 0 Objective | ✓ fits a $2,000 low-to-medium-risk account |
| 1 Data | ✓ 13 tickers, 2,134 days, 0 missing |
| 2–3 Card + weights | ✓ locked before testing; rows sum to 1; max 30% |
| 4 Checks | N = 7 tries counted |
| 5 Scorecard | FUND |
| 6 Revisions | none needed: nothing failed |
| 7 Report | kill switch: sell to SHY at −12% from peak |

| ID | Check | Value | Bar | |
|---|---|---|---|---|
| G1 | 1-day delay | 1.289 | > 0 | ✓ |
| G2 | Sharpe 10 bps | 1.289 | > 0 | ✓ |
| G3 | DSR (N=7) | 0.9897 | ≥ 0.95 | ✓ |
| G4 | vs random p99 | 1.289 vs 0.625 | > p99 | ✓ |
| T1 | Breakeven | 111.4 bps | ≥ 30 | ✓ |
| T2 | Sharpe 20 bps | 1.161 | > 0 | ✓ |
| T3 | Worst drop | −24.45% | ≥ −25% | ✓ |
| T4 | Largest holding | 30% | ≤ 30% | ✓ |
| T5 | Days | 2,133 | ≥ 756 | ✓ |

## 4. Output (2018 – mid-2026, after costs)
| | v3 | SPY |
|---|---|---|
| Annual return (compounded) | **21.75%** | 14.55% |
| Sharpe | **1.289** | ~0.78 |
| Worst drop | −24.45% | |
| $2,000 became | **$10,581** | ~$6,300 |
| 2022 crash | −6.4% | −20% |

**Trading cost:** 10 bps per trade × 20.73 turnover/yr ≈ **2.1% a year** (about $3–4 a month on $2,000). The profit disappears only at **111.4 bps**.

**Be upfront about:** built on blind_04; sector data adjusted by Quantit; latest signal is from June 2026; worst drop is close to the −25% limit.

**Run it:** in the repo folder with the venv active, `python workflow/v3_check.py` (about 10 seconds; doesn't use a sandbox try).
