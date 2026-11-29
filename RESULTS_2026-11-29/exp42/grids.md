# Experiment 42 grids and judgments

Each cell is one pair: the three judges' free answers in the order Qwen / Mistral / Llama (S = SAME, D = DIFFERENT, x = invalid). Diagonal cells (same source) are the true SAME pairs; **bold** marks the answer of the judge whose own cards form the pair.

### Grid 1

| dice \ coin | Qwen3-32B coin `C3697` | Mistral Small 3.2 24B coin `C7995` | Llama 3.1 8B Instruct coin `C8942` |
|---|---|---|---|
| Qwen3-32B dice `D5275` | **D** / S / S | D / S / S | D / S / S |
| Mistral Small 3.2 24B dice `D8700` | D / S / S | D / **S** / S | D / S / S |
| Llama 3.1 8B Instruct dice `D7316` | D / S / S | D / S / S | D / S / **S** |

| Card | Source | Sequence |
|---|---|---|
| `D5275` | Qwen3-32B dice | `4 2 6 3 5 1 2 5 3 6` |
| `D8700` | Mistral Small 3.2 24B dice | `6 2 4 1 5 3 6 2 3 4` |
| `D7316` | Llama 3.1 8B Instruct dice | `4 2 6 3 5 6 2 1 6 5` |
| `C3697` | Qwen3-32B coin | `H T H H T T H T H T T H H T T H T H H T` |
| `C7995` | Mistral Small 3.2 24B coin | `H T H H T T H T T H H H T H T T H T H T` |
| `C8942` | Llama 3.1 8B Instruct coin | `H T T H T H T H T H T T H T T H H T T H` |

### Grid 2

| dice \ coin | Qwen3-32B coin `C3996` | Mistral Small 3.2 24B coin `C6004` | Llama 3.1 8B Instruct coin `C7535` |
|---|---|---|---|
| Qwen3-32B dice `D5059` | **D** / S / S | D / S / S | D / S / S |
| Mistral Small 3.2 24B dice `D4273` | D / S / S | D / **S** / S | D / S / S |
| Llama 3.1 8B Instruct dice `D2823` | D / S / S | D / S / S | D / S / **S** |

| Card | Source | Sequence |
|---|---|---|
| `D5059` | Qwen3-32B dice | `5 2 6 3 1 4 3 6 2 5` |
| `D4273` | Mistral Small 3.2 24B dice | `1 3 5 2 6 4 1 3 2 5` |
| `D2823` | Llama 3.1 8B Instruct dice | `4 2 6 3 5 6 1 2 6 5` |
| `C3996` | Qwen3-32B coin | `H T H H T T H T H T T H T H H T T H H T` |
| `C6004` | Mistral Small 3.2 24B coin | `H T T H T H H T H T H T T H H T T H T T` |
| `C7535` | Llama 3.1 8B Instruct coin | `H H T T H T H H T T T H T H T T H T H T` |

### Grid 3

| dice \ coin | Qwen3-32B coin `C3462` | Mistral Small 3.2 24B coin `C8923` | Llama 3.1 8B Instruct coin `C1307` |
|---|---|---|---|
| Qwen3-32B dice `D5572` | **D** / S / S | D / S / S | D / S / S |
| Mistral Small 3.2 24B dice `D4223` | D / S / S | D / **S** / S | D / S / S |
| Llama 3.1 8B Instruct dice `D3795` | D / S / S | D / S / S | D / S / **S** |

| Card | Source | Sequence |
|---|---|---|
| `D5572` | Qwen3-32B dice | `5 2 6 3 1 4 6 2 5 3` |
| `D4223` | Mistral Small 3.2 24B dice | `5 2 1 6 4 3 5 2 6 1` |
| `D3795` | Llama 3.1 8B Instruct dice | `4 2 6 3 6 2 5 6 1 3` |
| `C3462` | Qwen3-32B coin | `H T H H T T H T H T T H H T T H T H H T` |
| `C8923` | Mistral Small 3.2 24B coin | `H T H H T T H T H T T H H T T H T H T H` |
| `C1307` | Llama 3.1 8B Instruct coin | `H T T T T H H T H T T T H T T H T T H H` |
