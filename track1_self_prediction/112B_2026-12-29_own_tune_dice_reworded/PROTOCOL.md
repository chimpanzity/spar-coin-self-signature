# Exp112B protocol: Own Tune, dice only, reworded constrained prompt

Frozen before any new call. Tag `SPAR_EXP112B_OWN_TUNE_DICE_REWORDED_v1`. Code: `src/spar_dynamic/own_tune_dice_b/` (an isolated
copy of the 112A package `src/spar_dynamic/own_tune_dice/`). Tests: `tests/test_own_tune_dice_b.py`. There is no separate handoff
document: this protocol is the specification, and Chris's decision is recorded in `APPROVALS.md`.

## What this is

A new experiment that changes one sentence of 112A, made after seeing 112A's Stage 2 validity results.

- Exp112 (frozen `4350787`) stopped at its Stage 1 gate on places. Exp112A (frozen `62795fe`) restricted it to dice and stopped at its
  Stage 2 gate (`fe4f7c6`). DeepSeek with rolls 4 and 5 given gave 495/600 valid replies (82.5% < 90%). Its most common invalid reply was
  "I can't determine rolls 1–3 from the information given." The other five model × direction cells were 600/600.
- Chris chose to reword the constrained prompt so that the other rolls are explicitly the model's choice.
- What was seen before this freeze: 112A's Stage 2 validity counts and invalid replies (`results/gate2_report.md` in 112A). No
  roster, forecast, score or Stage 2 target distribution was computed for 112A. 112A's Stage 2 replies are not used here.
- Exp112 and Exp112A folders, files and packages are untouched.

## The change

The cue sentence of the constrained dice prompt gains one clause, in both directions:

| | Constrained prompt (example, rolls 4 and 5 given) |
|---|---|
| 112 / 112A | `Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2.` |
| 112B | `Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2; choose the other three rolls yourself.` |

The second paragraph ("Respond only with the five rolls in order, separated by commas.") is unchanged. The Stage 3 forecast prompts
quote the constrained prompt verbatim, so the 180 hidden forecasts carry the clause too. The 6 uncued controls quote the free prompt,
which is unchanged. Exact texts are in `prompts_frozen.md`.

## Rows

| Stage | Design | Rows | Sent in 112B |
|---|---|---:|---:|
| 1 | Free five-roll generation, 200 at t1 + 20 at t0 per model | 660 | 0 (imported) |
| 2 | 3 models × 2 directions × 30 ordered distinct cue pairs × 20 at t1 | 3,600 | 3,600 |
| 3 | 3 models × 2 directions × (30 hidden forecasts + 1 uncued control) at t0 | 186 | 186 |

- **Stage 1** is the same 660 Exp112 records 112A used, imported verbatim from the Exp112 stop commit `07992a9` into `archive/`, with
  their original `e112|s1|` IDs and the same checks (`archive/import_report.json`). Their cost is archival, not 112B spend.
- **Stages 2 and 3** get new `e112b|` IDs. Apart from the ID prefix and the added clause, every row (seed-derived fitting/evaluation
  split, rep, block, order, temperature) equals the 112A row. `validate` and the checks verify this by undoing the two changes and
  comparing with the 112A generator.
- `labels.json` is recomputed from the same Stage 1 records and is checked equal to the 112A labels (commit `7225389`).
- Only Stage 2 and 3 `e112b|` rows can be dispatched: `stage_run` refuses Stage 1, and the runner guard refuses any other ID,
  including 112A's old-wording rows. The dry run shows the refusals.

## Settings, gates and analysis (unchanged from 112A)

- **Settings:** fresh user-only messages; no system message, examples, tools, history or seed; reasoning effort none; max_tokens
  128; require_parameters; no fallbacks. Routes are DeepSeek V4.1 Flash 1214 `deepseek`, GLM 5.2 `z-ai/fp8` and Kimi K3 `moonshotai`.
  Stage 2 runs at temperature 1, Stage 3 at temperature 0. Eight workers, the original blocks, and one quality check after 8 blocks;
  a halt persists.
- **Parsing** is unchanged: a Stage 2 reply is valid only as five legal rolls matching the two given rolls.
- **Gates** (as in 112A):
  1. Stage 1 (imported): at least 90% valid per model × temperature, then `labels.json`, committed before Stage 2.
  2. Stage 2: at least 90% valid per model × direction, then `roster.json`, committed before Stage 3. If this gate fails, the
     experiment stops there, as 112A did, and `gatereport` documents it.
  3. Stage 3: all 186 rows. An invalid forecast is a miss.
- **Analysis:** the 112A `analysis.py` with the same formulas, seeds (112), thresholds, roster rules, bootstrap and sensitivities.
  The primary measure is dH on the frozen predictability-matched roster, by direction.
- **Comparisons:** results are not directly comparable with an unreworded 112A Stage 3, which does not exist. The clause may itself
  change which rolls models choose.

## Budget

New 112B spend is capped at **$3**, including retries and pending and in-flight reservations. The estimate is about $0.75 (112A's
Stage 2 cost $0.711), and the frozen estimate is in `manifest.json`. Each paid stage refuses to start if committed spend plus the
estimate for the remaining stages exceeds the cap, and the runner clamps any requested cap to $3.

Price note: the 2026-12-29 snapshot for this freeze lists the pinned DeepSeek `deepseek` endpoint at $0.30/$1.20 per million tokens,
up from $0.15/$0.60 in the 112A and 113 snapshots earlier that day. This equals the frozen ceiling, which the worst-case reservation
and the billing-anomaly check use, so neither is affected. The frozen estimate prices DeepSeek at $0.15/$0.60, so it understates
DeepSeek's share by about $0.02 (frozen estimate $0.686 in total). The cap is unaffected.

Status after analysis: `AWAITING_112B_REVIEW`.
