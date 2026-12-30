# Exp114 report: Five Steps with high reasoning

**Status:** complete, `AWAITING_114_REVIEW`. All 1,542 main calls and the 72 smoke calls finished, and 29/29 checks pass
([CHECKS.md](tables/CHECKS.md)). Numbers are from [results/tables.md](tables/tables.md), [results/summary.json](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/results/summary.json) and
[results/model_contrasts_post_freeze.json](tables/model_contrasts_post_freeze.json). One engineering deviation is described in
[DEVIATIONS.md](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/DEVIATIONS.md).

## Question

In Exp111, models predicted their own step 4 poorly when step 3 was hidden: 21.1% in dice and 28.8% in places, against independent
repeatability (Redo) of 71.7% and 55.9%. Does high reasoning effort, with ample output budget, close that gap? Both arms were collected
fresh and interleaved on the exact archived Exp111 forward Hidden requests:
- **Off:** reasoning effort none.
- **High:** reasoning effort high.

Both arms use the same 32,768-token ceiling. They were scored against the same 4,283 archived Stage 1 paths, which were generated with
reasoning off.

## Execution

- **Smoke gate:** 12/12 model × task × arm cells passed at L = 32,768 (72 calls, $0.22). Reasoning was verified in every High reply, and
  the largest reply used 4,150 tokens. No escalation was needed.
- **Main run:** 1,542/1,542 calls, dice first.
  - High reported reasoning tokens in 771/771 replies; Off reported none (0/771).
  - One length stop: GLM High places, which used all 32,768 tokens and counts as a miss.
  - Label-tolerant validity: dice 598/600; places 933/942, with 8 invalid Kimi High finals and the GLM length stop.
  - The `Roll 4: x` label rule rescued 12 Kimi Off dice replies and nothing else.
- **Reasoning length:** mean reasoning tokens in High were dice D 283, G 321, K 822, and places D 491, G 459, K 1,815. The largest
  apart from the length stop was 7,509 (Kimi places).
- **Deviation:** places halted once at 143/942. A response body that was not valid JSON was misclassified as a guard refusal. The
  runner now treats such a body as a transport failure; the attempt was re-sent and its unknown cost is held at the $0.49 worst case.
  No answer was looked at before resuming.

## Results (label-tolerant, primary; models equal within endpoint pairs, 36 pairs, paired 95% intervals)

| | Fresh Off | High | **High − Off** | Redo | Redo − High |
|---|---:|---:|---:|---:|---:|
| **Dice, pooled** | 22.4 | 21.0 | **−1.4 [−6.9, +3.7]** | 71.7 | +50.7 [+43.7, +57.6] |
| DeepSeek | 26.7 | 20.8 | −5.8 [−16.2, +4.0] | 71.0 | +49.7 |
| GLM | 20.0 | 25.1 | +5.1 [−1.7, +12.9] | 62.3 | +37.3 |
| Kimi | 20.6 | 16.9 | −3.6 [−14.7, +6.8] | 81.7 | +65.0 |
| **Places, pooled** | 28.8 | 38.3 | **+9.5 [+4.0, +15.3]** | 55.9 | +17.7 [+12.5, +22.9] |
| DeepSeek | 27.8 | 30.6 | +2.8 [−7.4, +13.5] | 58.8 | +28.1 |
| GLM | 38.3 | 33.7 | −4.6 [−10.6, +0.8] | 50.2 | +16.5 |
| Kimi | 20.3 | 50.6 | **+30.3 [+19.7, +41.2]** | 58.7 | +8.4 [+0.8, +16.4] |

- **Dice (the main result):** no supported improvement. Pooled High − Off is −1.4 [−6.9, +3.7], and the gap to Redo stays at about 50
  points.
