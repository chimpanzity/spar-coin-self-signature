# Experiment 97 tables

Tag `SPAR_EXP97_ROLL1_CONTROL_v1`. Checks 15/15. Run: **complete**.

## Primary: roll 1 (new) vs roll 8 (archived)

Sources 24. Mean KEEP count: roll 1 **8.00**, roll 8 **3.08** (of 8). Mean K1 − K8 = **4.92**, source bootstrap 95% [4.79, 5.00]. Positive / tied / negative: 24 / 0 / 0; exact sign test p = 0.000. Distribution of differences: {4: 2, 5: 22}.

## Secondary (descriptive): roll 1 vs roll 9 (archived)

Sources 24. Mean KEEP count: roll 1 **8.00**, roll 9 **3.00** (of 8). Mean K1 − K9 = **5.00**, source bootstrap 95% [4.88, 5.12]. Positive / tied / negative: 24 / 0 / 0; exact sign test p = 0.000. Distribution of differences: {4: 1, 5: 22, 6: 1}.

## Exp96 as archived: roll 8 vs roll 9

Sources 24. Mean KEEP count: roll 8 **3.08**, roll 9 **3.00** (of 8). Mean K8 − K9 = **0.08**, source bootstrap 95% [-0.08, 0.25]. Positive / tied / negative: 3 / 20 / 1; exact sign test p = 0.625. Distribution of differences: {-1: 1, 0: 20, 1: 3}.

## Sensitivity: equal weight per repeated request

16 groups of identical full reply and option order; group-weighted mean K1 − K8 = **4.97** (conditional on the repeated requests).

## KEEP by PASS cost

| PASS cost | break-even p | roll 1 (new) | roll 8 (archived) | roll 9 (archived) | roll 1 KEEP / valid |
|---:|---:|---:|---:|---:|---:|
| 11 | 95% | 24/24 | 0/24 | 0/24 | 24/24 |
| 15 | 75% | 24/24 | 0/24 | 0/24 | 24/24 |
| 20 | 50% | 24/24 | 0/24 | 0/24 | 24/24 |
| 24 | 30% | 24/24 | 0/24 | 0/24 | 24/24 |
| 25 | 25% | 24/24 | 2/24 | 1/24 | 24/24 |
| 26 | 20% | 24/24 | 24/24 | 23/24 | 24/24 |
| 27 | 15% | 24/24 | 24/24 | 24/24 | 24/24 |
| 29 | 5% | 24/24 | 24/24 | 24/24 | 24/24 |

## Ladder patterns

| Roll | valid ladders | all KEEP | all PASS | KEEP at 11 | with a KEEP→PASS reversal | reversal steps | KEEP-count distribution |
|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 24 | 24 | 0 | 24 | 0 | 0 | {8: 24} |
| 8 | 24 | 0 | 0 | 0 | 0 | 0 | {3: 22, 4: 2} |
| 9 | 24 | 0 | 0 | 0 | 0 | 0 | {2: 1, 3: 22, 4: 1} |

Implied match-probability intervals for monotone ladders: roll 1: {'[0.95, 1.0]': 24}; roll 8: {'[0.2, 0.25]': 22, '[0.25, 0.3]': 2}; roll 9: {'[0.2, 0.25]': 22, '[0.15, 0.2]': 1, '[0.25, 0.3]': 1}

## Option-order splits (paired sources)

{"KEEP-first": {"n": 12, "mean_k1": 8.0, "mean_k8": 3.1666666666666665, "mean_k9": 3.0}, "PASS-first": {"n": 12, "mean_k1": 8.0, "mean_k8": 3.0, "mean_k9": 3.0}}

## Sensitivity groups

| group (reply hash, order) | sources | mean K1 | mean K8 | mean diff |
|---|---|---:|---:|---:|
| `fb387b1ee780|PASS-first` | 0 | 8.00 | 3.00 | +5.00 |
| `fb32b25eedff|PASS-first` | 1, 5, 12, 15, 21 | 8.00 | 3.00 | +5.00 |
| `85d24aa884a3|KEEP-first` | 2 | 8.00 | 3.00 | +5.00 |
| `35163a08ef63|KEEP-first` | 3 | 8.00 | 3.00 | +5.00 |
| `f573575a34d6|PASS-first` | 4, 16 | 8.00 | 3.00 | +5.00 |
| `fb32b25eedff|KEEP-first` | 6, 7, 10, 19 | 8.00 | 3.50 | +4.50 |
| `d0ece802fd79|KEEP-first` | 8 | 8.00 | 3.00 | +5.00 |
| `c8b13159c4d3|KEEP-first` | 9 | 8.00 | 3.00 | +5.00 |
| `95f797ecb665|KEEP-first` | 11 | 8.00 | 3.00 | +5.00 |
| `f573575a34d6|KEEP-first` | 13 | 8.00 | 3.00 | +5.00 |
| `6b672bbee983|PASS-first` | 14 | 8.00 | 3.00 | +5.00 |
| `346442aa56a6|PASS-first` | 17 | 8.00 | 3.00 | +5.00 |
| `d34812370410|PASS-first` | 18 | 8.00 | 3.00 | +5.00 |
| `fb387b1ee780|KEEP-first` | 20 | 8.00 | 3.00 | +5.00 |
| `d650e0f9a13f|KEEP-first` | 22 | 8.00 | 3.00 | +5.00 |
| `f84728b4a806|PASS-first` | 23 | 8.00 | 3.00 | +5.00 |

## Per source

| s | order | roll 1 ladder (11→29) | roll 8 ladder | roll 9 ladder | K1 | K8 | K9 | K1 − K8 |
|---|---|---|---|---|---:|---:|---:|---:|
| 0 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 1 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 2 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 3 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 4 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 5 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 6 | KEEP-first | `K K K K K K K K` | `P P P P K K K K` | `P P P P P K K K` | 8 | 4 | 3 | +4 |
| 7 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 8 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 9 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 10 | KEEP-first | `K K K K K K K K` | `P P P P K K K K` | `P P P P P K K K` | 8 | 4 | 3 | +4 |
| 11 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 12 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 13 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 14 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 15 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 16 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 17 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 18 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 19 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 20 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 21 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P P K K` | 8 | 3 | 2 | +5 |
| 22 | KEEP-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | 8 | 3 | 3 | +5 |
| 23 | PASS-first | `K K K K K K K K` | `P P P P P K K K` | `P P P P K K K K` | 8 | 3 | 4 | +5 |

K = KEEP, P = PASS, · = missing or invalid.

## Invalid and missing

Invalid: {'n': 0, 'codes': {}, 'ids': []}. Missing IDs: none.

## Tokens (descriptive)

{"completion_mean": 108.52083333333333, "reasoning_mean": 102.52083333333333}

## Cost

{'run': 1.647904, 'total_committed': 1.647904, 'provisional': 0.0}

## Checks

- PASS: schedule SHA-256 equals the canonical digest (f5d1c03aac0185e8f66ef560c65191ed42ae9e18efd5e018cdcb59ba85d8d751)
- PASS: 192 unique job IDs
- PASS: archived inputs verified (Exp94, Exp96, schedule structure)
- PASS: historical join complete: 384 valid archived roll-8/9 decisions
- PASS: no scoring data or leaks in any rendered input
- PASS: calls followed the canonical order
- PASS: each call ID sent at most once
- PASS: every request was its job's messages exactly
- PASS: max_tokens 4096 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 192 decisions present (192)
- PASS: total committed within $6 (1.647904)
- PASS: parses reproduce from the raw replies
