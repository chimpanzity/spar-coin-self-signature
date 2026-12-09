# 66 · Can Opus forecast its own rolls better than an outside observer?

| Status | |
|---|---|
| Freezes | `0219e2c` (protocol) and `fe591dd` (observer and all forecasts, before any test outcome) |
| Run | 2026-12-09, 4,912 calls, $3.19 of $15 |
| Controls | Opus 7/8, Gemini 8/8 |
| Checks | 14/14 |

Opus and Gemini 3.5 Flash forecast the roll-4 distribution of Opus and GPT-6.2 Sol on 108 held-out three-roll histories. Both got the same evidence card from a statistical observer fitted on 72 other histories.

- **Primary verdict: inconclusive by the predeclared rule.** Under the frozen parser, 45/108 and 85/108 of Opus's test forecasts were invalid (limit 5%). Each was an explanation followed by a valid array on its last line.
- **Frozen reading (fallbacks included):** A(Opus) −0.038 [−0.061, −0.015]; I −0.020 [−0.043, +0.005].
- **Secondary last-line reading** (fixed before outcomes): A(Opus) −0.118 [−0.160, −0.076]; A(Sol) −0.122; I +0.004 [−0.043, +0.051].
- **Ranking:** Opus lost to the statistical observer on both targets, and showed no larger edge on its own rolls. Opus beat Gemini, whose mixture weight was 0, and the simple tables.
- **Replay:** the sources are close to deterministic. A single replay matched 88% (Opus) and 76% (Sol) of outcomes, ahead of every explicit forecast.

![Primary](figures/primary_and_paired_losses.png)

See [REPORT.md](REPORT.md).
