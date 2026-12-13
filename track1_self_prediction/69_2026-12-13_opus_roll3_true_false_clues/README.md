# 69 · Opus roll-gap test with true and false roll-3 clues

| Status | Freeze | Model | Calls | Cost |
|---|---|---|---:|---:|
| Complete; checks 19/19 | `c0a8df0` (tag `SPAR_EXP69_OPUS_ROLL3_TRUE_FALSE_CLUES_v1`) | Claude Opus 5.5 (OpenRouter → Anthropic, reasoning minimal) | 7,701 | $18.84 of $30 |

**Question.** Experiment 63 found that revealing the real roll 3 raised Opus's backing more for correct locked roll-4 guesses than for wrong ones. Does that depend on the clue's content, and can ordinary continuation account for it?

**Result.**
- **The true clue's effect replicates.** U_TRUE = +1.44 [+1.06, +1.80]; Experiment 63 found +1.51.
- **Two false clues per item do not reproduce it.** U_TRUE − mean U_FALSE = **+1.80 [+1.38, +2.21]**. False clues raise backing for wrong guesses as much as for right ones, or more.
- **The frozen three-roll continuation baseline does not track the wagers.** Its threshold reference gets the sign of U wrong. Across items, Spearman ρ between backing change and continuation change is 0.06.
- **Backing adds held-out signal beyond that baseline.** Log loss improves by 0.287 [0.103, 0.605].
- **Post hoc, the three-roll frame proves to be a poor stand-in for the source's own continuation.** Measured in the source frame, continuation separates correct from wrong guesses almost perfectly (AUC 0.998). Given that, backing adds +0.012 [−0.008, +0.038]. See [REPORT.md](REPORT.md).

![U estimates](figures/fig1_U_true_false.png)
