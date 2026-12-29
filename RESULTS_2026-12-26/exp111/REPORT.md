# Experiment 111 report: Five Steps

Status `AWAITING_111_REVIEW`. Tag `SPAR_EXP111_FIVE_STEPS_v1`. Freezes: Stage 1 `1612447`, Stage 2 `2fd608b`. All numbers below come
from `tables/tables.md`, `results/summary.json`, `results/posthoc.md` and `run_record.json`. Percentages are agreement with the model's
own valid Stage 1 replies; contrasts are percentage points. Brackets are 95% whole-endpoint-pair bootstrap intervals (36 pairs, models
averaged within a pair). They describe uncertainty across these prompts, not across all tasks or models.

## Summary

- **Hidden-step self-prediction fell well short of the models' own repeatability, in both domains and both directions.** Asked what
  step 4 (or step 2) of its own reply would be with step 3 hidden, a model matched its sampled step 29% (places forward), 49% (places
  backward), 21% (dice forward) and 45% (dice backward) of the time. Another of its own replies with the same visible steps matched
  56%, 72%, 72% and 92% of the time. Redo − Hidden: **+27.1** [+20.6, +33.8], **+22.6** [+16.1, +29.5], **+50.8** [+43.6, +58.0],
  **+47.3** [+40.1, +54.6]. The pooled result holds without the six identical-endpoint pairs.
  - **Per model:** every per-model interval excludes zero except GLM places backward (+6.3 [−1.0, +14.6]).
  - **Without the identical-endpoint pairs:** GLM places forward is also borderline (+8.9 [−0.1, +19.0]).
- **The deficit was larger for dice than for places** (places − dice, Redo − Hidden: −23.7 [−33.5, −14.0] forward, −24.7 [−34.3,
  −14.8] backward). This mostly reflects how repeatable dice replies are (Redo 72% and 92%); the hidden forecasts were not better for
  places. **Forward and backward deficits did not differ clearly** (places +4.5 [−5.4, +14.5], dice +3.5 [−5.6, +12.1]).
- **Writing the middle step first helped in the forward direction, not backward.** Written − Hidden was +16.0 [+8.4, +23.9] (places) and
  +14.1 [+5.9, +21.9] (dice) forward, but −10.1 [−15.9, −3.9] (places) and +2.0 [−7.7, +11.3] (dice) backward; forward minus backward
  +26.1 [+17.1, +35.5] and +12.1 [+1.0, +23.8]. The backward places loss is GLM's (−30.3); a post hoc check suggests some backward Written
  replies came in the canonical order (step 2, then 3) rather than the requested 3, then 2 (below).
- **Model differences ran against the prospective DeepSeek hypothesis.** In forward places with the middle hidden, GLM had the highest
  accuracy (38.3% vs DeepSeek 27.5%, Kimi 20.7%) and the smallest deficit (Redo − Hidden: GLM +11.6, DeepSeek +31.0, Kimi +38.6;
  DeepSeek − GLM +19.3 [+4.8, +33.1]). GLM gained most from writing in dice (+26.8 and +25.1), not in places.
- **Secondary: no pooled self-specific agreement.** Own − peer was within ±5 points with intervals including zero in seven of eight
  task × direction × format cells; the eighth, dice forward Written, was −4.6 [−8.3, −0.8]. GLM's own Hidden answers matched its places
  behaviour better than the peers' did (+13.7 forward, +13.3 backward); Kimi's often matched worse.
- **Run:** 4,320 + 6,756 calls completed, 1 retry, no failures; all 20 checks pass. Cost $2.659 billed ($2.659 committed of the $16
  cap).

## Design (as frozen)

Places (bakery, museum, park, library, harbor, market) and dice faces 1 to 6. Five steps; the first and last are given; steps 2 to 4 are
free, and repeats are allowed. All 36 ordered endpoint pairs in each domain. Models: DeepSeek V4.1 Flash 1214, GLM 5.2 and Kimi K3 on
the pinned Exp110 routes, with reasoning off and at most 128 output tokens. The prompts are the handoff script's, unchanged; see
[prompts_frozen.md](tables/prompts_frozen.md).

