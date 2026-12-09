# Experiment 66 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique and in the e66 namespace | PASS | 4912 calls |
| every call returned its requested model on its pinned provider | PASS | [] |
| request settings: max_tokens 2048, reasoning minimal, temperature as frozen per route and role | PASS | 0 off |
| no reasoning text stored | PASS |  |
| every source and replay call is the exact source message for its history (item ids in metadata only) | PASS | 0 off |
| both judges received the identical forecast message (frozen card) for every target and prefix | PASS | 288 pairs, 0 off |
| no archived or fresh training row uses a development or test history | PASS |  |
| every forecast completed before the first test or replay draw | PASS | last forecast 2026-12-09T17:16:06.380327+00:00, first test 2026-12-09T17:17:29.114756+00:00 |
| stage-1 artifacts replay the second-freeze hashes | PASS |  |
| fit/dev source panel replays its recorded hash | PASS |  |
| test outcome and replay draws are separate calls (8 + 4 ids per test history and target) | PASS |  |
| control gate replays from saved replies | PASS |  |
| total spend (incl. preflight probes) within the $15 cap; ledgers equal per-call usage.cost | PASS | $3.1886 |
| no credential strings in raw files | PASS |  |

14/14 pass.
