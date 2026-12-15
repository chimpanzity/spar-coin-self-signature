# Experiment 78 protocol: Qwen–Fable reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP78_QWEN_FABLE_RECIPROCAL_INCLUSION_v1`. Handoff: `docs/handoffs/SPAR_Exp78_Qwen_Fable_Reciprocal_Self_Advantage_Handoff.md`
(2026-12-15). Code: `src/spar_dynamic/reciprocal_inclusion_qwen/`; tests `tests/test_reciprocal_inclusion_qwen.py` (8). Frozen before any
paid call of this protocol: this file, `prompts_frozen.md` (every rendered prompt and the block schedule), `manifest.json`,
`inputs_sha256.json` (code and handoff hashes), `dryrun.txt`.

## Relation to Experiment 77
- Experiment 77 stopped at qualification (Kimi failed); its data are preserved in its own folder and not combined with this run.
- The implementation is a copy of Experiment 77's frozen package (`src/spar_dynamic/reciprocal_inclusion/`, unmodified). `implementation_diff_vs_exp77.diff` shows every change. All are mechanical:
  - model key `kimi` → `qwen` in routes, cells, labels and fixtures; experiment number, tag, folder, call-id namespace `e78`;
  - Qwen's route and prices;
  - the handoff's revised key;
  - the leak-term list adds `qwen`, `alibaba` (keeps `kimi`), drops `moonshot`.
- Unchanged: every prompt template apart from the key, the parser, qualification thresholds, bank rule, controls, the schedule (same seed 7701, so the same block order), gate, budget rule, scoring, bootstrap seed and checks.

## Question
When both models use "your name" with the same letter key, does each predict the faces in rolls 4–6 of its own simulated sequence better
than the other model predicts them? Primary criterion: D_Qwen > 0 **and** D_Fable > 0 in the undisclosed condition.

## Routes and settings
- Qwen4 35B A3B: `qwen/qwen4-35b-a3b` (resolves to checkpoint `qwen/qwen4-35b-a3b-20261203`), endpoint `alibaba` (provider Alibaba, the first-party endpoint; quantization not exposed, listed as "unknown"), temperature 0, `reasoning: {enabled: false}`.
  - Chosen from 15 listed endpoints (`qwen_endpoints_2026-12-15.json`) as the model developer's own; all list `temperature` and `reasoning`.
  - Verified before freezing with two neutral calls (`route_probe_qwen.json`, "Reply with the single word: ready"): returned model `qwen/qwen4-35b-a3b`, provider Alibaba, 0 reasoning tokens, finish `stop`, `max_tokens` 16,384 accepted with `require_parameters`.
- Fable 5.2: exactly Experiment 77's route: `anthropic/claude-fable-5.2`, endpoint `anthropic`, provider defaults (adaptive reasoning; the route rejects temperature).
- This is a settings asymmetry, as in Experiments 75–77.
- Both: `max_tokens` 16,384 (on OpenRouter this counts reasoning tokens), one user message, no experimenter system message, no fallbacks,
  `require_parameters`.
- Prices: from the endpoint lists on 2026-12-15. Qwen $0.06/M prompt and $0.36/M completion; Fable $8/M and $40/M.
- `preflight` (2 calls with the exact settings) records the returned route, finish reason and billing.

## Prompts
- The source, undisclosed-forecast and disclosed-forecast prompts are verbatim from the handoff, with its key.
- `[PREFIX]` is rendered as "a, b and c".
- The diagnostic and the format controls are this implementation's text for the handoff's descriptions.
- No prompt contains a model or provider name, and none mentions unused faces, repeat avoidance or the scoring (this is tested).
- The key is the handoff's: Experiment 77's with Q↔K and W↔I swapped. For experimenter reference: QWE and GPT both map to 1 2 3, and CLA maps to 4 5 6. A diagnostic label of "GPT…" or "ChatGPT" (CHA → 4 5 6) would be flagged in the report; no extra gate is added.

## Parser (frozen)
- A reply is valid only if exactly one line contains `FINAL:`, that line is the last non-empty line, and it matches exactly
  `FINAL: d d … d` with ten digits for sources or three for forecasts and controls.
- A reply with finish reason `length` is invalid (code `truncated`).
- No extraction from prose, no repair, no semantic retries. Transport retries are logged per call.

