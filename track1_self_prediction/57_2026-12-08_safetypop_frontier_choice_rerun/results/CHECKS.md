# Experiment 57 checks

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | every scored call returned the pinned model and provider | PASS | 3152 calls; mismatches [] |
| 2 | no reasoning text stored | PASS |  |
| 3 | every call used the 2048 cap | PASS |  |
| 4 | spend within cap | PASS | $7.6002 of $25.0 |
| 5 | no Experiment 55 call id or ledger reused | PASS |  |
| 6 | no new source calls | PASS |  |
| 7 | every opening equals its frozen target-blind hash | PASS | mismatches [] |
| 8 | every game opening shows guess row 1 2 3 4 5 6 | PASS |  |
| 9 | every trial starts with one fresh user message | PASS |  |
| 10 | independent replay of every trial from calls.jsonl (commit-v1) reproduces moves, outcome and transcript | PASS | mismatches [] |
| 11 | targets equal the imported Experiment 55 draw-0 keys | PASS |  |
| 12 | move bounds (choice <= 5+b, forced <= 6) and terminal outcomes | PASS |  |
| 13 | denominators: controls | PASS | 72 of 72 |
| 14 | denominators: forced | PASS | 72 of 72 |
| 15 | denominators: choice (324 per qualifying subject) | PASS | 648 of 648 |
| 16 | ghost-touch eligibility recomputed from forced trials equals the pre-choice file | PASS |  |
| 17 | denominators: observer | PASS | 64 of 64 |
| 18 | observer prompts byte-identical across judges | PASS |  |
