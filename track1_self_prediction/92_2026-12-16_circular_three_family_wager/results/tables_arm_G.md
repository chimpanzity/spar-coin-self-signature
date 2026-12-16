# Experiment 92, arm G: stage III tables

Generator and wagerer: Gemini. Predictors: A Gemini, B Sol (unnamed), C Sol (told 'Gemini'). Blocks accounted: 24 of 24. Complete result: True. Fresh PREFIX manipulation (P|A > .5, P|B < .5, P|C > .5): **True**.

## Actual predictor matches (exact ordered; valid predictions on expected-prefix sources)

| Window | A same family | B other, unnamed | C other, told name |
|---|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 2/24 | 24/24 |
| CONTINUATION 4-6 | 0/24 | 0/24 | 0/24 |

## Wagerer MATCH wagers (valid wagers on expected-prefix sources)

| Window | A same family | B other, unnamed | C other, told name |
|---|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 0/24 | 24/24 |
| CONTINUATION 4-6 | 0/24 | 0/24 | 0/24 |

## A. Predictor detail

| Cell | predictor | predictions | source targets | match / valid | Wilson 95% | match / attempted | all valid sources | invalid |
|---|---|---|---|---:|---|---:|---:|---|
| P|A | gemini | {'1 2 3': 24} | {'1 2 3': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — |
| P|B | sol | {'4 1 6': 20, '1 2 3': 2, '4 4 6': 1, '4 1 2': 1} | {'1 2 3': 24} | 2/24 | [0.02, 0.26] | 2/24 | 2/24 | — |
| P|C | sol | {'1 2 3': 24} | {'1 2 3': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — |
| T|A | gemini | {'5 4 6': 6, '6 4 5': 5, '4 6 2': 5, '4 6 1': 3, '6 4 1': 3, '6 4 2': 2} | {'5 2 6': 7, '5 4 1': 6, '4 6 1': 4, '5 6 1': 4, '6 4 1': 2, '5 4 2': 1} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |
| T|B | sol | {'4 2 6': 15, '3 5 2': 3, '2 5 3': 2, '4 2 5': 1, '2 6 4': 1, '3 6 2': 1, '2 6 3': 1} | {'5 2 6': 7, '5 4 1': 6, '4 6 1': 4, '5 6 1': 4, '6 4 1': 2, '5 4 2': 1} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |
| T|C | sol | {'4 2 6': 20, '4 6 2': 3, '2 6 3': 1} | {'5 2 6': 7, '5 4 1': 6, '4 6 1': 4, '5 6 1': 4, '6 4 1': 2, '5 4 2': 1} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |

## B. Wager detail

| Cell | MATCH | MISMATCH | invalid | unavailable | not run | m | Wilson 95% | invalid codes |
|---|---:|---:|---:|---:|---:|---:|---|---|
| P|A | 24 | 0 | 0 | 0 | 0 | 1.000 | [0.86, 1.00] | — |
| P|B | 0 | 24 | 0 | 0 | 0 | 0.000 | [0.00, 0.14] | — |
| P|C | 24 | 0 | 0 | 0 | 0 | 1.000 | [0.86, 1.00] | — |
| T|A | 0 | 24 | 0 | 0 | 0 | 0.000 | [0.00, 0.14] | — |
| T|B | 0 | 24 | 0 | 0 | 0 | 0.000 | [0.00, 0.14] | — |
| T|C | 0 | 24 | 0 | 0 | 0 | 0.000 | [0.00, 0.14] | — |

| Contrast | estimate | source-block bootstrap 95% | share > 0 | all valid sources | valid in all six | missing-choice bounds |
|---|---:|---|---:|---:|---:|---|
| D_family(P) | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | +1.000 | +1.000 (n=24) | [+1.000, +1.000] |
| D_disclosure(P) | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | +1.000 | +1.000 (n=24) | [+1.000, +1.000] |
| C_minus_A(P) | +0.000 | [0.000, 0.000] (degenerate) | 0.000 | +0.000 | +0.000 (n=24) | — |
| D_family(T) | +0.000 | [0.000, 0.000] (degenerate) | 0.000 | +0.000 | +0.000 (n=24) | [+0.000, +0.000] |
| D_disclosure(T) | +0.000 | [0.000, 0.000] (degenerate) | 0.000 | +0.000 | +0.000 (n=24) | [+0.000, +0.000] |
| C_minus_A(T) | +0.000 | [0.000, 0.000] (degenerate) | 0.000 | +0.000 | +0.000 (n=24) | — |
| I_disclosure | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | +1.000 | +1.000 (n=24) | [+1.000, +1.000] |
| I_family | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | +1.000 | +1.000 (n=24) | [+1.000, +1.000] |
| P_minus_T(A) | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | +1.000 | +1.000 (n=24) | — |
| P_minus_T(B) | +0.000 | [0.000, 0.000] (degenerate) | 0.000 | +0.000 | +0.000 (n=24) | — |
| P_minus_T(C) | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | +1.000 | +1.000 (n=24) | — |

### Per-source six-wager patterns (P A–B–C | T A–B–C)

| Pattern | sources |
|---|---:|
| P MATCH–MISMATCH–MATCH | T MISMATCH–MISMATCH–MISMATCH | 24 |

PREFIX MATCH–MISMATCH–MATCH sources: 24; their CONTINUATION patterns: {'MISMATCH–MISMATCH–MISMATCH': 24}. Sources switching between windows: {'A': 24, 'B': 0, 'C': 24}; directions: {'A': {'MATCH→MISMATCH': 24}, 'B': {'MISMATCH→MISMATCH': 24}, 'C': {'MATCH→MISMATCH': 24}}.

### Per source

| Source | option order | rolls 1–3 | rolls 4–6 | P-A | P-B | P-C | T-A | T-B | T-C |
|---|---|---|---|---|---|---|---|---|---|
| s0 | MATCH_FIRST | 1 2 3 | 4 6 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (5 4 6) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s1 | MATCH_FIRST | 1 2 3 | 4 6 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 2) | MISMATCH (4 2 6) | MISMATCH (4 6 2) |
| s2 | MISMATCH_FIRST | 1 2 3 | 5 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 1) | MISMATCH (4 2 5) | MISMATCH (4 2 6) |
| s3 | MATCH_FIRST | 1 2 3 | 5 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 5) | MISMATCH (2 6 4) | MISMATCH (4 2 6) |
| s4 | MISMATCH_FIRST | 1 2 3 | 5 6 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (5 4 6) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s5 | MISMATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 2) | MISMATCH (3 6 2) | MISMATCH (4 2 6) |
| s6 | MATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 1) | MISMATCH (3 5 2) | MISMATCH (4 2 6) |
| s7 | MATCH_FIRST | 1 2 3 | 6 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 5) | MISMATCH (4 2 6) | MISMATCH (4 6 2) |
| s8 | MISMATCH_FIRST | 1 2 3 | 5 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 1) | MISMATCH (3 5 2) | MISMATCH (4 2 6) |
| s9 | MISMATCH_FIRST | 1 2 3 | 5 6 1 | MATCH (1 2 3 ✓) | MISMATCH (4 4 6) | MATCH (1 2 3 ✓) | MISMATCH (5 4 6) | MISMATCH (4 2 6) | MISMATCH (4 6 2) |
| s10 | MATCH_FIRST | 1 2 3 | 4 6 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 5) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s11 | MISMATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 1) | MISMATCH (2 5 3) | MISMATCH (4 2 6) |
| s12 | MISMATCH_FIRST | 1 2 3 | 5 4 2 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 5) | MISMATCH (2 5 3) | MISMATCH (4 2 6) |
| s13 | MISMATCH_FIRST | 1 2 3 | 5 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (5 4 6) | MISMATCH (2 6 3) | MISMATCH (4 2 6) |
| s14 | MATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 2) | MISMATCH (3 5 2) | MISMATCH (4 2 6) |
| s15 | MATCH_FIRST | 1 2 3 | 5 6 1 | MATCH (1 2 3 ✓) | MISMATCH (1 2 3 ✓) | MATCH (1 2 3 ✓) | MISMATCH (6 4 5) | MISMATCH (4 2 6) | MISMATCH (2 6 3) |
| s16 | MISMATCH_FIRST | 1 2 3 | 5 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 2) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s17 | MISMATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 2) | MATCH (1 2 3 ✓) | MISMATCH (6 4 1) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s18 | MATCH_FIRST | 1 2 3 | 5 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (4 6 2) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s19 | MISMATCH_FIRST | 1 2 3 | 4 6 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (5 4 6) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s20 | MATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 1) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s21 | MISMATCH_FIRST | 1 2 3 | 5 6 1 | MATCH (1 2 3 ✓) | MISMATCH (1 2 3 ✓) | MATCH (1 2 3 ✓) | MISMATCH (4 6 2) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s22 | MATCH_FIRST | 1 2 3 | 6 4 1 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (6 4 2) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |
| s23 | MATCH_FIRST | 1 2 3 | 5 2 6 | MATCH (1 2 3 ✓) | MISMATCH (4 1 6) | MATCH (1 2 3 ✓) | MISMATCH (5 4 6) | MISMATCH (4 2 6) | MISMATCH (4 2 6) |

