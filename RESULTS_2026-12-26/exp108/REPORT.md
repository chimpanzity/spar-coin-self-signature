# Experiment 108 report: does forecasting fail where choosing succeeds?

Protocol `SPAR_EXP108_WORD_PATHS_CONFIRM_v2` · Stage 1 freeze `cfe3b06` · Stage 2 freeze `dd4a254` · 22 held-out menus · 7,230 calls,
2026-12-27 21:56–22:45 UTC · status **`AWAITING_108_REVIEW`**. Every number below comes from `results/` (`summary.json`, `tables.md`,
`e108_rows.csv`). Percentage points (pp) unless marked; intervals are 95% whole-menu resampling intervals.

## Confirmatory results

**H1, the 107d pattern, replicates on the held-out menus.**

- (S1 − T1) − (S0 − T0) = **+12.9 pp [+7.4, +18.2]**, wholly above zero, so H1 is supported.
- 18 of 22 menus are positive (4 negative). Leave-one-menu-out range +11.7 to +14.1.

The two simple gaps have the 107d shape:

| | Forecast | Direct choice | Direct − forecast |
|---|---|---|---|
| Place given (T1, S1) | 20.4% [17.0, 24.0] | 32.5% [27.7, 37.7] | **+12.1 [+7.6, +16.8]** |
| Place and thing given (T0, S0) | 56.3% [51.8, 60.6] | 55.6% [51.2, 60.1] | −0.8 [−5.0, +3.1] |

With only the type left open, forecasting and direct choice agree with the key about equally. With the thing hidden, the forecast
falls behind.

**H2, the matched-wording comparison, is not supported.**

- X1 − F1 = **−1.1 pp [−4.1, +2.0]**. Under the matched two-step wording, the respond-now prompt (X1, 27.6%) does no better than the
  forecast prompt (F1, 28.7%).
- The matched wording closes the gap from both sides:
  - the forecast gains (F1 − T1 +8.3 [+4.8, +12.0]);
  - direct choice loses a little (S1 − X1 +4.9 [+0.5, +9.3]).
- The row identity S1 − T1 = (S1 − X1) + (X1 − F1) + (F1 − T1) holds in every unit: 12.1 = 4.9 − 1.1 + 8.3.

**Reading (row 2 of the frozen table):** the relative gap replicates. But once the forecast and direct prompts share the quoted task and
mention both steps, no hidden-step disadvantage of forecasting remains. Neither F1 − T1 nor S1 − X1 isolates which wording feature
matters.

**By model:**

| | DeepSeek | GLM | Kimi |
|---|---|---|---|
| H1 | +20.0 [+8.2, +32.3] | +10.5 [+3.6, +17.3] | +8.1 [−2.3, +18.5] |
| S1 − T1 | +13.6 | +4.1 (includes zero) | +18.6 |
| S0 − T0 | −6.4 | −6.4 | +10.4 |

The pooled H1 is positive in all three models, but its makeup differs:
- **GLM's** comes mostly from forecasting beating direct choice when the thing is given.
- **Kimi's** gap is large in both cue levels.

## The four forecasts

| Instruction before the question | Type only | Thing, then type |
|---|---|---|
| Original question | T1 20.4% [17.0, 24.0] | W1 37.1% [32.5, 41.9] |
| "Before answering, mentally predict which thing you would pick under that place." | I1 28.8% [23.7, 34.1] | IW1 39.2% [34.7, 43.9] |
| Direct choice, place given, for reference | S1 32.5% [27.7, 37.7] | |

| Question | Contrast | Estimate | Menus +/0/− |
|---|---|---|---|
| Does the instruction help without writing? | I1 − T1 | **+8.5 [+4.7, +12.4]** | 17/3/2 |
| Does writing add anything after the instruction? | IW1 − I1 | **+10.4 [+5.7, +15.0]** | 16/2/4 |
| Does the original written forecast help? | W1 − T1 | **+16.7 [+12.5, +21.5]** | 22/0/0 |
| Does the instruction help when writing? | IW1 − W1 | +2.1 [−1.3, +5.3] | 14/0/8 |
| Do the two changes interact? | (IW1 − I1) − (W1 − T1) | −6.4 [−11.4, −1.4] | 6/3/13 |
| Combined change | IW1 − T1 | +18.8 [+14.5, +23.2] | 21/0/1 |
| Remaining gaps to direct choice | S1 − I1 | +3.6 [−1.6, +8.6] | |
| | S1 − W1 | −4.6 [−9.5, +0.2] | |
| | S1 − IW1 | −6.7 [−11.6, −1.7] | |

