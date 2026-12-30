# Exp112B report: Own Tune, dice only, reworded constrained prompt

**Status:** complete, `AWAITING_112B_REVIEW`. All 3,600 Stage 2 and 186 Stage 3 calls finished, and 27/27 checks pass
([CHECKS.md](tables/CHECKS.md)). Every number below is from [results/tables.md](tables/tables.md) or
[results/summary.json](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/results/summary.json).

## Why this experiment exists

Exp112A (the dice-only continuation of Exp112) stopped at its Stage 2 validity gate. When rolls 4 and 5 were given, DeepSeek produced only
495/600 valid replies and often said it "can't determine rolls 1–3." Chris chose to reword the constrained prompt. Exp112B adds one clause
to the cue sentence in both directions, for example:

> Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2**; choose the other three rolls yourself**.

Everything else is 112A: the imported Exp112 Stage 1 records, the same labels, splits, gates, roster rules and analysis. The wording was
chosen after seeing 112A's Stage 2 validity results (no 112A forecast or score existed). See [PROTOCOL.md](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/PROTOCOL.md) and
[APPROVALS.md](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/APPROVALS.md).

## The question

Does a model forecast its own constrained continuation better when the two given rolls appear in the order it prefers (as measured from
its free rolls) than in the reversed order? The primary measure is **dH**, the hidden-forecast accuracy for the preferred order minus the
reversed order, in points. It is computed on pairs matched for how predictable the model's own continuations are (|dq| ≤ 0.10). Accuracy
is agreement with the model's own held-out (evaluation-split) Stage 2 rolls.

## What ran

| Stage | Rows | Result |
|---|---:|---|
| 1. Free dice generation | 660 | Imported from Exp112, not re-sent. 660/660 valid |
| Labels | 90 pair cells | Equal to the 112A labels. 0 tied, 86/90 stable across halves |
| 2. Constrained generation (t1) | 3,600 | Complete, 7 resends. **Gate passed**: DeepSeek backward 598/600 (2 broke a given roll), every other cell 600/600 |
| Roster | 90 | 90 supported. Matched forward D/G/K 7/4/10, backward 8/11/14 |
| 3. Hidden + uncued forecasts (t0) | 186 | Complete. One Kimi forecast invalid (counted as a miss) |

The rewording fixed the validity problem: DeepSeek backward went from 82.5% to 99.7% valid.

## Primary result: no detectable order effect

Matched pairs, dH in points with 95% pair-bootstrap intervals:

| Direction | DeepSeek | GLM | Kimi | Pooled (pairs) |
|---|---|---|---|---|
| Forward (rolls 1, 2 given; predict 4) | −1.4 [−4.3, +0.0] | −7.5 [−22.5, +5.0]* | +22.0 [+0.0, +48.0] | **+4.4 [−4.7, +13.2]** (21) |
| Backward (rolls 4, 5 given; predict 2) | +1.4 [−27.5, +22.8] | −6.4 [−20.9, +6.4] | +0.0 [−2.1, +2.1] | **−1.7 [−13.3, +8.1]** (33) |

\* GLM forward has 4 matched pairs, below the frozen 5-pair support threshold (limited support).

Both pooled intervals include zero. The secondary analyses agree:
- All supported pairs: forward −2.0 [−9.6, +6.2], backward −0.6 [−7.6, +5.6].
- Regression adjusting for dq: alpha forward +1.1 [−6.7, +9.1], backward −0.3 [−7.4, +7.2].
- Continuous naturalness measures: all intervals include zero.

Kimi forward (+22.0) is the only per-model estimate whose interval touches zero from above. It is one of six cells and should not be read
as an effect.

Two sensitivities exclude zero in forward. Neither is primary:
- **Evaluation-target resampling:** matched dH +4.4 [+0.7, +7.9]. This varies only the targets, not the pairs.
- **Same-unique-mode subset:** dM +7.1 [+1.0, +13.0].

The matched control dH − dU, which asks whether order helps beyond the uncued forecast, is +7.9 [−0.1, +17.4] forward and −2.6
[−14.3, +7.1] backward.

## Forecasts are far below the models' own predictability

Across all 30 contexts per cell, hidden forecasts matched the model's held-out roll 1.3–17.3% of the time, around or below the 1/6 chance
line. The fitting-split mode M matched it 57–84% of the time:

| Direction | Model | Hidden H | Held-out mode M | Redo | Uncued U |
|---|---|---:|---:|---:|---:|
| Forward | DeepSeek | 11.7 | 77.3 | 71.8 | 8.7 |
| Forward | GLM | 13.7 | 73.7 | 62.8 | 19.0 |
| Forward | Kimi | 12.3 | 84.0 | 80.7 | 8.7 |
| Backward | DeepSeek | 8.4 | 67.5 | 56.6 | 0.0 |
| Backward | GLM | 17.3 | 57.0 | 49.2 | 4.3 |
| Backward | Kimi | 1.3 | 81.3 | 77.1 | 6.0 |

So the models' constrained dice rolls are highly regular, but their forecasts of those rolls are not. Because of that floor, the order
comparison has little room to show a difference.

## Run

- 3,786 new calls, 7 resends, all `stop`, no reasoning tokens; 2026-12-30 03:17–03:37 UTC.
- **New spend:** $0.804 billed and committed, of the $3 cap. Stage 2: D $0.036, G $0.153, K $0.574. Stage 3: $0.041.
- **Archived spend:** the Exp112 Stage 1 charges ($0.257 for all of Stage 1, $0.114 for dice) are not new.
- **Price note:** DeepSeek's pinned endpoint was listed at $0.30/$1.20 per million tokens for this run, double the morning's price and
  equal to the frozen ceiling. DeepSeek's Stage 2 cost ($0.036) is about twice 112A's ($0.019). No billing check tripped.

## Caveats

- The wording change came after seeing 112A's Stage 2 validity results, and the clause may itself change which rolls models choose. There
  is no unreworded Stage 3 to compare against.
- Matched-pair counts are small: 4–14 per model × direction.
- In the figure, the frozen footnote is clipped at both edges. Its text is in `own_tune_dice_b/analysis.py`. The figure was not edited
  after the data came in.
- Dice only; this says nothing about places.

## Files

- [Tables](tables/tables.md), [summary](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/results/summary.json), [checks](tables/CHECKS.md).
- Pairs, contexts and crossovers: `results/e112b_*.csv`.
- [Figure](tables/e112b_own_tune_dice_b.png), [roster](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/roster.json), [labels](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/labels.json), [prompts](tables/prompts_frozen.md),
  [dry run](../../track1_self_prediction/112B_2026-12-29_own_tune_dice_reworded/dryrun.txt).
