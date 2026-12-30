# Experiment 116 report: high reasoning on Word Paths (T1 and T0)

- **Protocol:** `SPAR_EXP116_WORD_PATHS_HIGH_REASONING_v1`. Freeze `5167749`; smoke gate `aab1b16`.
- **Calls:** 36 smoke and 2,628 main, 2026-12-30 15:51–16:28 UTC.
- **Status:** **`AWAITING_116_REVIEW`**.
- **Sources:** every number comes from `results/` (`summary.json`, `tables.md`, `e116_rows.csv`, `e116_pairs.csv`).
- **Units and intervals:** percentages, with differences in percentage points (pp). Intervals are 95% whole-menu resampling intervals
  (10,000 paired draws, seed 11601).

## What was run

- **Sample:** the 657 valid Exp108 G keys (DeepSeek 220, GLM 220, Kimi 217; 22 menus × 10 display orders).
- **Formats:** each key's archived T1 body (place given, thing hidden) and T0 body (place and thing given). Both ask for the type only.
- **Arms:** each body was sent fresh twice, reasoning off and reasoning high. Only `reasoning` and `max_tokens` (32,768) were changed.
- **Pairing:** the two arms were adjacent in a seeded, balanced schedule.
- **Scoring:** against the archived Exp108 G path with the Exp108 evaluator. Label-tolerant scoring is primary.
- **Clean run:**
  - every row resolved, with no failures, retries, length stops or alerts;
  - every High reply reported reasoning tokens and no Off reply did;
  - no reply needed the `Type:` label rescue, so strict and label-tolerant scores are identical;
  - 33/33 checks pass.

## Main result A: hidden-gap performance

| | T1 Off | T1 High | T0 Off | T0 High | ΔT1 = High − Off | ΔT0 | Gap-specific ΔT1 − ΔT0 |
|---|---|---|---|---|---|---|---|
| **Kimi** (focal) | 13.2 | 17.6 | 47.1 | 51.6 | **+4.4 [−0.6, +9.5]** | +4.4 [−3.9, +13.4] | **+0.0 [−10.0, +10.0]** |
| DeepSeek | 21.4 | 26.4 | 57.3 | 53.2 | +5.0 [−1.4, +11.8] | −4.1 [−10.5, +1.4] | +9.1 [−0.5, +19.1] |
| GLM | 33.6 | 45.9 | 70.9 | 67.3 | **+12.3 [+2.7, +20.9]** | −3.6 [−9.5, +2.3] | **+15.9 [+6.4, +24.5]** |
| Pooled | 22.7 | 30.0 | 58.4 | 57.3 | **+7.2 [+3.9, +10.6]** | −1.1 [−5.3, +3.3] | **+8.3 [+3.6, +12.6]** |

- **Kimi: no supported hidden-gap improvement.**
  - ΔT1 is +4.4 pp; its interval includes zero. Raw counts: 28 → 38 of 217; 26 units up, 16 down.
  - ΔT0 is the same +4.4, so the gap-specific benefit is zero.
  - Whatever small gain high reasoning gives Kimi here, it is not specific to the hidden step.
- **GLM shows the pattern the experiment was looking for, but GLM is not the focal model.**
  - ΔT1 is +12.3 pp, and ΔT1 − ΔT0 is +15.9 pp; both intervals are above zero.
  - The T1 gain is positive in 16 of 22 menus. T0 does not improve (−3.6).
- **Pooled:** ΔT1 +7.2 and gap-specific +8.3, both above zero. This is driven by GLM, with smaller, uncertain DeepSeek and Kimi
  contributions.
- **Sensitivities:**
  - The answered-only and verified-reasoning analyses give the same picture.
  - On the 429 keys that Exp108 G2 repeated, GLM is unchanged (+12.3, gap +16.1).
  - Kimi has only 59 stable keys, too few to fill every menu cell. Unweighted, its ΔT1 is +8.5 and its gap +1.7.

## Main result B: own route or typical route? (Kimi, T1, discordant keys)

The test set is 101 directional pairs (53 vs DeepSeek, 48 vs GLM) on 88 Kimi displays in all 22 menus. In each, the Kimi and peer keys share
the place but end in different types, and the two T1 prompts are byte-identical.

| Kimi, T1 discordant keys | Own accuracy | Peer accuracy | Own − peer |
|---|---:|---:|---:|
| Off | 8.3 | 14.6 | −6.2 [−14.2, +2.1] |
| High | 17.0 | 28.1 | −11.1 [−25.0, +3.8] |
| High − Off | +8.7 [+1.9, +15.5] | +13.6 [+3.3, +23.9] | **−4.8 [−18.3, +8.7]** |

- **No own-specific gain.** High reasoning raised agreement with Kimi's own archived type (+8.7). It raised agreement with the peer's
  type to the same prompt at least as much (+13.6).
  - Δspecificity is −4.8 pp, with an interval including zero.
  - Raw counts: own 11 → 18, peer 17 → 33. Pairs: 16 up, 24 down, 61 unchanged.
  - This is the handoff's "generic improvement" case: Kimi's high-reasoning forecasts move toward the answers models in general give,
    not toward its own.
- **Kimi's forecasts never favoured its own key.** Own − peer is negative in both arms.
- **Sensitivities:** Exp108's pair weighting gives the same result (Δspecificity −4.8). So do both peer-specific subsets (−0.1 vs
  DeepSeek, −0.4 vs GLM).
- **Reciprocity, on the same displays (descriptive):**
  - With high reasoning, DeepSeek and GLM favour their own keys over Kimi's: own − peer is +25.1 and +7.3.
  - Their Δspecificity is +25.2 and +20.1, but both intervals include zero.
  - Across all their eligible pairs, DeepSeek's and GLM's high-reasoning own − peer is +25.6 [+11.8, +39.7] and +19.5 [+1.3, +36.9].
