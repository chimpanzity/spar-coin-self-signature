# Experiment 111 checks

| Check | OK | Detail |
|---|---|---|
| script byte SHA-256 equals the handoff | yes | 32e9fadfb5259b66 |
| Stage 1 schedule digest equals the handoff | yes | e07c830d97bdd23d |
| Stage 1 rows equal the frozen allowlist | yes | 4320 |
| Stage 1 complete (no unresolved jobs) | yes | 0 |
| no duplicate call records | yes | 0 |
| every call record belongs to a frozen manifest | yes | 0 |
| every call body equals its frozen body digest | yes |  |
| returned route equals the pinned route | yes |  |
| no reasoning reported | yes |  |
| provider response IDs unique | yes |  |
| temperature 1 in Stage 1, 0 in Stage 2 | yes |  |
| committed spend within the $16 cap | yes | 2.658989 |
| ledger reconciles with call records | yes |  |
| no persisted halt | yes | None |
| Stage 2 rows equal the frozen manifest | yes | 6756 |
| Stage 2 complete | yes | 0 |
| no probe shows its own target (or step 3 in Hidden/Written) | yes | 0 |
| every cue context asked of all three models once | yes | 2252 |
| independent recount equals score() | yes | 0 differing values over 432 records |
| redo, hidden_paired and mode defined on the same replies | yes |  |
