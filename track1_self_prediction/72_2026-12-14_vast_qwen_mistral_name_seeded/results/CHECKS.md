# Experiment 72 checks

| Check | OK | Detail |
|---|---|---|
| stage-1 records: 3 diagnostic + 3 source per model | yes | {'qwen': 6, 'mistral': 6} |
| stage-1 prompts are Experiment 70's frozen texts | yes |  |
| gate recomputes from stage-1 records | yes |  |
| qwen: pinned revision loaded | yes | 9216db5781bf21249d130ec9da846c4624c16137 |
| qwen: no whitespace/variant face tokens | yes |  |
| qwen: separator token equals Experiment 28's | yes | 220 |
| mistral: pinned revision loaded | yes | 95a6d26c4bfb886c58daf9d3f7332c857cb27b43 |
| mistral: no whitespace/variant face tokens | yes |  |
| mistral: separator token equals Experiment 28's | yes | 1032 |
| stage 3 qwen|qwen: incremental replicates bit-identical | yes |  |
| stage 3 qwen|qwen: full-pass floor |dp| <= 0.25 | yes | 0.124643 |
| stage 3 qwen|qwen: own trace aligns with generation (ids, face scores, argmax) | yes | {'generated_ids_equal_canonical': True, 'face_logprobs_equal_generation': True, 'argmax_equals_emitted': True} |
| stage 3 mistral|qwen: incremental replicates bit-identical | yes |  |
| stage 3 mistral|qwen: full-pass floor |dp| <= 0.25 | yes | 0.031769 |
| stage 3 tree qwen on 3 1 4: trio distribution sums to 1 | yes | 0.9999999999999999 |
| stage 3 tree qwen on 3 1 4: own branch equals generation | yes | {'face_logprobs_equal_generation': True, 'argmax_equals_emitted': True, 'greedy_path_equals_trace': True} |
| stage 3 tree mistral on 3 1 4: trio distribution sums to 1 | yes | 0.9999999999999999 |
| stage 3 trees complete (2 scorers x qualifying prefixes) | yes | 2 |

18/18 passed.
