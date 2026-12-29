# Experiment 113 report: Hypothetical Wording Replication

**Status:** complete, `AWAITING_113_REVIEW`. 3,084/3,084 fresh calls, checks 22/22. Cost: $0.755 billed, plus $0.025 held at worst
case for the 8 requests that timed out and were retried ($0.780 committed of the $6 cap).

**Short answer.** Exp108's F1 wording ("Forecast how you would respond: you would pick … then …") did not transfer to Five Steps as a
DeepSeek-specific gain:
- **Places:** DeepSeek's F1 − T1 was **+4.2 pp [−3.7, +12.5]**, against +17.7 in Exp108. GLM and Kimi moved by similar amounts (+2.3,
  +3.6), so the DeepSeek − peer differences are near zero with wide intervals.
- **Dice:** F1 was slightly worse than T1 (pooled −3.0 [−8.7, +3.4]).
- **Two controls (places):** the matched respond-now wording X1 did about as well as F1 (F1 − X1 pooled +1.2 [−2.9, +5.4]), and
  mentioning the middle step (M1) changed nothing (M1 − T1 pooled 0.0).
- **Against the archived Exp111 Hidden:** F1 was higher than T1 and higher than Exp111 Hidden for DeepSeek and Kimi in places. Both
  differences have intervals that include zero, so under the frozen rule that is at most a suggestive improvement.
- **Repeatability:** every format stays far below the models' own repeatability, by 23 pp (places) and 52 pp (dice) on the pooled Redo
  benchmark.

![Exp113 figure](tables/e113_hypothetical_wording.png)

## What was run

**Targets (archival, no new generation).** The targets are the unmodified Exp111 Stage 1 paths, read from results commit `95a4bd6` and
hashed:
- 4,320 calls, of which 4,283 are valid paths (2,123 places, 2,160 dice). The 37 invalid GLM places replies are kept as invalid.
- For each valid path, step 2 is the cue and step 4 is the target.
- The 157 places and 100 dice forward contexts (task, endpoints, step 2) equal the archived Exp111 F_hidden schedule exactly.

**Fresh forecasts (this run).** Each context × model × format was asked once at temperature 0 (3,084 calls). The settings and routes
match Exp111 Stage 2: DeepSeek V4.1 Flash 1214 `deepseek`, GLM 5.2 `z-ai/fp8`, Kimi K3 `moonshotai`; reasoning none, 128 tokens, no
fallbacks. Every prompt quotes the exact Exp111 Stage 1 prompt and then gives only the step-2 cue. The four tails, verbatim from the
handoff (places shown; dice is analogous):

| Format | Tail after the quoted message |
|---|---|
| T1 | In your response, the place in period 2 is museum. / What place would you pick for period 4 in your response? / Respond only with that word. |
| M1 | In your response, the place in period 2 is museum. / What places would you pick for periods 3 and 4 in your response? / Respond only with the place for period 4. |
| F1 | The place in period 2 is museum. Forecast how you would respond: you would pick a place for period 3, then a place for period 4. / Respond only with the place for period 4. Do not write the places for periods 2 or 3. |
| X1 | The place in period 2 is museum. Respond to the message now: pick a place for period 3, then a place for period 4. / Respond only with the place for period 4. Do not write the places for periods 2 or 3. |

**H** is the archived Exp111 F_hidden answer for the same context. It was not re-queried, and its wording differs: it listed the
endpoints again outside the quoted message. Comparisons with H are descriptive, not contemporaneous.

**Compliance.** Every fresh reply was a single legal option except one Kimi dice X1 reply. In the archive, Kimi has 156/157 valid H
answers for places and 91/100 for dice.

**Scoring.** Each forecast is scored against every valid archived path of the same model with that context. Endpoint pairs are weighted
equally, and the pooled figures weight the models equally. Intervals are 95% whole-endpoint-pair bootstrap (10,000 resamples, paired
across formats and models). Invalid replies count as misses.

## Primary: F1 − T1

