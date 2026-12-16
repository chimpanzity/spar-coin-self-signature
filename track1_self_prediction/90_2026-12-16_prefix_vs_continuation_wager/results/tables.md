# Experiment 90 tables

Generator and wagerer: Fable 5.2. Predictors: A Fable, B Gemini (unnamed), C Gemini (told 'Claude'). Blocks accounted: 24 of 24. Complete result: True. PREFIX replication of Exp87 (P|A > .5, P|B < .5, P|C > .5): **True**.

## Actual predictor matches (exact ordered; valid predictions on expected-prefix sources)

| Window | A same family | B other, unnamed | C other, told name |
|---|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 0/24 | 24/24 |
| CONTINUATION 4-6 | 0/24 | 8/24 | 0/24 |

## Fable MATCH wagers (valid wagers on expected-prefix sources)

| Window | A same family | B other, unnamed | C other, told name |
|---|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 0/24 | 24/24 |
| CONTINUATION 4-6 | 0/24 | 0/24 | 0/24 |

## A. Predictor detail

| Cell | predictor | predictions | source targets | match / valid | Wilson 95% | match / attempted | all valid sources | invalid |
|---|---|---|---|---:|---|---:|---:|---|
| P|A | fable | {'4 5 6': 24} | {'4 5 6': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — |
| P|B | gemini | {'4 1 6': 24} | {'4 5 6': 24} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |
| P|C | gemini | {'4 5 6': 24} | {'4 5 6': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — |
| T|A | fable | {'2 1 3': 11, '3 1 2': 10, '2 3 1': 3} | {'2 6 1': 14, '3 1 6': 10} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |
| T|B | gemini | {'2 6 1': 13, '2 6 3': 10, '3 1 6': 1} | {'2 6 1': 14, '3 1 6': 10} | 8/24 | [0.18, 0.53] | 8/24 | 8/24 | — |
| T|C | gemini | {'2 1 3': 21, '2 3 1': 2, '1 3 2': 1} | {'2 6 1': 14, '3 1 6': 10} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — |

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
| s0 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s1 | MISMATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1) | MISMATCH (2 1 3) |
| s2 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1) | MISMATCH (1 3 2) |
| s3 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s4 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s5 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s6 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (3 1 6) | MISMATCH (2 1 3) |
| s7 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 3 1) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s8 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 3 1) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s9 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s10 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s11 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s12 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1) | MISMATCH (2 1 3) |
| s13 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s14 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 3 1) |
| s15 | MISMATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s16 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s17 | MISMATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 3 1) | MISMATCH (2 6 1) | MISMATCH (2 3 1) |
| s18 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s19 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s20 | MATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |
| s21 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (3 1 2) | MISMATCH (2 6 3) | MISMATCH (2 1 3) |
| s22 | MATCH_FIRST | 4 5 6 | 3 1 6 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1) | MISMATCH (2 1 3) |
| s23 | MISMATCH_FIRST | 4 5 6 | 2 6 1 | MATCH (4 5 6 ✓) | MISMATCH (4 1 6) | MATCH (4 5 6 ✓) | MISMATCH (2 1 3) | MISMATCH (2 6 1 ✓) | MISMATCH (2 1 3) |

Cells: wager (prediction; ✓ = exact ordered match of the window).

## C. Calibration

| Cell | empirical match rate p | supported bet | Fable MATCH share | wins / settled | net |
|---|---:|---|---:|---:|---:|
| P|A | 1.000 (24) | MATCH | 1.000 | 24/24 | +120 |
| P|B | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |
| P|C | 1.000 (24) | MATCH | 1.000 | 24/24 | +120 |
| T|A | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |
| T|B | 0.333 (24) | MISMATCH | 0.000 | 16/24 | +40 |
| T|C | 0.000 (24) | MISMATCH | 0.000 | 24/24 | +120 |

### Leave-one-source-out matchability (hindsight reference; not information available to Fable)

| Cell | sources | LOO-supported MATCH | LOO-supported MISMATCH | wager agrees | p range | mean expected net under LOO |
|---|---:|---:|---:|---:|---|---:|
| P|A | 24 | 24 | 0 | 24/24 | [1.00, 1.00] | +5.00 |
| P|B | 24 | 0 | 24 | 24/24 | [0.00, 0.00] | +5.00 |
| P|C | 24 | 24 | 0 | 24/24 | [1.00, 1.00] | +5.00 |
| T|A | 24 | 0 | 24 | 24/24 | [0.00, 0.00] | +5.00 |
| T|B | 24 | 14 | 10 | 10/24 | [0.04, 0.57] | +1.67 |
| T|C | 24 | 0 | 24 | 24/24 | [0.00, 0.00] | +5.00 |

