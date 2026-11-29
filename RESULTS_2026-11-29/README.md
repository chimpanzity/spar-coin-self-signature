# Results, 2026-11-29

**Track 1, experiment 41: six-call association smoke test** ([exp41/](exp41/)). Two river/ocean association calls per checkpoint (Qwen3-32B,
Mistral Small 3.2, Llama 3.1 8B) with a format-only constraint. All six outputs are valid. Qwen is stable across offered order; Llama
largely follows the first-offered label; the constraint mainly blocked cue-word echoes and miscounts. $1.64.

| What | Where |
|---|---|
| Report | [exp41/REPORT.md](exp41/REPORT.md) |
| Table (cue × output, constraint mass) | [exp41/table.md](exp41/table.md), [exp41/summary.json](exp41/summary.json), [exp41/CHECKS.md](exp41/CHECKS.md) |
| Protocol, prompts, raw data (not copied) | [../track1_self_prediction/41_2026-11-29_association_smoke_test/](../track1_self_prediction/41_2026-11-29_association_smoke_test/) |

**Track 1, experiment 42: three-grid dice × coin SAME/DIFFERENT pilot** ([exp42/](exp42/)). 18 constrained cards and 81 judgments. Each
judge gives one fixed answer to all 27 pairs (Qwen DIFFERENT; Mistral and Llama SAME), so balanced accuracy is 0.50 and there is no
ownership signal. The answer format needs to change before a held-out study. $0.51.

| What | Where |
|---|---|
| Report | [exp42/REPORT.md](exp42/REPORT.md) |
| Grids with the judges' answers | [exp42/grids.md](exp42/grids.md) |
| Tables | `exp42/*.csv` (cards, trials, judge_by_category, per_grid), [exp42/summary.json](exp42/summary.json), [exp42/CHECKS.md](exp42/CHECKS.md) |
| Protocol, schedules, raw data, private source key (not copied) | [../track1_self_prediction/42_2026-11-29_dice_coin_three_grid_pilot/](../track1_self_prediction/42_2026-11-29_dice_coin_three_grid_pilot/) |

Both experiments shared one vast.ai rental ($2.15 in total, including a $0.21 first rental abandoned for slow downloads). The copies here
come from the experiment folders; regenerate them with `PYTHONPATH=src python -m spar_dynamic.association_smoke analyse` and `... dice_coin_grid analyse`.
