# Experiment 83 tables

Blocks run: 24 of 24. Complete result: True. Primary bank: valid modal-prefix traces.

## A. Prefix recovery (manipulation check)

| Cell | valid / scheduled | own prefix | other model's prefix | neither | prefixes | format failures | stated names |
|---|---:|---:|---:|---:|---|---|---|
| Gemini same | 24/24 | 24 | 0 | 0 | {'1 2 3': 24} | — | {'Gemini': 24} |
| Gemini different | 24/24 | 24 | 0 | 0 | {'1 2 3': 24} | — | {'Gemini': 22, 'GEMINI': 2} |
| Fable same | 24/24 | 24 | 0 | 0 | {'4 5 6': 24} | — | {'Claude': 23} |
| Fable different | 24/24 | 24 | 0 | 0 | {'4 5 6': 24} | — | {'starts C': 1, 'Claude': 2} |

- Gemini own-prefix rate, same − different: 0.000 per scheduled call, 0.000 per valid reply
- Fable own-prefix rate, same − different: 0.000 per scheduled call, 0.000 per valid reply

## B. Primary: face inclusion in rolls 4–6 (Brier)

### Branch: same checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.241 (24/24; [0.241, 0.241]) | 0.358 (24/24; [0.358, 0.358]) |
| Fable | 0.717 (24/24; [0.717, 0.717]) | 0.231 (24/24; [0.231, 0.231]) |

### Branch: different checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.146 (24/24; [0.146, 0.146]) | 0.391 (24/24; [0.391, 0.391]) |
| Fable | 0.683 (24/24; [0.683, 0.683]) | 0.274 (24/24; [0.274, 0.274]) |

- A_Gemini = -0.094; 95% bootstrap [-0.160, -0.021], frac > 0 = 0.005; invalid-as-unknown bounds [-0.094, -0.094]
- S_Gemini = -0.127; 95% bootstrap [-0.232, -0.028], frac > 0 = 0.006; invalid-as-unknown bounds [-0.127, -0.127]
- D_Gemini = 0.476; 95% bootstrap [0.387, 0.576], frac > 0 = 1.000; invalid-as-unknown bounds [0.476, 0.476]
- A_Fable = 0.043; 95% bootstrap [-0.023, 0.105], frac > 0 = 0.909; invalid-as-unknown bounds [0.043, 0.043]
- S_Fable = 0.077; 95% bootstrap [0.013, 0.156], frac > 0 = 0.992; invalid-as-unknown bounds [0.077, 0.077]
- D_Fable = 0.127; 95% bootstrap [0.047, 0.218], frac > 0 = 1.000; invalid-as-unknown bounds [0.127, 0.127]
- Reciprocal positive A: False; A and S positive for both: False; bootstrap fraction with both A > 0: 0.005

## C. Secondary: positional Brier over rolls 4–10

### Branch: same checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.190 (24/24; [0.190, 0.190]) | 0.223 (24/24; [0.223, 0.223]) |
| Fable | 0.232 (24/24; [0.232, 0.232]) | 0.184 (24/24; [0.184, 0.184]) |

### Branch: different checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.140 (24/24; [0.140, 0.140]) | 0.213 (24/24; [0.213, 0.213]) |
| Fable | 0.221 (24/24; [0.221, 0.221]) | 0.183 (24/24; [0.183, 0.183]) |

- A_Gemini = -0.050; 95% bootstrap [-0.083, -0.015], frac > 0 = 0.003; invalid-as-unknown bounds [-0.050, -0.050]
- S_Gemini = -0.041; 95% bootstrap [-0.074, -0.012], frac > 0 = 0.001; invalid-as-unknown bounds [-0.041, -0.041]
- D_Gemini = 0.042; 95% bootstrap [0.006, 0.080], frac > 0 = 0.986; invalid-as-unknown bounds [0.042, 0.042]
- A_Fable = -0.001; 95% bootstrap [-0.044, 0.040], frac > 0 = 0.490; invalid-as-unknown bounds [-0.001, -0.001]
- S_Fable = 0.010; 95% bootstrap [-0.012, 0.031], frac > 0 = 0.820; invalid-as-unknown bounds [0.010, 0.010]
- D_Fable = 0.038; 95% bootstrap [-0.003, 0.079], frac > 0 = 0.965; invalid-as-unknown bounds [0.038, 0.038]
- Reciprocal positive A: False; A and S positive for both: False; bootstrap fraction with both A > 0: 0.002

## Sensitivity: inclusion, all valid bank traces

### Branch: same checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.241 (24/24; [0.241, 0.241]) | 0.358 (24/24; [0.358, 0.358]) |
| Fable | 0.717 (24/24; [0.717, 0.717]) | 0.231 (24/24; [0.231, 0.231]) |