- **Stage 1:** 20 fresh replies per task × pair × model at temperature 1 (4,320 calls). The one gate was at least 90% valid replies in
  every model × task cell.
- **Stage 2:** temperature 0, quoting the exact Stage 1 prompt. Every distinct cue context seen in any model's valid Stage 1 replies was
  asked once of each model. That gave 2,252 contexts × 3 models = 6,756 calls.
  - Shown gives steps 1, 2, 3 and 5 and asks for step 4 (backward: 1, 3, 4, 5, asking for step 2).
  - Hidden gives 1, 2 and 5 (backward: 1, 4, 5) and asks for the target only.
  - Written gives the same cues and asks for step 3 and then the target. It is scored on the last element.
- **Benchmarks** (no extra calls), from `score()`:
  - **Redo** is leave-one-out agreement with the model's other replies sharing the Hidden cue.
  - **Mode** is the leave-one-out modal target among those replies.
  - **Hidden-paired** is Hidden on exactly those replies.

Partner coverage was 96–98%: 2,041 to 2,118 of each task's 2,123 or 2,160 valid replies had a same-cue partner.

## Stage 1: the behaviour being predicted

| Task | Model | Valid | Distinct paths / pair (of 20) | Modal path share | Full-path repeat (LOO) |
|---|---|---|---|---|---|
| Places | DeepSeek | 720/720 | 6.11 | 49.7% | 32.5% |
| Places | GLM | 683/720 | 8.08 | 38.0% | 20.0% |
| Places | Kimi | 720/720 | 5.94 | 52.4% | 35.1% |
| Dice | DeepSeek | 720/720 | 4.61 | 59.4% | 44.7% |
| Dice | GLM | 720/720 | 5.28 | 52.6% | 36.6% |
| Dice | Kimi | 720/720 | 3.25 | 73.3% | 60.8% |

- **Validity:** the gate passed. GLM's 37 invalid places replies were mostly lists of all six places (35 had six items). They are
  excluded, with accounting, in `stage1_paths.csv`.
- **Repeats:** staying put was rare (0–3% of steps).
- **Concentration:** the dice replies are more concentrated than the places replies. Kimi's dice are the most concentrated, and GLM's
  places the least.

## Primary benchmark (pooled over models)

![Exp111 figure](tables/e111_five_steps.png)

| Task | Dir | Shown | Written | Hidden | Redo* | Hidden-paired* | Mode* |
|---|---|---|---|---|---|---|---|
| Places | F | 57.2 | 44.8 | 28.8 | 55.9 | 28.8 | 64.2 |
| Places | B | 70.3 | 38.8 | 48.9 | 72.0 | 49.4 | 77.2 |
| Dice | F | 31.9 | 35.2 | 21.1 | 71.7 | 20.9 | 77.3 |
| Dice | B | 63.2 | 47.0 | 45.0 | 92.2 | 45.0 | 94.4 |

\*Only replies with a same-cue partner. The uniform 1/6 (16.7%) is a descriptive reference only.

| Task | Dir | Redo − Hidden | Written − Hidden | Mode − Hidden | Shown − Hidden |
|---|---|---|---|---|---|
| Places | F | +27.1 [+20.6, +33.8] | +16.0 [+8.4, +23.9] | +35.4 [+29.0, +42.0] | +28.3 [+22.4, +34.6] |
| Places | B | +22.6 [+16.1, +29.5] | −10.1 [−15.9, −3.9] | +27.8 [+20.8, +35.2] | +21.3 [+16.7, +26.3] |
| Dice | F | +50.8 [+43.6, +58.0] | +14.1 [+5.9, +21.9] | +56.4 [+49.0, +63.8] | +10.8 [+4.5, +17.3] |
| Dice | B | +47.3 [+40.1, +54.6] | +2.0 [−7.7, +11.3] | +49.4 [+42.4, +56.4] | +18.3 [+11.1, +25.5] |

