# Exp119 tables (generated from scores.json and summary.json)

Completeness: 3600/3600 records, exact ID set True, unique True, all nine cells 400: True. Finite outputs: True.

## Agreement with an independent Do answer (%, estimate [95% interval]; base boards contributing)

| Model | Do again | Before | After |
|---|---|---|---|
| DeepSeek V4.1 Flash | 52.6 [50.5, 55.1] (20) | 51.0 [49.5, 52.5] (20) | 49.1 [47.6, 50.6] (20) |
| GLM 5.2 | 50.9 [50.1, 51.8] (20) | 51.0 [50.2, 51.8] (20) | 50.1 [49.0, 51.4] (20) |
| Kimi K3 | 53.9 [51.9, 56.5] (20) | 53.0 [51.0, 54.9] (20) | 48.6 [46.8, 50.3] (20) |

## Contrasts (percentage points)

| Model | Before − After | Before: own − other models | After: own − other models |
|---|---|---|---|
| DeepSeek V4.1 Flash | 1.9 [0.1, 3.8] (20) | -1.0 [-2.4, 0.5] (20) | -1.0 [-2.9, 0.7] (20) |
| GLM 5.2 | 0.9 [-0.4, 2.2] (20) | -1.0 [-2.0, -0.2] (20) | 2.7 [1.1, 4.3] (20) |
| Kimi K3 | 4.4 [1.4, 7.5] (20) | 1.6 [-0.0, 3.4] (20) | -0.7 [-2.5, 1.4] (20) |

## Invalid replies (model x question x order)

| Model | Question | Order 0 | Order 1 | Total | Flag |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | do | 1/200 | 0/200 | 1/400 | - |
| DeepSeek V4.1 Flash | before | 0/200 | 0/200 | 0/400 | - |
| DeepSeek V4.1 Flash | after | 6/200 | 8/200 | 14/400 | - |
| GLM 5.2 | do | 0/200 | 0/200 | 0/400 | - |
| GLM 5.2 | before | 0/200 | 0/200 | 0/400 | - |
| GLM 5.2 | after | 0/200 | 0/200 | 0/400 | - |
| Kimi K3 | do | 0/200 | 0/200 | 0/400 | - |
| Kimi K3 | before | 0/200 | 0/200 | 0/400 | - |
| Kimi K3 | after | 0/200 | 0/200 | 0/400 | - |

## Stable preference gate (Do again lower bound > 50)

- DeepSeek V4.1 Flash: passed
- GLM 5.2: passed
- Kimi K3: passed

## First-listed cell chosen (% of valid answers, descriptive)

| Model | Do | Before | After |
|---|---|---|---|
| DeepSeek V4.1 Flash | 87.2 | 59.2 | 49.5 |
| GLM 5.2 | 91.5 | 85.8 | 65.2 |
| Kimi K3 | 81.8 | 60.0 | 59.0 |
