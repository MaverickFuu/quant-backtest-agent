# Step 6: Revision loop (what to do when a check fails)

**Goal:** Turn a failed scorecard into one specific fix, or stop and say PASS.
**Input:** The Step 5 scorecard and its list of failed check IDs.
**Output:** Either (a) one revised strategy card sent back to the right step, or (b) a final PASS with a short record of what was tried.

## 1. Diagnose: which failure goes back to which step

| Failed check | Likely cause | Go back to | Allowed fix |
|---|---|---|---|
| G1 Timing | Signal used data not yet available | Step 1 (data) | Lag the input data, or use filing dates. Re-run everything |
| G2 Costs or T1/T2 | Trades too often | Step 3 (portfolio) | Rebalance less often, or smooth the signal |
| G3 DSR | Too many tries for this Sharpe | **Stop** | None. More tries only lower DSR. Final verdict: PASS |
| G4 Random portfolios | The idea has no real edge | Step 2 (candidates) or Step 0 | New idea only, with an economic reason. This counts as a new trial |
| G5 Survivorship | Results depended on dropping failed companies | Step 1 (data) | Add delisted names back. Re-run everything |
| T3 Drawdown | Too much crash risk | Step 3 (portfolio) | Add or tighten the cash shield or kill switch |
| T4 Concentration | One holding too large | Step 3 (portfolio) | Cap weights at 30% |
| T5 History | Not enough data | Step 1 (data) | Use a longer window, or PASS if none exists |

If two or more checks fail, fix the official gate (G) first.

## 2. Loop rules

1. **One change per revision.** Change one thing, and write down why before re-running.
2. **Every re-run is a trial.** Append it to `logs/strategy_trials.jsonl` (id, date, what changed, why, net Sharpe). Never edit or delete old lines. Step 5 uses this count as N.
3. **At most 3 revisions per idea.** If it still fails after revision 3, the final verdict is PASS.
4. **The fix needs an economic reason**, not "this number worked better". Trying many look-back windows to find the best one is overfitting.
5. **Never change a Step 5 threshold** to make a strategy pass.
6. **A DSR failure ends the loop.** Do not try to repair it.

## 3. When the mistake is ours, not the strategy's

Sometimes the check itself is wrong, for example when the agent compared against random portfolios from the wrong universe (our Nov 10 mistake), or when a tool rule broke the official bar (our `decide()` PILOT rule, fixed Nov 16).

- Fix the check, then re-run **every** strategy through it, not just the one you care about.
- Log it in TEST_LOG.md as a tool fix. It does not count as a strategy trial.
- If the agent's statement and the script's printed number disagree, the script wins. Re-run before writing anything.

## 4. Exit record

```
Strategy: <name>
Revisions used: <0-3>   Trials counted (N): <N>
Path: v1 failed <check ID> (<value>) -> <one change> -> v2 <result> ...
Final verdict: FUND / PILOT / PASS
```

A PASS here is a success for the workflow, because it stopped us from funding a mirage.