- **T0** (43 Kimi pairs with the same place and thing; descriptive): Kimi's High own − peer is −47.5.

**Decision rules:**

| Rule | Met? |
|---|---|
| Kimi hidden-gap improvement | **no** |
| Gap-specific benefit | **no** |
| Improved own-specific prediction | **no** |
| Strongest (joint) result | **no** |

## What predicts the answers

- **Common-choice baselines** (keys of all models on other displays of the same menu):
  - The leave-one-display-out modal type matches the key 44.9% of the time in T1 and 70.3% in T0. These are well above the uniform 11.1%
    and 33.3%.
  - So keys are fairly predictable from what models usually choose. The first-child heuristic is near chance (12.7% in T1).
- **Position preference:**
  - High reasoning made T1 forecasts more often pick the first listed option (answer = first child: 33.3% → 44.8%, pooled).
  - DeepSeek shows this most: with high reasoning, its forecasts' implied thing was the first listed in 181 of 220 replies. Its T1
    accuracy went to 54.4% when the key's thing was listed first, and to 4.4% when it was listed third.
  - GLM did not shift toward first positions. Its gains spread across positions (position 3: 28.6% → 58.9%).
- **Output-implied parent:** the thing above the answered type matched the key's thing more often with high reasoning.
  - Kimi +11.9 [+6.0, +17.8], GLM +10.9, DeepSeek +2.3.
  - This is implied by the answer, not separate evidence about a middle step.

## Reasoning traces (light diagnostic)

- **Storage:** all 1,314 High replies returned reasoning text. It is kept in the gitignored `private/` folder and not published.
- **Length:**
  - Kimi T1: median 337 completion tokens, maximum 5,615.
  - DeepSeek: 191. GLM: 294.
- **Mention counts in High T1 traces** (frozen deterministic scanner, quoted menu lines removed):
  - Almost all traces name a legal thing under the given place before giving the type (Kimi 206/217, GLM 218/220).
  - Most name several things (Kimi 187).
  - An explicit selection of exactly one thing was identifiable in 96 Kimi traces. In 44 of those it was the key's thing; in 25 of those
    44, the final type was still wrong.
  - These are mentions in returned text, not measurements of computation.
- **Paraphrased examples (Kimi T1, High):** in typical traces Kimi:
  - says the question is underdetermined because the thing is its own free choice;
  - lists the place's three things and their types;
  - then settles on one type "arbitrarily", or by a heuristic such as taking the first listed thing.

  None of the read examples tried to reconstruct what it would itself have chosen in the original task.

## Archived references and drift

- **Exp108 G2 = G repeatability:** DeepSeek 160/220, GLM 210/220, Kimi 59/217.
  - Kimi's own archived paths are themselves unstable, which caps how well any forecast of them can do.
  - Scored against the archived G2 path instead, GLM's T1 gain is the same (+12.4). Kimi's balanced estimate is unavailable (114
    compatible rows); unweighted, its gain is +6.1.
- **Drift:** fresh Off matches Exp108's archived Off accuracy on the identical bodies.
  - Pooled T1 +2.4 [−0.3, +5.0]; T0 +2.1 [−1.2, +5.7].
  - The exact reply was identical in 407/657 (T1) and 515/657 (T0) cases. Kimi was least repeatable at temperature 0 (97/217 in T1).
- **Exp108 historical references** (pooled, not fresh controls): T1 20.4, W1 37.1, F1 28.7, I1 28.8, IW1 39.2, S1 32.5. High-reasoning T1
  (30.0 pooled; Kimi 17.6) is about where Exp108's I1 and F1 wordings were.

## Interpretation

- **The Exp114 Places result did not carry over for Kimi.** On Word Paths, Kimi's high-reasoning gain on the hidden-thing forecast is small
  and uncertain. It is the same size when nothing is hidden. Its extra matches are not its own: it gained more agreement with other
  models' choices than with its own.
- **This is the handoff's generic-improvement pattern,** consistent with reasoning pushing Kimi toward commonly chosen answers. It is not
  evidence of self-specific reconstruction.
- **GLM is the model whose reasoning helped specifically when the thing was hidden.**
  - Its T1 gain is large and absent in T0.
  - With reasoning, its own − peer advantage is positive. But the change in that advantage is not supported (+20.1 on the Kimi displays,
    +21.7 across all its pairs, intervals including zero).
  - GLM's archived choices are also very stable (G2 = G 210/220), so they are easier to reconstruct.
  - This was not the prespecified focal test, and it should be treated as exploratory.
- **Limitation:** T1 is the original hypothetical wording. Exp108's F1, which named both choices, was closer to Exp114's wording, so this
  null for Kimi cannot separate task structure from wording. F1 was not run.

## Cost

- **Billed:** $3.897 in total: $3.849 for main and $0.047 for smoke. Nothing is held provisionally. Cap $60.
- **By model:** Kimi High accounts for $2.76, and GLM High $0.58.

## Files

- [tables](tables/tables.md) · [checks](tables/CHECKS.md) · [smoke report](tables/smoke_report.md) · [protocol](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/PROTOCOL.md) ·
  [approvals](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/APPROVALS.md) · [deviations](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/DEVIATIONS.md) · [prompts](tables/prompts_frozen.md) · [dry run](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/dryrun.txt).
- [summary.json](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/results/summary.json) · [scored units](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/results/e116_rows.csv) · [own–peer pairs](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/results/e116_pairs.csv) ·
  [estimates](../../track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/results/e116_estimates.csv).
- ![figure](tables/e116_high_reasoning.png)
