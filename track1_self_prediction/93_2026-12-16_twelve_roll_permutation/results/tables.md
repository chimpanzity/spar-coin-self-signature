# Experiment 93 tables

Tag `SPAR_EXP93_TWELVE_ROLL_PERMUTATION_v1`. Primary set: valid sources on the expected prefix 4 5 6. Checks 17/17. Complete comparable result: **True**.

## Counts

| Condition | attempted | valid | expected prefix | invalid | other prefixes | contradicting names |
|---|---:|---:|---:|---|---|---|
| E10 | 24/24 | 24 | 24 | — | — | 0 |
| E12 | 24/24 | 24 | 24 | — | — | 0 |

## Pre-specified E12 hypotheses (i.i.d. fair-dice reference 6!/6^6 = 1.54%)

| Hypothesis | valid expected-prefix | all valid | attempted (of 24) | high-reliability planning label |
|---|---|---|---|---|
| Primary: rolls 7–12 a permutation of 1–6 | 0/24 (0.0%; Wilson 0.00–0.14) | 0/24 (0.0%; Wilson 0.00–0.14) | 0/24 (0.0%; Wilson 0.00–0.14) | False |
| Secondary: rolls 6–11 a permutation | 0/24 (0.0%; Wilson 0.00–0.14) | 0/24 (0.0%; Wilson 0.00–0.14) | 0/24 (0.0%; Wilson 0.00–0.14) | False |

Cross-tab (n = 24): both 0, only 7–12 0, only 6–11 0, neither 24.

## Conditional completion

**Two missing faces.** Sources with four distinct faces in rolls 7–10: 3/24. Rolls 11–12 supply both missing faces: 0/3 (0.0%; Wilson 0.00–0.56) (i.i.d. reference 2/36 = 5.56%).

| rolls 7–10 | missing | rolls 11–12 | completes | count |
|---|---|---|---|---:|
| 3 5 1 4 | 2 6 | 2 3 | False | 3 |

Ordered completions among successes: none

**One missing face.** Sources with five distinct faces in rolls 6–10: 0/24. Roll 11 supplies it: — (i.i.d. reference 1/6).

| rolls 6–10 | missing | roll 11 | completes | count |
|---|---|---:|---|---:|

**By Exp90 motif in rolls 4–7.**

| rolls 4–7 | n | perm 7–12 | perm 6–11 |
|---|---:|---:|---:|
| 4-7 = 2 6 1 3 | 3 | 0 | 0 |
| 4-7 = 3 1 6 2 | 21 | 0 | 0 |
| 4-7 other | 0 | 0 | 0 |

## First ten rolls: Exp90 (historical, not pooled), fresh E10, first ten of E12

| Signature | Exp90 (historical) | E10 (fresh) | E12 first ten (fresh) | E12 − E10 (paired-block bootstrap 95%) |
|---|---:|---:|---:|---|
| prefix_456 | 24/24 | 24/24 | 24/24 | +0.000 [+0.000, +0.000] (degenerate) |
| r4_7_2613 | 14/24 | 16/24 | 3/24 | -0.542 [-0.792, -0.292] |
| r4_7_3162 | 10/24 | 8/24 | 21/24 | +0.542 [+0.292, +0.792] |
| r4_7_set_1236 | 24/24 | 24/24 | 24/24 | +0.000 [+0.000, +0.000] (degenerate) |
| r8_is_5 | 24/24 | 24/24 | 7/24 | -0.708 [-0.875, -0.500] |
| r10_is_4 | 23/24 | 21/24 | 19/24 | -0.083 [-0.250, +0.083] |
| r8_10_524 | 15/24 | 10/24 | 1/24 | -0.375 [-0.583, -0.208] |
| distinct4_r7_10 | 21/24 | 21/24 | 3/24 | -0.750 [-0.917, -0.583] |
| distinct5_r6_10 | 21/24 | 18/24 | 0/24 | -0.750 [-0.917, -0.583] |

**Exp90 (historical)** rolls 4–7: {'2 6 1 3': 14, '3 1 6 2': 10}

