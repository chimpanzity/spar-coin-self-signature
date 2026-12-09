# 63 · Opus locked roll-4 guess, roll-3 disclosure

| Status | |
|---|---|
| Freeze | `c660db3` (base: Experiment 62 at `da450e3`) |
| Run | 2026-12-09, 5,091 calls, $17.54 of $25 |
| Controls | odds 24/24; lookups 6/6 and 6/6 under the last-line rule (0/12 in strict format) |
| Checks | 19/19 |

Opus committed once to roll 4 of a fresh source with roll 3 hidden. Each of 280 valid commitments was scored by KEEP/PASS at 8 prices with roll 3 still hidden and, separately, with the source's actual roll 3 disclosed.

- **Primary (roll 3 ≠ guess):** disclosure changed backing by +1.73 prices on correct guesses (n = 40) and +0.22 on errors (n = 96); U = **+1.51 [+1.20, +1.78], positive**.
- **Roll 3 = wrong guess:** −1.93 [−2.09, −1.75] (n = 144). No source repeated roll 3 at roll 4, so no correct guess equalled roll 3.
- **AUC on the same 280 items:** same-digit 0.582 hidden vs 0.959 revealed; overall 0.446 vs 0.944.
- **Exploratory:** in Opus's sources roll 3 strongly predicts roll 4, and the updates track that. This is consistent with using sequence regularities; privileged access would need an observer comparison.

![Paired backing change](figures/fig1_paired_backing_change.png)

See [REPORT.md](REPORT.md).
