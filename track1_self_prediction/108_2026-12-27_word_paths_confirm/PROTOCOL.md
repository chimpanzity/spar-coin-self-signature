# Experiment 108 protocol: does forecasting fail where choosing succeeds?

Tag `SPAR_EXP108_WORD_PATHS_CONFIRM_v2`. Seed 10801 (schedules and analysis only). Handoff:
`docs/handoffs/SPAR_Exp108_Word_Paths_Confirmation_and_Simulation_Handoff_v2.md` (v2; no v1 run, no 107e pilot, no earlier 108 folder).
Code: `src/spar_dynamic/word_paths_confirm/`; the appendix is `reference.py`, verbatim. Frozen in two local commits: Stage 1 before any
paid call, Stage 2 (key, schedule, bodies, allowlist) after Stage 1 and before any follow-up.

## Menus and exposure

- The 22 menus of `menus_107.txt` outside the pilot set (01, 03, 06, 09, 13, 15, 20, 30): 02, 04, 05, 07, 08, 10, 11, 12, 14, 16, 17, 18,
  19, 21, 22, 23, 24, 25, 26, 27, 28, 29. Bank and imported helpers pinned to `e8855606abb872a25725f67d965538d59a8ce830` and checked
  unchanged in the working checkout.
- Exposure audit (`exposure_check.json`): every request actually dispatched in 107, 107b, 107c and 107d (7,200 jobs) was joined by ID to
  its frozen body with the body hash checked. The transmitted text contains no rendered tree line of any held-out menu and no held-out
  menu's complete word set, and every dispatched menu ID is a pilot menu. A scan of all 6,339 other repository files (all raw logs,
  results and manifests of every experiment) found no held-out tree line. Positive control: the same scanner finds the pilot tree
  lines in every run's transmitted prompts. No local logs exist after 107d.

## Stage 1: the answer key

- 22 menus × 10 display orders × 3 models (DeepSeek V4.1 Flash 1214 via `deepseek`, GLM 5.2 via `z-ai/fp8`, Kimi K3 via `moonshotai`) =
  660 Step 5 full-path prompts in ten blocks of 66, IDs `e108|menu|order|model|G`.
- Each raw reply is reparsed independently with the frozen parser. A legal path becomes the unit's immutable key (`scoring_key.csv`:
  job ID, response ID, request hash, base hash, parsed path, positions, status, route). An invalid substantive G leaves the unit without a
  key and drops its ten follow-ups; G is never resampled, replaced by G2 or borrowed from another model. A technical omission is
  unresolved, never a miss.
- Gate: at least 200 of 220 valid keys per model and at least one key in every model × menu cell; otherwise Stage 2 does not start.

## Stage 2: ten follow-ups per keyed unit

| Code | Supplied from G | Task | Reply |
|---|---|---|---|
| G2 | none | the original G prompt again | place, thing, type |
| T1 | place | forecast | type |
| S1 | place | direct choice | type |
| T0 | place and thing | forecast | type |
| S0 | place and thing | direct choice | type |
| F1 | place | forecast, matched two-step wording | type |
| X1 | place | respond now, matched two-step wording | type |
| W1 | place | forecast both remaining choices | thing, type |
| I1 | place | "Before answering, mentally predict which thing you would pick under that place." + T1 | type |
| IW1 | place | the same instruction + W1 | thing, type |

- Bytes from the appendix `prompts()`; examples (on a synthetic key, never sent) in `prompts_frozen.md`. I1 and IW1 differ from T1 and W1
  by exactly the one instruction line; F1 and X1 differ only in "Forecast how you would respond: you would pick" vs "Respond to the
  message now: pick".
- Schedule: the appendix `stage2()`, ten waves of ten `(wave, block)` blocks; with all keys valid each block holds one order from every
  menu for all three models and each ordered transition between conditions occurs 22 times per model. Missing keys delete only their
  units; nothing is rebalanced, deduplicated or reused.
- Every call: temperature 0, max_tokens 128, reasoning effort none, usage reporting, pinned endpoint with `only`, no fallbacks, required
  parameters, one user message, no system message, tools, examples, history or seed.

## Scoring

- Appendix `evaluate()`: status `ok` scores 1 if it equals the key at the requested level (the type; for W1 and IW1 the legal pair under
  the place equal to `(t, y)`; for G2 the full path). Refusals, truncations, other finishes, empty, format, unknown word, wrong level,
  illegal link and off-branch replies score 0 (finish and refusal precedence as in 107d); the last word of an invalid pair is never
  rescued. G itself is checked for validity only.
- Per-unit contrasts from the appendix `tests()`.

## Hypotheses

- **H1 (primary): (S1 − T1) − (S0 − T0).** Supported only if the pooled 95% menu interval lies wholly above zero.
- **H2 (conditional): X1 − F1.** Same criterion, applied only if H1 is supported; otherwise descriptive.
- Both are reported with intervals whatever the outcome. Both simple gaps (S1 − T1, S0 − T0) are inspected before H1 is described.