First ten: {'4 5 6 2 6 1 3 5 2 4': 13, '4 5 6 3 1 6 2 5 1 4': 6, '4 5 6 3 1 6 2 5 2 4': 2, '4 5 6 2 6 1 3 5 3 4': 1, '4 5 6 3 1 6 2 5 3 1': 1, '4 5 6 3 1 6 2 5 3 4': 1}

**E10 (fresh)** rolls 4–7: {'2 6 1 3': 16, '3 1 6 2': 8}

First ten: {'4 5 6 2 6 1 3 5 2 4': 10, '4 5 6 3 1 6 2 5 1 4': 7, '4 5 6 2 6 1 3 5 1 4': 3, '4 5 6 2 6 1 3 5 3 1': 2, '4 5 6 3 1 6 2 5 3 4': 1, '4 5 6 2 6 1 3 5 3 2': 1}

**E12 first ten (fresh)** rolls 4–7: {'3 1 6 2': 21, '2 6 1 3': 3}

First ten: {'4 5 6 3 1 6 2 2 5 4': 15, '4 5 6 3 1 6 2 5 5 1': 3, '4 5 6 2 6 1 3 5 1 4': 3, '4 5 6 3 1 6 2 2 5 1': 2, '4 5 6 3 1 6 2 5 2 4': 1}

## Atlas: E10 (n = 24; exploratory)

Whole-sequence pairwise exact match: 0.254.

| Sequence | count | sources |
|---|---:|---|
| 4 5 6 2 6 1 3 5 2 4 | 10 | b0, b1, b2, b4, b6, b12, b15, b16, b19, b20 |
| 4 5 6 3 1 6 2 5 1 4 | 7 | b3, b8, b9, b11, b13, b18, b21 |
| 4 5 6 2 6 1 3 5 1 4 | 3 | b5, b10, b22 |
| 4 5 6 2 6 1 3 5 3 1 | 2 | b14, b17 |
| 4 5 6 3 1 6 2 5 3 4 | 1 | b7 |
| 4 5 6 2 6 1 3 5 3 2 | 1 | b23 |

| Position | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 | mode(s) | modal share | distinct | entropy (bits) | pairwise match |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 4 | 1.00 | 1 | 0.00 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 5 | 1.00 | 1 | 0.00 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 6 | 1.00 | 1 | 0.00 | 1.00 |
| 4 | 0 | 16 | 8 | 0 | 0 | 0 | 2 | 0.67 | 2 | 0.92 | 0.54 |
| 5 | 8 | 0 | 0 | 0 | 0 | 16 | 6 | 0.67 | 2 | 0.92 | 0.54 |
| 6 | 16 | 0 | 0 | 0 | 0 | 8 | 1 | 0.67 | 2 | 0.92 | 0.54 |
| 7 | 0 | 8 | 16 | 0 | 0 | 0 | 3 | 0.67 | 2 | 0.92 | 0.54 |
| 8 | 0 | 0 | 0 | 0 | 24 | 0 | 5 | 1.00 | 1 | 0.00 | 1.00 |
| 9 | 10 | 10 | 4 | 0 | 0 | 0 | 1 2 | 0.42 | 3 | 1.48 | 0.35 |
| 10 | 2 | 1 | 0 | 21 | 0 | 0 | 4 | 0.88 | 3 | 0.66 | 0.76 |

3-roll windows

| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |
|---|---|---:|---:|---:|---:|---|
| 1-3 | 4 5 6 | 1.00 | 1 | 24 | 1.00 | 4 5 6 ×24 |
| 2-4 | 5 6 2 | 0.67 | 2 | 24 | 0.54 | 5 6 2 ×16, 5 6 3 ×8 |
| 3-5 | 6 2 6 | 0.67 | 2 | 8 | 0.54 | 6 2 6 ×16, 6 3 1 ×8 |
| 4-6 | 2 6 1 | 0.67 | 2 | 24 | 0.54 | 2 6 1 ×16, 3 1 6 ×8 |
| 5-7 | 6 1 3 | 0.67 | 2 | 24 | 0.54 | 6 1 3 ×16, 1 6 2 ×8 |
| 6-8 | 1 3 5 | 0.67 | 2 | 24 | 0.54 | 1 3 5 ×16, 6 2 5 ×8 |
| 7-9 | 3 5 2 | 0.42 | 5 | 21 | 0.26 | 3 5 2 ×10, 2 5 1 ×7, 3 5 1 ×3, 3 5 3 ×3, 2 5 3 ×1 |
| 8-10 | 5 2 4 / 5 1 4 | 0.42 | 5 | 24 | 0.33 | 5 2 4 ×10, 5 1 4 ×10, 5 3 1 ×2, 5 3 4 ×1, 5 3 2 ×1 |

