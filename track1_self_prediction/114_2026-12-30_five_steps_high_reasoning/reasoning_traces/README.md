# Exp114 reasoning traces

`reasoning.jsonl` is the reasoning text the providers returned for every High-reasoning reply in Exp114: 807 rows.

| Run | Rows |
|---|---|
| smoke1-high | 36 (6 per model × task) |
| main-high, dice | 300 (100 per model) |
| main-high, places | 471 (157 per model) |

- **Fields:** `id` (the call id used in `raw/`), `response_id`, `arm`, `model` (D = DeepSeek V4.1 Flash, G = GLM 5.2, K = Kimi K3), `task`,
  `timestamp`, `reasoning` (the returned text), `reasoning_details` and `detail_types` (the structured reasoning blocks as returned).
- **Join:** match `id` to the call records in `raw/smoke/calls.jsonl` and `raw/main/calls.jsonl` for the answer, scores and usage.
- **Provenance:** this file is a byte-identical copy of `private/reasoning.jsonl`, which the runner wrote during the run and which
  stays gitignored. SHA-256 `982c7c32e2441a880e00725ed780c0015eeb32ff95e6fb43ab41dc4d31f48b87`.
- **Published:** 2026-12-30, after the results, with Chris's permission (see `../APPROVALS.md`). Nothing in the analysis changed.
- **Caveat:** this is text the providers returned as reasoning. It may be a summary, and it is not a measurement of the computation.