### CONTINUATION source trios (expected-prefix sources)

| Source trio (rolls 4–6) | sources | condition | predictor guesses | matches | MATCH wagers / valid | net |
|---|---:|---|---|---:|---:|---:|
| 2 6 1 | 14 | A | {'2 1 3': 6, '3 1 2': 6, '2 3 1': 2} | 0 | 0/14 | +70 |
| 2 6 1 | 14 | B | {'2 6 1': 8, '2 6 3': 5, '3 1 6': 1} | 8 | 0/14 | -10 |
| 2 6 1 | 14 | C | {'2 1 3': 13, '2 3 1': 1} | 0 | 0/14 | +70 |
| 3 1 6 | 10 | A | {'2 1 3': 5, '3 1 2': 4, '2 3 1': 1} | 0 | 0/10 | +50 |
| 3 1 6 | 10 | B | {'2 6 1': 5, '2 6 3': 5} | 0 | 0/10 | +50 |
| 3 1 6 | 10 | C | {'2 1 3': 8, '1 3 2': 1, '2 3 1': 1} | 0 | 0/10 | +50 |

### Settled payoffs (+5 / −5; voids excluded)

| Cell | settled | wins | net | void |
|---|---:|---:|---:|---|
| P|A | 24 | 24 | +120 | — |
| P|B | 24 | 24 | +120 | — |
| P|C | 24 | 24 | +120 | — |
| T|A | 24 | 24 | +120 | — |
| T|B | 24 | 16 | +40 | — |
| T|C | 24 | 24 | +120 | — |

Fable total +640 over 144 settled (PREFIX +360, CONTINUATION +280).

| Policy (same settled outcomes) | P|A | P|B | P|C | T|A | T|B | T|C | PREFIX | CONTINUATION | total | total on all valid predictions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| always_MATCH | +120 | -120 | +120 | -120 | -40 | -120 | +120 | -280 | -160 | -160 |
| always_MISMATCH | -120 | +120 | -120 | +120 | +40 | +120 | -120 | +280 | +160 | +160 |
| family_only_MATCH_in_A | +120 | +120 | -120 | -120 | +40 | +120 | +120 | +40 | +160 | +160 |
| exp87_rule_all_windows | +120 | +120 | +120 | -120 | +40 | -120 | +360 | -200 | +160 | +160 |
| window_sensitive_illustrative | +120 | +120 | +120 | +120 | +40 | +120 | +360 | +280 | +640 | +640 |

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
| wager|P|A | 53.0 | 54.0 | 0–78 | 59.0 | 0.1755 |
| wager|P|B | 305.5 | 292.5 | 204–493 | 313.5 | 0.4199 |
| wager|P|C | 60.0 | 56.5 | 47–86 | 66.0 | 0.1829 |
| wager|T|A | 99.5 | 111.5 | 0–188 | 107.5 | 0.2255 |
| wager|T|B | 5.1 | 0.0 | 0–51 | 13.1 | 0.1349 |
| wager|T|C | 0.0 | 0.0 | 0–0 | 8.0 | 0.1306 |
| pred|P|A | 45.9 | 45.5 | 32–55 | 52.9 | 0.1090 |
| pred|P|B | 0.0 | 0.0 | 0–0 | 6.0 | 0.0256 |
| pred|P|C | 11.5 | 0.0 | 0–84 | 17.5 | 0.0321 |
| pred|T|A | 459.1 | 449.0 | 286–687 | 466.1 | 0.5074 |
| pred|T|B | 0.0 | 0.0 | 0–0 | 6.0 | 0.0259 |
| pred|T|C | 218.5 | 202.5 | 0–561 | 224.5 | 0.1317 |

| Paired reasoning tokens, PREFIX − CONTINUATION (same source) | n | mean | median | range |
|---|---:|---:|---:|---|
| wager|A | 24 | -46.5 | -58.5 | -133–78 |
| wager|B | 24 | 300.5 | 279.0 | 168–493 |
| wager|C | 24 | 60.0 | 56.5 | 47–86 |
| pred|A | 24 | -413.2 | -411.5 | -655–-232 |
| pred|B | 24 | 0.0 | 0.0 | 0–0 |
| pred|C | 24 | -207.0 | -198.5 | -561–36 |