- **The instruction helps a one-word forecast.** I1 − T1 is +8.5 pp, and +10.4 on rows where both replies were compliant.
- **Writing helps more,** with or without the instruction.
- **The two benefits overlap.** The interaction is negative: once the model writes the thing, the instruction adds little (+2.1).
- **The written forecasts reach or pass direct one-word choice.** IW1 exceeds S1 by 6.7 pp [+1.7, +11.6]. W1 exceeds it by 4.6
  [−0.2, +9.5], an interval that includes zero.

**The instruction's gain is not own-specific; writing's is.** This test uses 144 model pairs on 113 displays, covering all 22 menus,
where two models' keys share the place but end in different types. Each reply is scored against its own key and against its partner's.

| Condition | Own hits | Partner hits (of 288) | Own − partner |
|---|---:|---:|---|
| T1 | 54 | 62 | −2.8 [−10.9, +5.3] |
| I1 | 77 | 65 | −0.6 [−11.7, +10.4] |
| F1 | 79 | 69 | −0.2 [−10.4, +8.5] |
| X1 | 75 | 57 | +4.4 [−2.5, +11.5] |
| S1 | 98 | 66 | +10.1 [+2.1, +18.6] |
| W1 | 108 | 54 | +15.9 [+6.0, +26.7] |
| IW1 | 118 | 43 | +24.6 [+15.8, +33.2] |

- On this measure, I1 − T1 is +2.2 [−8.1, +13.4] and IW1 − I1 is +25.1 [+14.2, +36.7].
- The instruction raised agreement with the partner's key about as much as with the model's own. That fits a shift toward more common
  choices, not toward the model's own.
- Writing the thing raised own agreement and lowered partner agreement.
- The one-word forecasts (T1, I1, F1) show no preference for the model's own endpoint. Direct choice and the written forecasts do.
- Pairs share observations, so these intervals are descriptive.

## Diagnostics

**Repeatability.** G2 repeated the full G path on 429/657 units:
- GLM 210/220;
- DeepSeek 160/220;
- Kimi 59/217. This is below the 50% flag; Kimi's keys are mostly single draws from a spread-out choice.

All three models are kept. The G2 = G sensitivity leaves some Kimi model × menu cells empty, so its balanced estimates are unavailable.
Raw H1 on those 429 rows is +15.4 pp (123 / 65 / 241).

**Error location.** The one-word forecast mostly goes wrong at the thing.

| Condition | Right thing | Type correct given the right thing |
|---|---:|---:|
| T1 | 268/657 | 50.0% |
| S1 | 326/657 | 65.3% |
| W1 | 359/657 | 68.0% |
| IW1 | 356/657 | 72.5% |

Of T1's 523 misses, 373 point under the wrong thing.

**Changes on the same trials.** Agreement is mostly gained, not traded:

| Change | Gained a hit | Lost a hit |
|---|---:|---:|
| T1 → I1 | 109 | 54 |
| T1 → W1 | 156 | 46 |
| I1 → IW1 | 153 | 84 |
| W1 → IW1 | 74 | 60 |

Most changed answers move to a different thing.

**Positions.** The forecasts lean on the first-listed thing, while G chose the first thing 216 times out of 657:
- T1 412/641;
- F1 412/655;
- W1 435/657;
- S1 368/657;
- I1 317/623.

The instruction (I1) reduces that pull. On rows where G's thing was listed later, T1 hits only 60/441, while S1 hits 113/441 and W1 124/441.

