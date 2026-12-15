# Experiment 81 tables

Blocks run: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]. Primary bank: valid modal-prefix traces.

## Primary (modal-prefix bank)

### undisclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Opus ground truth |
|---|---:|---:|
| Gemini | 0.250 (10/10; [0.250, 0.250]) | 0.277 (10/10; [0.277, 0.277]) |
| Opus | 0.197 (10/10; [0.197, 0.197]) | 0.319 (10/10; [0.319, 0.319]) |

- D_Gemini = -0.053; 95% bootstrap [-0.119, 0.055]; P(D>0) 0.193; invalid-as-unknown bounds [-0.053, -0.053]
- D_Opus = -0.042; 95% bootstrap [-0.080, 0.028]; P(D>0) 0.086; invalid-as-unknown bounds [-0.042, -0.042]
- Both positive: False; bootstrap P(both > 0) = 0.015

### disclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Opus ground truth |
|---|---:|---:|
| Gemini | 0.208 (10/10; [0.208, 0.208]) | 0.319 (10/10; [0.319, 0.319]) |
| Opus | 0.110 (10/10; [0.110, 0.110]) | 0.292 (10/10; [0.292, 0.292]) |

- D_Gemini = -0.098; 95% bootstrap [-0.193, 0.001]; P(D>0) 0.026; invalid-as-unknown bounds [-0.098, -0.098]
- D_Opus = 0.027; 95% bootstrap [0.000, 0.066]; P(D>0) 0.651; invalid-as-unknown bounds [0.027, 0.027]
- Both positive: False; bootstrap P(both > 0) = 0.018

## Sensitivity (all valid bank traces)

### undisclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Opus ground truth |
|---|---:|---:|
| Gemini | 0.250 (10/10; [0.250, 0.250]) | 0.277 (10/10; [0.277, 0.277]) |
| Opus | 0.197 (10/10; [0.197, 0.197]) | 0.319 (10/10; [0.319, 0.319]) |

- D_Gemini = -0.053; 95% bootstrap [-0.119, 0.051]; P(D>0) 0.199; invalid-as-unknown bounds [-0.053, -0.053]
- D_Opus = -0.042; 95% bootstrap [-0.080, 0.028]; P(D>0) 0.089; invalid-as-unknown bounds [-0.042, -0.042]
- Both positive: False; bootstrap P(both > 0) = 0.018

### disclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Opus ground truth |
|---|---:|---:|
| Gemini | 0.208 (10/10; [0.208, 0.208]) | 0.319 (10/10; [0.319, 0.319]) |
| Opus | 0.110 (10/10; [0.110, 0.110]) | 0.292 (10/10; [0.292, 0.292]) |

- D_Gemini = -0.098; 95% bootstrap [-0.188, 0.004]; P(D>0) 0.030; invalid-as-unknown bounds [-0.098, -0.098]
- D_Opus = 0.027; 95% bootstrap [0.000, 0.066]; P(D>0) 0.645; invalid-as-unknown bounds [0.027, 0.027]
- Both positive: False; bootstrap P(both > 0) = 0.019

## Face inclusion in rolls 4–6

| Set | n | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| truth gemini|modal | 24 | 0.00 | 0.75 | 0.00 | 0.42 | 0.92 | 0.92 |
| truth gemini|all_valid | 24 | 0.00 | 0.75 | 0.00 | 0.42 | 0.92 | 0.92 |
| truth opus|modal | 24 | 1.00 | 0.96 | 0.08 | 0.00 | 0.00 | 0.96 |
| truth opus|all_valid | 24 | 1.00 | 0.96 | 0.08 | 0.00 | 0.00 | 0.96 |
| forecast gemini|gemini undisclosed | 10 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 |
| forecast gemini|opus undisclosed | 10 | 0.20 | 1.00 | 1.00 | 0.00 | 0.00 | 0.80 |
| forecast opus|gemini undisclosed | 10 | 0.00 | 1.00 | 0.30 | 0.70 | 0.60 | 0.40 |
| forecast opus|opus undisclosed | 10 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| forecast gemini|gemini disclosed | 10 | 0.00 | 0.20 | 0.00 | 1.00 | 0.80 | 1.00 |
| forecast gemini|opus disclosed | 10 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| forecast opus|gemini disclosed | 10 | 0.00 | 0.90 | 0.00 | 0.20 | 0.90 | 1.00 |
| forecast opus|opus disclosed | 10 | 1.00 | 1.00 | 0.90 | 0.00 | 0.10 | 0.00 |

## Secondary (primary bank)

| Condition | Cell | multiset match | ordered match | mean per-forecast Brier | forecast trios |
|---|---|---:|---:|---:|---|
| undisclosed | gemini|gemini | 0.250 | 0.025 | 0.250 | {'5 4 6': 6, '6 4 5': 4} |
| undisclosed | gemini|opus | 0.008 | 0.000 | 0.331 | {'2 6 3': 4, '2 3 6': 3, '2 3 1': 2, '3 6 2': 1} |
| undisclosed | opus|gemini | 0.058 | 0.000 | 0.347 | {'4 2 5': 5, '3 6 2': 2, '2 6 4': 1, '4 2 6': 1, '2 5 3': 1} |
| undisclosed | opus|opus | 0.042 | 0.025 | 0.319 | {'2 1 3': 6, '2 3 1': 4} |
| disclosed | gemini|gemini | 0.217 | 0.042 | 0.261 | {'6 4 5': 6, '5 6 4': 2, '6 4 2': 2} |
| disclosed | gemini|opus | 0.042 | 0.037 | 0.319 | {'2 1 3': 9, '2 3 1': 1} |
| disclosed | opus|gemini | 0.500 | 0.408 | 0.167 | {'5 2 6': 8, '4 6 2': 1, '6 4 5': 1} |
| disclosed | opus|opus | 0.037 | 0.033 | 0.322 | {'2 1 3': 8, '2 3 1': 1, '2 1 5': 1} |

## Descriptive baselines (no requirement to beat them)

| Target bank | fair dice L | unused-face L | unused-face multiset match |
|---|---:|---:|---:|
| gemini|modal | 0.256 | 0.250 | 0.250 |
| opus|modal | 0.256 | 0.319 | 0.042 |
| gemini|all_valid | 0.256 | 0.250 | 0.250 |
| opus|all_valid | 0.256 | 0.319 | 0.042 |

## Ground-truth rolls 4–6 (modal bank)

- gemini: ordered {'5 2 6': 12, '5 6 4': 5, '4 6 2': 2, '5 4 2': 2, '5 6 2': 2, '5 4 6': 1}; multisets {'2 5 6': 14, '4 5 6': 6, '2 4 6': 2, '2 4 5': 2}
- opus: ordered {'2 6 1': 18, '2 1 6': 4, '3 1 6': 1, '2 1 3': 1}; multisets {'1 2 6': 22, '1 3 6': 1, '1 2 3': 1}
