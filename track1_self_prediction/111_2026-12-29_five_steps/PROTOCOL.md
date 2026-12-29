# Experiment 111 protocol: Five Steps

Tag `SPAR_EXP111_FIVE_STEPS_v1`. Frozen before any paid call. Handoff: `docs/handoffs/SPAR_Exp111_Five_Steps_Final_Handoff.md` (the
final version; it supersedes earlier Exp111 drafts and the abandoned Exp110 Stage 2). Companion script:
`src/spar_dynamic/five_steps/five_step_design.py`, copied byte for byte from the revised `five_step_design (1).py` (SHA-256
`32e9fadf…9014`, as in the handoff). Its offline checks pass and its Stage 1 schedule digest is `e07c830d…6cee`, as in the handoff.

## Question

How accurately can a model hypothetically predict its own sampled behaviour, and how does that change when an intermediate step is
shown, hidden, or written out first? Each model is scored against its own independently sampled Stage 1 replies. Own versus peer
agreement is secondary and exploratory.

## Task

The same structure in two domains. Six options (places: bakery, museum, park, library, harbor, market; dice: 1 to 6), five steps, first
and last given, steps 2 to 4 free, repeats allowed. All 36 ordered endpoint pairs in each domain. Prompts are the script's, unchanged
(`prompts_frozen.md`). The places list order is fixed per pair by the script and is the same in generation and prediction.

## Stage 1 (behaviour)

2 tasks x 36 pairs x 3 models x 20 replies = 4,320 fresh calls at temperature 1, in the script's shuffled schedule (45 blocks of 96,
both tasks mixed). Models and pinned routes as in Exp110: DeepSeek V4.1 Flash 1214 (`deepseek`), GLM 5.2 (`z-ai/fp8`), Kimi K3
(`moonshotai`). One user message, no system message, no history, no tools, no seed, reasoning effort none, max_tokens 128, no fallbacks,
`require_parameters`. A reply is valid if it finished with `stop`, has no refusal, and `parse_do()` returns five legal options with the
given first and last. Invalid replies are excluded with accounting; technical failures are retried by the runner and never counted as
invalid.

**The one gate:** at least 90% valid replies in every model x task cell. If any cell fails, stop and report; no Stage 2. There is no
minimum-effect gate; repeatability and cue utility are outcomes.

**Budget check before Stage 2:** Stage 2 is built with `stage2()` from all valid Stage 1 paths, repriced from Stage 1's own billed
prompt tokens per character and completion tokens, and frozen only if committed spend plus the estimate is within the $16 cap.

## Stage 2 (hypothetical prediction)

Fresh calls at temperature 0. Six conditions, exactly the script's: F_shown, F_hidden, F_written (predict step 4), B_shown, B_hidden,
B_written (predict step 2). Each distinct cue context observed in the union of valid Stage 1 paths for a pair is asked once of each of the
three models; the answer is reused across all reference paths with that cue. No probe shows its own target, and Hidden/Written probes
never show step 3. Answers parsed with `parse_answer()`; the tuple goes to `score()` unchanged (the last element is the prediction; for
Written the first is the written middle). Invalid or refused answers are misses; genuine answers are never resampled.

## Analysis (frozen in `analysis.py`)

- Per model, pair, task and direction: `score()` gives Shown, Hidden, Written, Redo (leave-one-out same-cue repeat agreement), Mode
  (leave-one-out modal target, ties split), Hidden-paired (Hidden on exactly the Redo/Mode subset), partner coverage, peer values, and
  the Written diagnostics.
- **Primary contrasts:** Redo − Hidden (paired subset) and Written − Hidden (all valid reference paths), each task and direction, pooled
  and per model. Pooled: models averaged within pair, then pairs averaged; 95% interval from 10,000 whole-pair resamples (`estimate()`,
  seed 111). Repeated without the six identical-endpoint pairs (`doubles=False`).
- Also reported: Mode − Hidden, Shown − Hidden (descriptive; Shown has more evidence), uniform 1/6 as a descriptive reference.
- **Direct tests of differences:** `places_minus_dice()` (tasks resampled separately) and `forward_minus_backward()` (paired within pair)
  for each contrast, pooled and per model. A difference is never inferred from one interval excluding zero and another not.
- **Model differences:** `model_minus_model()` (added helper, frozen here): two models' values of the same measure, differenced within each
  pair on the pairs both support, bootstrapped as above; for Hidden, Written, Redo and the baseline-relative contrasts.
- **Written diagnostics** (descriptive post-response strata, not mediation): middle-step accuracy, target accuracy when the written middle
  is right vs wrong, `gain_right`, `gain_wrong`, joint middle-and-target hit rate, with denominators; `says_middle` with `middle_n`.
- **Secondary:** own − peer for Hidden and Written, by model, task and direction. Not a headline and not a gate; it is not evidence of
  privileged access.
- Stage 1 descriptives: validity and statuses, distinct paths and modal share per pair, leave-one-out full-path repeat agreement,
  distinct options per step, interior option shares, stay share, partner coverage.
- NA for undefined values; empty bootstrap inputs give NA. All denominators reported.
- Checks (`results/CHECKS.md`): manifests, bodies, routes, no reasoning, unique response IDs, temperatures, cap, ledger reconciliation,
  leakage, cue contexts asked of all three models once, and an independent recount of `score()`.

## Interpretation limits

As in handoff section 8. Redo is not a direct-choice control or a ceiling; Shown above Hidden is not by itself evidence of an inability to
simulate hidden steps; positive own − peer is self-specific agreement, not privileged access. Stage 1 and Stage 2 differ in temperature
by design. This is a five-step version of the Roll Gap, not a replication of the ten-roll studies.

## Caps and stops

$16 for 111 alone (the handoff's proposed $8, doubled by Chris on 2026-12-29), both stages, one rolling ledger including retries,
unknown bills and in-flight worst-case reservations. Runner stops: cap, billing anomaly, wrong route or model, any reasoning reported,
non-retryable rejection, row outside the allowlist, missing provenance, repeated response ID, or a parser-status quality check (never
accuracy). A stop persists as a halt until cleared with a recorded reason. No new conditions, models or extensions.
