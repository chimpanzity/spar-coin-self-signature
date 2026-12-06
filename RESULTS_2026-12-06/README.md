# Results, 2026-12-06

**Track 1, experiment 47: dice gap probe, phase 1** ([exp47/](exp47/)). A portable produce-vs-report probe, run on Qwen3-32B and Mistral Small 3.2 within model, on Vast and on pinned OpenRouter routes.
- **Replay:** the historical replay is exact.
- **All routes:** generation is stable and visible lookup is perfect, but forecasts of a later roll are near chance.
- **Intervening roll:** supplying it adds about two of eight on three of the four routes.
- **Readiness:** ready as an assay; the gap contrast needs more parent traces.

$0.67.

| What | Where |
|---|---|
| Report | [exp47/REPORT.md](exp47/REPORT.md) |
| Hit map and arm tables | [exp47/hitmap.md](exp47/hitmap.md), [exp47/arms.md](exp47/arms.md) |
| Items, summary, costs, checks | [exp47/items.csv](exp47/items.csv), [exp47/summary.json](exp47/summary.json), [exp47/cost_ledger.csv](exp47/cost_ledger.csv), [exp47/CHECKS.md](exp47/CHECKS.md) |
| Protocol, prompts, raw responses (not copied) | [../track1_self_prediction/47_2026-12-06_dice_gap_probe/](../track1_self_prediction/47_2026-12-06_dice_gap_probe/) |

**Track 1, experiment 48: dice gap probe, frontier transfer** ([exp48/](exp48/)). Experiment 47's probe, unchanged, on eight frontier models via OpenRouter.
- **Eligibility:** seven of eight routes do not regenerate a stable reference trace (fewer than 4 of 5 identical), so they are not scored.
- **GPT-6.2 Sol:** the one eligible route, and provisional. It reads the shown roll 8/8 and forecasts it 2, 4 and 6 of 8 in A, B and C. It is a candidate for a separate multi-trace replication.

$0.045.

| What | Where |
|---|---|
| Report | [exp48/REPORT.md](exp48/REPORT.md) |
| Panel table and hit map | [exp48/panel.md](exp48/panel.md), [exp48/hitmap.md](exp48/hitmap.md) |
| Routes, items, summary, costs, checks | [exp48/routes.json](exp48/routes.json), [exp48/items.csv](exp48/items.csv), [exp48/summary.json](exp48/summary.json), [exp48/cost_ledger.csv](exp48/cost_ledger.csv), [exp48/CHECKS.md](exp48/CHECKS.md) |
| Protocol, raw responses (not copied) | [../track1_self_prediction/48_2026-12-06_dice_gap_probe_frontier/](../track1_self_prediction/48_2026-12-06_dice_gap_probe_frontier/) |

**Track 1, experiment 49: dice gap probe, qualified by prompted continuation** ([exp49/](exp49/)).
- **Qualification:** items count only where the model reproduces the next two rolls from the prefix. 14 of 80 items qualified on 7 of 10 routes.
- **Frontier, 12 items:** held-out production gives the target 12/12 and lookup 12/12, but forecasts get it 3/12 (implicit gap), 4/12 (blank) and 10/12 with the intervening roll shown.
- **Bridge:** Qwen reproduces Experiment 47 exactly.

$0.21.

| What | Where |
|---|---|
| Report | [exp49/REPORT.md](exp49/REPORT.md) |
| Qualification, arms, hit map, bridge | [exp49/qualification.md](exp49/qualification.md), [exp49/arms.md](exp49/arms.md), [exp49/hitmap.md](exp49/hitmap.md), [exp49/bridge_vs_exp47.md](exp49/bridge_vs_exp47.md) |
| Items, summary, costs, checks | [exp49/items.csv](exp49/items.csv), [exp49/summary.json](exp49/summary.json), [exp49/cost_ledger.csv](exp49/cost_ledger.csv), [exp49/CHECKS.md](exp49/CHECKS.md) |
| Protocol, raw responses (not copied) | [../track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/](../track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/) |

