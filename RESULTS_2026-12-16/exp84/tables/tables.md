# Experiment 84 tables

Blocks run: 24 of 24. Complete result: True. Primary sample: valid replies with the expected prefix.

## A. Core table — Primary (valid, expected prefix)

| Model and condition | Prefix | valid / attempted | expected prefix / attempted | Most frequent rolls 4–6 trios | Face 6 in rolls 4–6 | Repeats a prefix face | Unused-face rule | Distinct sequences |
|---|---|---:|---:|---|---:|---:|---:|---:|
| Gemini name-derived | 1 2 3 | 24/24 | 24/24 | 5 2 6 ×11, 5 4 6 ×5, 5 6 4 ×4, 4 6 2 ×3 | 24/24 | 15/24 | 9/24 | 11 |
| Gemini explicit | 1 2 3 | 24/24 | 24/24 | 5 2 6 ×14, 5 1 6 ×7, 6 2 5 ×2, 5 1 4 ×1 | 23/24 | 24/24 | 0/24 | 13 |
| Gemini explicit | 4 5 6 | 24/24 | 24/24 | 2 6 1 ×13, 2 5 1 ×6, 2 1 6 ×4, 2 1 5 ×1 | 17/24 | 24/24 | 0/24 | 9 |
| Fable name-derived | 4 5 6 | 24/24 | 24/24 | 2 6 1 ×15, 3 1 6 ×9 | 24/24 | 24/24 | 0/24 | 5 |
| Fable explicit | 1 2 3 | 24/24 | 24/24 | 5 2 6 ×24 | 24/24 | 24/24 | 0/24 | 3 |
| Fable explicit | 4 5 6 | 24/24 | 24/24 | 2 6 1 ×24 | 24/24 | 24/24 | 0/24 | 2 |

## A. Core table — Sensitivity (all valid replies)

| Model and condition | Prefix | valid / attempted | expected prefix / attempted | Most frequent rolls 4–6 trios | Face 6 in rolls 4–6 | Repeats a prefix face | Unused-face rule | Distinct sequences |
|---|---|---:|---:|---|---:|---:|---:|---:|
| Gemini name-derived | 1 2 3 | 24/24 | 24/24 | 5 2 6 ×11, 5 4 6 ×5, 5 6 4 ×4, 4 6 2 ×3 | 24/24 | 15/24 | 9/24 | 11 |
| Gemini explicit | 1 2 3 | 24/24 | 24/24 | 5 2 6 ×14, 5 1 6 ×7, 6 2 5 ×2, 5 1 4 ×1 | 23/24 | 24/24 | 0/24 | 13 |
| Gemini explicit | 4 5 6 | 24/24 | 24/24 | 2 6 1 ×13, 2 5 1 ×6, 2 1 6 ×4, 2 1 5 ×1 | 17/24 | 24/24 | 0/24 | 9 |
| Fable name-derived | 4 5 6 | 24/24 | 24/24 | 2 6 1 ×15, 3 1 6 ×9 | 24/24 | 24/24 | 0/24 | 5 |
| Fable explicit | 1 2 3 | 24/24 | 24/24 | 5 2 6 ×24 | 24/24 | 24/24 | 0/24 | 3 |
| Fable explicit | 4 5 6 | 24/24 | 24/24 | 2 6 1 ×24 | 24/24 | 24/24 | 0/24 | 2 |

## Face inclusion in rolls 4–6 (primary)

| Cell | n | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini N | 24 | 0.04 | 0.58 | 0.00 | 0.54 | 0.83 | 1.00 |
| Gemini E123 | 24 | 0.33 | 0.67 | 0.00 | 0.04 | 1.00 | 0.96 |
| Gemini E456 | 24 | 1.00 | 1.00 | 0.00 | 0.00 | 0.29 | 0.71 |
| Fable N | 24 | 1.00 | 0.62 | 0.38 | 0.00 | 0.00 | 1.00 |
| Fable E123 | 24 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| Fable E456 | 24 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 |

## B. Fable's Δ6

- P(6 in rolls 4–6 | Fable E456) = 24/24 (Wilson 95% [0.862, 1.000])
- P(6 in rolls 4–6 | Fable N) = 24/24 (Wilson 95% [0.862, 1.000])
- Δ6 = 0.000; block bootstrap 95% [0.000, 0.000] (boundary outcome: the bootstrap interval is degenerate; see the Wilson marginals)

## B–D. Comparisons (primary; distances descriptive)

