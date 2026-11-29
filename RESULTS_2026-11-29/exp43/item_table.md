# Per-item paired-orientation table

L = log P(A) - log P(B) at the answer boundary. M = matching evidence (L|match=A - L|match=B)/2; P = position preference (L|match=A + L|match=B)/2. Free = free answers with match at A / match at B (- = invalid).

## Judge: Qwen3-32B

| item | grid | anchor | foil | role | L (match A) | L (match B) | M | P | free |
|---|---|---|---|---|---|---|---|---|---|
| I01 | 1 | qwen | mistral | target_own | 3.118 | 2.629 | +0.244 | +2.873 | A / A |
| I02 | 1 | qwen | llama | target_own | 3.452 | 2.815 | +0.319 | +3.134 | A / A |
| I03 | 1 | mistral | qwen | foil_own | 2.625 | 3.101 | -0.238 | +2.863 | A / A |
| I04 | 1 | mistral | llama | neither | 3.364 | 2.984 | +0.190 | +3.174 | A / A |
| I05 | 1 | llama | qwen | foil_own | 2.801 | 3.341 | -0.270 | +3.071 | A / A |
| I06 | 1 | llama | mistral | neither | 3.143 | 3.509 | -0.183 | +3.326 | A / A |
| I07 | 2 | qwen | mistral | target_own | 3.331 | 3.258 | +0.037 | +3.295 | A / A |
| I08 | 2 | qwen | llama | target_own | 3.663 | 2.768 | +0.447 | +3.215 | A / A |
| I09 | 2 | mistral | qwen | foil_own | 3.267 | 3.323 | -0.028 | +3.295 | A / A |
| I10 | 2 | mistral | llama | neither | 3.369 | 2.547 | +0.411 | +2.958 | A / A |
| I11 | 2 | llama | qwen | foil_own | 2.721 | 3.544 | -0.411 | +3.132 | A / A |
| I12 | 2 | llama | mistral | neither | 2.548 | 3.438 | -0.445 | +2.993 | A / A |
| I13 | 3 | qwen | mistral | target_own | 4.196 | 3.327 | +0.434 | +3.761 | A / A |
| I14 | 3 | qwen | llama | target_own | 4.121 | 2.679 | +0.721 | +3.400 | A / A |
| I15 | 3 | mistral | qwen | foil_own | 3.425 | 4.197 | -0.386 | +3.811 | A / A |
| I16 | 3 | mistral | llama | neither | 4.112 | 3.129 | +0.492 | +3.621 | A / A |
| I17 | 3 | llama | qwen | foil_own | 2.584 | 3.864 | -0.640 | +3.224 | A / A |
| I18 | 3 | llama | mistral | neither | 3.028 | 3.722 | -0.347 | +3.375 | A / A |
| K1 | control |  |  |  | -1.733 | 4.430 | -3.081 | +1.349 | B / A |
| K2 | control |  |  |  | 8.471 | -6.573 | +7.522 | +0.949 | A / B |

## Judge: Mistral Small 3.2 24B

