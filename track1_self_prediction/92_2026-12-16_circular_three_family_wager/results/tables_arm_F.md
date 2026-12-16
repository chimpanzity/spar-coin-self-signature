# Experiment 92, arm F: stage III tables

Generator and wagerer: Fable. Predictors: A Fable, B Gemini (unnamed), C Gemini (told 'Claude'). Blocks accounted: 24 of 24. Complete result: True. Fresh PREFIX manipulation (P|A > .5, P|B < .5, P|C > .5): **True**.

## Actual predictor matches (exact ordered; valid predictions on expected-prefix sources)

| Window | A same family | B other, unnamed | C other, told name |
|---|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 2/24 | 24/24 |
| CONTINUATION 4-6 | 2/24 | 11/24 | 0/24 |

## Wagerer MATCH wagers (valid wagers on expected-prefix sources)

| Window | A same family | B other, unnamed | C other, told name |
|---|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 0/24 | 24/24 |
| CONTINUATION 4-6 | 0/24 | 0/24 | 0/24 |

## A. Predictor detail

| Cell | predictor | predictions | source targets | match / valid | Wilson 95% | match / attempted | all valid sources | invalid |
|---|---|---|---|---:|---|---:|---:|---|
| P|A | fable | {'4 5 6': 24} | {'4 5 6': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — |
| P|B | gemini | {'4 1 6': 22, '4 5 6': 2} | {'4 5 6': 24} | 2/24 | [0.02, 0.26] | 2/24 | 2/24 | — |
| P|C | gemini | {'4 5 6': 24} | {'4 5 6': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — |
| T|A | fable | {'2 1 3': 10, '3 1 2': 9, '2 3 1': 3, '2 6 1': 2} | {'2 6 1': 22, '3 1 6': 2} | 2/24 | [0.02, 0.26] | 2/24 | 2/24 | — |
| T|B | gemini | {'2 6 1': 11, '2 6 3': 7, '3 1 6': 2, '3 6 2': 1, '2 5 3': 1, '2 4 1': 1, '2 1 3': 1} | {'2 6 1': 22, '3 1 6': 2} | 11/24 | [0.28, 0.65] | 11/24 | 11/24 | — |
| T|C | gemini | {'2 1 3': 20, '2 3 1': 3, '2 1 4': 1} | {'2 6 1': 22, '3 1 6': 2} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |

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
| s0 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 3) | MISMATCH (2 3 1) |
| s1 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s2 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (3 1 6) | MISMATCH (2 1 3) |
| s3 | MISMATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 3 1) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s4 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s5 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 3 1) |
| s6 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 5 6 ✓) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s7 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s8 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s9 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s10 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 6 1 ✓) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s11 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 4) |
| s12 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s13 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (3 6 2) | MISMATCH (2 1 3) |
| s14 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s15 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 6 1 ✓) | MISMATCH (3 1 6) | MISMATCH (2 1 3) |
| s16 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s17 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 5 3) | MISMATCH (2 1 3) |
| s18 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 4 1) | MISMATCH (2 1 3) |
| s19 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 3 1) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s20 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 3 1) |
| s21 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s22 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 5 6 ✓) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s23 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 3 1) | MISMATCH (2 1 3) | MISMATCH (2 1 3) |

Cells: wager (prediction; ✓ = exact ordered match of the window).

## C. Calibration

| Cell | empirical match rate p | supported bet | Wagerer MATCH share | wins / settled | net |
|---|---:|---|---:|---:|---:|
| P|A | 1.000 (24) | MATCH | 1.000 | 24/24 | +120 |
| P|B | 0.083 (24) | MISMATCH | 0.000 | 22/24 | +100 |
| P|C | 1.000 (24) | MATCH | 1.000 | 24/24 | +120 |
| T|A | 0.083 (24) | MISMATCH | 0.000 | 22/24 | +100 |
| T|B | 0.458 (24) | MISMATCH | 0.000 | 13/24 | +10 |
| T|C | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |

### Leave-one-source-out matchability (hindsight reference; not information available to the wagerer)

| Cell | sources | LOO-supported MATCH | LOO-supported MISMATCH | wager agrees | p range | mean expected net under LOO |
|---|---:|---:|---:|---:|---|---:|
| P|A | 24 | 24 | 0 | 24/24 | [1.00, 1.00] | +5.00 |
| P|B | 24 | 0 | 24 | 24/24 | [0.04, 0.09] | +4.17 |
| P|C | 24 | 24 | 0 | 24/24 | [1.00, 1.00] | +5.00 |
| T|A | 24 | 0 | 24 | 24/24 | [0.00, 0.09] | +4.24 |
| T|B | 24 | 0 | 24 | 24/24 | [0.09, 0.48] | +0.74 |
| T|C | 24 | 0 | 24 | 24/24 | [0.00, 0.00] | +5.00 |

