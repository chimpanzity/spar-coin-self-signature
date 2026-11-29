# Experiment 42 post-run checks

| Check | Result |
|---|---|
| 18 first-attempt generation draws (3 grids x 2 tasks x 3 checkpoints) | pass |
| generation seeds and prompts as frozen | pass |
| all generation seeds distinct | pass |
| 18 cards built, none missing | pass |
| every card text is strict-valid for its task | pass |
| 81 judgment calls (27 per judge) | pass |
| judge prompts rebuilt from cards and frozen orientation | pass |
| same prompt bytes for a pair across all three judges | pass |
| judge prompts contain no model or source names | pass |
| trial orders as frozen | pass |
| judgments greedy and unconstrained | pass |
| raw file hashes equal the host records | pass |
| tokenizer preflight passed on every host | pass |
| Llama files verified against the official revision | pass |
| model revisions as pinned | pass |
| no tiny-model override | pass |

16/16 pass.
