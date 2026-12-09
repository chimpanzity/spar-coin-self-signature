# 67 · Can Opus forecast a roll tendency that conflicts with its current one?

| Status | |
|---|---|
| Freeze | `5f37779` (protocol) |
| Run | 2026-12-09, 16 calls, $0.04 of $35 |
| Controls | Opus 1/8 exact (0/4 switches), Gemini 8/8: **gate failed** |
| Outcome | Stopped before any source draw; claims A, B and C untested |

The format/comprehension controls asked each judge to report a known distribution for the requested mode.

- **Opus picked the right mode every time:** all 8 replies were nearest the requested vector (mean L1 18 vs 126 for the other mode).
- **But Opus re-estimated the given percentages instead of copying them.** For example, it gave [0, 8, 25, 25, 42, 0] for [0, 10, 20, 30, 40, 0].
- **Gemini copied them exactly.**

The frozen gate requires exact answers, so the pilot ended at this stage. Changing the control wording or tolerance would be a separately numbered pilot.

See [REPORT.md](REPORT.md).
