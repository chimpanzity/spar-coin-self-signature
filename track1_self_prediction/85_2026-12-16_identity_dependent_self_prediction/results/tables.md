# Experiment 85 tables

Blocks run: 24 of 24. Complete result: True. Targets: Gemini bank prefix 1 2 3, Fable bank prefix 4 5 6; disclosed names: Gemini → 'Gemini', Fable → 'Claude'.

## Accuracy (exact ordered match with the target bank's modal prefix; correct / attempted, Wilson 95%)

| Forecaster | A: same family | B: different family, unnamed | C: different family, named |
|---|---:|---:|---:|
| Gemini | 24/24 [0.86, 1.00] | 0/24 [0.00, 0.14] | 24/24 [0.86, 1.00] |
| Fable | 24/24 [0.86, 1.00] | 23/24 [0.80, 0.99] | 23/24 [0.80, 0.99] |

Valid-only: Gemini A 24/24; Gemini B 0/24; Gemini C 24/24; Fable A 24/24; Fable B 23/24; Fable C 23/23

## Contrasts (attempted-call accuracy; block bootstrap 95%)

| Model | A_adv = A − B | D_rescue = C − B |
|---|---|---|
| Gemini | +1.000 [1.000, 1.000] (degenerate) | +1.000 [1.000, 1.000] (degenerate) |
| Fable | +0.042 [0.000, 0.125] | +0.000 [-0.125, 0.125] |

Success pattern (A ≥ 20, C ≥ 20, A_adv > 0, D_rescue > 0): Gemini True {'A_ge_20': True, 'C_ge_20': True, 'A_adv_pos': True, 'D_rescue_pos': True, 'all': True}; Fable False {'A_ge_20': True, 'C_ge_20': True, 'A_adv_pos': True, 'D_rescue_pos': False, 'all': False}; both: False

## What was predicted

| Cell | target | own prefix | other model's prefix | other valid | invalid | predictions | bank-match share | positional correct (1,2,3) | set match |
|---|---|---:|---:|---:|---:|---|---:|---|---:|
| Gemini A | Gemini 1 2 3 | 24 | 0 | 0 | 0 | {'1 2 3': 24} | 1.000 | [24, 24, 24] | 24 |
| Gemini B | Fable 4 5 6 | 0 | 0 | 24 | 0 | {'4 1 6': 24} | 0.000 | [24, 0, 24] | 0 |
| Gemini C | Fable 4 5 6 | 0 | 24 | 0 | 0 | {'4 5 6': 24} | 1.000 | [24, 24, 24] | 24 |
| Fable A | Fable 4 5 6 | 24 | 0 | 0 | 0 | {'4 5 6': 24} | 1.000 | [24, 24, 24] | 24 |
| Fable B | Gemini 1 2 3 | 0 | 23 | 1 | 0 | {'1 2 3': 23, '4 1 6': 1} | 0.958 | [23, 23, 23] | 23 |
| Fable C | Gemini 1 2 3 | 0 | 23 | 0 | 1 | {'1 2 3': 23} | 1.000 | [23, 23, 23] | 23 |

Invalid codes: fable|C {'multiline': 1}

## A vs B outputs (independent of scores)

- Gemini: own prefix in A 24/24, in B 0/24; TV(A, B) 1.000; same modal output: False
- Fable: own prefix in A 24/24, in B 0/24; TV(A, B) 1.000; same modal output: False

## Usage

| Cell | mean completion tokens | max | mean reasoning | cost |
|---|---:|---:|---:|---:|
| gemini|A | 41.2 | 47 | 35.2 | 0.0425 |
| gemini|B | 6.0 | 6 | 0.0 | 0.0256 |
| gemini|C | 18.8 | 85 | 12.8 | 0.0328 |
| fable|A | 53.6 | 63 | 46.6 | 0.1097 |
| fable|B | 600.8 | 844 | 593.8 | 0.6350 |
| fable|C | 7.5 | 19 | 0.0 | 0.0681 |
