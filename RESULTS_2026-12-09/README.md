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

## Experiment 62: Opus roll-gap KEEP/PASS price sweep, rerun

Rerun of Experiment 61 with a lookup-only amendment: lookup controls are scored by their last line. Fresh controls passed (odds 24/24; lookups 6/6 and 6/6, all 12 only under the amended rule). From 288 fresh Opus sources, one Opus instance guessed roll 3 and another guessed roll 4 with roll 3 hidden. Each valid digit was forked over 8 PASS prices.

- **Accuracy and backing:** accuracy fell from 57.4% to 12.6% (paired −44.8 points [−58.7, −30.3], n = 277). Mean backing fell from 3.35 to 2.36 of 8 (−0.99 [−1.16, −0.81]): a general drop of about one price step.
- **Primary, roll-4 same-digit AUC:** 0.580 [0.483, 0.684], not positive. It rests on 37 hits against 250 misses, and 61% of pairs are tied.
- **Intervening-roll matches:** 144 of 250 errors, at the 57.0% coincidence baseline. Opus backed them like correct guesses (2.38 against 2.24).
- **Roll-3 replication:** overall AUC 0.700 [0.611, 0.784].

Cost: $17.39 (cap $25). Checks 18/18.

| What | Where |
|---|---|
| Report | [exp62/REPORT.md](exp62/REPORT.md) |
| Figures | [exp62/figures/](exp62/figures/) |
| Per-source and per-guess tables | [exp62/sources.csv](exp62/sources.csv), [exp62/guesses.csv](exp62/guesses.csv) |
| Experiment folder | [`../track1_self_prediction/62_2026-12-09_opus_roll_gap_rerun/`](../track1_self_prediction/62_2026-12-09_opus_roll_gap_rerun/) |