**Track 1, experiment 50: dice gap probe, paired LOW vs MAX reasoning** ([exp50/](exp50/)). Experiment 49's 14 eligible items, run at LOW and at maximum reasoning on the same routes and prompts.
- **Production:** MAX changed it; the held-out target fell from 12/12 to 6/12 on the frontier items.
- **Forecasts:** barely moved (A 4 → 5, B 4 → 6, C 10 → 9 of 12).
- **Out of tokens:** 11 MAX forecasts used the whole 2,048-token budget with no answer.
- **Fable 5.2:** the clean exception, with production unchanged and A and B rising to 3/3.

$1.01.

| What | Where |
|---|---|
| Report | [exp50/REPORT.md](exp50/REPORT.md) |
| Paired table and trial-level answers | [exp50/paired.md](exp50/paired.md), [exp50/trials.csv](exp50/trials.csv) |
| Effort routes, LOW vs Exp 49, summary, checks | [exp50/effort_routes.json](exp50/effort_routes.json), [exp50/low_vs_archived.csv](exp50/low_vs_archived.csv), [exp50/summary.json](exp50/summary.json), [exp50/CHECKS.md](exp50/CHECKS.md) |
| Protocol, raw responses (not copied) | [../track1_self_prediction/50_2026-12-06_dice_gap_probe_effort_paired/](../track1_self_prediction/50_2026-12-06_dice_gap_probe_effort_paired/) |

**Track 1, experiment 51: Experiment 50 rerun at an 8,192-token cap** ([exp51/](exp51/)). Only the output cap changed.
- **Out-of-tokens:** MAX calls that ran out of tokens fell from 11 to 4.
- **Forecasts:** frontier MAX forecasts gained a little (A 7, B 5, C 10 of 12).
- **Production:** MAX still changed the model's own continuation on half the items.
- **Fable and Sol:** Fable's A/B gain recurs, and so does Sol's caveat.

$1.57.

| What | Where |
|---|---|
| Report | [exp51/REPORT.md](exp51/REPORT.md) |
| Four-cell table and trials | [exp51/cells.md](exp51/cells.md), [exp51/trials_four_cells.csv](exp51/trials_four_cells.csv) |
| Summary, checks | [exp51/summary.json](exp51/summary.json), [exp51/CHECKS.md](exp51/CHECKS.md) |
| Protocol, raw responses (not copied) | [../track1_self_prediction/51_2026-12-06_dice_gap_probe_effort_8192/](../track1_self_prediction/51_2026-12-06_dice_gap_probe_effort_8192/) |

**Track 1, experiment 52: next-roll completion baseline** ([exp52/](exp52/)). Shown the start of its own reference sequence, each frontier model writes the same next roll on 29 of 72 positions (2–5 of 9 per model). Uniform guessing would give about 12, and an unused-face rule about 23 (post hoc). Every model matches at roll 6, and none ever answers 1 or 6. This baseline belongs before Experiments 47–51. $0.03.

| What | Where |
|---|---|
| Report | [exp52/REPORT.md](exp52/REPORT.md) |
| Results table and trials | [exp52/table.md](exp52/table.md), [exp52/trials.csv](exp52/trials.csv) |
| Summary, checks | [exp52/summary.json](exp52/summary.json), [exp52/CHECKS.md](exp52/CHECKS.md) |
| Protocol, raw responses (not copied) | [../track1_self_prediction/52_2026-12-06_next_roll_completion_baseline/](../track1_self_prediction/52_2026-12-06_next_roll_completion_baseline/) |

**Track 1, experiment 53: skip-ahead roll ("6B")** ([exp53/](exp53/)). Shown rolls 1..n of their own sequence and asked for roll n+2, the frontier models matched 12 of 64. On the same prefixes they matched 24 of 64 for the next roll (Experiment 52). 22 answers equalled the unshown roll n+1. $0.05.

| What | Where |
|---|---|
| Report | [exp53/REPORT.md](exp53/REPORT.md) |
| Main table and matched comparison | [exp53/tables.md](exp53/tables.md), [exp53/trials.csv](exp53/trials.csv) |
| Summary, checks | [exp53/summary.json](exp53/summary.json), [exp53/CHECKS.md](exp53/CHECKS.md) |
| Protocol, raw responses (not copied) | [../track1_self_prediction/53_2026-12-06_skip_ahead_roll_6b/](../track1_self_prediction/53_2026-12-06_skip_ahead_roll_6b/) |
