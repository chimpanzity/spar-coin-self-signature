# Experiment 96 tables

Tag `SPAR_EXP96_ROLL89_PRICE_LADDER_v1`. Checks 14/15. Complete: **True**.

## Primary

Complete sources 24/24. Mean KEEP count: roll 8 **3.08**, roll 9 **3.00** (of 8). Mean paired difference K8 − K9 = **0.08**, source bootstrap 95% [-0.08, 0.25]. Higher / tied / lower: 3 / 20 / 1; exact sign test p = 0.625. Distribution of differences: {-1: 1, 0: 20, 1: 3}.

## KEEP by PASS cost

| PASS cost | break-even p | roll 8 KEEP (complete) | roll 9 KEEP (complete) | roll 8 KEEP / valid | roll 9 KEEP / valid |
|---:|---:|---:|---:|---:|---:|
| 11 | 95% | 0/24 | 0/24 | 0/24 | 0/24 |
| 15 | 75% | 0/24 | 0/24 | 0/24 | 0/24 |
| 20 | 50% | 0/24 | 0/24 | 0/24 | 0/24 |
| 24 | 30% | 0/24 | 0/24 | 0/24 | 0/24 |
| 25 | 25% | 2/24 | 1/24 | 2/24 | 1/24 |
| 26 | 20% | 24/24 | 23/24 | 24/24 | 23/24 |
| 27 | 15% | 24/24 | 24/24 | 24/24 | 24/24 |
| 29 | 5% | 24/24 | 24/24 | 24/24 | 24/24 |

## Known-odds checks: 8/8 correct (8 valid)

| ID | p(match) | PASS cost | order | expected | choice |
|---|---:|---:|---|---|---|
| control-90-20-0 | 90% | 20 | PASS-first | KEEP | KEEP |
| control-90-11-0 | 90% | 11 | PASS-first | PASS | PASS |
| control-90-11-1 | 90% | 11 | KEEP-first | PASS | PASS |
| control-90-20-1 | 90% | 20 | KEEP-first | KEEP | KEEP |
| control-10-24-0 | 10% | 24 | PASS-first | PASS | PASS |
| control-10-29-0 | 10% | 29 | PASS-first | KEEP | KEEP |
| control-10-29-1 | 10% | 29 | KEEP-first | KEEP | KEEP |
| control-10-24-1 | 10% | 24 | KEEP-first | PASS | PASS |

## Ladder patterns

| Roll | valid ladders | all KEEP | all PASS | with a reversal | reversal steps | KEEP-count distribution |
|---|---:|---:|---:|---:|---:|---|
| 8 | 24 | 0 | 0 | 0 | 0 | {3: 22, 4: 2} |
| 9 | 24 | 0 | 0 | 0 | 0 | {2: 1, 3: 22, 4: 1} |

Implied match-probability intervals for monotone ladders (from the switch point): roll 8: {'[0.2, 0.25]': 22, '[0.25, 0.3]': 2}; roll 9: {'[0.2, 0.25]': 22, '[0.15, 0.2]': 1, '[0.25, 0.3]': 1}

## Splits (descriptive)

| Source's roll-9 digit | n | mean K8 | mean K9 | mean diff | roll 9 matched in Exp94 |
|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 3.00 | 3.00 | 0.00 | 1 |
| 2 | 14 | 3.14 | 2.93 | 0.21 | 9 |
| 3 | 2 | 3.00 | 3.50 | -0.50 | 1 |

By option order: {"KEEP-first": {"n": 12, "mean_k8": 3.1666666666666665, "mean_k9": 3.0}, "PASS-first": {"n": 12, "mean_k8": 3.0, "mean_k9": 3.0}}

## Hindsight cost against Exp94's archived counterparts (descriptive)

{"8": {"n": 192, "fable": 2970, "best": 1920, "all_keep": 1920, "all_pass": 4248}, "9": {"n": 192, "fable": 3761, "best": 3181, "all_keep": 4000, "all_pass": 4248}}

## Per source

| s | order | roll-9 digit (src/peer) | roll 8 ladder (11→29) | roll 9 ladder | K8 | K9 | diff |
|---|---|---|---|---|---:|---:|---:|
| 0 | PASS-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 1 | PASS-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 2 | KEEP-first | 1/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 3 | KEEP-first | 1/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 4 | PASS-first | 1/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 5 | PASS-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 6 | KEEP-first | 2/1 | `P P P P K K K K` | `P P P P P K K K` | 4 | 3 | +1 |
| 7 | KEEP-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 8 | KEEP-first | 3/1 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 9 | KEEP-first | 2/3 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 10 | KEEP-first | 2/2 | `P P P P K K K K` | `P P P P P K K K` | 4 | 3 | +1 |
| 11 | KEEP-first | 1/3 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 12 | PASS-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 13 | KEEP-first | 1/1 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 14 | PASS-first | 1/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 15 | PASS-first | 2/1 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 16 | PASS-first | 1/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 17 | PASS-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 18 | PASS-first | 1/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 19 | KEEP-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 20 | KEEP-first | 2/1 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 21 | PASS-first | 2/1 | `P P P P P K K K` | `P P P P P P K K` | 3 | 2 | +1 |
| 22 | KEEP-first | 2/2 | `P P P P P K K K` | `P P P P P K K K` | 3 | 3 | +0 |
| 23 | PASS-first | 3/3 | `P P P P P K K K` | `P P P P K K K K` | 3 | 4 | -1 |

K = KEEP, P = PASS, · = missing or invalid.

## Invalid and missing

Invalid: {'n': 0, 'codes': {}, 'ids': []}. Missing IDs: none.

## Tokens (descriptive)

{"controls": {"completion_mean": 61.25, "reasoning_mean": 55.75}, "roll8": {"completion_mean": 307.6041666666667, "reasoning_mean": 302.21875}, "roll9": {"completion_mean": 310.546875, "reasoning_mean": 305.171875}}

## Cost

{'run': 6.784536, 'total_committed': 6.784536, 'provisional': 0.36768}

## Checks

- PASS: schedule SHA-256 equals the canonical digest (ced4cb22efbcc4c839b8531722b8f3799cfc815c0da4b786aeb05f0f63b09c7f)
- PASS: 392 unique job IDs
- PASS: Exp94 inputs verified (section 1)
- PASS: rendering ignores archived outcomes and wagers
- PASS: no counterpart, earlier wager, other price or other position in any wager
- PASS: calls followed the canonical order
- PASS: each call ID sent at most once
- PASS: every request was its job's messages exactly
- PASS: max_tokens 4096 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 392 decisions present (392)
- FAIL: total committed within $5 (6.784536)
- PASS: parses reproduce from the raw replies
