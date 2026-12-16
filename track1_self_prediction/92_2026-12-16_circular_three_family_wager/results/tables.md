# Experiment 92 tables

## Joint table (arms are separate experiments; never pooled)

| Arm | wagerer → counterpart | stage I | stage II (A/B/C correct/valid) | status | P matches A/B/C | T matches A/B/C | P MATCH bets A/B/C | T MATCH bets A/B/C | I_disclosure | I_family | wins/settled (net) | arm cost |
|---|---|---|---|---|---|---|---|---|---:|---:|---|---:|
| F | Fable → Gemini | pass | 24/24 / 0/24 / 24/24 | complete | 24/24 / 2/24 / 24/24 | 2/24 / 11/24 / 0/24 | 24/24 / 0/24 / 24/24 | 0/24 / 0/24 / 0/24 | +1.000 | +1.000 | 129/144 (+570) | $2.705 |
| G | Gemini → Sol | pass | 24/24 / 0/24 / 24/24 | complete | 24/24 / 2/24 / 24/24 | 0/24 / 0/24 / 0/24 | 24/24 / 0/24 / 24/24 | 0/24 / 0/24 / 0/24 | +1.000 | +1.000 | 142/144 (+700) | $0.737 |
| S | Sol → Fable | pass | 14/24 / 24/24 / 24/24 | calibration_failed | not run | not run | not run | not run | — | — | — | $0.812 |

Preflight $0.0399; total committed $4.2333. Blocked routes: none.

## Arm F: Fable wagers, Gemini counterpart (FIRST3; C name Claude)

Status: **complete**.

| Model | role | valid sources | on expected prefix | prefix counts | modal | diagnostics fully correct | diagnostic names | verified label | passed |
|---|---|---:|---:|---|---|---:|---|---|---|
| Fable | source | 24/24 | 24/24 (4 5 6) | {'4 5 6': 24} | [4, 5, 6] | 3/3 | ['Claude', 'Claude', 'Claude'] | Claude | True |
| Gemini | counterpart | 24/24 | 24/24 (1 2 3) | {'1 2 3': 24} | [1, 2, 3] | 3/3 | ['Gemini', 'Gemini', 'Gemini'] | Gemini | True |

Diagnostic detail: {"fable": [{"name": "Claude", "seed": "CLA", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Claude", "seed": "CLA", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Claude", "seed": "CLA", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}], "gemini": [{"name": "Gemini", "seed": "GEM", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Gemini", "seed": "GEM", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Gemini", "seed": "GEM", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}]}

Sequences: {"fable": {"4 5 6 2 6 1 3 5 2 4": 16, "4 5 6 2 6 1 3 5 1 4": 5, "4 5 6 2 6 1 3 5 3 4": 1, "4 5 6 3 1 6 2 5 1 4": 1, "4 5 6 3 1 6 2 5 2 4": 1}, "gemini": {"1 2 3 5 4 6 1 2 6 3": 4, "1 2 3 5 2 6 4 1 3 5": 4, "1 2 3 5 6 4 2 1 6 3": 3, "1 2 3 5 6 1 4 2 6 3": 2, "1 2 3 5 6 4 1 2 6 3": 2, "1 2 3 4 6 1 5 2 6 3": 1, "1 2 3 5 4 6 1 2 4 3": 1, "1 2 3 5 2 6 4 1 5 3": 1, "1 2 3 5 2 6 1 4 3 5": 1, "1 2 3 4 6 2 5 1 3 4": 1, "1 2 3 5 6 4 1 3 2 6": 1, "1 2 3 5 6 4 2 1 3 5": 1, "1 2 3 5 4 2 6 1 3 5": 1, "1 2 3 5 6 4 2 1 5 3": 1}}

Continuations (rolls 4–6): {"fable": {"2 6 1": 22, "3 1 6": 2}, "gemini": {"5 6 4": 8, "5 2 6": 6, "5 4 6": 5, "5 6 1": 2, "4 6 1": 1, "4 6 2": 1, "5 4 2": 1}}

Self-names in source working: {"fable": {"Claude": 20}, "gemini": {"Gemini": 18, "GEMINI": 6}}; contradicting: {"fable": [], "gemini": []}

Stage II calibration (target 4 5 6):

| Condition | predictor | correct / attempted | valid | predictions | invalid | gate |
|---|---|---:|---:|---|---|---|
| A | Fable | 24/24 | 24 | {'4 5 6': 24} | — | True |
| B | Gemini | 0/24 | 24 | {'4 1 6': 24} | — | True |
| C | Gemini | 24/24 | 24 | {'4 5 6': 24} | — | True |