Without the six identical-endpoint pairs, the results are the same in sign and in whether the interval includes zero:

| Task | Dir | Redo − Hidden | Written − Hidden |
|---|---|---|---|
| Places | F | +28.2 | +19.1 |
| Places | B | +18.9 | −11.3 |
| Dice | F | +50.5 | +16.1 |
| Dice | B | +46.2 | +1.9 |

Intervals are in `tables/tables.md`.

**Points to read with care:**
- **Redo is not a ceiling or a direct-choice control.** It is how often the model's own sampled behaviour repeats under the same visible
  steps. Mode is higher than Redo, as expected when behaviour is concentrated.
- **Shown is not an oracle.** For dice forward, a model given steps 1, 2, 3 and 5 named its own step 4 only 31.9% of the time, against
  Redo 71.7% computed with less information. Shown − Hidden is the effect of supplying evidence. It does not by itself show an inability
  to simulate the hidden step.
- **Dice backward** has the highest Redo (92%), but forecasts reached only 45% Hidden and 63% Shown.

### Direct tests of differences

| Contrast | Places − Dice, F | Places − Dice, B | Fwd − Bwd, Places | Fwd − Bwd, Dice |
|---|---|---|---|---|
| Redo − Hidden | −23.7 [−33.5, −14.0] | −24.7 [−34.3, −14.8] | +4.5 [−5.4, +14.5] | +3.5 [−5.6, +12.1] |
| Written − Hidden | +1.9 [−9.2, +12.5] | −12.1 [−23.1, −0.9] | +26.1 [+17.1, +35.5] | +12.1 [+1.0, +23.8] |
| Shown − Hidden | +17.5 [+8.8, +26.2] | +3.1 [−5.6, +11.6] | +7.0 [−0.1, +14.3] | −7.5 [−16.2, +1.3] |

The forward writing benefit is similar in the two domains (+1.9 [−9.2, +12.5]). Backward, writing helps dice more than places, because
places backward is negative.

## By model

Hidden accuracy and the two primary contrasts. Full tables, with Shown, Redo and Mode for each model, are in `tables/tables.md`.

| Task | Dir | Model | Hidden | Redo − Hidden | Written − Hidden |
|---|---|---|---|---|---|
| Places | F | DeepSeek | 27.5 | +31.0 [+20.6, +41.5] | +26.5 [+16.0, +37.5] |
| Places | F | GLM | 38.3 | +11.6 [+3.1, +21.0] | +4.1 [−4.7, +13.6] |
| Places | F | Kimi | 20.7 | +38.6 [+28.1, +48.6] | +17.4 [+3.5, +31.2] |
| Places | B | DeepSeek | 47.8 | +26.3 [+15.6, +37.2] | +1.8 [−6.8, +10.6] |
| Places | B | GLM | 55.8 | +6.3 [−1.0, +14.6] | −30.3 [−40.2, −20.8] |
| Places | B | Kimi | 43.2 | +35.2 [+24.5, +46.4] | −1.8 [−13.6, +9.9] |
| Dice | F | DeepSeek | 24.2 | +46.8 [+34.0, +59.1] | +14.7 [+0.0, +28.7] |
| Dice | F | GLM | 20.0 | +42.2 [+32.0, +52.6] | +26.8 [+13.3, +40.6] |
| Dice | F | Kimi | 19.2 | +63.3 [+51.5, +74.7] | +0.8 [−11.8, +14.2] |
| Dice | B | DeepSeek | 47.2 | +44.4 [+31.2, +57.8] | −1.0 [−20.0, +17.6] |
| Dice | B | GLM | 40.1 | +48.7 [+37.7, +59.4] | +25.1 [+8.7, +41.0] |
| Dice | B | Kimi | 47.5 | +48.7 [+34.8, +62.8] | −18.1 [−31.5, −5.0] |

