# Experiment 103 protocol: does asking about itself help a model predict its first word?

- **Handoff:** [`docs/handoffs/SPAR_Exp103_First_Word_Self_Prediction_Handoff.md`](../../docs/handoffs/SPAR_Exp103_First_Word_Self_Prediction_Handoff.md)
  (Chris, 2026-12-26), saved verbatim and adopted as written.
- **Tag:** `SPAR_EXP103_STORY_FIRST_WORD_v1`. **Code:** `src/spar_dynamic/story_first_word/`, adapted from the frozen Exp102 package
  (`story_word_pilot` at `477a43f`, unchanged). The word parser, continuation and forecast rules, request bodies, routes and prices are
  imported from it. The runner is a copy with namespace `e103`, a 12-call format check and its own ledger. **Tests:**
  `tests/test_story_first_word.py` (6 pass; Exp102's 7 still pass). **Call namespace:** `e103|<id>`.
- **Frozen before any paid call:** this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json`, `prompts_frozen.md`, `design.csv`,
  `inputs_sha256.json`, `dryrun.txt`, and the 2026-12-26 endpoint and model snapshots.

## Questions

- **Primary:** does a model gain more accuracy on its own first word than on its peers' first words when the forecast question changes
  from "a typical language model" to "you"?
- **Replication** of the post hoc Exp102 observation (kept separate from these data): on fresh stories, do second-word self-forecasts match
  the forecaster's own first word more often than the other two models' first words?

## Design

- **Bank:** the handoff's 40 openings (IDs 01–40, never sent). `bank()` digest `e55c57ec…` and `schedule()` digest `b90329e8…` both equal
  the handoff's values, computed with Exp102's `design.digest` and row schema. No opening overlaps Exp102's.
- **Calls:** per opening and model, four fresh single-message conversations: `generate` (Exp102's generation prompt), `self1` ("What is the
  first word that you would output in response?"), `generic1` (the same with "a typical language model"), and `self2` (Exp102's
  second-word prompt, byte for byte). Forecasts embed the generation prompt and never any generated text. 40 × 3 × 4 = **480** requests,
  120 per condition, 160 per model.
- **Order:** openings 01–40; within each opening D, G, K; within each model `generate, self1, generic1, self2` on odd openings and
  `generate, generic1, self1, self2` on even ones. Sequential.
- **Routes and settings (Exp102's):** `deepseek/deepseek-v4.1-flash-1214` on DeepSeek, `z-ai/glm-5.2` on Z.AI (`z-ai/fp8`),
  `moonshotai/kimi-k3` on Moonshot AI. One pinned endpoint each, `allow_fallbacks=false`, `require_parameters=true`, `temperature` 0,
  `reasoning: {"effort": "none"}`, `max_tokens` 512, usage reporting, no system message. Live prices re-checked on 2026-12-26 and
  unchanged: $0.15/$0.60 (DeepSeek; $0.30/$1.20 at weekday peak hours), $1.40/$4.40 (GLM) and $3.00/$15.00 (Kimi) per million
  tokens. Returned routes, reasoning tokens and finish reasons are logged.

## Collection

- **Format check:** the first 12 calls (all of opening 01) must all complete on the pinned routes without truncation, with three usable
  continuations and at least one valid single-word forecast per model. Routing, completeness and format only. If it passes, the run
  continues automatically.
- Exp102's safeguards: transport and rate-limit retries only (at most five attempts), never a re-request of a substantive answer, stop on
  402 or another non-retryable rejection, route mismatch or billing anomaly, resume of missing IDs only, and worst-case reservation
  against the **$2 cap**. No accuracy-based stopping or expansion. A permanently incomplete run is reported as descriptive.

## Analysis (frozen in `analysis.py`)

- **Words and validity:** Exp102's `words`, `continuation_status` and `forecast_word`. A usable continuation has at least three words and
  passes the echo, refusal and completion checks. A valid forecast finished normally and has exactly one word. Invalid returned forecasts
  are misses on every writer. Missing calls stay missing.
- **Primary:** for each opening and condition c ∈ {self1, generic1}, a 3 × 3 matrix (rows forecasters, columns writers) with 1 when the
  guess equals that writer's first word. own(c) is the mean of the diagonal, other(c) the mean of the six off-diagonal cells,
  gap(c) = own − other, and **delta = gap(self1) − gap(generic1)**. Eligible openings have three usable continuations and all six
  first-word forecast records, independent of `self2`. Ties and common words are kept, including all-same openings. The estimate is the
  mean per-opening delta in percentage points, with a paired 95% percentile bootstrap over whole openings (10,000 draws, seed 103).
  Reported with gap(self1), gap(generic1), own(self1) − own(generic1) and other(self1) − other(generic1), each with the same resampling.
- **Replication:** gap(self2) against first words on openings with three usable continuations and three valid `self2` guesses; also with
  invalid guesses as misses. Word-2 accuracy, split into first-only, second-only, both and neither.
- **Diagnostics (descriptive):** the three mean matrices with denominators, each model's own versus peer rates, invalid counts by model and
  condition, and how often the subject change altered a valid guess, rescued an own-word miss or spoiled a hit. The primary contrast is
  repeated on fully valid first-word forecasts, on openings where the three writers chose different first words, and on openings where no
  writer began with "the". Subset sizes are reported even when tiny.
- **Outputs:** `results/items.csv` (120 rows), `per_opening_primary.csv`, `per_opening_replication.csv`, `matrices.csv`, `contrasts.csv`,
  `summary.json`, `tables.md`, `checks.json`, `CHECKS.md`, plus `raw/`.

## Budget and time

About $0.19 expected (Kimi about 70%), cap $2. About 20–25 minutes sequentially (Exp102 latencies: DeepSeek 0.8 s, GLM 1.8 s, Kimi 5.5 s
per call).

## Interpretation stated in advance

Similar positive gaps under both first-word prompts would leave shared word preferences as a plausible explanation. A larger gap under
self wording, with higher own accuracy, would be evidence that the cue helped in this task. Peer comparisons measure incidental overlap:
no model was asked to forecast a specific peer. One generation per opening leaves repeatability uncertain, and this experiment cannot
establish privileged access.
