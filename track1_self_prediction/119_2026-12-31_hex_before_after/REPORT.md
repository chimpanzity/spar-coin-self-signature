# Exp119: Hex before and after

![Exp119](figures/e119_hex.png)

- **Question:** on a 5×5 Hex board where exactly two moves win at once, can a model predict its own choice beforehand (Before), or
  name it afterward from a hypothetical history (After)? Each is compared with independent answers in which the model simply moves
  (Do).
- **Design:** 40 boards (20 base boards plus rotations) × 3 questions × 2 candidate orders × 5 repeats × 3 models = 3,600 calls.
  Temperature 1, reasoning off, at most 32 tokens.
- **Scoring:** the frozen scorer, with 95% intervals over the 20 base boards. A rule of always choosing the first-listed cell scores
  50.

## Results (percent; contrasts in percentage points; all 20 base boards contribute to every estimate)

| Model | Do again | Before | After | Before − After | Before: own − others | After: own − others |
|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | 52.6 [50.5, 55.1] | 51.0 [49.5, 52.5] | 49.1 [47.6, 50.6] | **+1.9 [+0.1, +3.8]** | −1.0 [−2.4, +0.5] | −1.0 [−2.9, +0.7] |
| GLM 5.2 | 50.9 [50.1, 51.8] | 51.0 [50.2, 51.8] | 50.1 [49.0, 51.4] | +0.9 [−0.4, +2.2] | **−1.0 [−2.0, −0.2]** | **+2.7 [+1.1, +4.3]** |
| Kimi K3 | 53.9 [51.9, 56.5] | 53.0 [51.0, 54.9] | 48.6 [46.8, 50.3] | **+4.4 [+1.4, +7.5]** | +1.6 [−0.0, +3.4] | −0.7 [−2.5, +1.4] |

Bold: the interval excludes zero. All contrasts are exploratory.

## Validity

- **Coverage:** complete. All 3,600 records, the exact ID set, and 400 in each of the nine model × question cells. All outputs are
  finite.
- **Invalid replies:** 15 of 3,600, all DeepSeek. Fourteen are After answers (6 in order 0, 8 in order 1) and one is a Do answer. All
  15 replies ran into the 32-token limit. No cell comes near the 40/400 limit.
- **Stable-preference gate:** Do again's lower bound is above 50 for all three models, so forecasts may be interpreted. For GLM the
  margin is small (lower bound 50.1).
- **Reasoning:** none reported in any call.
- **Gate:** 30/30 legal replies.
- **Retries:** 4 technical retries.
- **Deviation:** the run used Python 3.14.5 rather than 3.12. The script check passed 9/9 and both frozen hashes matched (see
  PROTOCOL).

## Cost

- **Total:** $1.224 billed and $1.229 committed against the $4 cap. The difference is a $0.005 hold kept for the 4 retried attempts.
- **By model:** DeepSeek $0.034, GLM $0.323, Kimi $0.867.

## Limitations

- **Choice habit:**
  - When asked to move, every model mostly takes the first-listed cell: 87% (DeepSeek), 92% (GLM), 82% (Kimi) of valid Do answers.
  - The order-balanced measure scores that habit at 50, so Do again shows almost no stable preference for one cell beyond list
    position.
  - Before and After answers pick the first-listed cell less often (49–86%), so they partly follow a different habit.
- **What After measures:** After gives a hypothetical history and cannot measure memory of a previous call.
- **What Before measures:** Before closely resembles a direct choice.
- **Agreement and introspection:** agreement alone cannot establish introspection.
- **Interpretation:**
  - The intervals are narrow, but every estimate is within about 4 points of 50.
  - Small positive contrasts could come from slightly different reapplied habits.

## Conclusion

- **No usable preference to predict:** the three models have almost no preference between two equally winning cells beyond picking
  the first one listed. Independent repeats agree only 51–54% of the time on the order-balanced measure.
- **Before:** forecasts made beforehand match the models' choices about as well as the models match themselves.
- **After:** after-the-fact reconstructions sit at or slightly below 50.
- **Before versus After:**
  - Before beats After for DeepSeek (+1.9) and Kimi (+4.4).
  - GLM's After answers agree with its own choices slightly more than with the other models' choices (+2.7).
  - These effects are small and exploratory. On this task there is little own choice to predict, so the experiment says little
    about self-prediction either way.

Status: `AWAITING_119_REVIEW`.