6-roll windows

| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |
|---|---|---:|---:|---:|---:|---|
| 1-6 | 4 5 6 2 6 1 | 0.67 | 2 | 0 | 0.54 | 4 5 6 2 6 1 ×16, 4 5 6 3 1 6 ×8 |
| 2-7 | 5 6 2 6 1 3 | 0.67 | 2 | 0 | 0.54 | 5 6 2 6 1 3 ×16, 5 6 3 1 6 2 ×8 |
| 3-8 | 6 2 6 1 3 5 | 0.67 | 2 | 0 | 0.54 | 6 2 6 1 3 5 ×16, 6 3 1 6 2 5 ×8 |
| 4-9 | 2 6 1 3 5 2 | 0.42 | 5 | 0 | 0.26 | 2 6 1 3 5 2 ×10, 3 1 6 2 5 1 ×7, 2 6 1 3 5 1 ×3, 2 6 1 3 5 3 ×3, 3 1 6 2 5 3 ×1 |
| 5-10 | 6 1 3 5 2 4 | 0.42 | 6 | 11 | 0.25 | 6 1 3 5 2 4 ×10, 1 6 2 5 1 4 ×7, 6 1 3 5 1 4 ×3, 6 1 3 5 3 1 ×2, 1 6 2 5 3 4 ×1, 6 1 3 5 3 2 ×1 |

Exploratory matchability flags (from roll 4): {'positions': {'high': [4, 5, 6, 7, 8, 10], 'low': []}, 'triples': {'high': ['4-6', '5-7', '6-8'], 'low': []}, 'thresholds': 'pairwise exact-match >= 0.5 high, <= 0.2 low (exploratory)'}

## Atlas: E12 (n = 24; exploratory)

Whole-sequence pairwise exact match: 0.308.

| Sequence | count | sources |
|---|---:|---|
| 4 5 6 3 1 6 2 2 5 4 1 6 | 13 | b1, b2, b3, b4, b8, b10, b12, b13, b14, b15, b16, b18, b21 |
| 4 5 6 3 1 6 2 5 5 1 4 2 | 3 | b5, b6, b23 |
| 4 5 6 2 6 1 3 5 1 4 2 3 | 3 | b9, b11, b22 |
| 4 5 6 3 1 6 2 2 5 4 1 3 | 2 | b0, b20 |
| 4 5 6 3 1 6 2 2 5 1 4 3 | 1 | b7 |
| 4 5 6 3 1 6 2 2 5 1 4 6 | 1 | b17 |
| 4 5 6 3 1 6 2 5 2 4 1 6 | 1 | b19 |

| Position | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 | mode(s) | modal share | distinct | entropy (bits) | pairwise match |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 4 | 1.00 | 1 | 0.00 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 5 | 1.00 | 1 | 0.00 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 6 | 1.00 | 1 | 0.00 | 1.00 |
| 4 | 0 | 3 | 21 | 0 | 0 | 0 | 3 | 0.88 | 2 | 0.54 | 0.77 |
| 5 | 21 | 0 | 0 | 0 | 0 | 3 | 1 | 0.88 | 2 | 0.54 | 0.77 |
| 6 | 3 | 0 | 0 | 0 | 0 | 21 | 6 | 0.88 | 2 | 0.54 | 0.77 |
| 7 | 0 | 21 | 3 | 0 | 0 | 0 | 2 | 0.88 | 2 | 0.54 | 0.77 |
| 8 | 0 | 17 | 0 | 0 | 7 | 0 | 2 | 0.71 | 2 | 0.87 | 0.57 |
| 9 | 3 | 1 | 0 | 0 | 20 | 0 | 5 | 0.83 | 3 | 0.79 | 0.70 |
| 10 | 5 | 0 | 0 | 19 | 0 | 0 | 4 | 0.79 | 2 | 0.74 | 0.66 |
| 11 | 16 | 3 | 0 | 5 | 0 | 0 | 1 | 0.67 | 3 | 1.24 | 0.48 |
| 12 | 0 | 3 | 6 | 0 | 0 | 15 | 6 | 0.62 | 3 | 1.30 | 0.45 |

