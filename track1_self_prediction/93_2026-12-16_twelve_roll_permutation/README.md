# 93 · Twelve-roll direct generation: implicit permutation cycles (OpenRouter, Fable only)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. No permutation cycle: E12 rolls 7–12 0/24, rolls 6–11 0/24.** The requested length changes the whole plan. Checks 17/17 | `1a33ef0` (tag `SPAR_EXP93_TWELVE_ROLL_PERMUTATION_v1`) | $0.45 of $5 |

**Question.** In Exp90, Fable's rolls 4–7 were always the four faces {1, 2, 3, 6}, and rolls 6–10 were usually five distinct faces. Does a
twelve-roll request (E12) make Fable complete a six-face permutation in rolls 7–12 or 6–11? There were 24 blocks, each with one fresh E10
call (Exp90's prompt, unchanged) and one fresh E12 call; generation only.

**Result.**

| | E10 (fresh) | E12 |
|---|---:|---:|
| Rolls 7–12 a permutation | — | **0/24** |
| Rolls 6–11 a permutation | — | **0/24** |
| Rolls 4–7 = set {1, 2, 3, 6} | 24/24 | 24/24 |
| Rolls 4–7 = 2 6 1 3 / 3 1 6 2 | 16 / 8 | 3 / 21 |
| Roll 8 = 5 | 24/24 | 7/24 |
| Adjacent repeated face after roll 3 (post hoc) | 0/24 | 20/24 |

- **E10:** fresh E10 replicates Exp90's structure.
- **E12:** it switches to the other order of rolls 4–7, repeats roll 7 (2 2 in 17/24), and leaves out face 3 or 6 in rolls 7–12. The modal
  sequence is `4 5 6 3 1 6 2 2 5 4 1 6` (13/24).
- **Conclusion:** the permutation hypothesis is not supported. Later assays should use fresh E12 regularities, not E10 anchors.

See [REPORT.md](REPORT.md).