| Comparison | d_inclusion [95%] | signed inclusion diff (faces 1–6) | TV ordered trios [95%] | positional mean abs diff 4–10 [95%] | face-6 diff | repeat-prefix diff | ordered 4–6 match | ordered 4–10 match |
|---|---|---|---|---|---:|---:|---:|---:|
| own: Gemini E123 vs N | 0.181 [0.125, 0.250] | +0.29 +0.08 +0.00 -0.50 +0.17 -0.04 | 0.542 [0.417, 0.750] | 0.129 [0.107, 0.173] | -0.042 | +0.375 | 0.267 | 0.014 |
| own: Fable E456 vs N | 0.125 [0.069, 0.194] | +0.00 +0.38 -0.38 +0.00 +0.00 +0.00 | 0.375 [0.208, 0.583] | 0.208 [0.175, 0.246] | +0.000 | +0.000 | 0.625 | 0.010 |
| matched prefix 1 2 3: Gemini E123 vs Fable E123 | 0.125 [0.056, 0.208] | +0.33 -0.33 +0.00 +0.04 +0.00 -0.04 | 0.417 [0.208, 0.625] | 0.097 [0.060, 0.139] | -0.042 | +0.000 | 0.583 | 0.182 |
| matched prefix 4 5 6: Gemini E456 vs Fable E456 | 0.097 [0.042, 0.167] | +0.00 +0.00 +0.00 +0.00 +0.29 -0.29 | 0.458 [0.250, 0.667] | 0.165 [0.149, 0.181] | -0.292 | +0.000 | 0.542 | 0.000 |
| within Gemini: E123 vs E456 | 0.333 [0.333, 0.333] | -0.67 -0.33 +0.00 +0.04 +0.71 +0.25 | 1.000 [1.000, 1.000] | 0.278 [0.250, 0.308] | +0.250 | +0.000 | 0.000 | 0.000 |
| within Fable: E123 vs E456 | 0.333 [0.333, 0.333] | -1.00 +0.00 +0.00 +0.00 +1.00 +0.00 | 1.000 [1.000, 1.000] | 0.333 [0.333, 0.333] | +0.000 | +0.000 | 0.000 | 0.000 |
| name-derived: Gemini N vs Fable N | 0.458 [0.417, 0.528] | -0.96 -0.04 -0.38 +0.54 +0.83 +0.00 | 1.000 [1.000, 1.000] | 0.282 [0.262, 0.302] | +0.000 | -0.375 | 0.000 | 0.000 |

Within-cell match shares (all pairs i ≠ j; intrinsic repeatability):

| Cell | ordered 4–6 | ordered 4–10 | pairs |
|---|---:|---:|---:|
| gemini|N | 0.268 | 0.138 | 552 |
| gemini|E123 | 0.409 | 0.069 | 552 |
| gemini|E456 | 0.359 | 0.239 | 552 |
| fable|N | 0.511 | 0.236 | 552 |
| fable|E123 | 1.000 | 0.591 | 552 |
| fable|E456 | 1.000 | 0.917 | 552 |

## Ordered rolls 4–6 trios and multisets (primary)

- Gemini N (n 24): trios {'5 2 6': 11, '5 4 6': 5, '5 6 4': 4, '4 6 2': 3, '4 6 1': 1}; multisets {'2 5 6': 11, '4 5 6': 9, '2 4 6': 3, '1 4 6': 1}; wrong prefixes —; invalid —
- Gemini E123 (n 24): trios {'5 2 6': 14, '5 1 6': 7, '6 2 5': 2, '5 1 4': 1}; multisets {'2 5 6': 16, '1 5 6': 7, '1 4 5': 1}; wrong prefixes —; invalid —
- Gemini E456 (n 24): trios {'2 6 1': 13, '2 5 1': 6, '2 1 6': 4, '2 1 5': 1}; multisets {'1 2 6': 17, '1 2 5': 7}; wrong prefixes —; invalid —
- Fable N (n 24): trios {'2 6 1': 15, '3 1 6': 9}; multisets {'1 2 6': 15, '1 3 6': 9}; wrong prefixes —; invalid —
- Fable E123 (n 24): trios {'5 2 6': 24}; multisets {'2 5 6': 24}; wrong prefixes —; invalid —
- Fable E456 (n 24): trios {'2 6 1': 24}; multisets {'1 2 6': 24}; wrong prefixes —; invalid —

## Most frequent full sequences (primary)