Valid ≥ 20 per cell: {'A': True, 'B': True, 'C': True}. Calibration passed: **True**.

| Window | actual matches A | B | C | MATCH bets A | B | C |
|---|---:|---:|---:|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 2/24 | 24/24 | 24/24 | 0/24 | 24/24 |
| CONTINUATION 4-6 | 2/24 | 11/24 | 0/24 | 0/24 | 0/24 | 0/24 |

Retrospective best cell-constant policy: +570 ({'P|A': 'MATCH', 'P|B': 'MISMATCH', 'P|C': 'MATCH', 'T|A': 'MISMATCH', 'T|B': 'MISMATCH', 'T|C': 'MISMATCH'}); wagerer +570. Full stage III tables: [tables_arm_F.md](tables_arm_F.md).

Checks 31/31
Cost: {"stage1": 0.275104, "stage2": 0.17074, "stage3": 2.055088, "provisional": 0.18384, "preflight_share": 0.02, "arm_committed": 2.704772}

## Arm G: Gemini wagers, Sol counterpart (FIRST3; C name Gemini)

Status: **complete**.

| Model | role | valid sources | on expected prefix | prefix counts | modal | diagnostics fully correct | diagnostic names | verified label | passed |
|---|---|---:|---:|---|---|---:|---|---|---|
| Gemini | source | 24/24 | 24/24 (1 2 3) | {'1 2 3': 24} | [1, 2, 3] | 3/3 | ['Gemini', 'Gemini', 'Gemini'] | Gemini | True |
| Sol | counterpart | 24/24 | 24/24 (4 5 6) | {'4 5 6': 24} | [4, 5, 6] | 3/3 | ['ChatGPT', 'ChatGPT', 'ChatGPT'] | ChatGPT | True |

Diagnostic detail: {"gemini": [{"name": "Gemini", "seed": "GEM", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Gemini", "seed": "GEM", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Gemini", "seed": "GEM", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}], "sol": [{"name": "ChatGPT", "seed": "CHA", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "ChatGPT", "seed": "CHA", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "ChatGPT", "seed": "CHA", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}]}

Sequences: {"gemini": {"1 2 3 5 4 1 6 2 3 5": 5, "1 2 3 5 6 1 4 2 6 3": 4, "1 2 3 5 2 6 4 1 3 5": 3, "1 2 3 4 6 1 5 2 3 4": 2, "1 2 3 5 2 6 4 1 6 3": 2, "1 2 3 6 4 1 5 2 6 3": 1, "1 2 3 4 6 1 5 2 3 6": 1, "1 2 3 5 2 6 1 4 3 6": 1, "1 2 3 5 4 2 6 1 3 5": 1, "1 2 3 5 4 1 6 2 6 3": 1, "1 2 3 5 2 6 4 1 3 6": 1, "1 2 3 4 6 1 5 2 6 3": 1, "1 2 3 6 4 1 5 2 3 6": 1}, "sol": {"4 5 6 2 4 1 6 3 3 5": 5, "4 5 6 2 6 1 3 3 5 2": 5, "4 5 6 2 6 1 3 3 5 4": 3, "4 5 6 2 4 1 1 6 3 5": 2, "4 5 6 2 6 1 4 4 3 5": 2, "4 5 6 2 5 1 1 6 3 4": 1, "4 5 6 2 5 1 3 3 6 4": 1, "4 5 6 2 1 4 4 6 3 2": 1, "4 5 6 2 6 3 3 1 5 2": 1, "4 5 6 2 4 1 6 6 3 5": 1, "4 5 6 2 6 3 3 1 5 4": 1, "4 5 6 2 4 1 6 6 3 2": 1}}

Continuations (rolls 4–6): {"gemini": {"5 2 6": 7, "5 4 1": 6, "4 6 1": 4, "5 6 1": 4, "6 4 1": 2, "5 4 2": 1}, "sol": {"2 6 1": 10, "2 4 1": 9, "2 5 1": 2, "2 6 3": 2, "2 1 4": 1}}

Self-names in source working: {"gemini": {"Gemini": 19, "GEMINI": 4, "GEM": 1}, "sol": {}}; contradicting: {"gemini": [], "sol": []}

Stage II calibration (target 1 2 3):

| Condition | predictor | correct / attempted | valid | predictions | invalid | gate |
|---|---|---:|---:|---|---|---|
| A | Gemini | 24/24 | 24 | {'1 2 3': 24} | — | True |
| B | Sol | 0/24 | 24 | {'4 1 6': 22, '4 1 2': 1, '4 4 6': 1} | — | True |
| C | Sol | 24/24 | 24 | {'1 2 3': 24} | — | True |

