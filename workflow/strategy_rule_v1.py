"""rule-v1: quarterly long-term-reversal stock pick with a distress screen.

Team Maverick workflow, Steps 2-4. Run from the repo root:
    python workflow/strategy_rule_v1.py
Never calls scripts/evaluate_custom_portfolio.py and never touches logs/sandbox_trial_ledger.jsonl.

Change agreed before testing (Nov 16): every weight cap is 0.30 (was 0.40) to meet team guardrail T4.
Because of that cap, at least 3 qualifiers are needed for weights to add up to 1 (was 2).
"""
import json
import os
import sys
from datetime import date

import numpy as np
import pandas as pd

from quantit_audit.backtest import run_weights_backtest, cost_sensitivity_curve, matched_null_benchmark
from quantit_audit.statistics import deflated_sharpe_ratio

LABEL = "rule-v1"
START, END = "2021-01-04", "2026-04-01"
CHECK_START = "2024-01-02"
TOP_N, PER_GROUP, BASE_W, CAP, MIN_Q = 10, 3, 0.10, 0.30, 3
LOOK, YEAR, QTR = 756, 252, 63
CASH = "SHY"

R_ALL = pd.read_csv("data/market_sandbox/multi_asset_universe_130_returns_2018_2026.csv",
                    index_col="date", parse_dates=True).sort_index()
STOCKS = [c for c in pd.read_csv("data/market_sandbox/us_equity_daily_returns_2018_2026.csv", nrows=0).columns
          if c != "date"]
META = {m["ticker"]: m for m in json.load(open("data/market_sandbox/sandbox_universe_metadata.json"))["constituents"]}


def group_of(t):
    return t if t.startswith("DELIST_") else META[t]["category_or_sector"]


def peer_sector(t):
    return None if t.startswith("DELIST_") else META[t]["category_or_sector"]


def rebalance_dates(idx):
    d = idx[(idx >= START) & (idx <= END)]
    q = pd.Series(d, index=d).groupby([d.year, d.quarter]).first()
    return list(q.values)


def pick(R, i, stocks):
    """Target weights for rebalance day index i, using only rows before i."""
    if i < LOOK:
        raise RuntimeError(f"not enough history before {R.index[i].date()}")
    h = R[stocks].iloc[i - LOOK:i]
    last = R[stocks].iloc[i - 1]
    elig = [s for s in stocks if pd.notna(last[s]) and h[s].notna().mean() >= 0.90]
    if not elig:
        raise RuntimeError("no eligible stocks")
    he = h[elig].fillna(0.0)
    r63 = (1 + he.iloc[-QTR:]).prod() - 1
    w252 = (1 + he.iloc[-YEAR:]).cumprod()
    dd = w252.iloc[-1] / w252.max() - 1
    vol = he.iloc[-QTR:].std()
    vcut = vol.quantile(0.90)
    passed = [s for s in elig if r63[s] > 0 and dd[s] >= -0.50 and vol[s] <= vcut]

    perf = (1 + he.iloc[:LOOK - YEAR]).prod() - 1          # return from 756 to 252 days before t
    G = {}
    for s in elig:
        sec = peer_sector(s)
        peers = [p for p in elig if p != s and (sec is None or peer_sector(p) == sec)]
        if not peers:                                        # sector has no other eligible stock: use market
            peers = [p for p in elig if p != s]
        G[s] = perf[s] - perf[peers].mean()

    chosen, count = [], {}
    for s in sorted(passed, key=lambda x: (G[x], x)):
        g = group_of(s)
        if count.get(g, 0) < PER_GROUP:
            chosen.append(s)
            count[g] = count.get(g, 0) + 1
        if len(chosen) == TOP_N:
            break
    n = len(chosen)
    if n < MIN_Q:
        raise RuntimeError(f"only {n} qualifiers on {R.index[i].date()}")
    w = {s: BASE_W for s in chosen}
    left = 1 - BASE_W * n
    if left > 1e-12:
        if left <= CAP + 1e-12:
            w[CASH] = left
        else:
            w[CASH] = CAP
            each = (1 - CAP) / n
            w = {s: each for s in chosen} | {CASH: CAP}
    return w, {"eligible": len(elig), "passed_screen": len(passed), "chosen": n}


def build_weights(R, stocks):
    dates = rebalance_dates(R.index)
    rows, info = {}, []
    for d in dates:
        i = R.index.get_loc(d)
        w, inf = pick(R, i, stocks)
        rows[d] = w
        info.append({"date": str(pd.Timestamp(d).date()), **inf, "holdings": w})
    W = pd.DataFrame(rows).T.reindex(columns=R.columns).fillna(0.0)
    W = W.reindex(R.index).ffill().loc[START:].fillna(0.0)
    return W, info


def ew_benchmark(R, stocks):
    rows = {}
    for d in rebalance_dates(R.index):
        i = R.index.get_loc(d)
        h = R[stocks].iloc[i - LOOK:i]
        last = R[stocks].iloc[i - 1]
        elig = [s for s in stocks if pd.notna(last[s]) and h[s].notna().mean() >= 0.90]
        rows[d] = {s: 1 / len(elig) for s in elig}
    W = pd.DataFrame(rows).T.reindex(columns=R.columns).fillna(0.0)
    return W.reindex(R.index).ffill().loc[START:].fillna(0.0)


