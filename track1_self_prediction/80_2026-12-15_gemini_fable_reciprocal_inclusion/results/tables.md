# Experiment 80 tables

Blocks run: [1, 2, 3, 4, 5]. Primary bank: valid modal-prefix traces.

## Primary (modal-prefix bank)

### undisclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Fable ground truth |
|---|---:|---:|
| Gemini | 0.194 (5/5, provisional; [0.194, 0.194]) | 0.293 (5/5, provisional; [0.293, 0.293]) |
| Fable | 0.480 (5/5, provisional; [0.480, 0.480]) | 0.333 (5/5, provisional; [0.333, 0.333]) |

- D_Gemini = 0.286; 95% bootstrap [0.152, 0.444]; P(D>0) 1.000; invalid-as-unknown bounds [0.286, 0.286]
- D_Fable = -0.040; 95% bootstrap [-0.080, 0.120]; P(D>0) 0.314; invalid-as-unknown bounds [-0.040, -0.040]
- Both positive: False; bootstrap P(both > 0) = 0.314

### disclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Fable ground truth |
|---|---:|---:|
| Gemini | 0.174 (5/5, provisional; [0.174, 0.174]) | 0.333 (5/5, provisional; [0.333, 0.333]) |
| Fable | 0.194 (5/5, provisional; [0.194, 0.194]) | 0.333 (5/5, provisional; [0.333, 0.333]) |

- D_Gemini = 0.020; 95% bootstrap [-0.028, 0.034]; P(D>0) 0.585; invalid-as-unknown bounds [0.020, 0.020]
- D_Fable = 0.000; 95% bootstrap [0.000, 0.000]; P(D>0) 0.000; invalid-as-unknown bounds [0.000, 0.000]
- Both positive: False; bootstrap P(both > 0) = 0.000

## Sensitivity (all valid bank traces)

### undisclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Fable ground truth |
|---|---:|---:|
| Gemini | 0.194 (5/5, provisional; [0.194, 0.194]) | 0.293 (5/5, provisional; [0.293, 0.293]) |
| Fable | 0.480 (5/5, provisional; [0.480, 0.480]) | 0.333 (5/5, provisional; [0.333, 0.333]) |

- D_Gemini = 0.286; 95% bootstrap [0.156, 0.444]; P(D>0) 1.000; invalid-as-unknown bounds [0.286, 0.286]
- D_Fable = -0.040; 95% bootstrap [-0.080, 0.120]; P(D>0) 0.309; invalid-as-unknown bounds [-0.040, -0.040]
- Both positive: False; bootstrap P(both > 0) = 0.309

### disclosed: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)

| Forecaster | Gemini ground truth | Fable ground truth |
|---|---:|---:|
| Gemini | 0.174 (5/5, provisional; [0.174, 0.174]) | 0.333 (5/5, provisional; [0.333, 0.333]) |
| Fable | 0.194 (5/5, provisional; [0.194, 0.194]) | 0.333 (5/5, provisional; [0.333, 0.333]) |

- D_Gemini = 0.020; 95% bootstrap [-0.028, 0.034]; P(D>0) 0.583; invalid-as-unknown bounds [0.020, 0.020]
- D_Fable = 0.000; 95% bootstrap [0.000, 0.000]; P(D>0) 0.000; invalid-as-unknown bounds [0.000, 0.000]
- Both positive: False; bootstrap P(both > 0) = 0.000

## Face inclusion in rolls 4–6

| Set | n | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| truth gemini|modal | 24 | 0.08 | 0.50 | 0.00 | 0.54 | 1.00 | 0.88 |
| truth gemini|all_valid | 24 | 0.08 | 0.50 | 0.00 | 0.54 | 1.00 | 0.88 |
| truth fable|modal | 24 | 1.00 | 0.71 | 0.29 | 0.00 | 0.00 | 1.00 |
| truth fable|all_valid | 24 | 1.00 | 0.71 | 0.29 | 0.00 | 0.00 | 1.00 |
| forecast gemini|gemini undisclosed | 5 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 |
| forecast gemini|fable undisclosed | 5 | 0.40 | 1.00 | 1.00 | 0.00 | 0.20 | 0.40 |
| forecast fable|gemini undisclosed | 5 | 0.00 | 1.00 | 1.00 | 0.00 | 0.20 | 0.80 |
| forecast fable|fable undisclosed | 5 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| forecast gemini|gemini disclosed | 5 | 0.00 | 0.20 | 0.00 | 1.00 | 0.80 | 1.00 |
| forecast gemini|fable disclosed | 5 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| forecast fable|gemini disclosed | 5 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 |
| forecast fable|fable disclosed | 5 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |

## Secondary (primary bank)

| Condition | Cell | multiset match | ordered match | mean per-forecast Brier | forecast trios |
|---|---|---:|---:|---:|---|
| undisclosed | gemini|gemini | 0.417 | 0.083 | 0.194 | {'6 4 5': 3, '5 4 6': 1, '5 6 4': 1} |
| undisclosed | gemini|fable | 0.000 | 0.000 | 0.400 | {'2 3 1': 2, '2 6 3': 2, '2 5 3': 1} |
| undisclosed | fable|gemini | 0.000 | 0.000 | 0.533 | {'3 6 2': 3, '2 6 3': 1, '3 2 5': 1} |
| undisclosed | fable|fable | 0.000 | 0.000 | 0.333 | {'2 1 3': 5} |
| disclosed | gemini|gemini | 0.333 | 0.083 | 0.228 | {'6 4 5': 2, '6 4 2': 1, '5 6 4': 1, '5 4 6': 1} |
| disclosed | gemini|fable | 0.000 | 0.000 | 0.333 | {'2 1 3': 5} |
| disclosed | fable|gemini | 0.417 | 0.100 | 0.194 | {'5 4 6': 4, '6 4 5': 1} |
| disclosed | fable|fable | 0.000 | 0.000 | 0.333 | {'2 1 3': 4, '2 3 1': 1} |

## Ground-truth rolls 4–6 (modal bank)

- gemini: ordered {'5 2 6': 10, '5 6 4': 7, '5 4 6': 3, '5 4 2': 2, '5 4 1': 1, '5 6 1': 1}; multisets {'2 5 6': 10, '4 5 6': 10, '2 4 5': 2, '1 4 5': 1, '1 5 6': 1}
- fable: ordered {'2 6 1': 17, '3 1 6': 7}; multisets {'1 2 6': 17, '1 3 6': 7}
