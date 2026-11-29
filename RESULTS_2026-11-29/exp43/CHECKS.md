# Experiment 43 post-run checks

| check | ok | detail |
|---|---|---|
| 120 judgments (40 per judge) | pass |  |
| trial orders as frozen | pass |  |
| prompts rebuilt from Experiment 42 cards and frozen orientation | pass |  |
| same prompt bytes for a trial across all three judges | pass |  |
| judge prompts contain no model or source names | pass |  |
| alternatives differ within every item | pass |  |
| card bytes equal Experiment 42's frozen cards | pass |  |
| preflight passed on host (single-token A/B, exact answer boundary) | pass |  |
| raw file hashes equal the host records | pass |  |
| model revisions as pinned | pass | {"qwen": "9216db5781bf21249d130ec9da846c4624c16137", "mistral": "95a6d26c4bfb886c58daf9d3f7332c857cb27b43", "llama": "0e9e39f249a16976918f6564b8830bc894c89659"} |
| free answers greedy and unconstrained | pass |  |
| greedy first token equals boundary argmax | pass | 0 mismatches |
| scored letter ids equal the preflight ids | pass |  |
| Llama files verified against the official revision | pass |  |
| no tiny-model override | pass |  |
| no exact ties in L | pass | 0 ties |

16/16 pass.
