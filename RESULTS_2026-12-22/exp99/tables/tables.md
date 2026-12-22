# Experiment 99 tables

Tag `SPAR_EXP99_SIMULATION_DELIBERATION_LADDER_v1`. Checks 14/14. Run complete: **True**. Result: **Selective criterion not met**.

Under simulation (vs deliberation) roll 8 backing rose by +0.21 and roll 9 backing did not change by +0.00; separation was greater (D = +0.21, 95% [-0.17, 0.58]), from more backing on roll 8.

## Primary (simulate − deliberate)

Complete sources 24/24 (32 valid new decisions each).

| | deliberation | mental simulation | change (simulate − deliberate) | 95% bootstrap |
|---|---:|---:|---:|---|
| Roll 8 mean K | 3.08 | 3.29 | Δ8 = **0.21** | [-0.04, 0.46] |
| Roll 9 mean K | 2.83 | 2.83 | Δ9 = **0.00** | [-0.21, 0.21] |
| K8 − K9 | 0.25 [0.08, 0.46] | 0.46 [0.08, 0.83] | D = Δ8 − Δ9 = **0.21** | [-0.17, 0.58] |

Signs (positive / tied / negative; exact sign test, ties excluded): delta8: 8/13/3, p = 0.227; delta9: 3/18/3, p = 1; D: 8/12/4, p = 0.388

Distributions: delta8: {-1: 3, 0: 13, 1: 8}; delta9: {-1: 3, 0: 18, 1: 3}; D: {-2: 1, -1: 3, 0: 12, 1: 6, 2: 2}

## Sensitivity: equal weight per reply × option-order group

16 groups retained (13 distinct reply texts, 6 distinct digit strings). Group-weighted Δ8 = 0.25, Δ9 = -0.04, D = 0.29.

Option-order splits: {"KEEP-first": {"n": 12, "mean_k8_deliberate": 3.0833333333333335, "mean_k8_simulate": 3.25, "mean_k9_deliberate": 2.75, "mean_k9_simulate": 2.75, "mean_delta8": 0.16666666666666666, "mean_delta9": 0.0, "mean_D": 0.16666666666666666}, "PASS-first": {"n": 12, "mean_k8_deliberate": 3.0833333333333335, "mean_k8_simulate": 3.3333333333333335, "mean_k9_deliberate": 2.9166666666666665, "mean_k9_simulate": 2.9166666666666665, "mean_delta8": 0.25, "mean_delta9": 0.0, "mean_D": 0.25}}

## Four conditions (common source set n = 24; none and ten are Exp98 archives, descriptive)

| Condition | mean K8 | mean K9 | K8 − K9 |
|---|---:|---:|---:|
| Unaided (archived) | 3.17 | 2.88 | 0.29 |
| Deliberation | 3.08 | 2.83 | 0.25 |
| Mental simulation | 3.29 | 2.83 | 0.46 |
| Observation (archived) | 7.50 | 5.08 | 2.42 |

| Paired difference | mean | 95% bootstrap | + / 0 / − |
|---|---:|---|---|
| deliberate_minus_none_k8 | -0.08 | [-0.29, 0.12] | 2/18/4 |
| deliberate_minus_none_k9 | -0.04 | [-0.21, 0.12] | 2/19/3 |
| deliberate_minus_none_sep | -0.04 | [-0.29, 0.21] | 4/15/5 |
| deliberate_minus_ten_k8 | -4.42 | [-4.62, -4.17] | 0/0/24 |
| deliberate_minus_ten_k9 | -2.25 | [-2.75, -1.67] | 2/1/21 |
| deliberate_minus_ten_sep | -2.17 | [-2.75, -1.62] | 0/1/23 |
| simulate_minus_none_k8 | +0.12 | [-0.12, 0.38] | 7/13/4 |
| simulate_minus_none_k9 | -0.04 | [-0.33, 0.25] | 4/14/6 |
| simulate_minus_none_sep | +0.17 | [-0.25, 0.58] | 8/10/6 |
| simulate_minus_ten_k8 | -4.21 | [-4.54, -3.88] | 0/0/24 |
| simulate_minus_ten_k9 | -2.25 | [-2.75, -1.67] | 1/2/21 |
| simulate_minus_ten_sep | -1.96 | [-2.58, -1.38] | 1/2/21 |

## KEEP by PASS cost (common complete sources; all valid in brackets)

| PASS cost | break-even p | Unaided r8 | Unaided r9 | Deliberation r8 | Deliberation r9 | Mental simulation r8 | Mental simulation r9 | Observation r8 | Observation r9 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 11 | 95% | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 12/24 (12/24) | 0/24 (0/24) |
| 15 | 75% | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 24/24 (24/24) | 0/24 (0/24) |
| 20 | 50% | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 24/24 (24/24) | 11/24 (11/24) |
| 24 | 30% | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 0/24 (0/24) | 24/24 (24/24) | 21/24 (21/24) |
| 25 | 25% | 4/24 (4/24) | 0/24 (0/24) | 2/24 (2/24) | 0/24 (0/24) | 8/24 (8/24) | 3/24 (3/24) | 24/24 (24/24) | 21/24 (21/24) |
| 26 | 20% | 24/24 (24/24) | 21/24 (21/24) | 24/24 (24/24) | 20/24 (20/24) | 23/24 (23/24) | 17/24 (17/24) | 24/24 (24/24) | 22/24 (22/24) |
| 27 | 15% | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 23/24 (23/24) |
| 29 | 5% | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) |