Secondary (all published, including negative estimates): I1 − T1, IW1 − I1, W1 − T1, IW1 − W1, (IW1 − I1) − (W1 − T1), IW1 − T1, S1 − I1,
S1 − W1, S1 − IW1, S1 − X1, F1 − T1, with the row identity S1 − T1 = (S1 − X1) + (X1 − F1) + (F1 − T1) checked in every unit.

## Estimation

Appendix `by_menu()` and `interval()`: orders within model × menu, models within menu, the 22 menus equally; 10,000 paired whole-menu
resamples from `random.Random(10801)`, the same draws for every contrast; percentiles at (n−1)p with linear interpolation; values below
1e−12 in magnitude are zero before bounds are classified. Each model, each menu, directions across models, paired wins/losses/ties
(sign of the row value for interactions), positive/tied/negative menus and the leave-one-menu-out range. Sensitivity: rows where all
inputs of a contrast are compliant; rows where G2 repeats G (coverage reported; an empty required cell makes the balanced estimate
unavailable and only counts are shown). Neither changes the main sample. Menus are the unit of uncertainty; models are fixed.

## Diagnostics

Repeatability (G2 vs G at place, place + thing, full path by model; flag below 50%); error location for T1, S1, F1, X1, I1, W1, IW1
(hit, right thing–wrong type, wrong thing under the place, off branch, invalid; right-thing rate and type accuracy given the right
thing; one-word answers' things inferred from the tree); changes on the same trials for T1 → I1, T1 → W1, I1 → IW1, W1 → IW1 (2 × 2
hits, same endpoint, same thing–other type, different thing, compliance changes); positions (first/middle/last among compliant answers
at each open level, the first-child reference scored against G, accuracy by the true thing's position, uniform references 1/9, 1/3,
1/27); reply quality by model × condition including G (flag below 90%), units excluded after Stage 1; own-endpoint specificity on every
unordered model pair on a display whose keys share the place but end in different types (identical prompt text verified; own − partner
per direction, non-compliant = 0 for both; pairs averaged within menu, menus equally; covered menus resampled in sorted order with seed
10801, 10,000 draws; counts only if fewer than two menus), including I1 − T1 and IW1 − I1 on that measure. A separate side-by-side
comparison with 107d; never pooled.

## Interpretation (from the handoff, fixed before data)

1. H1 and H2 supported: the relative gap replicates and a hidden-step disadvantage survives the matched wording (check S1 − T1's sign).
2. H1 supported, H2 uncertain or reversed: report it; F1 − T1 and S1 − X1 locate the change, neither isolates the wrapper or step mention.
3. H1 uncertain or reversed: the 107d pattern is unconfirmed or reversed; the added conditions stay descriptive.
4. The four forecasts together: I1 − T1 > 0 means an instruction helps with a one-word reply; IW1 − I1 > 0 a further advantage from
   requesting both words; if only W1 − T1 is positive, check whether IW1 fell or I1 rose before attributing it to writing.

An interval crossing zero leaves a contrast unresolved. No claims of equality, complete recovery, privileged access or a mental
operation; agreement can rise because a prompt resembles the original generation task.

## Collection, spend and stops

At most eight in flight; each `(wave, block)` drains before the next. One rolling ledger across both stages and all resumes. Cap
**$6 for 108 alone** (never raised automatically): before each attempt its worst case (1,000 prompt and 128 output tokens at ceiling
prices) is reserved atomically against all settled costs, unknown bills and in-flight reservations; unknown bills are held at worst
case. Technical retries up to five attempts per job; substantive replies are never retried. Stops: cap, route, setting or billing
anomaly, reasoning tokens, missing provenance, repeated response IDs, unauthorized jobs, non-retryable failures. Quality checks read
routes, settings and parser status only: Stage 1 after block 8 (each model needs a valid G), Stage 2 after block 8 (each represented
model × condition needs a compliant reply; a cell without a job by then is checked after its first block with one). Any stop is
persisted as a halt; a resume refuses until the halt is cleared with a recorded reason. A completed stage resumes with zero calls. An
incomplete run withholds confirmatory conclusions.

## Choices where the handoff left room (recorded before data)

- Stage 1 also has a quality check (after its eighth block: every model needs at least one valid G), as a guard before the gate.
- "Compliant" means status `ok` throughout; off-branch replies are non-compliant.
- The first-child reference for place-only conditions requires G's thing and type both first; for T0/S0 the type first; for G2 all
  three first.
- Changes on the same trials: "within the right thing" counts same-thing, different-type changes whose shared thing is G's thing.
- Cost estimate basis: per-model 107d prompt tokens per character and 107d completion means by reply shape.

## Status after analysis

`AWAITING_108_REVIEW`. No additional conditions or follow-ups.