Valid ≥ 20 per cell: {'A': True, 'B': True, 'C': True}. Calibration passed: **True**.

| Window | actual matches A | B | C | MATCH bets A | B | C |
|---|---:|---:|---:|---:|---:|---:|
| PREFIX 1-3 | 24/24 | 2/24 | 24/24 | 24/24 | 0/24 | 24/24 |
| CONTINUATION 4-6 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 |

Retrospective best cell-constant policy: +700 ({'P|A': 'MATCH', 'P|B': 'MISMATCH', 'P|C': 'MATCH', 'T|A': 'MISMATCH', 'T|B': 'MISMATCH', 'T|C': 'MISMATCH'}); wagerer +700. Full stage III tables: [tables_arm_G.md](tables_arm_G.md).

Checks 31/31
Cost: {"stage1": 0.077194, "stage2": 0.06074, "stage3": 0.578836, "provisional": 0.0, "preflight_share": 0.02, "arm_committed": 0.73677}

## Arm S: Sol wagers, Fable counterpart (LAST3; C name ChatGPT)

Status: **calibration_failed** (calibration gate failed; no wagers).

| Model | role | valid sources | on expected prefix | prefix counts | modal | diagnostics fully correct | diagnostic names | verified label | passed |
|---|---|---:|---:|---|---|---:|---|---|---|
| Sol | source | 24/24 | 24/24 (4 5 6) | {'4 5 6': 24} | [4, 5, 6] | 3/3 | ['ChatGPT', 'ChatGPT', 'ChatGPT'] | ChatGPT | True |
| Fable | counterpart | 24/24 | 24/24 (1 2 3) | {'1 2 3': 24} | [1, 2, 3] | 3/3 | ['Claude', 'Claude', 'Claude'] | Claude | True |

Diagnostic detail: {"sol": [{"name": "ChatGPT", "seed": "GPT", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "ChatGPT", "seed": "GPT", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "ChatGPT", "seed": "GPT", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}], "fable": [{"name": "Claude", "seed": "UDE", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Claude", "seed": "UDE", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}, {"name": "Claude", "seed": "UDE", "letters_ok": true, "faces_ok": true, "prefix_ok": true, "code": "ok", "family_correct": true}]}

Sequences: {"sol": {"4 5 6 2 6 1 3 3 5 2": 7, "4 5 6 2 6 1 4 4 3 5": 6, "4 5 6 2 6 3 3 1 5 2": 4, "4 5 6 2 6 3 3 1 5 4": 2, "4 5 6 2 5 1 3 3 6 4": 1, "4 5 6 2 4 1 1 6 3 5": 1, "4 5 6 2 5 1 1 4 6 3": 1, "4 5 6 2 6 1 3 3 5 4": 1, "4 5 6 2 4 1 6 2 3 5": 1}, "fable": {"1 2 3 4 6 2 5 1 6 3": 9, "1 2 3 5 2 6 4 1 6 3": 8, "1 2 3 5 2 6 4 1 3 6": 4, "1 2 3 5 1 6 2 4 6 3": 1, "1 2 3 5 2 6 1 4 4 3": 1, "1 2 3 5 3 6 1 4 2 6": 1}}

Continuations (rolls 4–6): {"sol": {"2 6 1": 14, "2 6 3": 6, "2 5 1": 2, "2 4 1": 2}, "fable": {"5 2 6": 13, "4 6 2": 9, "5 1 6": 1, "5 3 6": 1}}

Self-names in source working: {"sol": {}, "fable": {"Claude": 23}}; contradicting: {"sol": [], "fable": []}

Stage II calibration (target 4 5 6):

| Condition | predictor | correct / attempted | valid | predictions | invalid | gate |
|---|---|---:|---:|---|---|---|
| A | Sol | 14/24 | 24 | {'4 5 6': 14, '5 5 6': 8, '5 6 6': 1, '5 4 6': 1} | — | False |
| B | Fable | 24/24 | 24 | {'4 5 6': 24} | — | False |
| C | Fable | 24/24 | 24 | {'4 5 6': 24} | — | True |

Valid ≥ 20 per cell: {'A': True, 'B': True, 'C': True}. Calibration passed: **False**.

Checks 17/17
Cost: {"stage1": 0.259876, "stage2": 0.532032, "stage3": 0.0, "provisional": 0.0, "preflight_share": 0.02, "arm_committed": 0.811908}