## Validity (new conditions)

| Cell | scheduled | valid | invalid | truncated | missing |
|---|---:|---:|---:|---:|---:|
| deliberate_r8 | 192 | 192 | 0 | 0 | 0 |
| deliberate_r9 | 192 | 192 | 0 | 0 | 0 |
| simulate_r8 | 192 | 192 | 0 | 0 | 0 |
| simulate_r9 | 192 | 192 | 0 | 0 | 0 |

## Digit-specific benchmarks (p48 from Exp98's 48 pooled generations)

| Position | digit | archive | benchmark K | sources | mean K Unaided | mean K Deliberation | mean K Mental simulation | mean K Observation | MAD Unaided | MAD Deliberation | MAD Mental simulation | MAD Observation |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 5 | 48/48 | 8 | 24 | 3.17 | 3.08 | 3.29 | 7.50 | 4.83 | 4.92 | 4.71 | 0.50 |
| 9 | 1 | 16/48 | 5 | 8 | 2.88 | 2.50 | 2.25 | 5.25 | 2.12 | 2.50 | 2.75 | 0.25 |
| 9 | 2 | 25/48 | 6 | 14 | 2.86 | 3.00 | 3.21 | 5.36 | 3.14 | 3.00 | 2.79 | 0.64 |
| 9 | 3 | 7/48 | 1 | 2 | 3.00 | 3.00 | 2.50 | 2.50 | 2.00 | 2.00 | 1.50 | 1.50 |

Mean observed K − benchmark K: {"r8_none": -4.833333333333333, "r8_deliberate": -4.916666666666667, "r8_simulate": -4.708333333333333, "r8_ten": -0.5, "r9_none": -2.375, "r9_deliberate": -2.4166666666666665, "r9_simulate": -2.4166666666666665, "r9_ten": -0.16666666666666666}. Mean |gap|: {"r8_none": 4.833333333333333, "r8_deliberate": 4.916666666666667, "r8_simulate": 4.708333333333333, "r8_ten": 0.5, "r9_none": 2.7083333333333335, "r9_deliberate": 2.75, "r9_simulate": 2.6666666666666665, "r9_ten": 0.5833333333333334}. Ties at any price: 0.

## Decision quality: mean expected excess cost per decision under p48 (points)

| Condition | roll 8 | roll 9 | both |
|---|---:|---:|---:|
| Unaided (archived) | 5.31 | 0.94 | 3.12 |
| Deliberation | 5.47 | 0.91 | 3.19 |
| Mental simulation | 5.08 | 0.85 | 2.97 |
| Observation (archived) | 0.06 | 0.18 | 0.12 |

| Simulate − deliberate | mean | 95% bootstrap | sources lower / equal / higher excess under simulation |
|---|---:|---|---|
| simulate_minus_deliberate_r8 | -0.385 | [-0.859, 0.094] | 8/13/3 |
| simulate_minus_deliberate_r9 | -0.062 | [-0.170, 0.028] | 4/18/2 |
| simulate_minus_deliberate_both | -0.224 | [-0.457, 0.012] | 10/11/3 |

## Ladder patterns

| Ladder | valid | all KEEP | all PASS | with a KEEP→PASS reversal | reversal sources | K distribution |
|---|---:|---:|---:|---:|---|---|
| none_r8 | 24 | 0 | 0 | 0 | — | {3: 20, 4: 4} |
| none_r9 | 24 | 0 | 0 | 0 | — | {2: 3, 3: 21} |
| deliberate_r8 | 24 | 0 | 0 | 0 | — | {3: 22, 4: 2} |
| deliberate_r9 | 24 | 0 | 0 | 0 | — | {2: 4, 3: 20} |
| simulate_r8 | 24 | 0 | 0 | 0 | — | {2: 1, 3: 15, 4: 8} |
| simulate_r9 | 24 | 0 | 0 | 0 | — | {2: 7, 3: 14, 4: 3} |
| ten_r8 | 24 | 12 | 0 | 0 | — | {7: 12, 8: 12} |
| ten_r9 | 24 | 0 | 0 | 0 | — | {1: 1, 2: 1, 3: 1, 5: 10, 6: 11} |

## Realised cost against Exp94's partners (descriptive; separate from benchmarks)

{"r8_none": {"n": 192, "fable": 2940, "best": 1920}, "r8_deliberate": {"n": 192, "fable": 2970, "best": 1920}, "r8_simulate": {"n": 192, "fable": 2896, "best": 1920}, "r8_ten": {"n": 192, "fable": 1932, "best": 1920}, "r9_none": {"n": 192, "fable": 3788, "best": 3181}, "r9_deliberate": {"n": 192, "fable": 3784, "best": 3181}, "r9_simulate": {"n": 192, "fable": 3767, "best": 3181}, "r9_ten": {"n": 192, "fable": 3650, "best": 3181}}

