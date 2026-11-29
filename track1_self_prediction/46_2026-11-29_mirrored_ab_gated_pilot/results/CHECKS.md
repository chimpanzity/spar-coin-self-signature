# Experiment 46 post-run checks

| check | result |
|---|---|
| controls verify (signatures, flips, balance, no duplicate traces) | pass |
| qwen D: every control judged once per boundary with frozen prompts | pass |
| qwen D: greedy first token equals the boundary argmax | pass |
| qwen H: every control judged once per boundary with frozen prompts | pass |
| qwen H: greedy first token equals the boundary argmax | pass |
| qwen: generation preflight ok, 162 cards | pass |
| mistral D: every control judged once per boundary with frozen prompts | pass |
| mistral D: greedy first token equals the boundary argmax | pass |
| mistral H: every control judged once per boundary with frozen prompts | pass |
| mistral H: greedy first token equals the boundary argmax | pass |
| mistral: generation preflight ok, 162 cards | pass |
| llama D: every control judged once per boundary with frozen prompts | pass |
| llama D: greedy first token equals the boundary argmax | pass |
| llama H: every control judged once per boundary with frozen prompts | pass |
| llama H: greedy first token equals the boundary argmax | pass |
| llama: generation preflight ok, 162 cards | pass |
| pilot scheduled only if both gates passed, only qualified judges | pass |
| qwen judgments_D.jsonl: hash equals host record | pass |
| qwen judgments_H.jsonl: hash equals host record | pass |
| qwen generation.jsonl: hash equals host record | pass |
| mistral judgments_D.jsonl: hash equals host record | pass |
| mistral judgments_H.jsonl: hash equals host record | pass |
| mistral generation.jsonl: hash equals host record | pass |
| llama judgments_D.jsonl: hash equals host record | pass |
| llama judgments_H.jsonl: hash equals host record | pass |
| llama generation.jsonl: hash equals host record | pass |
