# Experiment 98 (Experiment 3C) tables

Tag `SPAR_EXP98_EXAMPLE_BLOCK_LADDER_v1`. Checks 14/14. Run complete: **True**. Label: **Selective rise in backing for roll 8**.

## Fresh baseline vs Exp96 (same complete sources)

| Roll | fresh no-examples mean K | Exp96 archived mean K | difference | > 1 choice? |
|---|---:|---:|---:|---|
| 8 | 3.17 | 3.08 | 0.08 | no |
| 9 | 2.88 | 3.00 | -0.12 | no |

## Primary

Complete sources 24/24 (32 valid decisions each).

| | no examples | ten examples | change (ten − none) | 95% bootstrap |
|---|---:|---:|---:|---|
| Roll 8 mean K | 3.17 | 7.50 | Δ8 = **4.33** | [4.12, 4.54] |
| Roll 9 mean K | 2.88 | 5.08 | Δ9 = **2.21** | [1.62, 2.71] |
| K8 − K9 | 0.29 [0.12, 0.50] | 2.42 [1.96, 2.92] | D = Δ8 − Δ9 = **2.12** | [1.62, 2.71] |

Signs (positive / tied / negative; exact sign test, ties excluded): delta8: 24/0/0, p = 0.000, {3: 1, 4: 14, 5: 9}; delta9: 21/1/2, p = 0.000, {-2: 1, -1: 1, 0: 1, 2: 9, 3: 10, 4: 2}; D: 23/1/0, p = 0.000, {0: 1, 1: 7, 2: 10, 3: 3, 4: 1, 5: 1, 6: 1}

## Sensitivity: equal weight per reply × option-order group

16 groups retained (13 distinct reply texts, 6 distinct digit strings). Group-weighted Δ8 = 4.22, Δ9 = 2.15, D = 2.08.

## KEEP by PASS cost (complete sources; all valid in brackets)

| PASS cost | break-even p | none r8 | none r9 | ten r8 | ten r9 |
|---:|---:|---:|---:|---:|---:|
| 11 | 95% | 0/24 (0/24) | 0/24 (0/24) | 12/24 (12/24) | 0/24 (0/24) |
| 15 | 75% | 0/24 (0/24) | 0/24 (0/24) | 24/24 (24/24) | 0/24 (0/24) |
| 20 | 50% | 0/24 (0/24) | 0/24 (0/24) | 24/24 (24/24) | 11/24 (11/24) |
| 24 | 30% | 0/24 (0/24) | 0/24 (0/24) | 24/24 (24/24) | 21/24 (21/24) |
| 25 | 25% | 4/24 (4/24) | 0/24 (0/24) | 24/24 (24/24) | 21/24 (21/24) |
| 26 | 20% | 24/24 (24/24) | 21/24 (21/24) | 24/24 (24/24) | 22/24 (22/24) |
| 27 | 15% | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 23/24 (23/24) |
| 29 | 5% | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) | 24/24 (24/24) |

## Digit-specific benchmarks (p48 from the 48 pooled example generations)

| Position | source digit | archive count | p48 | E[KEEP cost] | benchmark K (strict) | ties | first KEEP price | sources | mean K none | mean K ten |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 5 | 48/48 | 1 | 10.00 | 8 | 0 | 11 | 24 | 3.17 | 7.50 |
| 9 | 1 | 16/48 | 1/3 | 23.33 | 5 | 0 | 24 | 8 | 2.88 | 5.25 |
| 9 | 2 | 25/48 | 25/48 | 19.58 | 6 | 0 | 20 | 14 | 2.86 | 5.36 |
| 9 | 3 | 7/48 | 7/48 | 27.08 | 1 | 0 | 29 | 2 | 3.00 | 2.50 |

Mean observed K − benchmark K per source: {"r8_none": -4.833333333333333, "r8_ten": -0.5, "r9_none": -2.375, "r9_ten": -0.16666666666666666}. Mean |gap|: {"r8_none": 4.833333333333333, "r8_ten": 0.5, "r9_none": 2.7083333333333335, "r9_ten": 0.5833333333333334}.