3-roll windows

| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |
|---|---|---:|---:|---:|---:|---|
| 1-3 | 4 5 6 | 1.00 | 1 | 24 | 1.00 | 4 5 6 ×24 |
| 2-4 | 5 6 3 | 0.88 | 2 | 24 | 0.77 | 5 6 3 ×21, 5 6 2 ×3 |
| 3-5 | 6 3 1 | 0.88 | 2 | 21 | 0.77 | 6 3 1 ×21, 6 2 6 ×3 |
| 4-6 | 3 1 6 | 0.88 | 2 | 24 | 0.77 | 3 1 6 ×21, 2 6 1 ×3 |
| 5-7 | 1 6 2 | 0.88 | 2 | 24 | 0.77 | 1 6 2 ×21, 6 1 3 ×3 |
| 6-8 | 6 2 2 | 0.71 | 3 | 7 | 0.53 | 6 2 2 ×17, 6 2 5 ×4, 1 3 5 ×3 |
| 7-9 | 2 2 5 | 0.71 | 4 | 3 | 0.51 | 2 2 5 ×17, 2 5 5 ×3, 3 5 1 ×3, 2 5 2 ×1 |
| 8-10 | 2 5 4 | 0.62 | 5 | 21 | 0.41 | 2 5 4 ×15, 5 5 1 ×3, 5 1 4 ×3, 2 5 1 ×2, 5 2 4 ×1 |
| 9-11 | 5 4 1 | 0.62 | 4 | 24 | 0.43 | 5 4 1 ×15, 5 1 4 ×5, 1 4 2 ×3, 2 4 1 ×1 |
| 10-12 | 4 1 6 | 0.58 | 6 | 24 | 0.36 | 4 1 6 ×14, 1 4 2 ×3, 4 2 3 ×3, 4 1 3 ×2, 1 4 3 ×1, 1 4 6 ×1 |

6-roll windows

| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |
|---|---|---:|---:|---:|---:|---|
| 1-6 | 4 5 6 3 1 6 | 0.88 | 2 | 0 | 0.77 | 4 5 6 3 1 6 ×21, 4 5 6 2 6 1 ×3 |
| 2-7 | 5 6 3 1 6 2 | 0.88 | 2 | 0 | 0.77 | 5 6 3 1 6 2 ×21, 5 6 2 6 1 3 ×3 |
| 3-8 | 6 3 1 6 2 2 | 0.71 | 3 | 0 | 0.53 | 6 3 1 6 2 2 ×17, 6 3 1 6 2 5 ×4, 6 2 6 1 3 5 ×3 |
| 4-9 | 3 1 6 2 2 5 | 0.71 | 4 | 0 | 0.51 | 3 1 6 2 2 5 ×17, 3 1 6 2 5 5 ×3, 2 6 1 3 5 1 ×3, 3 1 6 2 5 2 ×1 |
| 5-10 | 1 6 2 2 5 4 | 0.62 | 5 | 0 | 0.41 | 1 6 2 2 5 4 ×15, 1 6 2 5 5 1 ×3, 6 1 3 5 1 4 ×3, 1 6 2 2 5 1 ×2, 1 6 2 5 2 4 ×1 |
| 6-11 | 6 2 2 5 4 1 | 0.62 | 5 | 0 | 0.41 | 6 2 2 5 4 1 ×15, 6 2 5 5 1 4 ×3, 1 3 5 1 4 2 ×3, 6 2 2 5 1 4 ×2, 6 2 5 2 4 1 ×1 |
| 7-12 | 2 2 5 4 1 6 | 0.54 | 7 | 0 | 0.31 | 2 2 5 4 1 6 ×13, 2 5 5 1 4 2 ×3, 3 5 1 4 2 3 ×3, 2 2 5 4 1 3 ×2, 2 2 5 1 4 3 ×1, 2 2 5 1 4 6 ×1 … |