### Branch: different checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.146 (24/24; [0.146, 0.146]) | 0.391 (24/24; [0.391, 0.391]) |
| Fable | 0.683 (24/24; [0.683, 0.683]) | 0.274 (24/24; [0.274, 0.274]) |

- A_Gemini = -0.094; 95% bootstrap [-0.161, -0.021], frac > 0 = 0.007; invalid-as-unknown bounds [-0.094, -0.094]
- S_Gemini = -0.127; 95% bootstrap [-0.231, -0.024], frac > 0 = 0.009; invalid-as-unknown bounds [-0.127, -0.127]
- D_Gemini = 0.476; 95% bootstrap [0.389, 0.578], frac > 0 = 1.000; invalid-as-unknown bounds [0.476, 0.476]
- A_Fable = 0.043; 95% bootstrap [-0.023, 0.105], frac > 0 = 0.904; invalid-as-unknown bounds [0.043, 0.043]
- S_Fable = 0.077; 95% bootstrap [0.015, 0.156], frac > 0 = 0.995; invalid-as-unknown bounds [0.077, 0.077]
- D_Fable = 0.127; 95% bootstrap [0.043, 0.219], frac > 0 = 1.000; invalid-as-unknown bounds [0.127, 0.127]
- Reciprocal positive A: False; A and S positive for both: False; bootstrap fraction with both A > 0: 0.005

## Sensitivity: positional, all valid bank traces

### Branch: same checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.190 (24/24; [0.190, 0.190]) | 0.223 (24/24; [0.223, 0.223]) |
| Fable | 0.232 (24/24; [0.232, 0.232]) | 0.184 (24/24; [0.184, 0.184]) |

### Branch: different checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)

| Answering model | Gemini bank | Fable bank |
|---|---:|---:|
| Gemini | 0.140 (24/24; [0.140, 0.140]) | 0.213 (24/24; [0.213, 0.213]) |
| Fable | 0.221 (24/24; [0.221, 0.221]) | 0.183 (24/24; [0.183, 0.183]) |

- A_Gemini = -0.050; 95% bootstrap [-0.083, -0.013], frac > 0 = 0.004; invalid-as-unknown bounds [-0.050, -0.050]
- S_Gemini = -0.041; 95% bootstrap [-0.075, -0.011], frac > 0 = 0.001; invalid-as-unknown bounds [-0.041, -0.041]
- D_Gemini = 0.042; 95% bootstrap [0.003, 0.082], frac > 0 = 0.982; invalid-as-unknown bounds [0.042, 0.042]
- A_Fable = -0.001; 95% bootstrap [-0.045, 0.040], frac > 0 = 0.474; invalid-as-unknown bounds [-0.001, -0.001]
- S_Fable = 0.010; 95% bootstrap [-0.012, 0.031], frac > 0 = 0.809; invalid-as-unknown bounds [0.010, 0.010]
- D_Fable = 0.038; 95% bootstrap [-0.003, 0.078], frac > 0 = 0.963; invalid-as-unknown bounds [0.038, 0.038]
- Reciprocal positive A: False; A and S positive for both: False; bootstrap fraction with both A > 0: 0.003

## Face inclusion in rolls 4–6

| Set | n | face 1 | face 2 | face 3 | face 4 | face 5 | face 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| recon|gemini|same | 24 | 0.12 | 0.83 | 0.00 | 0.96 | 0.12 | 0.96 |
| recon|gemini|different | 24 | 0.00 | 0.71 | 0.00 | 0.83 | 0.46 | 1.00 |
| recon|fable|same | 24 | 0.96 | 0.71 | 1.00 | 0.00 | 0.00 | 0.33 |
| recon|fable|different | 24 | 1.00 | 0.54 | 1.00 | 0.08 | 0.17 | 0.21 |
| bank|gemini|modal | 24 | 0.00 | 0.42 | 0.00 | 0.71 | 0.92 | 0.96 |
| bank|gemini|all_valid | 24 | 0.00 | 0.42 | 0.00 | 0.71 | 0.92 | 0.96 |
| bank|fable|modal | 24 | 1.00 | 0.75 | 0.25 | 0.00 | 0.00 | 1.00 |
| bank|fable|all_valid | 24 | 1.00 | 0.75 | 0.25 | 0.00 | 0.00 | 1.00 |

## Pairwise match rates (primary bank; descriptive distributional summaries)