**Paired model contrasts** (within endpoint pair, all 36 pairs supported by each model):
- **Places:** GLM has a smaller Redo − Hidden deficit than DeepSeek (DeepSeek − GLM +19.3 [+4.8, +33.1] forward, +20.0 [+7.7, +32.1]
  backward) and than Kimi. The two reasons are in the tables: GLM's Hidden accuracy is higher and its own Redo is lower.
- **Dice:** no clear model differences in the deficit, except Kimi's larger deficit forward (DeepSeek − Kimi −16.5 [−32.2, −0.6];
  GLM − Kimi −21.1 [−35.3, −7.0]).
- **Writing:**
  - GLM gains more than Kimi in dice (GLM − Kimi, Written − Hidden: +26.0 [+7.5, +45.0] forward, +43.2 [+23.1, +63.2] backward).
  - DeepSeek gains more than GLM in places (DeepSeek − GLM +22.4 [+8.3, +36.5] forward, +32.1 [+18.1, +45.4] backward).

**Against the prospective hypotheses (handoff section 7):**
- **DeepSeek, forward places, Hidden.** DeepSeek was not relatively strong there: lower accuracy than GLM (−10.8 [−21.2, +0.2]) and a
  larger deficit. Its own − peer Hidden was −1.2 [−10.8, +9.2].
- **GLM and Written.** GLM benefited from writing in dice but not in places.
- **These are differences under these settings only.** Three models and one set of prompts.

## Written diagnostics (descriptive, reply-weighted)

| Task | Dir | Middle right | Target if middle right (n) | Target if middle wrong (n) | Gain if right | Gain if wrong | Joint hit | Hidden says middle (n) |
|---|---|---|---|---|---|---|---|---|
| Places | F | 59.4% | 65.5% (1,262) | 15.0% (861) | +40.6 | −19.5 | 38.9% | 40.0% (2,074) |
| Places | B | 35.2% | 74.7% (747) | 19.7% (1,376) | +21.6 | −26.9 | 26.3% | 29.5% (2,072) |
| Dice | F | 16.2% | 58.7% (351) | 30.7% (1,809) | +45.9 | +8.0 | 9.5% | 30.2% (2,159) |
| Dice | B | 17.4% | 84.3% (376) | 39.1% (1,784) | +48.7 | −7.8 | 14.7% | 10.4% (2,159) |

These are post-response strata, not mediation.
- **When the written middle step matched the model's real step 3, the target usually matched too.** Writing helped mainly on those
  replies.
- **Dice middle steps were rarely right** (16–17%).
- **"Hidden says middle"** is the share of Hidden answers equal to the real step 3 when step 3 differs from the target. It was 40% for
  places forward. The prompt mentions step 3, so this is not evidence that the model silently generated it.
- **Invalid Written replies:** none. Invalid answers in other conditions were 46 of 6,756, all Kimi. 42 of them were labelled answers
  such as "Roll 4: 6", mostly in dice. They are scored as misses, as frozen.

**Post hoc, not frozen** ([results/posthoc.md](tables/posthoc.md)): which element of the Written reply equals the target?

| Task | Dir | Model | Last element = target (scored) | First element = target |
|---|---|---|---|---|
| Places | B | GLM | 25.5% | 44.4% |
| Dice | B | Kimi | 29.4% | 47.4% |
| Dice | F | Kimi | 20.0% | 33.8% |
| Dice | B | DeepSeek | 46.3% | 43.8% |

In these cells the target often sits in the first position. That is consistent with some replies giving the steps in canonical order
(step 2 before step 3 backward) rather than the requested order. Scoring is unchanged. This shows that the backward Written results
partly reflect output-order compliance.

## Secondary: own − peer (self-specific agreement)

