# Experiment 60 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique across all stores (independent ids for identical text; no rebilling on resume) | PASS | 11586 calls |
| every call returned the requested model and provider | PASS | [] |
| both model ids appear in all four judge x player cells | PASS | {('sol', 'sol'): 2592, ('sol', 'opus'): 2528, ('opus', 'sol'): 2592, ('opus', 'opus'): 2528} |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored | PASS |  |
| sources and commits on the player's own route, rendered from prefix and player name alone (key blindness, separation) | PASS | 0 off |
| every fork rebuilds byte for byte from the saved commit reply, the item's order and one price (replay) | PASS | 10240 forks, 0 off |
| judge message arrays byte-identical within every player x item x price | PASS | 5120 forks pairs, 0 differ |
| Opus self condition reproduces Experiment 59's renderers at shared prices (asserted at import for all prefixes, prices 10-30, both orders) | PASS |  |
| decision calls only at scheduled prices (discovery H, validation G) | PASS | [] |
| forks only for keyed items with valid digits; commits only for keyed items | PASS | [] |
| phase order (controls before discovery; each panel's keys before its commitments; commitments before forks) | PASS | control_opus<source_D:ok, control_sol<source_D:ok, source_D<commit_D:ok, commit_D<decide_D:ok, decide_D<source_V:ok, source_V<commit_V:ok, commit_V<decide_V:ok |
| frozen_grid.json committed before the first validation call | PASS | commit 2026-12-09T00:41:48-05:00, first V call 2026-12-09T05:41:49.346678+00:00 |
| frozen_grid.json replays from discovery action counts | PASS |  |
| selector output unchanged with every discovery key deleted | PASS |  |
| label order: 18/18 per player per block, shared across players, each validation prefix 4x per order | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| total spend within the $50 cap; ledgers equal per-call usage.cost | PASS | $22.1988 |
| control gate replays from saved replies | PASS |  |
| no credential strings in raw files | PASS |  |

20/20 pass.