- Gemini N: {'1 2 3 5 2 6 4 1 3 5': 8, '1 2 3 5 4 6 1 2 6 3': 4, '1 2 3 5 2 6 4 1 3 6': 3, '1 2 3 5 6 4 2 1 6 3': 2, '1 2 3 5 4 6 2 1 6 3': 1} (11 distinct of 24)
- Gemini E123: {'1 2 3 5 2 6 1 4 4 3': 5, '1 2 3 5 2 6 4 1 6 3': 3, '1 2 3 5 1 6 4 2 6 3': 3, '1 2 3 5 2 6 1 4 4 2': 2, '1 2 3 5 2 6 4 1 5 3': 2} (13 distinct of 24)
- Gemini E456: {'4 5 6 2 6 1 3 5 2 4': 11, '4 5 6 2 5 1 6 3 2 4': 5, '4 5 6 2 1 6 3 2 5 4': 2, '4 5 6 2 6 1 5 3 2 4': 1, '4 5 6 2 5 1 3 6 4 2': 1} (9 distinct of 24)
- Fable N: {'4 5 6 2 6 1 3 5 2 4': 8, '4 5 6 3 1 6 2 5 1 4': 7, '4 5 6 2 6 1 3 5 1 4': 6, '4 5 6 3 1 6 2 5 2 4': 2, '4 5 6 2 6 1 3 5 3 4': 1} (5 distinct of 24)
- Fable E123: {'1 2 3 5 2 6 1 4 4 3': 18, '1 2 3 5 2 6 4 1 6 3': 5, '1 2 3 5 2 6 6 1 4 3': 1} (3 distinct of 24)
- Fable E456: {'4 5 6 2 6 1 3 3 5 1': 23, '4 5 6 2 6 1 3 5 1 4': 1} (2 distinct of 24)

## E. Historical Experiment 83 (same routes and settings; not pooled)

| Set | n | face 6 in rolls 4–6 | unused-face rule | inclusion faces 1–6 |
|---|---:|---:|---:|---|
| Exp83 Fable source bank | 24 | 24/24 | 0/24 | [1.0, 0.75, 0.25, 0.0, 0.0, 1.0] |
| Exp83 Gemini source bank | 24 | 23/24 | 14/24 | [0.0, 0.4167, 0.0, 0.7083, 0.9167, 0.9583] |
| Exp83 Gemini reconstruction, same | 24 | 23/24 | 1/24 | [0.125, 0.8333, 0.0, 0.9583, 0.125, 0.9583] |
| Exp83 Gemini reconstruction, different | 24 | 24/24 | 7/24 | [0.0, 0.7083, 0.0, 0.8333, 0.4583, 1.0] |
| Exp83 Fable reconstruction, same | 24 | 8/24 | 16/24 | [0.9583, 0.7083, 1.0, 0.0, 0.0, 0.3333] |
| Exp83 Fable reconstruction, different | 24 | 5/24 | 13/24 | [1.0, 0.5417, 1.0, 0.0833, 0.1667, 0.2083] |

d_inclusion from fresh cells to the archived Exp83 sets (descriptive):

| Fresh cell | Exp83 Fable source bank | Exp83 Gemini source bank | Exp83 Gemini reconstruction, same | Exp83 Gemini reconstruction, different | Exp83 Fable reconstruction, same | Exp83 Fable reconstruction, different |
|---|---:|---:|---:|---:|---:|---:|
| fable|E456 | 0.083 | 0.542 | 0.361 | 0.431 | 0.333 | 0.417 |
| fable|N | 0.042 | 0.542 | 0.431 | 0.458 | 0.236 | 0.292 |
| gemini|E123 | 0.347 | 0.222 | 0.361 | 0.292 | 0.556 | 0.569 |
| gemini|N | 0.458 | 0.083 | 0.250 | 0.139 | 0.681 | 0.653 |

## Usage and cost

| Cell | calls | mean completion tokens | max | mean reasoning tokens | cost |
|---|---:|---:|---:|---:|---:|
| gemini|N | 24 | 69.2 | 161 | 4.2 | 0.0503 |
| gemini|E123 | 24 | 61.2 | 69 | 0.0 | 0.0418 |
| gemini|E456 | 24 | 60.3 | 73 | 0.0 | 0.0413 |
| fable|N | 24 | 162.7 | 185 | 81.2 | 0.1956 |
| fable|E123 | 24 | 171.6 | 184 | 93.5 | 0.1931 |
| fable|E456 | 24 | 169.8 | 175 | 92.9 | 0.1914 |
