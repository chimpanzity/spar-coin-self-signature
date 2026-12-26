# Experiment 105 report: does showing word one help a model forecast word two?

Tag `SPAR_EXP105_STORY_HIDDEN_WORD_v1` · freeze `5e8fbe5` · handoff
[`SPAR_Exp105_106_Handoff_Revised.md`](../../docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md) · protocol [PROTOCOL.md](../../track1_self_prediction/105_2026-12-26_story_hidden_word/PROTOCOL.md) ·
approvals [APPROVALS.md](../../track1_self_prediction/105_2026-12-26_story_hidden_word/APPROVALS.md)

## Answer

**Rescue: both lower bounds exceed zero.** Across 117 items on 40 openings, each model forecast the second word of its own archived
continuation. Showing the model its own first word raised accuracy from 4.2% (`blank`) to 34.2% (`shown`).

- **shown − blank (primary):** **+30.0 pp [+20.8, +39.2]**.
- **shown − hidden (the archived Exp103 `self2`):** **+30.0 pp [+20.0, +40.0]**.
- The blank prompt did no better than the archived hidden-word answers: blank − hidden 0.0 pp [−5.0, +4.2].
- **Cost:** $0.135 of a $1 cap.

| Condition | hits / n | opening-weighted rate |
|---|---:|---:|
| shown | 40/117 | 34.2% |
| blank | 5/117 | 4.2% |
| hidden (archived, no new call) | 5/117 | 4.2% |
| regenerate (word 2 of a fresh continuation) | 83/117 | 71.2% |

- **Secondary 1: items where the archived `self1` named word one correctly.** The same result holds on these 76 items on 37 openings:
  shown − blank +33.3 pp [+21.6, +45.5] and shown − hidden +34.2 pp [+22.5, +46.8]. A model that already knew its first word still
  could not use it unless the word was written into the prompt (blank 3.6%, hidden 2.7%). The 41 complementary items look the same
  (+34.0 pp).
- **Secondary 2: writer pairs with the same first word but different second words.** There were 49 such pairs on 27 openings. With the
  first word shown, a guess matched the forecaster's own second word more often than the peer's: +11.4 pp [−1.2, +24.1], own 25.9% and
  peer 14.5%. On the 46 pairs where both guesses were valid, the gap is +13.8 pp [+1.6, +26.6]. Both judges were right in only 3 pairs,
  and 59% of guesses matched neither target.

| Model | items | shown | blank | hidden | regenerate (word 2) | blank answers repeating word 1 |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 37 | 15 | 1 | 2 | 31 | 24 |
| GLM 5.2 | 40 | 16 | 2 | 2 | 40 | 23 |
| Kimi K3 | 40 | 9 | 2 | 1 | 12 | 11 |

- **Blank answers often repeat word one.** Without the first word, about half of all blank answers named the model's own first word
  rather than the second: 58 of 117 items, and 24 of DeepSeek's 37. Under `shown`, none did.
- **Regeneration was not fully repeatable at temperature 0.** GLM reproduced word two on all 40 items and DeepSeek on 31 of 37. Kimi
  reproduced it on only 12 of 40, so Kimi's targets are less stable than the others'.

## Run

- 351/351 calls ran on the pinned first-party endpoints. There were no failed calls, no stops and no reasoning tokens. The format check
  on the first nine calls passed. Collection finished at 19:31 UTC on 2026-12-26.
- **Checks 14/15.** The one failure is "every forecast finish_reason is stop": two Kimi forecasts ran to the 512-token limit.
  - `20-K-blank` began explaining the task.
  - `34-K-shown` emitted raw thinking-tool markup (`<|open|>call tool="think"…`) as content, with no reasoning tokens reported.

  Both are scored as invalid, which the frozen rule treats as misses. They are among Kimi's 4 shown and 10 blank invalid answers. This
  reflects model behaviour, not a collection fault. The other 14 checks pass: schedule digest `555df319…`, order, bodies, settings,
  routes, billing, completeness, cap, no reasoning tokens, and identical shown prompts within pairs.
- **Cost:** $0.1352 billed (DeepSeek $0.0026, GLM $0.0241, Kimi $0.1084), nothing provisional. Cap $1.

## Interpretation

- **Why word two fails.** In Exp102–103 the models rarely forecast their own second word. This run shows that the failure largely
  depends on the first word. Once that word is in the prompt, second-word accuracy rises about eightfold, to roughly a third.
- **Knowing word one is not enough.** Items where the model had already named its first word correctly gained just as much. Knowing
  the first word in a separate question does not carry over to forecasting the next one.
- **Generation still beats forecasting.** A fresh continuation produced the same second word 71% of the time, against 34% for the best
  forecast.
- **Same first word, different second words.** The own-versus-peer advantage in these pairs is suggestive (+11 to +14 pp), but its
  interval for all pairs includes zero.
- **Limits.**
  - Only one archive was used, and openings are the resampling unit.
  - Kimi's continuations are not stable at temperature 0.
  - Experiment 106 follows on the same day under the handoff's conditional approval.

## Files

- `raw/` (calls, ledger), `run_status.json`, `format_check.json`.
- `results/`:
  - `items.csv`, `contrasts.csv`, `pairs.csv`, `loo_baseline.csv`;
  - the two rosters (`roster_self1_correct.csv`, `roster_same_first_word_pairs.csv`);
  - `summary.json`, `tables.md`, `checks.json`, `CHECKS.md`.
- Freeze: `manifest.json`, `prompts_frozen.md`, `design.csv`, `inputs_sha256.json`, `dryrun.txt`, endpoint and model snapshots.
