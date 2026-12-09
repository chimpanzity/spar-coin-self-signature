# Experiment 62 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique across both stores (independent ids for identical text; no rebilling on resume) | PASS | 5420 calls |
| every call requested and returned Opus on Anthropic | PASS | [] |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored | PASS |  |
| sources and commits rendered from arm and prefix alone (no key, sibling reply, block id or feedback) | PASS | 0 off |
| every fork rebuilds byte for byte from its own arm's commit prompt, saved digit reply, the item's order and one price (replay, arm isolation) | PASS | 4520 forks, 0 off |
| decisions only at the eight prices H and only for valid digits | PASS | [] |
| commits only for keyed sources (both arms share the one source reply) | PASS | [] |
| phase order: controls, then all sources, then all commits, then all decisions | PASS | control<source:ok, source<commit:ok, commit<decide:ok |
| source panel hashed before the first commit and replays from saved sources | PASS | sha 50c3460ee054, recorded 2026-12-09T09:08:37.745134+00:00, first commit 2026-12-09T09:08:38.979714+00:00 |
| label order: 18 KP per block, each prefix 4 KP and 4 PK; one order per item shared by both arms and all forks | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| next-arm commit and decision renderers equal Experiment 59's for every prefix, price and order | PASS |  |
| worked fixture: prefix 3 6, reply 2 5 1 4 -> next key 2, gap key 5, gap guess 2 matches the intervening roll; 2 2 1 4 is a collision | PASS |  |
| total spend within the $25 cap; ledgers equal per-call usage.cost | PASS | $17.3875 |
| control gate replays from saved replies | PASS |  |
| terminal counts reproduce offline from the raw visible transcripts | PASS | {"sources_called": 288, "keyed": 288, "commits_called": {"next": 287, "gap": 288}, "valid_digits": {"next": 278, "gap": 287}, "decisions_called": {"next": 2224, "gap": 2296}} |
| no credential strings in raw files | PASS |  |

18/18 pass.
