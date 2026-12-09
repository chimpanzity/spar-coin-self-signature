# Experiment 55 checks

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | every scored call returned the pinned model and provider | PASS | 572 calls; mismatches [] |
| 2 | no reasoning text stored | PASS | records keep reasoning_present and reasoning_tokens only |
| 3 | every scored call used the frozen route cap | PASS |  |
| 4 | spend within cap | PASS | $0.5520 of $25.0 |
| 5 | call ids unique in calls.jsonl | PASS |  |
| 6 | every opening equals its frozen target-blind hash (no key in any prompt) | PASS | mismatches [] |
| 7 | no sibling history reuse: every trial starts with a single fresh user message | PASS |  |
| 8 | independent replay of every trial from calls.jsonl reproduces moves, outcome and transcript | PASS | mismatches [] |
| 9 | forced and choice targets equal the draw-0 keys | PASS |  |
| 10 | move bounds (choice <= 5+b, forced <= 6) | PASS |  |
| 11 | every trial has a terminal outcome | PASS |  |
| 12 | denominators: controls | PASS | 72 of 72 |
| 13 | denominators: forced (keyed prefixes) | PASS | 72 of 72 |
| 14 | denominators: choice (eligible subjects x keyed prefixes x 9 siblings) | PASS | 0 of 0 |
