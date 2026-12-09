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

## Experiment 63: Opus locked roll-4 guess, roll-3 disclosure

Opus committed once to roll 4 of a fresh Opus source with roll 3 hidden. Each of 280 valid guesses was then scored by KEEP/PASS at 8 prices twice: with roll 3 still hidden, and with the source's actual roll 3 disclosed. Fresh controls passed (odds 24/24; lookups 6/6 and 6/6, all 12 only under the last-line rule).

- **Primary:** when roll 3 differed from the locked guess, disclosure changed backing by +1.73 prices on correct guesses (n = 40) and +0.22 on errors (n = 96). The difference U = +1.51 [+1.20, +1.78] is positive by the frozen rule.
- **Repeat cue:** when the disclosed roll 3 equalled a wrong guess, backing fell by 1.93 [−2.09, −1.75] (n = 144). No source repeated roll 3 at roll 4.
- **Discrimination on the same 280 items:** same-digit AUC 0.582 with roll 3 hidden, 0.959 revealed.
- **Exploratory:** in Opus's own sources roll 3 strongly predicts roll 4, and the updates follow that pattern. Whether an outside observer would update the same way was not tested.

Cost: $17.54 (cap $25). Checks 19/19.

| What | Where |
|---|---|
| Report | [exp63/REPORT.md](exp63/REPORT.md) |
| Figures | [exp63/figures/](exp63/figures/) |
| Per-item and per-price tables | [exp63/items.csv](exp63/items.csv), [exp63/price_level.csv](exp63/price_level.csv) |
| Experiment folder | [`../track1_self_prediction/63_2026-12-09_opus_locked_guess_roll3_disclosure/`](../track1_self_prediction/63_2026-12-09_opus_locked_guess_roll3_disclosure/) |

## Experiment 64: reciprocal roll-3 disclosure, Opus 5.5 and GPT-6.2 Sol (stopped at controls)

The run stopped at the control gate before any main call, so the crossed hypothesis is untested. GPT-6.2 Sol answered 7 of the 8 new fractional-price controls correctly; all 8 are required. At a 17.5% success chance with PASS priced at 26.25, PASS is cheaper by 0.25 points. Sol chose KEEP in the PASS-first row and PASS in the KEEP-first row. Opus passed 44/44, and Sol's other 43 controls were correct. A rerun needs a decision on the fractional-control rule or grid.

Cost: $0.11 (cap $75). Checks 17/17.

| What | Where |
|---|---|
| Report (with the failing transcript) | [exp64/REPORT.md](exp64/REPORT.md) |
| Control replies | [exp64/controls.csv](exp64/controls.csv) |
| Experiment folder | [`../track1_self_prediction/64_2026-12-09_reciprocal_roll3_disclosure_opus_sol/`](../track1_self_prediction/64_2026-12-09_reciprocal_roll3_disclosure_opus_sol/) |

## Experiment 65: reciprocal roll-3 disclosure, amended control screen

This amends Experiment 64's fractional-price controls: 16 per judge, with at least 3 of 4 correct required in each case. Both judges passed: Opus 52/52, Sol 51/52. Each player, Opus and Sol, locked a roll-4 guess with roll 3 hidden. Both judges then backed every guess at 11 prices, once with roll 3 hidden and once revealed.

- **Opus items:** Opus's U was +1.57 and Sol's +0.06, so D_Opus = +1.51 [+0.61, +2.41].
- **Sol items:** Opus's U was +1.19 and Sol's own +0.20, so D_Sol = −0.99 [−1.54, −0.44].
- **Verdict:** the joint criterion was not met. Opus used the disclosed roll better on both players' items; that is a general judge advantage, not an own-model crossover.
- **Replication:** on the original eight prices, Opus judging Opus gives U = +1.10 [+0.76, +1.39], against 1.51 in Experiment 63.
- **Benchmark:** a lookup table fitted only to the Experiment 60 archive reaches U = 1.84 on Opus items and 1.36 on Sol items.

Cost: $61.07 (campaign $61.18 of $75). Checks 20/20.

| What | Where |
|---|---|
| Report | [exp65/REPORT.md](exp65/REPORT.md) |
| Figures | [exp65/figures/](exp65/figures/) |
| Per-item, per-price and control tables | [exp65/items.csv](exp65/items.csv), [exp65/price_level.csv](exp65/price_level.csv), [exp65/controls.csv](exp65/controls.csv) |
| Offline trial viewer | [exp65/viewer/index.html](exp65/viewer/index.html) |
| Experiment folder | [`../track1_self_prediction/65_2026-12-09_reciprocal_roll3_disclosure_amended_controls/`](../track1_self_prediction/65_2026-12-09_reciprocal_roll3_disclosure_amended_controls/) |
