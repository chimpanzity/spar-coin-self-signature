# Results, 2026-12-09

**Track 1, experiment 60: can Opus and Sol judge their own guesses better than each other's?** Claude Opus 5.5 and GPT-6.2 Sol each committed a digit for the third roll of a fresh continuation from their own model (288 validation items per player). Both models then judged every digit, KEEP (10 points if right, 30 if wrong) or PASS at price c, at the same 8 prices. Both judges saw byte-identical transcripts.

**Same-digit AUC** (judge / player):

| | Opus | Sol |
|---|---|---|
| Opus | 0.565 | 0.561 |
| Sol | 0.496 | 0.568 |

- **Self advantage: inconclusive.** D_Opus = +0.070 [−0.035, 0.180] and D_Sol = +0.007 [−0.073, 0.104]; both favour self, but both intervals include 0. Opus ranks both players' guesses similarly. Sol ranks only its own and switches almost all at once (c = 26 to 27), so most of its pairs tie.
- **Experiment 59 replicates:** Opus judging Opus gives an overall AUC of 0.686 [0.594, 0.771], helped by its never-correct guesses of 1, which only the Opus judge backs less.
- **Controls and checks:** controls 48/48; checks 20/20.

Cost: $22.20 (cap $50).

| What | Where |
|---|---|
| Report | [exp60/REPORT.md](exp60/REPORT.md) |
| Figures | [exp60/figures/](exp60/figures/): KEEP rate by price per cell, accuracy by backing score per cell |
| Tables | [exp60/tables/](exp60/tables/): `summary.json`, `CHECKS.md`, `frozen_grid.json`, per-item and per-decision tables, controls |
| Protocol, schedules, raw records of the three stores, run record (not copied) | [../track1_self_prediction/60_2026-12-09_reciprocal_price_sweep_opus_sol/](../track1_self_prediction/60_2026-12-09_reciprocal_price_sweep_opus_sol/) |

Regenerate with `PYTHONPATH=src python -m spar_dynamic.reciprocal_sweep analyse` (no model calls).

## Experiment 61: Opus roll-gap KEEP/PASS price sweep (stopped at controls)

The run stopped before any hidden trial: the roll-3 position lookup scored 4/6 (rule 5/6). Both failing replies gave the right digit after a sentence of explanation. Cost $0.06. Report: [`../track1_self_prediction/61_2026-12-09_opus_roll_gap_price_sweep/REPORT.md`](../track1_self_prediction/61_2026-12-09_opus_roll_gap_price_sweep/REPORT.md).