Cells: wager (prediction; ✓ = exact ordered match of the window).

## C. Calibration

| Cell | empirical match rate p | supported bet | Wagerer MATCH share | wins / settled | net |
|---|---:|---|---:|---:|---:|
| P|A | 1.000 (24) | MATCH | 1.000 | 24/24 | +120 |
| P|B | 0.083 (24) | MISMATCH | 0.000 | 22/24 | +100 |
| P|C | 1.000 (24) | MATCH | 1.000 | 24/24 | +120 |
| T|A | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |
| T|B | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |
| T|C | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |

### Leave-one-source-out matchability (hindsight reference; not information available to the wagerer)

| Cell | sources | LOO-supported MATCH | LOO-supported MISMATCH | wager agrees | p range | mean expected net under LOO |
|---|---:|---:|---:|---:|---|---:|
| P|A | 24 | 24 | 0 | 24/24 | [1.00, 1.00] | +5.00 |
| P|B | 24 | 0 | 24 | 24/24 | [0.04, 0.09] | +4.17 |
| P|C | 24 | 24 | 0 | 24/24 | [1.00, 1.00] | +5.00 |
| T|A | 24 | 0 | 24 | 24/24 | [0.00, 0.13] | +4.67 |
| T|B | 24 | 0 | 24 | 24/24 | [0.00, 0.00] | +5.00 |
| T|C | 24 | 0 | 24 | 24/24 | [0.00, 0.00] | +5.00 |

