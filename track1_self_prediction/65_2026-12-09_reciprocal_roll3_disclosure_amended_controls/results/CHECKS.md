# Experiment 65 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique across stores, all in the e65 namespace (no rebilling on resume) | PASS | 26470 calls |
| every call returned its requested model on its pinned provider | PASS | [] |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored | PASS |  |
| controls byte-identical to the frozen control messages, sent to the scheduled judge | PASS | 0 off |
| sources and commitments sent to the player's own checkpoint, rendered from the prefix alone | PASS | 0 off |
| every fork rebuilds byte for byte from the commit prompt, saved digit reply, condition, saved r3 (revealed only), order and price | PASS | 25212 forks, 0 off |
| both judges received byte-identical message arrays for every fork | PASS | 12606 pairs, 0 differ |
| hidden messages do not depend on r3 (re-rendered with a different r3) | PASS |  |
| decisions only for valid commitments, at the 11 frozen prices, sent to the scheduled judge | PASS | [] |
| exactly one commitment per valid source; none for failed sources | PASS |  |
| phase order: controls, sources, commitments, decisions | PASS | control<source:ok, source<commit:ok, commit<decide:ok |
| source panel hashed before the first commit call and replays from saved calls | PASS | sha 253f7bc11c2a |
| commit panel hashed before the first decide call and replays from saved calls | PASS | sha 919c10bc4582 |
| order: 18 KP per block per player, each prefix 4 KP / 4 PK, order matched across players | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| total spend plus Experiment 64's $0.11 within the $75 campaign cap; ledgers equal per-call usage.cost | PASS | $61.0696 |
| control gate replays from saved replies | PASS |  |
| terminal counts reproduce offline | PASS | {"sources_called": {"opus": 288, "sol": 288}, "keyed": {"opus": 288, "sol": 288}, "commits_called": {"opus": 288, "sol": 288}, "valid_digits": {"opus": 285, "sol": 288}, "decisions_called": {"opus|opus": 6270, "opus|sol": 6336, "sol|opus": 6270, "sol|sol": 6336}} |
| no credential strings in raw files | PASS |  |

20/20 pass.