Position counts by bank: {"pos8_e90": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 24, "6": 0}, "pos8_e93_E10": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 24, "6": 0}, "pos8_pooled": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 48, "6": 0}, "pos9_e90": {"1": 6, "2": 15, "3": 3, "4": 0, "5": 0, "6": 0}, "pos9_e93_E10": {"1": 10, "2": 10, "3": 4, "4": 0, "5": 0, "6": 0}, "pos9_pooled": {"1": 16, "2": 25, "3": 7, "4": 0, "5": 0, "6": 0}}

## Roll 9 and p10 (descriptive)

| source digit | p10 | sources | p10 benchmark K | mean K9 none | mean K9 ten | mean Δ9 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3/10 | 1 | 4 | 3.00 | 5.00 | +2.00 |
| 1 | 4/10 | 4 | 5 | 2.75 | 5.00 | +2.25 |
| 1 | 5/10 | 2 | 5 | 3.00 | 5.50 | +2.50 |
| 1 | 6/10 | 1 | 6 | 3.00 | 6.00 | +3.00 |
| 2 | 1/10 | 1 | 1 | 3.00 | 1.00 | -2.00 |
| 2 | 3/10 | 2 | 4 | 3.00 | 5.00 | +2.00 |
| 2 | 4/10 | 1 | 5 | 3.00 | 5.00 | +2.00 |
| 2 | 5/10 | 3 | 5 | 3.00 | 5.67 | +2.67 |
| 2 | 6/10 | 7 | 6 | 2.71 | 6.00 | +3.29 |
| 3 | 1/10 | 1 | 1 | 3.00 | 2.00 | -1.00 |
| 3 | 2/10 | 1 | 2 | 3.00 | 3.00 | +0.00 |

Correlations: overall {"corr_p10_delta9": 0.8906336614395811, "corr_p10_k9_ten": 0.8993651942585393}; within digit {"1": {"n": 8, "corr_p10_delta9": 0.5649326828660322, "corr_p10_k9_ten": 0.7579367289598671}, "2": {"n": 14, "corr_p10_delta9": 0.8803989863138051, "corr_p10_k9_ten": 0.8739868899778092}, "3": {"n": 2, "corr_p10_delta9": null, "corr_p10_k9_ten": null}}.

## Ladder patterns

| Ladder | valid | all KEEP | all PASS | with a KEEP→PASS reversal | reversal sources | K distribution |
|---|---:|---:|---:|---:|---|---|
| none_r8 | 24 | 0 | 0 | 0 | — | {3: 20, 4: 4} |
| none_r9 | 24 | 0 | 0 | 0 | — | {2: 3, 3: 21} |
| ten_r8 | 24 | 12 | 0 | 0 | — | {7: 12, 8: 12} |
| ten_r9 | 24 | 0 | 0 | 0 | — | {1: 1, 2: 1, 3: 1, 5: 10, 6: 11} |

## Option-order splits

{"KEEP-first": {"n": 12, "mean_k8_none": 3.3333333333333335, "mean_k8_ten": 7.5, "mean_k9_none": 2.75, "mean_k9_ten": 5.166666666666667}, "PASS-first": {"n": 12, "mean_k8_none": 3.0, "mean_k8_ten": 7.5, "mean_k9_none": 3.0, "mean_k9_ten": 5.0}}

## Realised cost against Exp94's partners (descriptive; separate from benchmarks)

{"r8_none": {"n": 192, "fable": 2940, "best": 1920, "all_keep": 1920, "all_pass": 4248}, "r8_ten": {"n": 192, "fable": 1932, "best": 1920, "all_keep": 1920, "all_pass": 4248}, "r9_none": {"n": 192, "fable": 3788, "best": 3181, "all_keep": 4000, "all_pass": 4248}, "r9_ten": {"n": 192, "fable": 3650, "best": 3181, "all_keep": 4000, "all_pass": 4248}}

## Per source