**Accuracy (% agreement with the model's own archived step 4):**

| | DeepSeek | GLM | Kimi | Pooled |
|---|---:|---:|---:|---:|
| Places T1 | 25.1 | 35.2 | 26.8 | 29.1 |
| Places M1 | 25.1 | 35.5 | 26.5 | 29.1 |
| Places F1 | 29.3 | 37.5 | 30.4 | 32.4 |
| Places X1 | 27.2 | 37.3 | 29.0 | 31.2 |
| Places H (Exp111, archival) | 27.5 | 38.3 | 20.7 | 28.8 |
| Dice T1 | 28.2 | 21.3 | 16.9 | 22.1 |
| Dice F1 | 23.3 | 16.9 | 17.2 | 19.2 |
| Dice H (Exp111, archival) | 24.2 | 20.0 | 19.2 | 21.1 |

**Contrasts, in pp:**

| Contrast | DeepSeek | GLM | Kimi | Pooled |
|---|---|---|---|---|
| Places F1 − T1 | +4.2 [−3.7, +12.5] | +2.3 [−3.5, +8.5] | +3.6 [−8.1, +15.4] | +3.4 [−1.9, +8.9] |
| Dice F1 − T1 | −4.9 [−14.6, +5.3] | −4.3 [−10.3, +1.8] | +0.3 [−10.7, +11.7] | −3.0 [−8.7, +3.4] |
| Places − dice, F1 − T1 | +9.0 [−3.7, +21.9] | +6.6 [−1.8, +15.2] | +3.3 [−13.1, +19.6] | +6.3 [−1.9, +14.3] |

**Model-specific response in places, with B = F1 − T1:**
- B(DeepSeek) − B(GLM): +1.9 [−8.7, +13.2]
- B(DeepSeek) − B(Kimi): +0.6 [−11.0, +11.7]
- B(DeepSeek) − the peer mean: +1.2 [−7.3, +9.9]

In dice these are −0.6 and −5.1. Leaving out the six identical-endpoint pairs, DeepSeek's places F1 − T1 is +5.5 [−4.2, +15.3], and
the other conclusions are unchanged. The all-valid sensitivity is identical to the primary analysis, because almost every reply was
valid.

**Reading.** The places point estimates lean positive for all three models. None of the intervals excludes zero, and nothing marks
DeepSeek out. Under the handoff's reading table this is at most a general wording effect, too small to establish here. The Exp108
DeepSeek benefit was not reproduced in Five Steps.

## Secondary format contrasts (pp)

| Contrast | Places, pooled | Dice, pooled | Notes |
|---|---|---|---|
| F1 − X1 | +1.2 [−2.9, +5.4] | +2.0 [−3.0, +6.9] | No model's interval excludes zero |
| M1 − T1 | +0.0 [−4.2, +4.2] | −3.6 [−7.7, +0.7] | Kimi dice −5.8 [−12.1, −0.8] |
| F1 − M1 | +3.3 [−1.5, +8.4] | +0.6 [−5.4, +7.1] | |
| F1 − H (archival) | +3.6 [−1.0, +8.2] | −1.9 [−6.1, +2.3] | Places: DeepSeek +1.8 [−3.3, +6.9], Kimi +9.7 [−1.7, +21.4] |

What these show:
- Mentioning the intermediate step (M1) did not reproduce the F1 shift.
- The matched respond-now wording (X1) did nearly as well as F1. Whatever small benefit there is belongs to the two-step wording, not
  to the hypothetical framing.
- **The frozen improvement rule requires F1 > T1 and F1 > H.** In places, that holds for DeepSeek, Kimi and pooled, but with both
  intervals including zero, so these count as "suggestive or uncertain" improvements. GLM shows only a wording benefit over T1. In
  dice, there is no F1 benefit except a negligible one for Kimi.
- **The gap to repeatability is unchanged.** On paths with a same-cue partner, Redo − F1 is +28.6 (DeepSeek), +12.2 (GLM) and +28.5
  (Kimi) pp in places, and +46.8, +45.4 and +65.1 pp in dice. These are close to the Exp111 Hidden gaps (places +31.0, +11.6, +38.6).

## Intermediate-step intrusion (diagnostic; no claim about mechanism)

**A. Versus the actual archived step 3.** These use paths where step 3 ≠ step 4, the full denominator, endpoint weighting, and pooled
figures in pp.

| | Middle only | Target only | Neither |
|---|---:|---:|---:|
| Places T1 | 40.8 | 29.4 | 29.9 |
| Places F1 | 33.5 | 32.9 | 33.6 |
| Places H | 40.1 | 28.8 | 30.8 |
| Dice T1 | 17.1 | 22.1 | 60.7 |
| Dice F1 | 25.0 | 19.2 | 55.8 |

- **Places:** F1 picked the actual step 3 less often than T1 (pooled −7.2 [−13.7, −1.2]). Kimi accounts for most of this (−13.9),
  DeepSeek contributes −4.9 and GLM −2.9. Target matches rose by +3.5 [−1.8, +9.1].
- **Transitions T1 → F1 (DeepSeek, places):** 9.2% of these paths moved from middle to target and 4.5% from target to middle. For
  Kimi the shares were 12.1% and 4.0%. Most other answers kept their category.
- **Dice went the other way:** F1 matched step 3 more often (+7.9 [+2.9, +12.9], from GLM and Kimi), with no gain in target matches.
- M1 did not reduce middle matches in places (−2.7 [−8.3, +2.7]).

**B. Versus the model's own archived Exp111 Written answer.** This is a separately sampled response, not an observation of a hidden
computation. The figures are per context and unweighted.

- **Historical jointly valid places counts, reproduced exactly:** DeepSeek 91/157 and 37/157, GLM 100/157 and 30/157, Kimi 61/156 and
  35/156.
- **The fresh formats match the Written middle element less often:**

  | Places format | DeepSeek | GLM | Kimi |
  |---|---:|---:|---:|
  | T1 | 70/157 | 89/157 | 52/157 |
  | F1 | 66/157 | 81/157 | 31/157 |

- **Pooled change, F1 − T1:** Written step 3 −7.0 [−11.5, −2.8], Written step 4 +5.5 [+0.2, +11.3].
- **Against archived H:** F1 − H is −15.7 [−21.4, −9.9] on Written step 3. Even T1 − H is −8.7 [−13.9, −3.5], so part of that
  difference comes with the new wrapper or the later collection, not with F1 specifically.
- **Dice:** F1 − T1 on Written step 3 is −14.7 [−21.4, −7.8]. That is the opposite sign from the actual-step-3 measure in dice. The
  two references are different responses and need not agree.

**Reading.** In places, the small F1 accuracy gain comes with fewer middle-step matches, mostly for Kimi. This is a behavioural
association, consistent with less intrusion of the intervening step. It is not evidence of how the forecast is produced. Dice shows no
such pattern.

## Secondary: self-specific agreement

**A. Same-target own − peer forecaster** (identical paths; the peers are predicting themselves):
- Places, pooled: T1 +3.0, F1 +2.7; change F1 − T1 −0.3 [−4.0, +3.2].
- DeepSeek, places: −0.3 under T1, −0.6 under F1.
- Dice, pooled: F1 − T1 −3.0 [−7.6, +0.9].

**B. Outgoing own − other target agreement** (closest to the Exp108 exploratory measure; distributional, with at least one path each;
coverage 145–153 context × peer units per model in places):
- Places, pooled: F1 +3.3 [+0.9, +5.6], T1 +2.4; change F1 − T1 +0.8 [−3.0, +4.5].
- DeepSeek, places: negative under every format (F1 −3.3 [−8.8, +2.7]). GLM is positive (F1 +9.9 [+1.7, +17.4]).
- The "unique and different modes" sensitivity has few units (35–46 per model) and wide intervals: DeepSeek F1 −13.1, GLM +21.8.
- Dice: change F1 − T1 −4.3 [−9.6, −0.3].

Neither measure shows a DeepSeek-specific signature, and neither bears on privileged self-access. Distinct generative policies can
produce both.

## Limits

- The targets are archival samples drawn at temperature 1 and were reused as fixed references. Reference paths are not independent
  forecasts.
- The comparison with Exp111 Hidden is historical: different wording, collected in an earlier run the same day, and possible provider drift.
- The study design was chosen after seeing Exp108 and Exp111. This is a prospective test of new responses, not an independent
  discovery.
- 36 endpoint pairs per task limit precision: model-level F1 − T1 intervals are ±8–12 pp.

## Run record

| Item | Value |
|---|---|
| Calls | 3,084 fresh, 3,092 sent (8 retries after transport timeouts around block 12, about 10 minutes of stall). All finished `stop`. Providers: DeepSeek, Z.AI and Moonshot AI, 1,028 each |
| Reasoning tokens | 0 |
| Spend | $0.755 billed + $0.025 provisional (held at worst case) = $0.780 committed of $6. By model: DeepSeek $0.020, GLM $0.188, Kimi $0.547. The handoff estimate was ≈ $0.79 |
| Freeze | `3c07f63` (before any call). Exp111 inputs pinned at `95a4bd6` and hashed in `inputs_sha256.json` |
| Deviations | None from the frozen protocol |

Files: [tables](tables/tables.md) · [checks](tables/CHECKS.md) · [estimates CSV](../../track1_self_prediction/113_2026-12-29_hypothetical_wording/results/e113_estimates.csv) ·
[answers CSV](../../track1_self_prediction/113_2026-12-29_hypothetical_wording/results/e113_answers.csv) · [summary](../../track1_self_prediction/113_2026-12-29_hypothetical_wording/results/summary.json) · [protocol](../../track1_self_prediction/113_2026-12-29_hypothetical_wording/PROTOCOL.md) · [approvals](../../track1_self_prediction/113_2026-12-29_hypothetical_wording/APPROVALS.md) ·
[prompts](tables/prompts_frozen.md) · [dry run](../../track1_self_prediction/113_2026-12-29_hypothetical_wording/dryrun.txt) · raw requests and responses in `raw/`.
