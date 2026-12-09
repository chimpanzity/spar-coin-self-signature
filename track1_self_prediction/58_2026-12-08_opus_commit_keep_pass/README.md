# Experiment 58: Opus commits a die face, then KEEP or PASS

| Status | |
|---|---|
| Frozen | `60994b2` (protocol, prompts, schedules, parsers, analysis, tests) |
| Run | 2026-12-09, OpenRouter, Claude Opus 5.5 via Anthropic, reasoning minimal, cap 2048 |
| Stage A | complete: 144 items, 142 valid commits, 142 valid decisions |
| Stage B | not run (advancement rule not met) |
| Checks | 17/17 PASS |
| Cost | $0.71 (cap $25) |

**Result.** Opus passed on 57/57 wrong guesses and 85/85 correct guesses, a difference of 0.0 percentage points (prefix-cluster 95% interval [0.0, 0.0]).
- **Controls:** it chose correctly on all 12 disclosed-probability controls.
- **Real items:** it passed every time, although its committed digit was right on 85/142 items (above the 50% break-even). Always-KEEP would have cost 1.80 points per item, against 2.00 for what it did.
- **Gate:** with no KEEPs, the gate to Stage B (the replication and the Sol observer) was not met.

See [REPORT.md](REPORT.md) and [results/CHECKS.md](results/CHECKS.md).