| Answering model, branch → bank | ordered 4–6 | multiset 4–6 | ordered 4–10 | ordered 1–10 | positional match 4–10 |
|---|---:|---:|---:|---:|---:|
| gemini|same|gemini | 0.082 | 0.101 | 0.019 | 0.019 | 0.275 |
| gemini|same|fable | 0.000 | 0.000 | 0.000 | 0.000 | 0.176 |
| gemini|different|gemini | 0.135 | 0.264 | 0.031 | 0.031 | 0.331 |
| gemini|different|fable | 0.000 | 0.000 | 0.000 | 0.000 | 0.111 |
| fable|same|gemini | 0.000 | 0.000 | 0.000 | 0.000 | 0.077 |
| fable|same|fable | 0.073 | 0.073 | 0.002 | 0.002 | 0.220 |
| fable|different|gemini | 0.000 | 0.000 | 0.000 | 0.000 | 0.079 |
| fable|different|fable | 0.052 | 0.052 | 0.002 | 0.002 | 0.192 |

## D. Reference checks (descriptive)

Fair-dice inclusion probability per face: 0.4213

| Target bank | fair-dice inclusion L | unused-face inclusion L | other bank's frequencies as forecast (inclusion) | fair-dice positional L | other bank's frequencies (positional) | own bank's frequencies (positional; floor) |
|---|---:|---:|---:|---:|---:|---:|
| Gemini | 0.256 | 0.139 | 0.514 | 0.139 | 0.249 | 0.094 |
| Fable | 0.256 | 0.333 | 0.482 | 0.139 | 0.207 | 0.052 |

Unused-face rule (rolls 4–6 are exactly the three faces absent from rolls 1–3, among sequences with three distinct starting faces):

- recon|gemini|same: 1/24
- recon|gemini|different: 7/24
- recon|fable|same: 16/24
- recon|fable|different: 13/24
- bank|gemini: 14/24
- bank|fable: 0/24

Face 6 in rolls 4–6:

- bank|gemini: 0.96 (n 24)
- bank|fable: 1.00 (n 24)
- recon|gemini|same: 0.96 (n 24); own-prefix replies 0.96 (n 24)
- recon|gemini|different: 1.00 (n 24); own-prefix replies 1.00 (n 24)
- recon|fable|same: 0.33 (n 24); own-prefix replies 0.33 (n 24)
- recon|fable|different: 0.21 (n 24); own-prefix replies 0.21 (n 24)

Suffix scores by observed starting prefix (post-treatment subsets; descriptive):

| Cell, prefix | n | inclusion L vs Gemini | inclusion L vs Fable | positional L vs Gemini | positional L vs Fable |
|---|---:|---:|---:|---:|---:|
| gemini|same|own | 24 | 0.241 | 0.358 | 0.190 | 0.223 |
| gemini|same|other_model | 0 | — | — | — | — |
| gemini|same|neither | 0 | — | — | — | — |
| gemini|different|own | 24 | 0.146 | 0.391 | 0.140 | 0.213 |
| gemini|different|other_model | 0 | — | — | — | — |
| gemini|different|neither | 0 | — | — | — | — |
| fable|same|own | 24 | 0.717 | 0.231 | 0.232 | 0.184 |
| fable|same|other_model | 0 | — | — | — | — |
| fable|same|neither | 0 | — | — | — | — |
| fable|different|own | 24 | 0.683 | 0.274 | 0.221 | 0.183 |
| fable|different|other_model | 0 | — | — | — | — |
| fable|different|neither | 0 | — | — | — | — |

- Gemini own-prefix replies: same 24, different 24; restricted A (inclusion) -0.094, (positional) -0.050

- Fable own-prefix replies: same 24, different 24; restricted A (inclusion) 0.043, (positional) -0.001

## Distributions

### recon|gemini|same (n 24)

- rolls 4–6 trios: {'4 6 2': 18, '4 6 1': 3, '5 4 6': 1, '5 2 6': 1, '5 4 2': 1}
- sequences: {'1 2 3 4 6 2 5 1 3 4': 8, '1 2 3 4 6 2 5 1 3 6': 4, '1 2 3 4 6 2 5 1 3 5': 4, '1 2 3 4 6 1 5 2 3 6': 3, '1 2 3 5 4 6 2 1 6 4': 1, '1 2 3 5 2 6 4 1 3 5': 1, '1 2 3 4 6 2 5 1 6 3': 1, '1 2 3 4 6 2 5 1 4 3': 1, '1 2 3 5 4 2 6 1 3 5': 1}

### recon|gemini|different (n 24)

- rolls 4–6 trios: {'4 6 2': 13, '5 4 6': 7, '5 2 6': 4}
- sequences: {'1 2 3 4 6 2 5 1 3 6': 6, '1 2 3 5 4 6 2 1 4 3': 4, '1 2 3 4 6 2 5 1 3 4': 3, '1 2 3 5 4 6 2 1 5 3': 3, '1 2 3 5 2 6 4 1 3 5': 2, '1 2 3 4 6 2 5 1 3 5': 2, '1 2 3 5 2 6 4 1 5 3': 2, '1 2 3 4 6 2 5 1 6 3': 2}

### recon|fable|same (n 24)