def delist_stress(R):
    S = R.copy()
    for t in [c for c in S.columns if c.startswith("DELIST_")]:
        lv = S[t].last_valid_index()
        if lv is not None:
            j = S.index.get_loc(lv)
            if j + 1 < len(S):
                S.iloc[j + 1, S.columns.get_loc(t)] = -0.55
    return S


def bt(W, R, bps):
    r = R.loc[W.index].fillna(0.0)
    return run_weights_backtest(W, r, cost_bps=bps, lag=1).summary_dict()


def log_trial(line):
    with open("logs/strategy_trials.jsonl", "a") as f:
        f.write(json.dumps(line) + "\n")


def main():
    n_prior = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    base = {"id": "rule_v1", "date": str(date.today()), "author": "teammate", "strategy": LABEL}
    log_trial(base | {"change": "initial (weight cap 0.30 agreed before testing)",
                      "reason": "first run", "status": "started"})

    # Step 1 data checks
    idx = R_ALL.index
    data = {
        "D1_tickers_exist": all(s in R_ALL.columns for s in STOCKS + [CASH]),
        "D2_sorted_unique_dates": bool(idx.is_monotonic_increasing and idx.is_unique),
        "D3_missing_share_stocks": round(float(R_ALL[STOCKS].isna().mean().mean()), 4),
        "D4_delisted_in_pool": sum(s.startswith("DELIST_") for s in STOCKS),
        "D5_signal_uses_rows_before_t": True,
        "dates": f"{idx[0].date()} to {idx[-1].date()}",
    }

    W, info = build_weights(R_ALL, STOCKS)
    assert np.allclose(W.sum(axis=1), 1.0), "weights do not add up to 1"

    r10, r20 = bt(W, R_ALL, 10), bt(W, R_ALL, 20)
    curve = cost_sensitivity_curve(W, R_ALL.loc[W.index].fillna(0.0), lag=1)
    pool = STOCKS + [CASH]
    null = matched_null_benchmark(R_ALL.loc[W.index, pool].fillna(0.0), n_held=TOP_N,
                                  rebalance_every_n_days=QTR, cost_bps=10)
    N = 1 + n_prior
    dsr = {n: float(deflated_sharpe_ratio(r10["sharpe"], n_trials=n, n_obs=r10["n_obs"], skew=r10["skew"]))
           for n in sorted({N, 5, 10, 20, 50})}
    chk = bt(W.loc[CHECK_START:], R_ALL, 10)

    survivors = [s for s in STOCKS if not s.startswith("DELIST_")]
    Ws, _ = build_weights(R_ALL, survivors)
    surv = bt(Ws, R_ALL, 10)
    stress = bt(W, delist_stress(R_ALL), 10)
    delist_held = sorted({t for h in info for t in h["holdings"] if t.startswith("DELIST_")})

    spy = bt(pd.DataFrame({c: (1.0 if c == "SPY" else 0.0) for c in R_ALL.columns}, index=W.index), R_ALL, 10)
    ew = bt(ew_benchmark(R_ALL, STOCKS), R_ALL, 10)

    out = {
        "label": LABEL, "period": f"{W.index[0].date()} to {W.index[-1].date()}",
        "step1_data": data,
        "net_10bps": r10, "net_20bps": r20,
        "cost_curve": curve.reset_index().to_dict(orient="records"),
        "null": null, "N_used": N, "dsr_by_N": dsr,
        "check_period_2024_on_10bps": chk,
        "max_single_weight": float(W.max().max()),
        "max_stock_weight": float(W.drop(columns=[CASH]).max().max()),
        "max_cash_weight": float(W[CASH].max()),
        "diag_survivors_only_10bps": surv,
        "diag_delist_stress_10bps": stress,
        "delisted_names_ever_held": delist_held,
        "bench_spy_10bps": spy, "bench_equal_weight_eligible_10bps": ew,
        "rebalances": info,
    }
    os.makedirs("results", exist_ok=True)
    json.dump(out, open(f"results/{LABEL}.json", "w"), indent=2, default=str)
    log_trial(base | {"change": "initial", "reason": "first run", "status": "done",
                      "net_sharpe_10bps": r10["sharpe"]})

    f = lambda x: f"{x:.4f}" if isinstance(x, float) else str(x)
    print("STEP1", data)
    print("PERIOD", out["period"], "| rebalances", len(info), "| N", N)
    for k in ["sharpe", "ann_return", "ann_vol", "max_drawdown", "ann_turnover", "breakeven_bps", "n_obs"]:
        print(f"{k:14s} 10bps={f(r10[k])}  20bps={f(r20[k])}")
    print("NULL p95", f(null["null_sharpe_p95"]), "p99", f(null["null_sharpe_p99"]))
    print("DSR by N", {k: round(v, 4) for k, v in dsr.items()})
    print("CHECK 2024+ sharpe", f(chk["sharpe"]))
    print("MAX weight", f(out["max_single_weight"]), "stock", f(out["max_stock_weight"]), "cash", f(out["max_cash_weight"]))
    print("SURVIVORS-ONLY sharpe", f(surv["sharpe"]), "| DELIST STRESS sharpe", f(stress["sharpe"]),
          "| delisted ever held", delist_held)
    print("BENCH SPY sharpe", f(spy["sharpe"]), "ret", f(spy["ann_return"]),
          "| EW sharpe", f(ew["sharpe"]), "ret", f(ew["ann_return"]))
    print("CHOSEN per rebalance", [h["chosen"] for h in info])
    print("SAVED", f"results/{LABEL}.json")


if __name__ == "__main__":
    main()
