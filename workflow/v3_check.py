"""Sector Shield v3: full workflow check (Steps 1, 3, 4, 5) in one file. No evaluator, no ledger writes."""
import json, numpy as np, pandas as pd
from quantit_audit.backtest import run_weights_backtest, cost_sensitivity_curve, matched_null_benchmark
from quantit_audit.statistics import deflated_sharpe_ratio
R = pd.read_csv("data/market_sandbox/multi_asset_universe_130_returns_2018_2026.csv", index_col="date", parse_dates=True)
m = json.load(open("cases/case_06_clean_sector_momentum/sector_etf_mapping.json"))
w = pd.read_csv("challenges/blind_04_defensive_sector_shield/target_weights.csv", index_col=0, parse_dates=True)
w = w.rename(columns={**{k: v["etf"] for k, v in m.items()}, "SHY_CASH": "SHY"}).reindex(R.index).ffill().fillna(0.0)
U = [c for c in w.columns if c != "SHY"]
print("STEP 1 DATA: tickers exist", all(t in R.columns for t in w.columns), "| sorted, no dup dates", R.index.is_monotonic_increasing and not R.index.duplicated().any(),
      "| missing values", int(R[w.columns].isna().sum().sum()), "|", R.index[0].date(), "to", R.index[-1].date(), len(R), "days")

def cap_fill(x, cap=0.30):
    x = x / x.sum(); capped = pd.Series(False, index=x.index)
    for _ in range(20):
        over = x > cap + 1e-12
        if not over.any(): break
        ex = (x[over] - cap).sum(); x[over] = cap; capped |= over; free = ~capped
        if not free.any(): break
        x[free] += ex * x[free] / x[free].sum()
    return x

stress = w["SHY"] > 0
share = pd.Series(1.0, index=w.index); share[stress] = 0.70
vol = R[U].fillna(0.0).rolling(63, min_periods=20).std()
W = pd.DataFrame(0.0, index=w.index, columns=w.columns); W.loc[stress, "SHY"] = 0.30
base = None
for i, d in enumerate(w.index):
    if i % 5 == 0 or base is None:
        held = w.loc[d, U][w.loc[d, U] > 0].index; v = vol.loc[d, held]
        base = cap_fill((1 / v) if v.notna().all() and (v > 0).all() else pd.Series(1.0, index=held))
    W.loc[d, base.index] = (base * share.loc[d]).values
print("STEP 3 WEIGHTS: rows sum", round(W.sum(axis=1).min(), 6), "-", round(W.sum(axis=1).max(), 6), "| max weight", round(W.max().max(), 6))

N = 7
r10 = run_weights_backtest(W, R, cost_bps=10, lag=1).summary_dict()
r20 = run_weights_backtest(W, R, cost_bps=20, lag=1).summary_dict()
curve = cost_sensitivity_curve(W, R, lag=1)
null = matched_null_benchmark(R[U], n_held=4, rebalance_every_n_days=5, cost_bps=10)
dsr = deflated_sharpe_ratio(r10["sharpe"], n_trials=N, n_obs=r10["n_obs"], skew=r10["skew"])
chk = run_weights_backtest(W.loc["2024-01-02":], R.loc["2024-01-02":], cost_bps=10, lag=1).summary_dict()
daily = run_weights_backtest(W, R, cost_bps=10, lag=1).daily_returns
print("STEP 4 NUMBERS:", json.dumps({"sharpe_10": r10["sharpe"], "sharpe_20": r20["sharpe"], "ann_return": r10["ann_return"],
      "compound_return": round(float((1 + daily).prod() ** (252 / len(daily)) - 1), 4), "max_dd": r10["max_drawdown"],
      "turnover": r10["ann_turnover"], "breakeven_bps": r10["breakeven_bps"], "null_p95": null["null_sharpe_p95"], "null_p99": null["null_sharpe_p99"],
      "dsr_N7": round(dsr, 4), "sharpe_2024_2026": chk["sharpe"], "cost_curve": dict(zip(curve.cost_bps, curve.sharpe))}))

rows = [("G1", "Timing, 1-day lag", r10["sharpe"], "> 0", r10["sharpe"] > 0), ("G2", "Net Sharpe 10 bps", r10["sharpe"], "> 0", r10["sharpe"] > 0),
        ("G3", "DSR at N=7", round(dsr, 4), ">= 0.95", dsr >= 0.95), ("G4", "Sharpe vs random p99", f'{r10["sharpe"]} vs {null["null_sharpe_p99"]}', "> p99", r10["sharpe"] > null["null_sharpe_p99"]),
        ("T1", "Breakeven cost bps", r10["breakeven_bps"], ">= 30", r10["breakeven_bps"] >= 30), ("T2", "Net Sharpe 20 bps", r20["sharpe"], "> 0", r20["sharpe"] > 0),
        ("T3", "Max drawdown", r10["max_drawdown"], ">= -0.25", r10["max_drawdown"] >= -0.25), ("T4", "Largest holding", round(W.max().max(), 4), "<= 0.30", W.max().max() <= 0.30 + 1e-9),
        ("T5", "Days of data", r10["n_obs"], ">= 756", r10["n_obs"] >= 756)]
print("STEP 5 SCORECARD (G5 n/a, ETFs only)")
for r in rows: print(f"  {r[0]} {r[1]:<22} {str(r[2]):<16} {r[3]:<9} {'PASS' if r[4] else 'FAIL'}")
g = all(r[4] for r in rows[:4]); t = sum(not r[4] for r in rows[4:])
print("VERDICT:", "FUND" if g and t == 0 else ("PILOT" if g and t == 1 else "PASS"), "| latest weights:", {k: round(v, 4) for k, v in W.iloc[-1].items() if v > 0})
