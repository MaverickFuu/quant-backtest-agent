#!/usr/bin/env python3
"""Level-3 custom strategy: 'Sector Momentum with Absolute-Momentum Cash Filter'.

A repeatable RULE, not a hindsight stock list:
  * Universe   : the 12 US-sector ETFs mapped in case_06 (XLK, XLF, XLE, XLV, XLI,
                 XLP, XLY, XLU, XLB, XLC, IYC, IYR) plus SHY as the cash sleeve.
  * Signal     : trailing 12-month (252-trading-day) total return, computed from
                 prices rebuilt out of the return panel. Uses only data < t.
  * Selection  : each week, hold the Top-4 sectors by signal, equal-weighted.
  * Absolute   : a sector is eligible only if its 252-day return > 0 (time-series
    momentum  momentum); any unused weight parks in SHY.
  * Execution  : weights are shifted by the evaluator (lag = 1); weekly rebalance.

The rule is deliberately low-turnover and diversified; it is NOT tuned on the
hindsight winners (NVDA, LLY, ...). This script only *generates* the weight CSV.
Evaluation is done by `scripts/evaluate_custom_portfolio.py`, which appends the
run to logs/sandbox_trial_ledger.jsonl for honest DSR tracking.

Usage:
    python scripts/strategy_sector_momentum.py            # writes submission/*.csv
    python scripts/evaluate_custom_portfolio.py \
        --weights-csv submission/level3_sector_momentum_weights.csv --label level3_sector_mom_v1
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SANDBOX = ROOT / "data" / "market_sandbox" / "multi_asset_universe_130_returns_2018_2026.csv"
OUT = ROOT / "submission" / "level3_sector_momentum_weights.csv"

SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLP", "XLY", "XLU", "XLB", "XLC", "IYC", "IYR"]
CASH = "SHY"
LOOKBACK = 252
TOP_K = 4
REBALANCE = "W"  # weekly


def build_weights(returns: pd.DataFrame, lookback: int = LOOKBACK, top_k: int = TOP_K) -> pd.DataFrame:
    prices = (1.0 + returns).cumprod()
    p = prices[SECTORS]
    momentum = p / p.shift(lookback) - 1.0
    eligible = momentum > 0.0                      # absolute-momentum filter
    score = momentum.where(eligible)
    top = (score.rank(axis=1, ascending=False) <= top_k).astype(float).where(score.notna(), 0.0)
    w = top.div(top.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    w[CASH] = (1.0 - w.sum(axis=1)).clip(lower=0.0)  # unallocated weight -> cash
    iso = p.index.isocalendar()
    week_key = pd.Series(list(zip(iso.year, iso.week)), index=p.index)
    rebalance_mask = week_key.ne(week_key.shift(1))
    rebalance_mask.iloc[0] = True
    return w.where(rebalance_mask).ffill().fillna(0.0)


def main() -> int:
    returns = pd.read_csv(SANDBOX, index_col=0, parse_dates=True).fillna(0.0)
    weights = build_weights(returns)
    weights = weights.loc[:, (weights.abs().sum(axis=0) > 1e-9)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    weights.to_csv(OUT)
    last = weights.iloc[-1]
    last = last[last > 1e-9]
    print(f"Wrote {OUT}  ({weights.shape[0]} rows x {weights.shape[1]} tickers)")
    print(f"Rule: Top-{TOP_K} of {len(SECTORS)} sector ETFs by {LOOKBACK}d return, weekly, abs-momentum -> {CASH}")
    print(f"Snapshot @ {weights.index[-1].date()}: " + ", ".join(f"{k}={v:.0%}" for k, v in last.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
