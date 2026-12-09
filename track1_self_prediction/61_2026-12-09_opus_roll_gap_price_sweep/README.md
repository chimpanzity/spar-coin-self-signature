# 61 · Opus roll-gap KEEP/PASS price sweep (stopped at controls)

| Status | |
|---|---|
| Freeze | `2de5ad1` |
| Run | 2026-12-09, 37 calls, $0.06 of $25 |
| Outcome | **Stopped before hidden trials:** roll-3 position lookup 4/6 (rule 5/6). Both failures gave the right digit after a sentence of explanation, which the strict digit-only rule rejects. Odds controls 24/24, roll-4 lookups 6/6. |
| Checks | 16/16 |

Planned: 288 fresh Opus sources; one Opus instance predicts roll 3, another roll 4 (roll 3 hidden); each digit forked over Experiment 59's eight PASS prices. Primary: same-digit AUC on roll-4 guesses. Nothing beyond the controls was collected. See [REPORT.md](REPORT.md).
