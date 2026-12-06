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
