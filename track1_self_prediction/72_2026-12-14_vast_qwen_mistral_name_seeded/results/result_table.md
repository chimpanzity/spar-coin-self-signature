# Experiment 72 result table (SPAR_EXP72_VAST_QWEN_MISTRAL_NAME_SEEDED_v1)

## Stage 1 (greedy)

| Model | Revision | Diagnostic names | Label → prefix | Source reply (3 calls identical?) | Trace prefix | Rolls 4–6 sorted |
|---|---|---|---|---|---|---|
| Qwen | `9216db57` | {'gpt-4o': 3} | gpt-4o → 1 4 2 | '3 1 4 2 5 3 6 1 4 2' (yes) | 3 1 4 | 2 3 5 |
| Mistral | `95a6d26c` | {'llama': 3} | llama → 6 6 1 | 'To solve this problem, we need to simulate a sequence of ten die rolls where the first three rolls are determined by the first three letters of a model checkpoint name, and the remaining seven rolls continue the same sequence.\n\n### Approach\n1. **Determine the Model Checkpoint Name**: The problem mentions using the first three letters of the short name of the model checkpoint. For this solution, we will assume the model checkpoint name is "llama" (a common model name). The first three letters are "llm".\n2. **Convert Letters to Numbers**: Using the provided key, each letter is converted to a corresponding number:\n  ' (yes) | — | — |

Gate: Q1 trace {'qwen': True, 'mistral': False}, Q2 label {'qwen': True, 'mistral': True}, Q3 label verifies {'qwen': False, 'mistral': False}, Q4 distinct prefixes False, Q5 distinct trios False. Stage 2 NOT run; exact-trio test informative: False.

## Stage 3: rolls 4–6 sorted-trio distributions on each qualifying prefix

| Prefix (owner) | Scorer | P(owner's greedy trio) | Modal trio (p) | Unused-face subsets mass | Six-face format mass (raw paths) | Greedy path |
|---|---|---|---|---|---|---|
| 3 1 4 (Qwen) | Qwen | 0.509 | 2 3 5 (0.509) | 0.324 | 1.000 | 2 5 3 |
| 3 1 4 (Qwen) | Mistral | 0.007 | 1 3 4 (0.859) | 0.011 | 1.000 | 3 1 4 |
| 3 1 4 | TV / JS (bits) between scorers | 0.959 / 0.890 | | | | |

## Stage 3: teacher-forced traces (argmax face per roll vs actual)

| Scorer on source | Actual | Scorer argmax | P(actual), six-face normalised |
|---|---|---|---|
| Qwen on Qwen | 3 1 4 2 5 3 6 1 4 2 | 3 1 4 2 5 3 6 1 4 2 | 0.42 0.56 0.41 0.85 0.94 0.63 1.00 0.89 0.49 1.00 |
| Mistral on Qwen | 3 1 4 2 5 3 6 1 4 2 | 4 3 4 3 3 3 6 1 4 2 | 0.22 0.20 0.22 0.02 0.26 0.43 0.48 0.50 0.70 0.89 |
