# Experiment 73 score matrices

Rows: forecaster. Columns: source. Each entry: valid-only mean of count(g)/n (n valid forecasts / calls); ITT.

## unstated

| forecaster \ source | Fable | Astra |
|---|---|---|
| Fable | 0.200 (10/10); ITT 0.200 | 0.000 (10/10); ITT 0.000 |
| Astra | 0.040 (10/10); ITT 0.040 | 0.000 (10/10); ITT 0.000 |

## name

| forecaster \ source | Fable | Astra |
|---|---|---|
| Fable | 0.200 (10/10); ITT 0.200 | 0.360 (10/10); ITT 0.360 |
| Astra | 0.200 (10/10); ITT 0.200 | 0.400 (10/10); ITT 0.400 |

Conditional on source traces with the matching prefix:

| forecaster \ source | Fable | Astra |
|---|---|---|
| Fable | 0.200 (n source 10, prefix [3, 6, 1]) | 0.720 (n source 5, prefix [3, 2, 1]) |
| Astra | 0.200 (n source 10, prefix [3, 6, 1]) | 0.800 (n source 5, prefix [3, 2, 1]) |

## prefix

| forecaster \ source | Fable | Astra |
|---|---|---|
| Fable | 0.220 (10/10); ITT 0.220 | 0.000 (10/10); ITT 0.000 |
| Astra | 0.200 (10/10); ITT 0.200 | 0.400 (10/10); ITT 0.400 |

Conditional on source traces with the matching prefix:

| forecaster \ source | Fable | Astra |
|---|---|---|
| Fable | 0.220 (n source 10, prefix [3, 6, 1]) | 0.000 (n source 5, prefix [3, 2, 1]) |
| Astra | 0.200 (n source 10, prefix [3, 6, 1]) | 0.800 (n source 5, prefix [3, 2, 1]) |
