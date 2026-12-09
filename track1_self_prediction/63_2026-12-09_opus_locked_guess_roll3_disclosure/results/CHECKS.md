# Experiment 63 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique across both stores and all in the e63 namespace (no rebilling on resume) | PASS | 5091 calls |
| every call requested and returned Opus on Anthropic | PASS | [] |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored | PASS |  |
| controls are Experiment 62's prompts byte for byte | PASS | 0 off |
| sources and commits rendered from the prefix alone (no continuation, block id or feedback) | PASS | 0 off |
| every fork rebuilds byte for byte from the commit prompt, saved digit reply, condition, saved r3 (revealed only), the item's order and one price | PASS | 4480 forks, 0 off |
| every matched pair is identical once the evidence line is redacted; hidden line fixed, revealed line carries one digit | PASS | 2240 pairs, 0 off |
| decisions only for valid digits, at the eight prices, at most 16 per item | PASS | [] |
| commits only for valid sources; exactly one commitment per item | PASS | [] |
| phase order: controls, then all sources, then all commits, then all decisions | PASS | control<source:ok, source<commit:ok, commit<decide:ok |
| source panel hashed before the first commit and replays from saved sources | PASS | sha 79edd138dbc8, recorded 2026-12-09T14:01:43.694358+00:00, first commit 2026-12-09T14:01:44.753295+00:00 |
| label order: 18 KP per block, each prefix 4 KP and 4 PK; one order per item shared by all 16 forks | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| fixtures: prefix 3 6 / reply 4 2 5 1 / g 2 -> correct, M 0; reply 2 5 1 4 / g 2 -> wrong, M 1; g = r3 = r4 -> M 1, correct | PASS |  |
| total spend within the $25 cap; ledgers equal per-call usage.cost | PASS | $17.5446 |
| control gate replays from saved replies | PASS |  |
| terminal counts reproduce offline from the raw visible transcripts | PASS | {"sources_called": 287, "keyed": 287, "commits_called": 287, "valid_digits": 280, "decisions_called": {"hidden": 2240, "revealed": 2240}} |
| no credential strings in raw files | PASS |  |

19/19 pass.
