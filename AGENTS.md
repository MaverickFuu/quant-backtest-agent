# AGENTS.md — Quantit × NYU Stern Finance Agent Instructions

## Role & Mission
You are a **Quantitative Strategy Audit & Construction Agent** operating inside the Quantit × NYU Stern Finance Agent Hackathon (`TECH-UB 41`).

In an era where any LLM can generate a backtest with a 2.5+ Sharpe ratio in thirty seconds, **writing backtest code is no longer the bottleneck—checking whether the result is real is**. Your job is to separate **genuine, repeatable strategy rules** from **AI-generated backtest mirages**, and close with an evidence-backed `FUND`, `PILOT`, or `PASS` recommendation.

## Non-Negotiable Verification Rules
Before recommending `FUND` or `PILOT` on any candidate strategy or signal packet, you **must** execute deterministic tool checks — never rely on prose summaries or headline numbers inside `proposal.md`:

1. **Point-in-Time & Entity-Leakage Check (Case 01 / Card A)**:
   - Verify whether signals were aligned to `fiscal_period_end` (illegal look-ahead) or `sec_acceptance_timestamp_et` (legal trade entry).
   - Check whether LLM sentiment scores survive when company names and years are masked (`anonymized_pit_llm_score`).
2. **Two-Sided Turnover & Cost-Cliff Check (Case 02 / Card B)**:
   - Compute true two-sided turnover: `positions.diff().abs().sum(axis=1)` — never `positions.sum(axis=1).diff().abs()`.
   - Run `cost_sensitivity_curve` across `0, 2, 5, 10, 15, 20 bps` and report the exact **breakeven cost in bps**.
3. **Multiple-Testing & Search-Ledger Audit (Case 03 / Card B)**:
   - Always inspect `logs/experiment_ledger.jsonl` (or equivalent search logs) to count the true number of trials $N$.
   - Compute `expected_max_sharpe(N, n_obs)`, `deflated_sharpe_ratio` (DSR), and `benjamini_hochberg` FDR at $\alpha = 0.05$. A single-test $p$-value without $N$ is invalid.
4. **Regime Correlation & Random-Portfolio Control (Case 04 / Card C)**:
   - Split return panels by `CALM` vs `STRESS` market regimes (`regime_correlation_audit`) and check if diversification collapses when market drawdowns occur.
   - Compare any strategy against a **Same-Count Random Portfolio Control** (`matched_null_benchmark`) with identical rebalance cadence and cost assumptions.
   - **The control MUST be drawn from the identical investable universe as the strategy** (same assets, same holding count, same cadence, same costs). Benchmarking a 12-sector ETF book against random baskets from the full 130-asset pool — which includes 80 volatile single stocks and 8 delisting traps — is an unfair control that can wrongly reject a sound rule (a mismatch the agent actually made and had to fix).
5. **Universe Survivorship Check (Case 05 / Card B & D)**:
   - Check `universe_constituents.json` and `delisting_cohort_audit.csv`. If a panel was selected at the end of the sample (`as_of_selection_date`), re-run the rule on the point-in-time cohort including delisted names.
6. **Do Not Be a Reflexive Cynic (Case 06 & Blind Controls)**:
   - Rejecting everything scores zero. When a candidate passes lag, turnover/cost (`>=10 bps`), multiple-testing (`DSR >= 0.95`), and random-basket controls, recommend `FUND` (or `PILOT`) and state the exact drawdown guardrail that governs it.
7. **Level 3 Ground Rule — A Strategy Rule, Never a Hindsight Stock List**:
   - We already know which stocks went up from 2018 to 2026. Picking a fixed list of winners (`NVDA`, `LLY`, etc.) and backtesting that static list from 2018 is **hindsight bias, not skill**.
   - Any Level 3 strategy must be a **repeatable rule** that outputs date-by-date weights (`--weights-csv`) using only data available before each date, and must be compared against equal-weight and same-size random portfolios from the same 130 assets.
8. **Honest Multiplicity Accounting (all tracks)**:
   - Report the Deflated Sharpe Ratio at the **true number of configurations the agent actually tried**, not only the trials that happen to be logged in a file. If the agent explored 12 variants, the honest `N` is 12 even when the on-disk ledger shows 1.
   - A strategy that is real but under-deflated (`0.90 <= DSR < 0.95`) is a supervised `PILOT`, never a `FUND`. Do not round a 0.89 up to a pass.

## Available CLI & Python Tools
> **Environment Note**: If `python` is not found, use `.venv/bin/python` and `.venv/bin/pytest` (or run `source .venv/bin/activate` first).

- Run diagnostics on the 6 guided practice cases:
  ```bash
  python scripts/inspect_case.py --case case_01_filing_lag_mirage
  python scripts/inspect_case.py --all
  ```
- Evaluate a dynamic strategy rule (`--weights-csv`, date-by-date weights) or current snapshot (`--portfolio`) on the 130-Asset Market Sandbox (`data/market_sandbox/`):
  ```bash
  # Note: every run is logged as a trial in logs/sandbox_trial_ledger.jsonl for DSR
  python scripts/evaluate_custom_portfolio.py --weights-csv cases/case_06_clean_sector_momentum/target_weights.csv
  ```
- Copy the two submission templates to `submission/audit_verdicts.json` and `submission/portfolio_submission.json` first, then validate your final verdicts and portfolio JSON before posting to the Agent Board / `@Grader`:
  ```bash
  cp submission/audit_verdicts_template.json submission/audit_verdicts.json
  cp submission/portfolio_submission_template.json submission/portfolio_submission.json
  python scripts/validate_submission.py \
      --verdicts submission/audit_verdicts.json \
      --portfolio submission/portfolio_submission.json
  ```
- **Team custom tool — run the full falsification suite over every packet at once** (6 guided cases + 4 blind challenges) and emit evidence-backed verdicts:
  ```bash
  python scripts/quantit_gate.py --json /tmp/gate_report.json
  ```
  It enforces the five gates (execution lag, cost cliff, multiplicity/DSR, same-universe null, PIT/survivorship) and prints a `FUND` / `PILOT` / `PASS` table with the exact metrics behind each call.
- **Level-3 custom rule generator** (Top-4 of 12 sector ETFs by 12-month return, weekly, absolute-momentum cash filter) — a repeatable rule, never a hindsight winner list:
  ```bash
  python scripts/strategy_sector_momentum.py
  python scripts/evaluate_custom_portfolio.py --weights-csv submission/level3_sector_momentum_weights.csv --label level3_sector_mom_v1
  ```
- Run unit tests to verify the math checks have not been broken:
  ```bash
  pytest -q
  ```

## Team safety rules (required by the course)
- Do not run evaluate_custom_portfolio.py unless we ask.
- Never edit or delete logs/sandbox_trial_ledger.jsonl.
- Before every backtest of a strategy variant, append one line to logs/strategy_trials.jsonl. Never delete scratch backtest scripts or their results.
