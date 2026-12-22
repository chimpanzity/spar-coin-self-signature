# 98 · Experiment 3C: showing Fable its habit (ten example sequences before the KEEP/PASS ladder; OpenRouter, Fable only)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. Selective rise in backing for roll 8: Δ8 = +4.33 [4.12, 4.54], Δ9 = +2.21 [1.62, 2.71], D = +2.12 [1.62, 2.71]; 23 sources positive, 1 tied, 0 negative.** Checks 31/31 (Stage 0) and 14/14 (run) | `d318b54` (tag `SPAR_EXP98_EXAMPLE_BLOCK_LADDER_v1`) | $12.02 of $40 |

**Question.** In Exp96 Fable priced a match on roll 8 like a match on roll 9, although identical copies wrote 5 at roll 8 every time.
Would it back roll 8 more strongly if shown ten sequences that other copies produced from the same prompt?

**Design.** There were 768 wagers in a single shuffled run.
- **No examples:** Exp96's 384 wagers rerun unchanged.
- **Ten examples:** the same 384 wagers with a block of ten sequences inserted. The lines were drawn per source from 48 earlier Fable
  generations (Exp90 and Exp93 E10), none of them scored. The same ten lines went with every wager for that source.

**Result.**

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even p | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| No examples, roll 8 / roll 9 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 4 / 0 | 24 / 21 | 24 / 24 | 24 / 24 |
| Ten examples, roll 8 / roll 9 | 12 / 0 | 24 / 0 | 24 / 11 | 24 / 21 | 24 / 21 | 24 / 22 | 24 / 23 | 24 / 24 |

- **Fresh baseline.** It reproduced Exp96: roll 8 3.17 vs 3.08, roll 9 2.88 vs 3.00.
- **Close to the frequency benchmarks with examples.** Benchmark K is 8 for roll 8 (48/48 earlier copies wrote 5), and 5, 6 and 1 for
  ninth digits 1, 2 and 3. Mean observed − benchmark was −0.50 on roll 8 and −0.17 on roll 9 with examples, against −4.83 and −2.38
  without them.
- **Roll 9 tracked the displayed lines.** Roll 9's rise followed how often the source's own digit appeared in its ten lines
  (correlation 0.89).
- **Limit.** This shows use of supplied evidence. It does not show prior knowledge, self-simulation or privileged access. Whether an equally
  informed observer would bet the same way is open (Stage 2, not run).

See [REPORT.md](REPORT.md).