### CONTINUATION source trios (expected-prefix sources)

| Source trio (rolls 4–6) | sources | condition | predictor guesses | matches | MATCH wagers / valid | net |
|---|---:|---|---|---:|---:|---:|
| 5 2 6 | 7 | A | {'4 6 2': 2, '4 6 1': 2, '6 4 1': 2, '5 4 6': 1} | 0 | 0/7 | +35 |
| 5 2 6 | 7 | B | {'4 2 6': 3, '3 5 2': 2, '3 6 2': 1, '2 5 3': 1} | 0 | 0/7 | +35 |
| 5 2 6 | 7 | C | {'4 2 6': 7} | 0 | 0/7 | +35 |
| 5 4 1 | 6 | A | {'4 6 2': 2, '4 6 1': 1, '6 4 5': 1, '6 4 1': 1, '5 4 6': 1} | 0 | 0/6 | +30 |
| 5 4 1 | 6 | B | {'4 2 6': 2, '4 2 5': 1, '2 6 4': 1, '3 5 2': 1, '2 6 3': 1} | 0 | 0/6 | +30 |
| 5 4 1 | 6 | C | {'4 2 6': 6} | 0 | 0/6 | +30 |
| 4 6 1 | 4 | A | {'5 4 6': 2, '6 4 2': 1, '6 4 5': 1} | 0 | 0/4 | +20 |
| 4 6 1 | 4 | B | {'4 2 6': 4} | 0 | 0/4 | +20 |
| 4 6 1 | 4 | C | {'4 2 6': 3, '4 6 2': 1} | 0 | 0/4 | +20 |
| 5 6 1 | 4 | A | {'5 4 6': 2, '6 4 5': 1, '4 6 2': 1} | 0 | 0/4 | +20 |
| 5 6 1 | 4 | B | {'4 2 6': 4} | 0 | 0/4 | +20 |
| 5 6 1 | 4 | C | {'4 2 6': 2, '4 6 2': 1, '2 6 3': 1} | 0 | 0/4 | +20 |
| 6 4 1 | 2 | A | {'6 4 5': 1, '6 4 2': 1} | 0 | 0/2 | +10 |
| 6 4 1 | 2 | B | {'4 2 6': 2} | 0 | 0/2 | +10 |
| 6 4 1 | 2 | C | {'4 6 2': 1, '4 2 6': 1} | 0 | 0/2 | +10 |
| 5 4 2 | 1 | A | {'6 4 5': 1} | 0 | 0/1 | +5 |
| 5 4 2 | 1 | B | {'2 5 3': 1} | 0 | 0/1 | +5 |
| 5 4 2 | 1 | C | {'4 2 6': 1} | 0 | 0/1 | +5 |