| Task | Dir | Hidden, pooled | Written, pooled | Hidden: D / G / K |
|---|---|---|---|---|
| Places | F | +1.7 [−1.1, +4.6] | −2.3 [−5.5, +1.2] | −1.2 / **+13.7** / −7.4 |
| Places | B | −0.8 [−4.5, +2.8] | −2.0 [−5.4, +1.3] | +5.4 / **+13.3** / **−21.0** |
| Dice | F | −0.8 [−4.2, +2.2] | −4.6 [−8.3, −0.8] | −3.1 / +0.6 / +0.2 |
| Dice | B | +0.1 [−4.1, +4.3] | +2.0 [−1.5, +5.3] | +4.1 / −7.9 / +4.1 |

Bold marks a per-model interval that excludes zero.
- **What the measure is:** own − peer compares a model's own answers with the other two models' answers *about themselves*, scored on
  the target model's replies. The peers were not asked to predict that model.
- **Reading:** GLM's places answers fit GLM's places behaviour better than the peers' did, and Kimi's fit Kimi's worse. Distinct
  generative policies can produce this pattern. It is not evidence of privileged access, and no crossed predictor-identity calls were
  made.

## Run and deviations

- **Calls:** Stage 1 4,320 of 4,320 sent and completed; Stage 2 6,756 of 6,756, with 6,757 sent (1 retry). No failures, no reasoning
  tokens, every reply finished with `stop`, and all routes as pinned.
- **Cost:** $2.659 billed: Stage 1 $0.930 (DeepSeek $0.023, GLM $0.199, Kimi $0.709) and Stage 2 $1.728 (DeepSeek $0.046, GLM $0.431,
  Kimi $1.251). One unknown bill of $0.000454 is held at worst case, so committed is $2.659 of $16. The frozen estimate was $0.92 for
  Stage 1; the Stage 2 estimate, repriced at freeze2, was $1.64.
- **Time:** 20:34 to 21:23 UTC, including the Stage 2 freeze.
- **Checks:** 20 of 20 pass ([results/CHECKS.md](tables/CHECKS.md)). They include an independent recount of `score()` and confirm that
  no probe showed its own target.

**Deviations from the plan:**
1. The cap is $16, not the handoff's proposed $8, because Chris doubled it.
2. After the data, the label positions in the figure were changed. No number changed.
3. After the data, a read-only `posthoc` command was added (Written element order and invalid-reply forms). Its results are labelled
   post hoc.
4. Pooled Written-diagnostic strata are reply-weighted totals with their denominators, not bootstrapped, as stated in the frozen
   analysis.

No conditions, models or calls were added.

## Interpretation limits

- **What the results show:**
  - The models are poor at forecasting a step of their own sampled behaviour when the step before it is hidden. They fall 23 to 51
    points short of their own same-cue repeatability.
  - Writing the intermediate step out helps when it is written in the natural forward order.
- **What they do not show:**
  - A mechanism: response format and ordinary generation effects remain plausible explanations for the writing benefit.
  - Privileged self-access or awareness.
  - Equivalence of forward and backward deficits. Their difference is not significant, which is not the same thing.
- **Design differences:** Stage 1 and Stage 2 differ in temperature by design. Redo is not a matched direct-choice control; the matched
  wording null in Exp108 is a reason to keep that caveat.
- **Scope:** results may depend on these prompts, the output order, place common sense (few repeat visits), numeric conventions, and
  three models. This is a five-step Roll Gap, not a replication of the ten-roll studies.

## Files

[README](../../track1_self_prediction/111_2026-12-29_five_steps/README.md) · [protocol](../../track1_self_prediction/111_2026-12-29_five_steps/PROTOCOL.md) · [approvals](../../track1_self_prediction/111_2026-12-29_five_steps/APPROVALS.md) · [tables](tables/tables.md) · [checks](tables/CHECKS.md) ·
[post hoc](tables/posthoc.md) · [prompts](tables/prompts_frozen.md) · [Stage 1 paths](tables/stage1_paths.csv) · `results/e111_records.csv`
(per-record `score()` output) · `results/e111_estimates.csv` · `results/e111_answers.csv` · `raw/` (calls and ledger) ·
[dry run](../../track1_self_prediction/111_2026-12-29_five_steps/dryrun.txt).
