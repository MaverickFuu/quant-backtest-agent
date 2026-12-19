# Team Maverick workflow: how to test your strategy

This folder is our agent workflow. Each step is one instruction file your agent follows in order.

| Step | File | Who writes it |
|---|---|---|
| 0 Objective | `step_00_objective.md` | Fixed (team) |
| 1 Data | `step_01_data.md` | Fixed (team) |
| 2-3 Strategy and portfolio | Your **strategy card** (template at the end of `step_05_evaluation.md`) | **You** |
| 4 Run checks | `step_04_run_checks.md` | Fixed (team) |
| 5 Scorecard | `step_05_evaluation.md` | Fixed (team) |
| 6 Revision loop | `step_06_revision_loop.md` | Fixed (team) |
| 7 Final report | `step_07_final_report.md` | Fixed (team) |

## Setup (once, in your own cube)

1. Copy this `workflow/` folder into `~/work/quantit-nyu-hackathon-2026/`.
2. Create an empty trial log: `touch logs/strategy_trials.jsonl`
3. Activate the environment: `source .venv/bin/activate`

## Run it

1. Start `pi` from the repo folder.
2. Open `workflow/PROMPT_FOR_AGENT.md`, replace `<YOUR NAME>`, and paste the prompt into Pi. The agent explains the workflow, helps you fill in your strategy card, waits for your approval, then runs every step.
3. Send Maverick the four files listed at the end of `PROMPT_FOR_AGENT.md`.

## Rules that matter

- **Be honest about tries.** Every version you backtest is one line in `logs/strategy_trials.jsonl`, including versions you tried before using this workflow. More tries lower the DSR.
- **Do not change the thresholds** in Step 5 to make your strategy pass.
- **Never run `scripts/evaluate_custom_portfolio.py`.** It uses one of our limited sandbox tries. The team decides on that together.
- **A PASS is a useful result.** It means the workflow caught a weak idea. Send it anyway.

## How we will compare strategies (Maverick does this)

When everyone's results are in, we put the scorecards side by side.

**Important:** picking the best of several team strategies is itself multiple testing. So for the final comparison, N = **all trials from all teammates added together**, and we recompute each strategy's DSR with that team-wide N before choosing. A strategy that only passes with its own small N does not pass.

| Strategy | Author | Own N | Net Sharpe 10 bps | DSR (team N) | Breakeven bps | Max DD | Beats p99? | Verdict |
|---|---|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... | ... | ... |

Then Step 7 picks the winner: highest DSR, and if DSRs are within 0.02, the smaller max drawdown.
