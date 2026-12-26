# 102 · Story Experiment 1, lightweight pilot: can models predict their own second and third words? (OpenRouter)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. Self-prediction near zero for all three models:** DeepSeek word 2 1/20, word 3 1/20; GLM 1/20, 2/20; Kimi 0/19, 0/19. Checks 12/13 (the failure is one refused, unbilled attempt before the account privacy setting allowed DeepSeek's endpoint) | `477a43f` (tag `SPAR_EXP102_STORY_WORD_PILOT_v1`) | $0.073 of $2 |

**Design.** 20 story openings × 3 models (DeepSeek V4.1 Flash 1214, GLM 5.2, Kimi K3) × 3 fresh calls: continue the story for two
sentences; forecast "the second word that you would output"; forecast the third word. Temperature 0, reasoning off, first-party endpoints.

**Result.** The informal observation of useful second-word prediction in DeepSeek was not reproduced. Many misses were the reply's actual
first word (exploratory). Not worth repeating in this form. [Report](REPORT.md) · [summary with all 60 items](results/summary.md).

**Commands:** `python -m spar_dynamic.story_word_pilot freeze | dryrun | validate | run | analyse` (with `PYTHONPATH="src;."`).
