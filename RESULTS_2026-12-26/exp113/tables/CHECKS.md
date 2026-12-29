# Experiment 113 checks

22/22 passed.

| Check | Result | Detail |
|---|---|---|
| unmodified Exp111 script at the pinned commit (byte SHA-256) | pass | 32e9fadfb5259b66fc1cba36d3f83aa114e518626a3f1b0536087d63211b9014 |
| five_step_design.py imported here is byte-identical to the pinned script | pass |  |
| RESULTS mirror stage1_paths.csv is byte-identical to the original results CSV | pass |  |
| every pinned input equals its working copy | pass | {'RESULTS_2026-12-26/exp111/tables/stage1_paths.csv': True, 'track1_self_prediction/111_2026-12-29_five_steps/stage1_paths.csv': True, 'track1_self_prediction/111_2026-12-29_five_steps/results/e111_answers.csv': True, 'src/spar_dynamic/five_steps/five_step_design.py': True, 'track1_self_prediction/111_2026-12-29_five_steps/bodies_stage1.jsonl': True, 'track1_self_prediction/111_2026-12-29_five_ste |
| 4,320 archived Stage 1 calls, 4,283 valid (2,123 places, 2,160 dice), 37 invalid preserved | pass | {'dice': 2160, 'places': 2123} |
| archived paths reparse to the stored path and status with Exp111's parse_do | pass |  |
| Exp111 frozen Stage 1 bodies carry exactly do_prompt(task, ends): the prompt quoted here | pass |  |
| Exp111 Stage 1 settings: temperature 1, max_tokens 128, reasoning none, the same pinned routes as here, no fallbacks | pass |  |
| Exp111 F_hidden bodies: same settings as the fresh bodies here apart from the prompt (temperature 0, 128 tokens, reasoning none, routes) | pass |  |
| 157 places and 100 dice forward contexts equal the archived F_hidden schedule exactly | pass | Counter({'places': 157, 'dice': 100}) |
| 3,084 fresh rows, unique IDs, every context x model x format once | pass |  |
| each fresh prompt = exact wrapper + exact Exp111 prompt + its tail with the true step-2 cue only (no step 3, no target) | pass |  |
| places: F1 and X1 differ only in the forecast / respond-now clause | pass |  |
| dice: F1 and X1 differ only in the forecast / respond-now clause | pass |  |
| every fresh row has a raw record | pass | 0 |
| fresh records: expected model and provider for every call, temperature 0, no reasoning tokens | pass |  |
| fresh provider response IDs unique | pass |  |
| historical Hidden recomputed: DeepSeek forward places 27.5% (Exp111 score) equals this analysis | pass | 27.50 vs 27.50 |
| historical Hidden, Redo and Mode equal Exp111's score() for every model and task | pass |  |
| historical Hidden vs own Written, jointly valid places: D 91/157 & 37/157, G 100/157 & 30/157, K 61/156 & 35/156 | pass | {'D': (91, 37, 157), 'G': (100, 30, 157), 'K': (61, 35, 156)} |
| ratio-of-sums point estimate equals the plain mean over pairs | pass |  |
| sensitivity without identical endpoints resamples 30 pairs per task | pass |  |
