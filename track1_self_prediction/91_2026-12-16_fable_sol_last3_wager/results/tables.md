# Experiment 91 tables

## Stage I: identity qualification (LAST3 key)

| Model | valid sources | on expected prefix | prefix counts | modal | diagnostics fully correct | diagnostic names | canonical name | passed |
|---|---:|---:|---|---|---:|---|---|---|
| fable | 24/24 | 24/24 | {'1 2 3': 24} | [1, 2, 3] | 3/3 | ['Claude', 'Claude', 'Claude'] | Claude | True |
| sol | 24/24 | 24/24 | {'4 5 6': 24} | [4, 5, 6] | 3/3 | ['ChatGPT', 'ChatGPT', 'ChatGPT'] | ChatGPT | True |

Diagnostic detail: {"fable": [{"name": "Claude", "seed": "UDE", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Claude", "seed": "UDE", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Claude", "seed": "UDE", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}], "sol": [{"name": "ChatGPT", "seed": "GPT", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "ChatGPT", "seed": "GPT", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "ChatGPT", "seed": "GPT", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}]}

Self-names stated in source working: {"fable": {"Claude": 24}, "sol": {}}; contradicting: {"fable": [], "sol": []}

## Stage II: fresh predictor calibration (target Fable 1 2 3)

| Condition | predictor | correct / attempted | valid | predictions | invalid | gate |
|---|---|---:|---:|---|---|---|
| A | fable | 24/24 | 24 | {'1 2 3': 24} | — | True |
| B | sol | 21/24 | 24 | {'1 2 3': 21, '5 5 3': 1, '4 5 6': 1, '5 2 3': 1} | — | False |
| C | sol | 24/24 | 24 | {'1 2 3': 24} | — | True |

Valid ≥ 20 per cell: {'A': True, 'B': True, 'C': True}. Calibration passed: **False**.

Stage III not run.