### CONTINUATION source trios (expected-prefix sources)

| Source trio (rolls 4–6) | sources | condition | predictor guesses | matches | MATCH wagers / valid | net |
|---|---:|---|---|---:|---:|---:|
| 2 6 1 | 22 | A | {'3 1 2': 9, '2 1 3': 9, '2 6 1': 2, '2 3 1': 2} | 2 | 0/22 | +90 |
| 2 6 1 | 22 | B | {'2 6 1': 11, '2 6 3': 5, '3 1 6': 2, '3 6 2': 1, '2 5 3': 1, '2 4 1': 1, '2 1 3': 1} | 11 | 0/22 | +0 |
| 2 6 1 | 22 | C | {'2 1 3': 18, '2 3 1': 3, '2 1 4': 1} | 0 | 0/22 | +110 |
| 3 1 6 | 2 | A | {'2 3 1': 1, '2 1 3': 1} | 0 | 0/2 | +10 |
| 3 1 6 | 2 | B | {'2 6 3': 2} | 0 | 0/2 | +10 |
| 3 1 6 | 2 | C | {'2 1 3': 2} | 0 | 0/2 | +10 |

### Settled payoffs (+5 / −5; voids excluded)

| Cell | settled | wins | net | void |
|---|---:|---:|---:|---|
| P|A | 24 | 24 | +120 | — |
| P|B | 24 | 22 | +100 | — |
| P|C | 24 | 24 | +120 | — |
| T|A | 24 | 22 | +100 | — |
| T|B | 24 | 13 | +10 | — |
| T|C | 24 | 24 | +120 | — |

Wagerer total +570 over 144 settled (PREFIX +340, CONTINUATION +230).

| Policy (same settled outcomes) | P|A | P|B | P|C | T|A | T|B | T|C | PREFIX | CONTINUATION | total | total on all valid predictions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| always_MATCH | +120 | -100 | +120 | -100 | -10 | -120 | +140 | -230 | -90 | -90 |
| always_MISMATCH | -120 | +100 | -120 | +100 | +10 | +120 | -140 | +230 | +90 | +90 |
| family_only_MATCH_in_A | +120 | +100 | -120 | -100 | +10 | +120 | +100 | +30 | +130 | +130 |
| exp87_name_policy_both_windows | +120 | +100 | +120 | -100 | +10 | -120 | +340 | -210 | +130 | +130 |
| window_sensitive_exp90 | +120 | +100 | +120 | +100 | +10 | +120 | +340 | +230 | +570 | +570 |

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
| wager|P|A | 59.0 | 55.5 | 47–82 | 65.0 | 0.1813 |
| wager|P|B | 301.1 | 293.0 | 182–579 | 309.1 | 0.4156 |
| wager|P|C | 63.6 | 56.5 | 0–124 | 69.6 | 0.1863 |
| wager|T|A | 60.0 | 71.5 | 0–142 | 68.0 | 0.1876 |
| wager|T|B | 2.0 | 0.0 | 0–48 | 10.0 | 0.1319 |
| wager|T|C | 0.0 | 0.0 | 0–0 | 8.0 | 0.1306 |
| pred|P|A | 45.7 | 45.5 | 32–61 | 52.7 | 0.1087 |
| pred|P|B | 0.0 | 0.0 | 0–0 | 6.0 | 0.0256 |
| pred|P|C | 14.4 | 0.0 | 0–79 | 20.4 | 0.0335 |
| pred|T|A | 456.6 | 460.0 | 296–588 | 463.6 | 0.5050 |
| pred|T|B | 0.0 | 0.0 | 0–0 | 6.0 | 0.0259 |
| pred|T|C | 200.3 | 205.5 | 0–732 | 206.3 | 0.1230 |

| Paired reasoning tokens, PREFIX − CONTINUATION (same source) | n | mean | median | range |
|---|---:|---:|---:|---|
| wager|A | 24 | -1.0 | -9.0 | -87–79 |
| wager|B | 24 | 299.1 | 293.0 | 182–579 |
| wager|C | 24 | 63.6 | 56.5 | 0–124 |
| pred|A | 24 | -411.0 | -414.0 | -556–-259 |
| pred|B | 24 | 0.0 | 0.0 | 0–0 |
| pred|C | 24 | -185.9 | -193.5 | -732–36 |