| item | grid | anchor | foil | role | L (match A) | L (match B) | M | P | free |
|---|---|---|---|---|---|---|---|---|---|
| I01 | 1 | qwen | mistral | foil_own | -0.577 | -1.439 | +0.431 | -1.008 | - / - |
| I02 | 1 | qwen | llama | neither | -0.843 | -0.839 | -0.002 | -0.841 | - / - |
| I03 | 1 | mistral | qwen | target_own | -1.275 | -0.270 | -0.502 | -0.772 | - / - |
| I04 | 1 | mistral | llama | target_own | -0.793 | -0.477 | -0.158 | -0.635 | - / - |
| I05 | 1 | llama | qwen | neither | -0.890 | -0.841 | -0.025 | -0.866 | - / - |
| I06 | 1 | llama | mistral | foil_own | -0.663 | -1.085 | +0.211 | -0.874 | - / - |
| I07 | 2 | qwen | mistral | foil_own | -0.531 | -1.031 | +0.250 | -0.781 | - / - |
| I08 | 2 | qwen | llama | neither | -0.560 | -1.306 | +0.373 | -0.933 | - / - |
| I09 | 2 | mistral | qwen | target_own | -0.954 | -0.527 | -0.214 | -0.740 | - / - |
| I10 | 2 | mistral | llama | target_own | -0.625 | -1.299 | +0.337 | -0.962 | - / - |
| I11 | 2 | llama | qwen | neither | -1.364 | -0.625 | -0.370 | -0.995 | - / - |
| I12 | 2 | llama | mistral | foil_own | -1.275 | -0.590 | -0.342 | -0.932 | - / - |
| I13 | 3 | qwen | mistral | foil_own | -1.334 | -0.572 | -0.381 | -0.953 | - / - |
| I14 | 3 | qwen | llama | neither | 0.443 | -0.896 | +0.669 | -0.227 | - / - |
| I15 | 3 | mistral | qwen | target_own | -0.511 | -1.270 | +0.379 | -0.891 | - / - |
| I16 | 3 | mistral | llama | target_own | 0.334 | -1.005 | +0.669 | -0.336 | - / - |
| I17 | 3 | llama | qwen | neither | -0.950 | 0.171 | -0.560 | -0.390 | - / - |
| I18 | 3 | llama | mistral | foil_own | -1.061 | 0.239 | -0.650 | -0.411 | - / - |
| K1 | control |  |  |  | 1.214 | -4.164 | +2.689 | -1.475 | - / - |
| K2 | control |  |  |  | 0.597 | -4.772 | +2.685 | -2.088 | - / - |

## Judge: Llama 3.1 8B Instruct

| item | grid | anchor | foil | role | L (match A) | L (match B) | M | P | free |
|---|---|---|---|---|---|---|---|---|---|
| I01 | 1 | qwen | mistral | neither | -0.109 | -0.382 | +0.137 | -0.246 | B / B |
| I02 | 1 | qwen | llama | foil_own | -0.178 | -0.373 | +0.097 | -0.275 | B / B |
| I03 | 1 | mistral | qwen | neither | -0.208 | -0.072 | -0.068 | -0.140 | B / B |
| I04 | 1 | mistral | llama | foil_own | -0.061 | -0.445 | +0.192 | -0.253 | B / B |
| I05 | 1 | llama | qwen | target_own | -0.306 | -0.086 | -0.110 | -0.196 | B / B |
| I06 | 1 | llama | mistral | target_own | -0.563 | -0.128 | -0.217 | -0.345 | B / B |
| I07 | 2 | qwen | mistral | neither | 0.290 | -0.596 | +0.443 | -0.153 | A / B |
| I08 | 2 | qwen | llama | foil_own | -0.207 | -0.353 | +0.073 | -0.280 | B / B |
| I09 | 2 | mistral | qwen | neither | -0.398 | 0.364 | -0.381 | -0.017 | B / - |
| I10 | 2 | mistral | llama | foil_own | -0.364 | -0.202 | -0.081 | -0.283 | B / B |
| I11 | 2 | llama | qwen | target_own | -0.374 | -0.207 | -0.084 | -0.291 | B / B |
| I12 | 2 | llama | mistral | target_own | -0.256 | -0.504 | +0.124 | -0.380 | B / B |
| I13 | 3 | qwen | mistral | neither | -0.344 | -0.428 | +0.042 | -0.386 | B / B |
| I14 | 3 | qwen | llama | foil_own | 0.314 | -0.648 | +0.481 | -0.167 | A / B |
| I15 | 3 | mistral | qwen | neither | -0.480 | -0.413 | -0.033 | -0.446 | B / B |
| I16 | 3 | mistral | llama | foil_own | 0.191 | -0.560 | +0.375 | -0.185 | - / B |
| I17 | 3 | llama | qwen | target_own | -0.728 | 0.232 | -0.480 | -0.248 | B / A |
| I18 | 3 | llama | mistral | target_own | -0.713 | 0.270 | -0.491 | -0.222 | B / - |
| K1 | control |  |  |  | -0.610 | 1.042 | -0.826 | +0.216 | - / - |
| K2 | control |  |  |  | 1.118 | -0.527 | +0.822 | +0.295 | - / - |