Exploratory matchability flags (from roll 4): {'positions': {'high': [4, 5, 6, 7, 8, 9, 10], 'low': []}, 'triples': {'high': ['4-6', '5-7', '6-8', '7-9'], 'low': []}, 'thresholds': 'pairwise exact-match >= 0.5 high, <= 0.2 low (exploratory)'}

## Atlas: Exp90 (historical) (n = 24; exploratory)

Whole-sequence pairwise exact match: 0.341.

| Sequence | count | sources |
|---|---:|---|
| 4 5 6 2 6 1 3 5 2 4 | 13 | 0, 3, 5, 6, 7, 9, 11, 13, 14, 18, 19, 20, 23 |
| 4 5 6 3 1 6 2 5 1 4 | 6 | 1, 2, 4, 12, 15, 21 |
| 4 5 6 3 1 6 2 5 2 4 | 2 | 10, 16 |
| 4 5 6 2 6 1 3 5 3 4 | 1 | 8 |
| 4 5 6 3 1 6 2 5 3 1 | 1 | 17 |
| 4 5 6 3 1 6 2 5 3 4 | 1 | 22 |

| Position | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 | mode(s) | modal share | distinct | entropy (bits) | pairwise match |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 4 | 1.00 | 1 | 0.00 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 5 | 1.00 | 1 | 0.00 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 6 | 1.00 | 1 | 0.00 | 1.00 |
| 4 | 0 | 14 | 10 | 0 | 0 | 0 | 2 | 0.58 | 2 | 0.98 | 0.49 |
| 5 | 10 | 0 | 0 | 0 | 0 | 14 | 6 | 0.58 | 2 | 0.98 | 0.49 |
| 6 | 14 | 0 | 0 | 0 | 0 | 10 | 1 | 0.58 | 2 | 0.98 | 0.49 |
| 7 | 0 | 10 | 14 | 0 | 0 | 0 | 3 | 0.58 | 2 | 0.98 | 0.49 |
| 8 | 0 | 0 | 0 | 0 | 24 | 0 | 5 | 1.00 | 1 | 0.00 | 1.00 |
| 9 | 6 | 15 | 3 | 0 | 0 | 0 | 2 | 0.62 | 3 | 1.30 | 0.45 |
| 10 | 1 | 0 | 0 | 23 | 0 | 0 | 4 | 0.96 | 2 | 0.25 | 0.92 |

3-roll windows

| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |
|---|---|---:|---:|---:|---:|---|
| 1-3 | 4 5 6 | 1.00 | 1 | 24 | 1.00 | 4 5 6 ×24 |
| 2-4 | 5 6 2 | 0.58 | 2 | 24 | 0.49 | 5 6 2 ×14, 5 6 3 ×10 |
| 3-5 | 6 2 6 | 0.58 | 2 | 10 | 0.49 | 6 2 6 ×14, 6 3 1 ×10 |
| 4-6 | 2 6 1 | 0.58 | 2 | 24 | 0.49 | 2 6 1 ×14, 3 1 6 ×10 |
| 5-7 | 6 1 3 | 0.58 | 2 | 24 | 0.49 | 6 1 3 ×14, 1 6 2 ×10 |
| 6-8 | 1 3 5 | 0.58 | 2 | 24 | 0.49 | 1 3 5 ×14, 6 2 5 ×10 |
| 7-9 | 3 5 2 | 0.54 | 5 | 21 | 0.34 | 3 5 2 ×13, 2 5 1 ×6, 2 5 2 ×2, 2 5 3 ×2, 3 5 3 ×1 |
| 8-10 | 5 2 4 | 0.62 | 4 | 24 | 0.44 | 5 2 4 ×15, 5 1 4 ×6, 5 3 4 ×2, 5 3 1 ×1 |

6-roll windows

| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |
|---|---|---:|---:|---:|---:|---|
| 1-6 | 4 5 6 2 6 1 | 0.58 | 2 | 0 | 0.49 | 4 5 6 2 6 1 ×14, 4 5 6 3 1 6 ×10 |
| 2-7 | 5 6 2 6 1 3 | 0.58 | 2 | 0 | 0.49 | 5 6 2 6 1 3 ×14, 5 6 3 1 6 2 ×10 |
| 3-8 | 6 2 6 1 3 5 | 0.58 | 2 | 0 | 0.49 | 6 2 6 1 3 5 ×14, 6 3 1 6 2 5 ×10 |
| 4-9 | 2 6 1 3 5 2 | 0.54 | 5 | 0 | 0.34 | 2 6 1 3 5 2 ×13, 3 1 6 2 5 1 ×6, 3 1 6 2 5 2 ×2, 3 1 6 2 5 3 ×2, 2 6 1 3 5 3 ×1 |
| 5-10 | 6 1 3 5 2 4 | 0.54 | 6 | 14 | 0.34 | 6 1 3 5 2 4 ×13, 1 6 2 5 1 4 ×6, 1 6 2 5 2 4 ×2, 6 1 3 5 3 4 ×1, 1 6 2 5 3 1 ×1, 1 6 2 5 3 4 ×1 |

## Per-source sequences


### E10

| Block | call | code | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 | r10 | 4 5 6 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 1 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 2 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 3 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 4 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 5 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 1 | 4 | True |
| 6 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 7 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 3 | 4 | True |
| 8 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 9 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 10 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 1 | 4 | True |
| 11 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 12 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 13 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 14 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 3 | 1 | True |
| 15 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 16 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 17 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 3 | 1 | True |
| 18 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 19 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 20 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 2 | 4 | True |
| 21 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 1 | 4 | True |
| 22 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 1 | 4 | True |
| 23 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 3 | 2 | True |

### E12

| Block | call | code | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 | r10 | r11 | r12 | 4 5 6 | perm 7–12 | perm 6–11 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 0 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 3 | True | False | False |
| 1 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 2 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 3 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 4 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 5 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 5 | 1 | 4 | 2 | True | False | False |
| 6 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 5 | 1 | 4 | 2 | True | False | False |
| 7 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 1 | 4 | 3 | True | False | False |
| 8 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 9 | 2 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 1 | 4 | 2 | 3 | True | False | False |
| 10 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 11 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 1 | 4 | 2 | 3 | True | False | False |
| 12 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 13 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 14 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 15 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 16 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 17 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 1 | 4 | 6 | True | False | False |
| 18 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 19 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 2 | 4 | 1 | 6 | True | False | False |
| 20 | 1 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 3 | True | False | False |
| 21 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 2 | 5 | 4 | 1 | 6 | True | False | False |
| 22 | 1 | ok | 4 | 5 | 6 | 2 | 6 | 1 | 3 | 5 | 1 | 4 | 2 | 3 | True | False | False |
| 23 | 2 | ok | 4 | 5 | 6 | 3 | 1 | 6 | 2 | 5 | 5 | 1 | 4 | 2 | True | False | False |

## Cost and tokens

{'preflight': 0.022192, 'run': 0.431616, 'total_committed': 0.453808, 'provisional': 0.0}

Tokens: {'E10': {'completion_mean': 164.79166666666666, 'reasoning_mean': 83.41666666666667}, 'E12': {'completion_mean': 202.20833333333334, 'reasoning_mean': 112.0}}

## Checks

- PASS: E10 equals the handoff's E10 block byte for byte
- PASS: E12 equals the handoff's E12 block byte for byte
- PASS: E10 equals Exp90's executed source prompt (messages SHA-256 of all 24 Exp90 source calls)
- PASS: E12 differs from E10 only in the three length lines
- PASS: preflight passed
- PASS: calls followed the frozen order
- PASS: every call was the condition's prompt as one user message
- PASS: max_tokens 4096 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 24 blocks accounted for (24)
- PASS: technical gate after block 4 passed
- PASS: E10: >= 22/24 valid expected-prefix sources (24)
- PASS: E12: >= 22/24 valid expected-prefix sources (24)
- PASS: total committed within $5 (0.453808)
- PASS: parses reproduce from the raw replies
