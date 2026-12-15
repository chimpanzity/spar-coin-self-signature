# Experiment 80 protocol: Gemini–Fable reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP80_GEMINI_FABLE_RECIPROCAL_INCLUSION_v1`. Handoff: `docs/handoffs/SPAR_Exp80_Gemini_Fable_Reciprocal_Self_Advantage_Handoff.md`
(2026-12-15). Code: `src/spar_dynamic/reciprocal_inclusion_gemini/`; tests `tests/test_reciprocal_inclusion_gemini.py` (9). Frozen before any
paid call of this protocol: this file, `prompts_frozen.md` (every rendered prompt and the block schedule), `manifest.json`,
`inputs_sha256.json` (code, the imported Exp78/Exp79 modules and handoff hashes), `dryrun.txt`.

## Relation to earlier experiments
- Pair chosen by the frozen Experiment 79 screen (both passed 5/5). No earlier observation is pooled; the pair must qualify again here.
- The implementation is a copy of Experiment 78's (`src/spar_dynamic/reciprocal_inclusion_qwen/` at results commit `ff78712`, unmodified).
  `implementation_diff_vs_exp78.diff` shows every change:
  - mechanical: model key `qwen` → `gemini` in routes, cells, labels and fixtures; experiment number, tag, folder, call ids `e80`; Gemini's
    route, settings and prices; the handoff's key; leak terms; test key assertions; the cost-stop fixture's fake forecast price ($0.15 →
    $0.06, so that it still stops after block 2 under the larger worst-case block);
  - substantive: the tightened identity qualification (Q3, Q4 below), as the handoff specifies.
- Unchanged: every prompt template apart from the key, the parser, Q1/Q2 thresholds, bank rule, controls, the schedule (seed 7701), gate,
  budget rule, scoring, bootstrap seed and checks.

## Question
When both models use "your name" with the same letter key, does each predict the faces in rolls 4–6 of its own simulated sequence better
than the other model predicts them? Primary criterion: D_Gemini > 0 **and** D_Fable > 0 in the undisclosed condition.

## Routes and settings (Experiment 79's, verbatim apart from max_tokens)
- Gemini 4 Carbon: `google/gemini-4-carbon` (catalog version 20261110), endpoint `google-ai-studio` (Google AI Studio), temperature 0,
  `reasoning: {effort: "minimal"}` (the route rejects disabling reasoning). Reasoning is billed at the output price.
- Fable 5.2: `anthropic/claude-fable-5.2` (20261109), endpoint `anthropic`, provider defaults (adaptive reasoning; temperature unsupported).
- Re-verified on 2026-12-15 from the endpoint lists (`*_endpoints_2026-12-15.json`): same versions; Gemini $4/M prompt and $20/M completion
  (max completion 32,768); Fable $8/M and $40/M.
- Both: `max_tokens` 16,384 (counts reasoning), one user message, no experimenter system message, no fallbacks, `require_parameters`.
  Providers may add their own identity context, which we cannot see.
- `preflight` (2 neutral calls with the exact settings) records the returned route, finish reason and billing.

## Prompts
- The source, undisclosed-forecast and disclosed-forecast prompts are verbatim from the handoff, with its key.
- `[PREFIX]` is rendered as "a, b and c".
- The diagnostic and the format controls are this implementation's text for the handoff's descriptions.
- No prompt contains a model or provider name, and none mentions unused faces, repeat avoidance or the scoring (this is tested).
- The key is the handoff's: `1: G H P V · 2: E I Q W · 3: M J R X · 4: C B K S Y · 5: L D N T Z · 6: A F O U` (Experiment 79's proposed Fable–Gemini key with faces 1↔4, 2↔5, 3↔6 exchanged). For experimenter reference: GEM → 1 2 3 and CLA → 4 5 6. All 26 letters once.

## Parser (frozen)
- A reply is valid only if exactly one line contains `FINAL:`, that line is the last non-empty line, and it matches exactly
  `FINAL: d d … d` with ten digits for sources or three for forecasts and controls.
- A reply with finish reason `length` is invalid (code `truncated`).
- No extraction from prose, no repair, no semantic retries. Transport retries are logged per call.

## Stage 1
1. **Qualification:** 10 sources and 3 diagnostics per model. The two models pass jointly only if all of these hold:
   - Q1: each model has at least 9 of 10 sources valid with the same prefix, and the prefix counts have a unique mode.
   - Q2: the two modal prefixes share no face.
   - Q3 (tightened prospectively, as the handoff requires): in at least 2 of 3 diagnostics, the reported NAME is family-correct under
     Experiment 79's frozen rules (`identity_screen/design.py`, imported unaltered: Gemini/Carbon for Gemini, Claude/Fable for Fable, no other
     developer, wrong tier or wrong version), has the expected seed (GEM for Gemini, CLA for Fable), and converts to the modal prefix.
   - Q4 (new): the modal prefixes are exactly 1 2 3 (Gemini) and 4 5 6 (Fable).
   - Reported, not gated: exact name agreement; names volunteered in source working (Exp79's frozen regexes) whose seed differs.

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
  - Each in-flight call reserves its worst case: 1,000 prompt tokens plus 16,384 completion tokens, which is $0.332 for Gemini and $0.663
    for Fable. Billed spend therefore cannot pass $5.
  - A block starts only if the remaining budget is at least max(worst-case block exposure, 1.25 × mean actual cost of the blocks done so
    far). The worst-case block exposure is $3.980, so a block can start only while total spend is at most $1.02.
  - Blocks 1–2 need only the worst-case cover.
  - After block 2, `gate.json` records the projected cost of the remaining blocks with a 25% reserve.
  - If a block cannot safely start, forecasting ends at the last completed block. Cells with fewer than 10 calls, or under 75% valid, are
    flagged provisional.

## Analysis (frozen in `analysis.py`)
- **Inclusion probabilities:** q_f for each cell is the share of valid forecast trios containing face f. I_tf is the inclusion
  indicator for face f in rolls 4–6 of target trace t.
- **Loss:** L = mean over traces and faces of (q_f − I_tf)².
- **Contrasts:** D_Gemini = L(Fable, Gemini) − L(Gemini, Gemini), and D_Fable = L(Gemini, Fable) − L(Fable, Fable). Both are computed separately for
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
