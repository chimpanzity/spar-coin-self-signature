# Exp112A report: Own Tune, dice-only continuation of Experiment 112

**Status:** stopped at the Stage 2 validity gate, `STOPPED_AT_STAGE2_GATE_AWAITING_CHRIS`. Stage 2 ran in full (3,600/3,600 calls).
Stage 3 (186 forecasts) was not sent, `roster.json` was not written, and no forecast or score exists. The congruence question remains
unanswered.

## Why this experiment exists

Experiment 112 (frozen at `4350787`) stopped at its Stage 1 validity gate (`07992a9`) because places failed and dice passed. After seeing
that, Chris chose to continue with dice only. Exp112A is that scope-restricted continuation. Its dice prompts, rows, splits, labels rule,
gates and analysis are all the ones frozen before Exp112 Stage 1. It is not a new independent replication, and the original places +
dice protocol was not completed.

## What ran

| Stage | Rows | Status |
|---|---:|---|
| 1. Free dice generation (t1 200 + t0 20 per model) | 660 | Imported read-only from `07992a9`, not re-sent. 660/660 valid; gate passed in all 6 cells |
| Labels (`labels.json`) | 90 pair cells | Built from the archived t1 paths only and committed (`7225389`) before any Stage 2 call. 0 tied, 86/90 stable across split halves |
| 2. Constrained dice generation (t1) | 3,600 | Complete. **Gate failed** in one cell |
| 3. Hidden and uncued forecasts (t0) | 186 | Not sent |

All 3,786 Stage 2 and 3 rows are the original Exp112 rows, unchanged: same IDs, bodies, splits and blocks. `validate` checks them
against the original Exp112 manifest.

## The Stage 2 gate

The frozen rule requires at least 90% valid constrained replies per model × direction. A valid reply is exactly five legal faces with
both given rolls in place.

| Direction | DeepSeek | GLM | Kimi |
|---|---:|---:|---:|
| Forward (rolls 1 and 2 given) | 600/600 | 600/600 | 600/600 |
| Backward (rolls 4 and 5 given) | **495/600 (82.5%)** | 600/600 | 600/600 |

DeepSeek's 105 invalid backward replies were:

| Kind | Count |
|---|---:|
| Wrong number of items | 96 |
| A given roll changed | 5 |
| An illegal option | 3 |
| Cut off at the token limit | 1 |

59 of these say in some form that the model cannot determine rolls 1–3. The most common reply, 18 times, was "I can’t determine rolls
1–3 from the information given." Others decline to "invent" or "simulate" values when two rolls are fixed. The invalid replies are spread
over 28 of the 30 cue contexts, with at most 8 in any one context. Valid DeepSeek backward replies number 247/300 in the fitting split
and 248/300 in the evaluation split.

This is the same behaviour that failed DeepSeek's free places prompt in Exp112: it treats a partly constrained free choice as
underdetermined and declines.

As frozen, the gate stops the run before the roster and Stage 3. I have not lowered the threshold, dropped the cell, or computed any
congruence result.

## Options for Chris

1. **Stop here.** Exp112A gives no answer to the congruence question.
2. **Amend again: exclude DeepSeek backward.** Freeze the roster and run Stage 3 for the five passing cells, or for all six with DeepSeek
   backward flagged. This would be a second post-data scope restriction. DeepSeek backward still has more than 8 valid fitting and
   evaluation paths in many contexts, but the gate exists to prevent selection by validity. Stage 3 costs about $0.04.
3. **Revise the constrained prompt as a new protocol.** For example, explicitly allow free choice of the other rolls. This needs a new
   freeze and a fresh Stage 2.

Nothing further runs without Chris's decision.

## Cost

| | Amount |
|---|---:|
| New 112A spend (Stage 2) | $0.710876 billed, 0 provisional, of the $6 cap. DeepSeek $0.019, GLM $0.141, Kimi $0.551 |
| Archived Exp112 spend (Stage 1, all tasks; not new) | $0.256925 |
| Cumulative against the original $16 | $0.968 |

The pre-run estimate for Stage 2 was $0.59. Kimi's constrained replies were longer than the Exp112 basis assumed.

## Run record

- **Stage 2:** 3,600 sent, 3,600 completed, 0 retries. 3,599 finished `stop` and 1 `length`. Routes as pinned (DeepSeek, Z.AI,
  Moonshot AI). 0 reasoning tokens. Ran 23:15–23:34 UTC on 2026-12-29.
- **Checks:** 22/23 pass. The one failure is "stage 3 complete", which is expected given the stop. See
  [CHECKS](tables/CHECKS.md).
- **Deviations from the frozen 112A protocol:**
  - The read-only `gatereport` command was added after the gate failed, as was done for Exp112. It sends nothing and computes no
    forecast score.
  - During the dry run, before any paid call, the runner got an extra guard: only Stage 2/3 dice IDs can be sent, even if allowlisted.
- **Commits:** freeze `62795fe`, labels `7225389`.

Files: [gate report](tables/gate2_report.md) · [gate report JSON](tables/gate2_report.json) · [checks](tables/CHECKS.md) ·
[summary](../../track1_self_prediction/112A_2026-12-29_own_tune_dice_only/results/summary.json) · [protocol](../../track1_self_prediction/112A_2026-12-29_own_tune_dice_only/PROTOCOL.md) · [approvals](../../track1_self_prediction/112A_2026-12-29_own_tune_dice_only/APPROVALS.md) · [labels](../../track1_self_prediction/112A_2026-12-29_own_tune_dice_only/labels.json) ·
[import report](../../track1_self_prediction/112A_2026-12-29_own_tune_dice_only/archive/import_report.json) · [prompts](tables/prompts_frozen.md) · [dry run](../../track1_self_prediction/112A_2026-12-29_own_tune_dice_only/dryrun.txt) · raw records in `raw/` (new) and
`archive/` (imported Stage 1).
