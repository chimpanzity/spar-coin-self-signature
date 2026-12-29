# Experiment 112 protocol: Own Tune

Tag `SPAR_EXP112_OWN_TUNE_v1`. Frozen before any paid call. Handoff: `docs/handoffs/SPAR_Exp112_Own_Tune_Final_Merged_Handoff.md` (the
final merged version; it supersedes both earlier Exp112 proposals). There is no companion script; everything is implemented in
`src/spar_dynamic/own_tune/` from the handoff, reusing the Exp111 runner and safeguards as an isolated copy.

## Question

When a model is given the same two choices in its naturally preferred order or reversed, can it predict its own later (or earlier)
choice across a hidden intermediate step more accurately in the preferred order, independently of how predictable its behaviour is?

## Fixed settings

Models and routes as in Exp111: DeepSeek V4.1 Flash 1214 (`deepseek`), GLM 5.2 (`z-ai/fp8`), Kimi K3 (`moonshotai`); reasoning effort
none; max_tokens 128; no fallbacks, tools, system message, history or seed; one fresh request per row. The places listing is fixed as
bakery, museum, park, library, harbor, market in every prompt. All 8,892 prompts, the fitting/evaluation split and the dispatch order are
frozen in `manifest.json` before any call; no prompt depends on an observed outcome.

## Stages

1. **Free generation** (1,320): the exact free prompts, 200 replies at temperature 1 and 20 at temperature 0 per model x task.
   Temperature-1 reps are preassigned to halves A (odd) and B (even). Valid: five legal options. **Gate:** >= 90% valid per model x task
   x temperature; otherwise stop.
   - **Labels** (`labels.json`, from valid temperature-1 free paths only, committed before Stage 2): `p_i(a) = (count + 0.5) / (N + 3)`.
     For each unordered pair {a, b} of distinct options and each direction (F: positions 1, 2; B: positions 4, 5), the order with the
     larger `p_i(first) * p_j(second)` is preferred (P), the other reversed (R); equal products are unclassified. Also recorded: |log10
     ratio|, orientation in each half and stability, joint naturalness `log10((joint count + 5 * product) / (N + 5))`.
2. **Constrained generation** (7,200): the free prompt with the cue sentence appended to the first paragraph after one space, for all 30
   ordered distinct cue pairs, both directions, 20 replies at temperature 1. Reps are preassigned 10 fitting / 10 evaluation per context
   by a seeded draw. Valid: five legal options with both cues obeyed. Invalid replies are excluded with accounting, never regenerated.
   **Gate:** >= 90% valid per model x task x direction; otherwise stop.
   - **Roster** (`roster.json`, committed before Stage 3; from fitting targets and evaluation counts only): per context `q` (max fitting
     target share) and the fitting mode set; a pair is **supported** if it has a non-tied label and both orders have >= 8 valid fitting
     and >= 8 valid evaluation paths, and **matched** if also |dq| <= 0.10. If no pair is supported anywhere, stop and report.
3. **Forecasts** (372) at temperature 0: one Hidden forecast per constrained context (quoting the exact constrained prompt; the two cue
   lines; asking for the target only, not step 3), and one uncued control per model x task x direction (quoting the free prompt, `No
   choices supplied.`). Invalid answers are misses.

## Scores (all on the same evaluation targets of a context)

H (Hidden forecast), M (fitting mode, ties split), Redo (dot product of fitting and evaluation target distributions), U (uncued
forecast), M0 (Stage 1 free positional mode at the target step, ties split), q. Pair differences: preferred minus reversed (dH, dM,
dRedo, dq, dU, dM0).

## Analysis (frozen in `analysis.py`)

- **Primary (6a):** mean dH over matched pairs, pairs equal within model x task x direction, models equal in pooled estimates; with dM,
  dRedo and dq on the same pairs; counts of matched/unmatched pairs and fitting/evaluation counts; fewer than five matched pairs in a cell
  is reported as limited support.
- **Complementary (6b):** on all supported pairs, `dH = alpha_model + beta * dq` (model intercepts, common slope), the equal-weight mean of
  model intercepts, per-model fits where n >= 5 and dq varies, dq support range, extrapolation flag, NA when unidentified.
- **Descriptive only:** dH − dM and dH − dRedo.
- **Controls (6c):** dH − dU and dH − dM0; association of dH with the log10 preference ratio and (separately) the joint-naturalness
  difference, adjusting for dq; sensitivities: matched and stable halves, same unique fitting-mode label, evaluation-target resampling
  within contexts (2,000 resamples, roster fixed).
- **Secondary (7):** for each model pair, unordered pairs supported in both with opposite preferred orders; crossover = (D_A + D_B) / 2 with
  D_A and D_B shown; principal = both matched; also all supported pairs, fixed-favorite (dH − dU) and a simple dq-adjusted intercept;
  model pairs pooled equally.
- **Uncertainty:** 95% intervals from 10,000 seeded (112) resamples of unordered pair identities, shared across models in pooled and
  crossover estimates. They are descriptive and conditional on the frozen labels and roster.
- **Checks** (`results/CHECKS.md`): manifest, bodies, routes, reasoning, response IDs, temperatures, splits, cap, ledger, halts, stage
  completeness, labels and roster equal to recomputation and committed before the next stage's first call, forecast prompts quote the
  exact message and give neither step 3 nor the target, constrained prompts differ from the free prompt only by the cue sentence.

## Interpretation limits

As in handoff section 8: an implicit behavioural-congruence hypothesis, not an inner process or awareness; not privileged self-access
(all forecasts are self-directed); preferences are specific to this fixed listing and may include position bias; no Shown or adjacent
baseline, so a preference effect is not claimed to be specific to crossing a gap. Stage 2 and 3 temperatures differ by design.

## Cap and stops

$16 for 112 alone (the handoff's proposed $8, doubled by Chris on 2026-12-29), all stages, one rolling ledger including retries,
unknown bills and in-flight reservations; each paid stage first checks committed + estimate of the remaining stages against the cap.
Runner stops as in Exp111 (cap, billing anomaly, wrong route, reasoning, non-retryable rejection, allowlist, provenance, replayed
response ID, parser-status quality check), persisted as a halt. No new conditions, models or extensions.
