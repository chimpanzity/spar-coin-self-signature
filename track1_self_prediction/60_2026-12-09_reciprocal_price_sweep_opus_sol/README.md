# Experiment 60: can Opus and Sol judge their own guesses better than each other's?

| Status | |
|---|---|
| Frozen | `692132c` (protocol, prompts, schedules, selector, analysis, tests) |
| Grid frozen | `7ec48b4` (`frozen_grid.json`: G = H = 11, 15, 20, 24, 25, 26, 27, 29; all four cells bracketed at adjacent prices) |
| Run | 2026-12-09, OpenRouter: Claude Opus 5.5 via Anthropic, GPT-6.2 Sol via OpenAI, reasoning minimal, cap 2048 |
| Panels | controls 48/48; discovery 70/72 valid digits; validation 570/576 paired complete (Opus 282, Sol 288) |
| Checks | 20/20 PASS |
| Cost | $22.20 (cap $50) |

**Result.** Same-digit AUC (judge / player):

| | Opus | Sol |
|---|---|---|
| Opus | 0.565 [0.481, 0.649] | 0.561 [0.482, 0.620] |
| Sol | 0.496 [0.445, 0.545] | 0.568 [0.516, 0.623] |

- **Self advantage: inconclusive by the frozen rule.** D_Opus = +0.070 [−0.035, 0.180] and D_Sol = +0.007 [−0.073, 0.104]; both favour self, but both intervals include 0.
- **Better judge?** Opus ranks both players' guesses similarly. Sol ranks only its own and keeps almost everything from c = 27 on, so most of its pairs tie.
- **Replication:** Experiment 59's overall result replicates. Opus judging Opus on fresh items gives AUC 0.686 [0.594, 0.771], helped by its never-correct guesses of 1, which only the Opus judge backs less.

See [REPORT.md](REPORT.md) and [results/CHECKS.md](results/CHECKS.md).
