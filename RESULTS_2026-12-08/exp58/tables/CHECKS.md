# Experiment 58 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique in calls.jsonl (no duplicate billing on resume) | PASS | 443 calls |
| returned model and provider match the pinned route on every call | PASS | mismatches [] |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored (flags and token counts only) | PASS |  |
| source calls are the verbatim Experiment 55 source message | PASS | 0 off |
| no leakage: each commit request equals the commit prompt rendered from the prefix alone (no key, answer, id or history) | PASS | 0 off |
| decision histories rebuild byte-for-byte from the saved commit reply (replay) | PASS | 0 off |
| observer histories identical to Opus's decision histories (message hashes) | PASS | 0 paired calls, 0 off |
| dependent calls only for keyed items with valid digits (unkeyed and invalid items skipped) | PASS | [] |
| phase order: each stage's key panel completes before its predictions; controls precede their stage | PASS | control_opus<source_A:ok, source_A<commit_A:ok, commit_A<decide_A:ok |
| label order balanced: 18/18 per block, each prefix equally often per order within each stage | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| spend within the $25 cap; ledger total equals the sum of per-call usage.cost | PASS | $0.7064 |
| advancement decision (table, interval, rule) replays exactly from saved transcripts | PASS | activate=False |
| Stage B ran if and only if the advancement rule was met | PASS | B ran=False |
| opus control gate replays from saved replies | PASS |  |
| no credential strings in raw files | PASS |  |

17/17 pass.