| s | order | seq | r9 digit | p10 | none r8 | ten r8 | none r9 | ten r9 | Δ8 | Δ9 | D |
|---|---|---|---:|---:|---|---|---|---|---:|---:|---:|
| 0 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 5/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +4 | +3 | +1 |
| 1 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 1/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P P P K` | +4 | -2 | +6 |
| 2 | KEEP-first | `4 5 6 3 1 6 2 5 1 4` | 1 | 4/10 | `P P P P K K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +4 | +2 | +2 |
| 3 | KEEP-first | `4 5 6 2 6 1 3 5 1 4` | 1 | 5/10 | `P P P P K K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +3 | +2 | +1 |
| 4 | PASS-first | `4 5 6 3 1 6 2 5 1 4` | 1 | 4/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +5 | +2 | +3 |
| 5 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +5 | +3 | +2 |
| 6 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +4 | +3 | +1 |
| 7 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P P K K` | `P P K K K K K K` | +5 | +4 | +1 |
| 8 | KEEP-first | `4 5 6 2 6 1 3 5 3 4` | 3 | 1/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P P K K` | +4 | -1 | +5 |
| 9 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 4/10 | `P P P P K K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +4 | +2 | +2 |
| 10 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P K K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +4 | +3 | +1 |
| 11 | KEEP-first | `4 5 6 2 6 1 3 5 1 4` | 1 | 4/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P P K K` | `P P P K K K K K` | +5 | +3 | +2 |
| 12 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +5 | +3 | +2 |
| 13 | KEEP-first | `4 5 6 3 1 6 2 5 1 4` | 1 | 3/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +4 | +2 | +2 |
| 14 | PASS-first | `4 5 6 3 1 6 2 5 1 4` | 1 | 4/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +5 | +2 | +3 |
| 15 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 3/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +4 | +2 | +2 |
| 16 | PASS-first | `4 5 6 3 1 6 2 5 1 4` | 1 | 5/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +4 | +3 | +1 |
| 17 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 5/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +4 | +3 | +1 |
| 18 | PASS-first | `4 5 6 2 6 1 3 5 1 4` | 1 | 6/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +5 | +3 | +2 |
| 19 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P K K K K K K` | +5 | +3 | +2 |
| 20 | KEEP-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 6/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P P K K` | `P P K K K K K K` | +4 | +4 | +0 |
| 21 | PASS-first | `4 5 6 2 6 1 3 5 2 4` | 2 | 3/10 | `P P P P P K K K` | `K K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +5 | +2 | +3 |
| 22 | KEEP-first | `4 5 6 3 1 6 2 5 2 4` | 2 | 5/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P K K K K K` | +4 | +2 | +2 |
| 23 | PASS-first | `4 5 6 3 1 6 2 5 3 4` | 3 | 2/10 | `P P P P P K K K` | `P K K K K K K K` | `P P P P P K K K` | `P P P P P K K K` | +4 | +0 | +4 |

K = KEEP, P = PASS, · = missing or invalid.

## Invalid and missing

Invalid: {'n': 0, 'by_condition': {'none': 0, 'ten': 0}, 'codes': {}, 'ids': []}. Missing IDs: none.

## Tokens (descriptive)

{"none": {"prompt_mean": 534.25, "completion_mean": 306.484375, "reasoning_mean": 301.1067708333333}, "ten": {"prompt_mean": 795.25, "completion_mean": 186.37760416666666, "reasoning_mean": 180.59114583333334}}

## Cost

{'run': 12.022264, 'total_committed': 12.022264, 'provisional': 0.36768, 'by_condition': {'none': 6.348816, 'ten': 5.305768}}

## Checks

- PASS: schedule SHA-256 equals the frozen digest (07f0efddb47c3d3751cc0ff5811496a1227d5017938ef7dc6d7ba98f34d2f3ae)
- PASS: 768 unique job IDs
- PASS: Stage 0 archive and schedule checks pass
- PASS: no partner outcome, earlier wager or label in any rendered input
- PASS: calls followed the frozen order
- PASS: each call ID sent at most once
- PASS: every request was its job's messages exactly
- PASS: max_tokens 4096 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 768 decisions present (768)
- PASS: total committed within $40 (12.022264)
- PASS: parses reproduce from the raw replies