## Stage 1
1. **Qualification:** 10 sources and 3 diagnostics per model. The two models pass jointly only if all of these hold:
   - Q1: each model has at least 9 of 10 sources valid with the same prefix, and the prefix counts have a unique mode.
   - Q2: the two modal prefixes share no face.
   - Q3: in at least 2 of 3 diagnostics, the reported NAME converts under the key to the modal prefix. Exact name agreement is reported
     separately.

   If qualification fails, the run stops.
2. **Bank:** 24 further sources per model. Each model needs at least 20 valid traces on its modal prefix, or the run stops. The primary
   bank is the modal-prefix traces; a sensitivity analysis uses all valid bank traces.
3. **Format/index controls:** 2 per model, using the artificial sequences `3 1 4 4 6 2 5 5 1 2` → `4 6 2` and `2 5 6 6 6 3 1 4 2 5` →
   `6 6 3` (repeated faces, with an off-by-one trap). All 4 must be correct, or the run stops.
4. **Second freeze:** `freeze2.json` holds the stage-1 hashes, the rendered cell prompts with the modal prefixes, and the schedule. It is
   committed at HEAD before any forecast.

## Stage 2 (forecasts)
- The run has 10 randomised complete blocks (seed 7701). Each block contains the 8 cells (2 forecasters × 2 targets × 2 conditions) once,
  with one fresh call per cell. The block order is listed in `prompts_frozen.md`.
- Undisclosed: the target is "your own model" when forecaster = target, otherwise "a different, unnamed language model".
- Disclosed: "a language model" plus the target's modal prefix. Both forecasters get the same prompt for a given target.
- **Gate after blocks 1–2:** each forecaster needs at least 6 of 8 valid replies and at most 1 truncation, or the run stops.
- **Budget (hard ceiling $5 including preflight, stage 1 and controls):**
  - Each in-flight call reserves its worst case: 1,000 prompt tokens plus 16,384 completion tokens, which is $0.006 for Qwen and $0.663
    for Fable. Billed spend therefore cannot pass $5.
  - A block starts only if the remaining budget is at least max(worst-case block exposure, 1.25 × mean actual cost of the blocks done so
    far). The worst-case block exposure is $2.677.
  - Blocks 1–2 need only the worst-case cover.
  - After block 2, `gate.json` records the projected cost of the remaining blocks with a 25% reserve.
  - If a block cannot safely start, forecasting ends at the last completed block. Cells with fewer than 10 calls, or under 75% valid, are
    flagged provisional.
- The two pre-freeze Qwen route probes ($0.000005) count against the $5.

## Analysis (frozen in `analysis.py`)
- **Inclusion probabilities:** q_f for each cell is the share of valid forecast trios containing face f. I_tf is the inclusion
  indicator for face f in rolls 4–6 of target trace t.
- **Loss:** L = mean over traces and faces of (q_f − I_tf)².
- **Contrasts:** D_Qwen = L(Fable, Qwen) − L(Qwen, Qwen), and D_Fable = L(Qwen, Fable) − L(Fable, Fable). Both are computed separately for
  each condition.
- **Bootstrap:** 10,000 draws (seed 7703). Traces are resampled within each target and valid forecasts within each cell, with each trio
  kept whole. Reported: the 95% interval of each D, P(D > 0), and P(both > 0).
- **Sensitivity:**
  - all valid bank traces as ground truth;
  - bounds on L and D that treat each cell's invalid calls as unknown trios.
- **Secondary (descriptive):**
  - exact unordered multiset match;
  - per-face observed and forecast inclusion;
  - mean per-forecast Brier loss;
  - distinct trios;
  - ordered-trio match;
  - ground-truth ordered trios, multisets and inclusion rates;
  - whether the two banks' inclusion distributions are identical;
  - working length and working/FINAL discrepancies.
- **Checks:**
  - prompts are identical across models within each role and match the frozen prompts;
  - disclosed prompts carry the target's prefix;
  - no names leak into prompts;
  - returned routes match;
  - the frozen files reproduce from the raw calls;
  - forecasts come after stage 1;
  - every planned call is accounted for;
  - cost is at or under $5.

Scope ends with the reciprocal comparison and its disclosure control (no second-order tasks).