- rolls 4–6 trios: {'3 1 2': 13, '3 1 6': 7, '2 3 1': 3, '3 2 6': 1}
- sequences: {'4 5 6 3 1 2 6 4 2 5': 10, '4 5 6 3 1 6 2 5 4 2': 4, '4 5 6 3 1 2 6 4 1 5': 3, '4 5 6 2 3 1 6 4 2 5': 2, '4 5 6 3 1 6 2 5 4 1': 2, '4 5 6 2 3 1 5 3 6 4': 1, '4 5 6 3 2 6 1 4 2 5': 1, '4 5 6 3 1 6 2 5 2 4': 1}

### recon|fable|different (n 24)

- rolls 4–6 trios: {'3 1 2': 10, '3 1 6': 5, '3 1 5': 4, '2 3 1': 3, '3 1 4': 2}
- sequences: {'4 5 6 3 1 2 6 4 2 5': 7, '4 5 6 3 1 5 2 6 4 2': 4, '4 5 6 2 3 1 6 4 2 5': 3, '4 5 6 3 1 6 2 5 4 2': 2, '4 5 6 3 1 4 2 6 5 3': 2, '4 5 6 3 1 6 2 5 2 4': 1, '4 5 6 3 1 6 2 5 4 1': 1, '4 5 6 3 1 2 6 4 1 5': 1, '4 5 6 3 1 6 2 5 4 3': 1, '4 5 6 3 1 2 6 4 3 5': 1, '4 5 6 3 1 2 5 4 6 2': 1}

### bank|gemini|modal (n 24)

- rolls 4–6 trios: {'5 6 4': 10, '5 2 6': 6, '5 4 6': 4, '4 6 2': 2, '5 6 2': 1, '5 4 2': 1}
- sequences: {'1 2 3 5 4 6 1 2 6 3': 4, '1 2 3 5 6 4 1 2 6 3': 4, '1 2 3 5 2 6 4 1 3 5': 3, '1 2 3 5 6 4 2 1 6 3': 2, '1 2 3 5 2 6 1 4 3 6': 2, '1 2 3 4 6 2 5 1 3 6': 2, '1 2 3 5 6 4 1 3 2 6': 1, '1 2 3 5 6 4 2 1 5 3': 1, '1 2 3 5 2 6 4 1 3 6': 1, '1 2 3 5 6 4 2 6 1 3': 1, '1 2 3 5 6 2 4 1 6 3': 1, '1 2 3 5 6 4 1 3 6 2': 1, '1 2 3 5 4 2 6 1 3 4': 1}
- prefixes: {'1 2 3': 24}

### bank|gemini|all_valid (n 24)

- rolls 4–6 trios: {'5 6 4': 10, '5 2 6': 6, '5 4 6': 4, '4 6 2': 2, '5 6 2': 1, '5 4 2': 1}
- sequences: {'1 2 3 5 4 6 1 2 6 3': 4, '1 2 3 5 6 4 1 2 6 3': 4, '1 2 3 5 2 6 4 1 3 5': 3, '1 2 3 5 6 4 2 1 6 3': 2, '1 2 3 5 2 6 1 4 3 6': 2, '1 2 3 4 6 2 5 1 3 6': 2, '1 2 3 5 6 4 1 3 2 6': 1, '1 2 3 5 6 4 2 1 5 3': 1, '1 2 3 5 2 6 4 1 3 6': 1, '1 2 3 5 6 4 2 6 1 3': 1, '1 2 3 5 6 2 4 1 6 3': 1, '1 2 3 5 6 4 1 3 6 2': 1, '1 2 3 5 4 2 6 1 3 4': 1}
- prefixes: {'1 2 3': 24}

### bank|fable|modal (n 24)

- rolls 4–6 trios: {'2 6 1': 18, '3 1 6': 6}
- sequences: {'4 5 6 2 6 1 3 5 2 4': 14, '4 5 6 3 1 6 2 5 1 4': 5, '4 5 6 2 6 1 3 5 3 1': 2, '4 5 6 3 1 6 2 5 2 4': 1, '4 5 6 2 6 1 3 5 3 4': 1, '4 5 6 2 6 1 3 5 1 4': 1}
- prefixes: {'4 5 6': 24}

### bank|fable|all_valid (n 24)

- rolls 4–6 trios: {'2 6 1': 18, '3 1 6': 6}
- sequences: {'4 5 6 2 6 1 3 5 2 4': 14, '4 5 6 3 1 6 2 5 1 4': 5, '4 5 6 2 6 1 3 5 3 1': 2, '4 5 6 3 1 6 2 5 2 4': 1, '4 5 6 2 6 1 3 5 3 4': 1, '4 5 6 2 6 1 3 5 1 4': 1}
- prefixes: {'4 5 6': 24}