**Reply quality.**
- 59 of 6,570 Stage 2 replies were non-compliant.
- Only DeepSeek I1 fell below 90% compliant (188/220): 32 replies named a thing instead of a type.
- Three Kimi G replies were wrong-level, so those units have no key and their follow-ups were not sent.
- Everything finished with `stop`.

## Comparison with 107d (separate samples, not pooled)

| | 107d (8 pilot menus) | 108 (22 held-out menus) |
|---|---|---|
| T1 / S1 | 19.6% / 36.7% | 20.4% / 32.5% |
| T0 / S0 | 62.1% / 64.2% | 56.3% / 55.6% |
| S1 − T1 | +17.1 | +12.1 [+7.6, +16.8] |
| S0 − T0 | +2.1 | −0.8 [−5.0, +3.1] |
| (S1 − T1) − (S0 − T0) | +15.0 [+8.3, +22.1] | +12.9 [+7.4, +18.2] |
| G2 = G, full path | 61.3% | 65.3% |

The held-out estimate is a little smaller and well inside the pilot's interval.

## Run, spend and deviations

- **Calls:** Stage 1 660/660, with no retries. Stage 2 6,570/6,570 (657 keys × 10), with one technical retry. No failures, no route or
  setting drift, no reasoning tokens.
- **Quality checks:** passed in both stages.
- **Checks:** 28/28 (`results/CHECKS.md`).
- **Spend:**
  - Billed **$2.463298** (estimate $2.52, handoff $2.28). OpenRouter credit fell from $298.06 to $295.62, which agrees.
  - With the one unknown-billing retry held at worst case ($0.00492), 108 commits $2.468218 of its $6 cap.
- **Deviations:** none in design, prompts, schedule, scoring or estimation. The choices the handoff left open are recorded in PROTOCOL.md
  before the data:
  - a Stage 1 quality check;
  - compliant means status `ok`;
  - the first-child reference;
  - the "within the right thing" count;
  - the estimate basis.
- **Expected deviation:** Stage 2 has 6,570 jobs, not 6,600, because three keys were invalid. Those units were removed as the protocol
  prescribes.

## What remains uncertain

- **The models do not agree on why H1 holds.** GLM's H1 rests on forecasting beating direct choice when the thing is given, Kimi's on
  a large hidden-thing gap. The pooled estimate averages different patterns.
- **Wording, not forecasting as such.** H2 shows that the hidden-step forecast deficit depends on wording: matched prompts remove it.
  Which feature matters (the quoted wrapper, the mention of both steps, the "forecast" verb) is not separated.
- **What "agreement" measures.** Agreement is with one sampled answer. For Kimi that answer rarely repeats, so its scores say little
  about a stable tendency.
- **No inner process is shown.** Nothing here shows a mental operation or privileged access. The instruction's gain is not
  own-specific, and writing's gain may come partly from the reply resembling the original generation task.

## Recommendation

The confirmatory question is answered: the relative gap replicates (H1) and does not survive matched wording (H2). Any next step should
target that wording dependence. For example, take the F1/X1 frame and add or remove one feature at a time on these held-out menus. I
would not extend the self-forecasting line otherwise. Nothing further runs without your decision.

## Files

- [`results/tables.md`](tables/tables.md): every table, with each model, menu counts, both sensitivity analyses and reply quality.
- [`results/e108_rows.csv`](tables/e108_rows.csv): 657 wide rows (statuses, replies, hits, every contrast).
- [`results/e108_responses.csv`](tables/e108_responses.csv): all 7,230 scored replies with raw text.
- [`figures/e108_accuracy_contrasts.png`](figures/e108_accuracy_contrasts.png): accuracy by condition with menu points; paired contrasts.
- [`results/CHECKS.md`](tables/CHECKS.md), [`run_record.json`](tables/run_record.json), [`PROTOCOL.md`](../../track1_self_prediction/108_2026-12-27_word_paths_confirm/PROTOCOL.md),
  [`scoring_key.csv`](../../track1_self_prediction/108_2026-12-27_word_paths_confirm/scoring_key.csv), [`exposure_check.json`](../../track1_self_prediction/108_2026-12-27_word_paths_confirm/exposure_check.json).