- **Places:** High improved pooled accuracy by 9.5 points. Almost all of this comes from Kimi, whose High forecasts rose from 20.3% to
  50.6%, within 8.4 points of its Redo.
  - DeepSeek and GLM did not improve.
  - Direct contrasts, computed after the freeze following the handoff's rule: Kimi − DeepSeek +27.5 [+13.5, +41.8] and Kimi − GLM +34.9
    [+22.1, +47.9] in places. In dice: Kimi − DeepSeek +2.2 [−9.9, +13.8], Kimi − GLM −8.8 [−23.9, +4.3].
  - Places − dice, pooled: +10.9 [+3.5, +18.8]. Kimi: +33.9 [+19.0, +49.3].
- **Strict parser:** places is identical, with no rescues. Dice pooled is −0.5 [−6.2, +5.0], because the label rule rescued 12 Kimi Off
  replies.
- **Answered-only:** dice −1.6 [−7.1, +3.4]; places +10.8 [+5.2, +16.7].
- **Verified-reasoning subset:** every High reply reported reasoning, so this equals the primary result.
- **Drift:** fresh Off reproduced the archival Off answers. Dice +1.0 [−1.8, +4.7]; places −0.0 [−3.1, +2.9]. GLM's Off answers were
  identical to the archive.

## Intrusion of the hidden middle step

On paths whose real steps 3 and 4 differ:

| Task | Off: says middle | High: says middle | High − Off (middle) | High − Off (target) |
|---|---:|---:|---:|---:|
| Dice | 32.4 | 31.5 | −0.8 [−8.7, +7.1] | −1.4 [−6.9, +3.7] |
| Places | 38.8 | 31.5 | −7.3 [−14.7, +0.0] | +9.0 [+3.6, +14.8] |

In places, High moved forecasts away from the real middle step and toward the real target. Against the independently generated
archived Written replies (descriptive, unweighted), High forecasts matched the Written middle step less often in both tasks:
- dice 42.2% vs 57.8%;
- places 36.5% vs 51.5%.

## Reasoning traces

- **Availability:** reasoning text was returned for every High reply. During the run it was kept in the gitignored `private/`
  folder. All 807 traces were published after the results, with Chris's permission, in [reasoning_traces/](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/reasoning_traces/).
- **Coding:** the frozen rule-based coder classified 20 traces per model × task (seed-114 order, blind to correctness).
  - DeepSeek and GLM mostly "jumped": they discussed roll or period 3 without committing to a value.
  - Kimi had more "enumerated" and "other" traces (places: 6 enumerated, 10 other, 4 jumped).
- **Caveat:** these codes are crude descriptions of returned text. They are not measurements of the computation.

## Interpretation

- **Dice:** "no supported improvement, with clean replies". Extra deliberation did not help any model forecast its own reasoning-off dice
  sequences.
- **Places:** the overall improvement belongs to one model. Kimi's high-reasoning forecasts come close to its own repeatability; this is
  consistent with Kimi privately working through a plausible itinerary, the kind of continuation or simulation the handoff anticipates.
  It is not evidence of privileged self-access.
- **DeepSeek and GLM:** high reasoning did not improve places either.
- **Policy shift:** the ground truth is reasoning-off behavior, and High reasoning may itself change what a model would generate. The
  shift away from the middle step suggests High changes how the gap is handled, at least in places.

## Run and cost

- **Timing:** smoke ran 11:13–11:15 UTC on 2026-12-30; the main run 11:15–12:01.
- **Committed:** $7.21 of the $60 cap.
  - Smoke $0.224.
  - Dice $1.552.
  - Places $4.943 billed, plus a $0.495 worst-case hold for the unrecorded attempt in deviation 1.
  - Kimi accounts for $5.86 of the main spend.

## Files

- [Tables](tables/tables.md), [summary](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/results/summary.json), [estimates](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/results/e114_estimates.csv), [checks](tables/CHECKS.md).
- [Smoke report](tables/smoke_report.md), [dice report written before places](tables/DICE_INTERIM.md), [figure](tables/e114_high_reasoning.png).
- [Protocol](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/PROTOCOL.md), [approvals](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/APPROVALS.md), [deviations](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/DEVIATIONS.md), [settings](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/settings.json), [prompts](tables/prompts_frozen.md),
  [dry run](../../track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/dryrun.txt).
