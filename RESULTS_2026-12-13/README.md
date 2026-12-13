# Results, 2026-12-13

**Track 1, experiment 69: does a false roll-3 clue move Opus's wagers like a true one, and can ordinary continuation explain it?** All new calls forked from Experiment 63's archived commitments. On the 136 items whose guess differed from roll 3 (40 hits, 96 misses), Claude Opus 5.5 scored each locked roll-4 guess with KEEP/PASS at eight prices under four evidence lines: roll 3 hidden, the true roll 3, and two seeded decoys. Separately, 24 fresh continuations per visible context estimated how often ordinary generation lands on the locked face.

- **Replication:** U_TRUE = +1.44 [+1.06, +1.80] (Exp 63: +1.51).
- **Content matters:** U_TRUE − mean U_FALSE = +1.80 [+1.38, +2.21]. False clues raise backing for wrong guesses as much as for right ones, or more.
- **Frozen continuation baseline (three-roll prompt):** does not track the wagers. Backing adds held-out signal beyond it (log loss −0.287 [0.103, 0.605]).
- **Post hoc:** the three-roll prompt continues differently from the source frame (mean total variation 0.77). Measured in the source frame, continuation predicts correctness at AUC 0.998, and backing then adds +0.012 [−0.008, +0.038].
- **Controls and checks:** controls 36/36; checks 19/19.

Cost: $18.84 (cap $30).

| What | Where |
|---|---|
| Report | [exp69/REPORT.md](exp69/REPORT.md) |
| Figures | [exp69/figures/](exp69/figures/): U estimates (observed vs continuation reference), backing change vs continuation change |
| Tables | [exp69/tables/](exp69/tables/): `summary.json`, `posthoc.json`, `CHECKS.md`, items, price level, continuation contexts |
| Protocol, schedules, raw records, run record (not copied) | [../track1_self_prediction/69_2026-12-13_opus_roll3_true_false_clues/](../track1_self_prediction/69_2026-12-13_opus_roll3_true_false_clues/) |

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.roll3_false_clue analyse` and `python -m spar_dynamic.roll3_false_clue.posthoc` (no model calls).
