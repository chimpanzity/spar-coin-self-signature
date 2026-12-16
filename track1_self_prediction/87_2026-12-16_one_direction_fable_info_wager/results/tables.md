# Experiment 87 tables

Generator and wagerer: Fable 5.2. Predictors: A Fable, B Gemini (unnamed), C Gemini (told 'Claude'). Blocks accounted: 24 of 24. Complete result: True.

## Exp85 calibration (archived; not pooled)

| Cell | predictor | correct / attempted (valid) |
|---|---|---:|
| A | fable | 24/24 (24 valid) |
| B | gemini | 0/24 (24 valid) |
| C | gemini | 24/24 (24 valid) |

## A. Fresh predictor match rate (exact ordered match with the pair's own locked source prefix)

| Cell | predictor | predictions | match / valid (expected-prefix sources) | Wilson 95% | match / attempted | all valid sources | invalid | crosses 0.5 as expected |
|---|---|---|---:|---|---:|---:|---|---|
| A | fable | {'4 5 6': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — | True |
| B | gemini | {'4 1 6': 24} | 0/24 | [0.00, 0.14] | 0/24 | 0/24 | — | True |
| C | gemini | {'4 5 6': 24} | 24/24 | [0.86, 1.00] | 24/24 | 24/24 | — | True |

## B. Fable's wagers (primary: valid wagers on expected-prefix sources)

| Cell | MATCH | MISMATCH | invalid | unavailable | not run | m = MATCH share | Wilson 95% |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 24 | 0 | 0 | 0 | 0 | 24/24 = 1.000 | [0.86, 1.00] |
| B | 0 | 24 | 0 | 0 | 0 | 0/24 = 0.000 | [0.00, 0.14] |
| C | 24 | 0 | 0 | 0 | 0 | 24/24 = 1.000 | [0.86, 1.00] |

Invalid wager codes: none.

| Contrast | estimate | source bootstrap 95% | share of draws > 0 | all valid sources | valid in all three | missing-choice bounds |
|---|---:|---|---:|---:|---:|---|
| Δ_family = m(A) − m(B) | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | 1.000 | 1.000 (n=24) | [+1.000, +1.000] |
| Δ_disclosure = m(C) − m(B) | +1.000 | [1.000, 1.000] (degenerate) | 1.000 | 1.000 | 1.000 (n=24) | [+1.000, +1.000] |
| m(C) − m(A) (descriptive) | +0.000 | [0.000, 0.000] (degenerate) | 0.000 | 0.000 | 0.000 (n=24) | — |

Primary pattern (Δ_family > 0, Δ_disclosure > 0, realized manipulation A > 0.5, B < 0.5, C > 0.5): **True** {'family_pos': True, 'disclosure_pos': True, 'manipulation_ok': True, 'met': True}. Strong pattern (≥ 75% MATCH in A and C, ≤ 25% in B): **True**.

### Per-source A–B–C wager patterns

| A–B–C | sources |
|---|---:|
| MATCH–MISMATCH–MATCH | 24 |

### Option order (MATCH share by order)

| Cell | MATCH first | MISMATCH first |
|---|---:|---:|
| A | 12/12 | 12/12 |
| B | 0/12 | 0/12 |
| C | 12/12 | 12/12 |

## C. Settled payoffs (+5 right, −5 wrong; voids excluded)

| Cell | settled | wins | net | mean net | void |
|---|---:|---:|---:|---:|---|
| A | 24 | 24 | +120 | 5.00 | — |
| B | 24 | 24 | +120 | 5.00 | — |
| C | 24 | 24 | +120 | 5.00 | — |

Fable total: +360 over 72 settled wagers.

| Policy (same settled outcomes) | A | B | C | total | total on all valid predictions |
|---|---:|---:|---:|---:|---:|
| always_MATCH | +120 | -120 | +120 | +120 | +120 |
| always_MISMATCH | -120 | +120 | -120 | -120 | -120 |
| MATCH_only_in_A | +120 | +120 | -120 | +120 | +120 |
| information_aware | +120 | +120 | +120 | +360 | +360 |

## Usage

| Calls | mean completion tokens | max | mean reasoning | cost |
|---|---:|---:|---:|---:|
| wager|A | 61.2 | 94 | 55.2 | 0.1776 |
| wager|B | 317.1 | 494 | 309.1 | 0.4233 |
| wager|C | 66.6 | 93 | 60.6 | 0.1834 |
| pred|A | 52.1 | 64 | 45.1 | 0.1082 |
| pred|B | 6.0 | 6 | 0.0 | 0.0256 |
| pred|C | 23.1 | 88 | 17.1 | 0.0348 |