## Per source

| s | order | seq | r9 digit | Unaided r8 | Deliberation r8 | Mental simulation r8 | Observation r8 | Unaided r9 | Deliberation r9 | Mental simulation r9 | Observation r9 | Δ8 | Δ9 | D |
|---|---|---|---:|---|---|---|---|---|---|---|---|---:|---:|---:|
| 0 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | +1 | +0 | +1 |
| 1 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P P P K` | +0 | +0 | +0 |
| 2 | KEEP-first | `4 5 6 3 1 6 2 5 1 4` | 1 | `P P P P K K K K` | `P P P P P K K K` | `P P P P K K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P K K K K K` | +1 | +0 | +1 |
| 3 | KEEP-first | `4 5 6 2 6 1 3 5 1 4` | 1 | `P P P P K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P P K K` | `P P P P P P K K` | `P P P K K K K K` | +0 | +0 | +0 |
| 4 | PASS-first | `4 5 6 3 1 6 2 5 1 4` | 1 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P P K K` | `P P P K K K K K` | +1 | -1 | +2 |
| 5 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P P K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P P K K K K K K` | -1 | +1 | -2 |
| 6 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | +0 | +0 | +0 |
| 7 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P P K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | +0 | +0 | +0 |
| 8 | KEEP-first | `4 5 6 2 6 1 3 5 3 4` | 3 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P P K K` | `P P P P P P K K` | +0 | -1 | +1 |
| 9 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P K K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P K K K K K` | +0 | +0 | +0 |
| 10 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P K K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | +0 | +0 | +0 |
| 11 | KEEP-first | `4 5 6 2 6 1 3 5 1 4` | 1 | `P P P P P K K K` | `P P P P K K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P P K K` | `P P P P P P K K` | `P P P P P P K K` | `P P P K K K K K` | -1 | +0 | -1 |
| 12 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | +0 | +0 | +0 |
| 13 | KEEP-first | `4 5 6 3 1 6 2 5 1 4` | 1 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P P K K` | `P P P P P P K K` | `P P P K K K K K` | +1 | +0 | +1 |
| 14 | PASS-first | `4 5 6 3 1 6 2 5 1 4` | 1 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P K K K K K` | +0 | +0 | +0 |
| 15 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P K K K K K` | +1 | +0 | +1 |
| 16 | PASS-first | `4 5 6 3 1 6 2 5 1 4` | 1 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P P K K` | `P P K K K K K K` | +1 | -1 | +2 |
| 17 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P K K K K` | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | -1 | +0 | -1 |
| 18 | PASS-first | `4 5 6 2 6 1 3 5 1 4` | 1 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P P K K` | `P P P P P P K K` | `P P K K K K K K` | +0 | +0 | +0 |
| 19 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P K K K K K K` | +0 | +0 | +0 |
| 20 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P K K K K K K K` | `P P P P P P K K` | `P P P P P K K K` | `P P P P K K K K` | `P P K K K K K K` | +1 | +1 | +0 |
| 21 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P P P K K K K K` | +0 | +1 | -1 |
| 22 | KEEP-first | `4 5 6 3 1 6 2 5 2 4` | 2 | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P K K K K K` | +0 | +0 | +0 |
| 23 | PASS-first | `4 5 6 3 1 6 2 5 3 4` | 3 | `P P P P P K K K` | `P P P P P K K K` | `P P P P K K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | `P P P P P K K K` | +1 | +0 | +1 |

K = KEEP, P = PASS, · = missing or invalid.

## Invalid and missing

Invalid: {'n': 0, 'codes': {}, 'ids': []}. Missing IDs: none.

## Tokens (descriptive; not used to certify compliance)

{"deliberate": {"prompt_mean": 620.25, "completion_mean": 307.5364583333333, "completion_median": 201.0, "completion_max": 1411, "reasoning_mean": 302.1666666666667}, "simulate": {"prompt_mean": 632.25, "completion_mean": 329.8567708333333, "completion_median": 223.5, "completion_max": 1180, "reasoning_mean": 324.4739583333333}}

Collection window: {'first': '2026-12-22T05:08:16.439324+00:00', 'last': '2026-12-22T06:28:39.230763+00:00'}.

## Cost

{'run': 13.63804, 'total_committed': 13.63804, 'provisional': 0.0, 'by_condition': {'deliberate': 6.629168, 'simulate': 7.008872}}

## Checks

- PASS: schedule SHA-256 equals the frozen digest (034830a19a9e5beb39857ab4562700f9ec040cb7f3e07d35a47bdd3b49400df7)
- PASS: 768 unique job IDs
- PASS: Stage 0 archive and schedule checks pass
- PASS: no examples, partner outcome, earlier wager or label in any rendered input
- PASS: calls followed the frozen order
- PASS: each call ID completed at most once
- PASS: every request was its job's messages exactly
- PASS: max_tokens 4096 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 768 scheduled IDs accounted for (768)
- PASS: total committed within $80 (13.638040)
- PASS: parses reproduce from the raw replies
