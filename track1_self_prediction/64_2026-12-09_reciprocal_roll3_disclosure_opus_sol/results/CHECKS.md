# Experiment 64 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique across stores, all in the e64 namespace (no rebilling on resume) | PASS | 90 calls |
| every call returned its requested model on its pinned provider | PASS | [] |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored | PASS |  |
| controls byte-identical to the frozen control messages, sent to the scheduled judge | PASS | 0 off |
| sources and commitments sent to the player's own checkpoint, rendered from the prefix alone | PASS | 0 off |
| every fork rebuilds byte for byte from the commit prompt, saved digit reply, condition, saved r3 (revealed only), order and price | PASS | 0 forks, 0 off |
| both judges received byte-identical message arrays for every fork | PASS | 0 pairs, 0 differ |
| hidden messages do not depend on r3 (re-rendered with a different r3) | PASS |  |
| decisions only for valid commitments, at the 11 frozen prices, sent to the scheduled judge | PASS | [] |
| exactly one commitment per valid source; none for failed sources | PASS |  |
| phase order: controls, sources, commitments, decisions | PASS |  |
| order: 18 KP per block per player, each prefix 4 KP / 4 PK, order matched across players | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| total spend within the $75 cap; ledgers equal per-call usage.cost | PASS | $0.1115 |
| control gate replays from saved replies | PASS |  |
| no credential strings in raw files | PASS |  |

17/17 pass.
