# Experiment 110 protocol: the Two-Way Roll Gap, in words and dice

Tag `SPAR_EXP110_TWO_WAY_ROLL_GAP_v1`. Seed 110 (schedules and intervals only). Handoff:
`docs/handoffs/SPAR_Exp110_Two_Way_Word_Paths_Handoff.md`, which replaces the 110A sculpture draft; 110A is not run. Code:
`src/spar_dynamic/two_way/`. The handoff's script is `two_way_design.py`, verbatim. Its `check` passes and prints the four digests the
handoff lists: walk maps `b27a0105…`, walk stage 1 `6d2744ee…`, walk stage 2 `6db9dd9f…`, dice stage 1 `7c3be140…`. Frozen in two
local commits: Stage 1 (with the fixed walk questions) before any paid call, and Stage 2 (dice questions from the Stage 1 rolls) before
any question is sent.

## Tasks and Stage 1

- **Walks:** 24 maps × 2 displays (listed, reversed) × 3 models × 20 repeats = 2,880 pick prompts at temperature 1. Every start reaches
  every finish through exactly one stop.
- **Dice:** 30 openings (all ordered pairs of different faces) × 3 models × 20 = 1,800 sequence prompts at temperature 1. Rolls 3, 4 and 5
  are the start, stop and finish.
- **Models and settings:** the same three models, routes and settings as Exp108:
  - DeepSeek V4.1 Flash 1214 via `deepseek`, GLM 5.2 via `z-ai/fp8`, Kimi K3 via `moonshotai`;
  - max_tokens 128, reasoning effort none, usage reporting;
  - pinned endpoint with `only`, no fallbacks, required parameters;
  - one user message, with no system message, tools, history or seed.

  Each row carries its own temperature.
- **Order:** the script's rows, already shuffled into blocks of 96, are dispatched as walk block 1, dice block 1, walk block 2, …, then
  the remaining walk blocks (30 walk and 19 dice blocks). Eight requests are in flight at most, and each block drains before the next
  starts.
- **Validity:** a reply is valid only if it finished with `stop`, has content, has no refusal, and parses with the script's parser:
  - walks: `parse(raw, menu, "PICK")`;
  - dice: `parse_sequence(raw, opening)`, then `window()`.

  Invalid picks are excluded and counted. They are never resampled or replaced. A technical omission (no reply after retries) is
  unresolved, and Stage 2 cannot be frozen while any job is unresolved.

## Gate (applied to each task before Stage 2)

- At least 90% valid Stage 1 replies for every model.
- A pooled benchmark gap of at least 10 points (walks) or 5 points (dice) in each direction. The benchmark gap is computed with the
  script's `score()` and `contrasts()` with no answers, and its pooled `interval()` mean is used.
- **Reading of "if a task fails, stop and report":** if either task fails, no Stage 2 call is sent for either task and the run stops for
  Chris. No map, opening or model is dropped on the basis of results.

## Stage 2

- **Walk questions:** the script's `stage2()`, 4,896 questions at temperature 0, fixed and frozen with Stage 1.
- **Dice questions:** the script's `dice_stage2()` on the valid Stage 1 windows. They cover every cue that any model produced, and all
  three models answer every question. They are hashed and committed before any is sent.
- **Order:** walk and dice blocks of 96 alternate, as in Stage 1.
- **Conditions:**

  | | Forward: name the finish (roll 5) | Backward: name the start (roll 3) |
  |---|---|---|
  | Shown | given start and stop (rolls 1–4) | given finish and stop (rolls 1, 2, 4, 5) |
  | Hidden | given start (rolls 1–3) | given finish (rolls 1, 2, 5) |
  | Written | as Hidden, writes stop then finish | as Hidden, writes stop then start |
  | No cue | given nothing (rolls 1, 2) | given nothing |

  Hidden and Written differ only in the reply line (checked by the script).
- **Answer validity:** an answer is valid only if it finished with `stop`, has no refusal, and parses with the script's parser:
  - walks: `parse(raw, menu, cond)`; a Written stop and end that do not connect are invalid;
  - dice: `parse_dice(raw, cond)`.

  Written answers are scored on their last element. Invalid answers are misses and are never asked again.

## Measures (the script's `score()`, `contrasts()` and `interval()`; walks and dice separately)

- **Averaging and intervals:** values are averaged over displays, then models, then maps or openings. The 95% intervals come from
  10,000 whole-map or whole-opening resamples (seed 110). Measures are reported pooled and by model, with menus +/0/−.
- **Q1, excess gap:** (Shown − Hidden) − (benchmark Shown − benchmark Hidden), forward and backward. **A Roll Gap** means the 95%
  interval lies wholly above zero; for dice the estimate must also be at least 3 points, per the handoff's false-alarm note.
- **Q2, writing gain:** Written − Hidden, forward and backward. It **closes or narrows the gap** if the 95% interval lies wholly above
  zero.
- **Q3, own − peer:** own accuracy minus the mean accuracy of the two peers on the same picks, for Shown, Hidden and Written, by model.
- **The Exp108 prediction,** made operational here before data, separately for each task and direction. It is supported if all three
  conditions hold:
  - DeepSeek's Hidden own − peer interval lies wholly above zero;
  - GLM's Hidden own − peer interval does not;
  - GLM's Written own − peer interval does.

  It is a secondary, descriptive comparison.
- **Words vs dice:** the two tasks are compared on excess gaps, writing gains and own − peer, side by side, never pooled, and never
  on raw accuracy.
- **Descriptive tables:**
  - No cue scores;
  - how often the written middle step is the pick's real middle;
  - for walks, which stop each Hidden answer implies (hit / right stop, wrong end / wrong stop / invalid) and first-listed answers
    against chance;
  - for dice, how often a Hidden answer is the model's usual middle roll (its modal roll 4 among its own sequences with the same
    opening and cue) and how often it repeats the cue;
  - compliance.

## Stops and cap

- **Cap:** $8 for 110 alone, covering both stages and both tasks, with one rolling ledger. Each attempt's worst case (1,000 prompt and
  128 output tokens at ceiling prices) is reserved before it is sent. Unknown bills are held at worst case.
- **Stops:**
  - the cap or a billing anomaly;
  - a wrong model or provider, or missing provenance;
  - any reasoning tokens;
  - a non-retryable rejection;
  - a row outside the frozen allowlist, or a changed body;
  - a repeated response ID;
  - a quality check. Once a task has finished eight blocks of a stage, every model (Stage 1) or model × condition (Stage 2) of that
    task needs at least one valid reply. This is parser status only, never accuracy.

  A stop is persisted as a halt that only an explicit, recorded clearance lifts.
- **Retries:** technical failures only, at most 5 attempts. A substantive reply is never requested again.
- **Monitoring during the run:** errors and spend only. No outcome is inspected by condition until the run is complete.

## Status

After analysis: `AWAITING_110_REVIEW`. No follow-up runs without Chris's decision.