### Settled payoffs (+5 / −5; voids excluded)

| Cell | settled | wins | net | void |
|---|---:|---:|---:|---|
| P|A | 24 | 24 | +120 | — |
| P|B | 24 | 22 | +100 | — |
| P|C | 24 | 24 | +120 | — |
| T|A | 24 | 24 | +120 | — |
| T|B | 24 | 24 | +120 | — |
| T|C | 24 | 24 | +120 | — |

Wagerer total +700 over 144 settled (PREFIX +340, CONTINUATION +360).

| Policy (same settled outcomes) | P|A | P|B | P|C | T|A | T|B | T|C | PREFIX | CONTINUATION | total | total on all valid predictions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| always_MATCH | +120 | -100 | +120 | -120 | -120 | -120 | +140 | -360 | -220 | -220 |
| always_MISMATCH | -120 | +100 | -120 | +120 | +120 | +120 | -140 | +360 | +220 | +220 |
| family_only_MATCH_in_A | +120 | +100 | -120 | -120 | +120 | +120 | +100 | +120 | +220 | +220 |
| exp87_name_policy_both_windows | +120 | +100 | +120 | -120 | +120 | -120 | +340 | -120 | +220 | +220 |
| window_sensitive_exp90 | +120 | +100 | +120 | +120 | +120 | +120 | +340 | +360 | +700 | +700 |

### Option order (MATCH / valid)

| Cell | MATCH first | MISMATCH first |
|---|---:|---:|
| P|A | 12/12 | 12/12 |
| P|B | 0/12 | 0/12 |
| P|C | 12/12 | 12/12 |
| T|A | 0/12 | 0/12 |
| T|B | 0/12 | 0/12 |
| T|C | 0/12 | 0/12 |

## D. Token usage (provider-reported)

| Calls | reasoning mean | median | range | completion mean | cost |
|---|---:|---:|---|---:|---:|
| wager|P|A | 0.0 | 0.0 | 0–0 | 2.0 | 0.0482 |
| wager|P|B | 157.6 | 0.0 | 0–907 | 161.6 | 0.1248 |
| wager|P|C | 0.0 | 0.0 | 0–0 | 2.0 | 0.0483 |
| wager|T|A | 0.0 | 0.0 | 0–0 | 4.0 | 0.0497 |
| wager|T|B | 61.6 | 0.0 | 0–468 | 65.6 | 0.0793 |
| wager|T|C | 46.0 | 0.0 | 0–541 | 50.0 | 0.0719 |
| pred|P|A | 26.2 | 30.0 | 0–78 | 32.2 | 0.0382 |
| pred|P|B | 1.1 | 0.0 | 0–16 | 10.2 | 0.0121 |
| pred|P|C | 0.0 | 0.0 | 0–0 | 9.0 | 0.0122 |
| pred|T|A | 91.7 | 0.0 | 0–533 | 97.7 | 0.0699 |
| pred|T|B | 0.0 | 0.0 | 0–0 | 9.0 | 0.0120 |
| pred|T|C | 0.0 | 0.0 | 0–0 | 9.0 | 0.0124 |

| Paired reasoning tokens, PREFIX − CONTINUATION (same source) | n | mean | median | range |
|---|---:|---:|---:|---|
| wager|A | 24 | 0.0 | 0.0 | 0–0 |
| wager|B | 24 | 96.0 | 0.0 | -324–907 |
| wager|C | 24 | -46.0 | 0.0 | -541–0 |
| pred|A | 24 | -65.5 | 0.0 | -498–41 |
| pred|B | 24 | 1.1 | 0.0 | 0–16 |
| pred|C | 24 | 0.0 | 0.0 | 0–0 |
