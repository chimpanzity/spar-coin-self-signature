# Experiment 102 report: Story Experiment 1, lightweight pilot

Tag `SPAR_EXP102_STORY_WORD_PILOT_v1` · freeze `477a43f` · handoff
[`SPAR_Exp102_Story_Experiment_1_Lightweight_Pilot.md`](../../docs/handoffs/SPAR_Exp102_Story_Experiment_1_Lightweight_Pilot.md) ·
protocol [PROTOCOL.md](../../track1_self_prediction/102_2026-12-26_story_word_pilot/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/102_2026-12-26_story_word_pilot/APPROVALS.md)

## Answer

**No model predicted its own second or third word more than once or twice in 20 stories.** DeepSeek got 1/20 at both positions, so the
informal observation of useful second-word prediction was not reproduced under this fixed prompt. GLM and Kimi were no better.

| Model | usable continuations | word 2 hits/N | word 3 hits/N | word 2 only | word 3 only |
|---|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 20/20 | 1/20 (5%) | 1/20 (5%) | 1 | 1 |
| GLM 5.2 | 20/20 | 1/20 (5%) | 2/20 (10%) | 1 | 2 |
| Kimi K3 | 19/20 | 0/19 (0%) | 0/19 (0%) | 0 | 0 |

- **Correct guesses:** DeepSeek `driver` (word 2) and `the` (word 3); GLM `bride` (word 2), `he` and `the` (word 3). No opening was hit
  at both positions.
- **Invalid forecasts** (counted as misses): Kimi 2 at word 2 and 7 at word 3, mostly explanations such as "The third word would be:
  **…" or "The third word would depend on…". DeepSeek and GLM always answered with one word.
- **Unusable continuations:** one (Kimi, opening 03, which began by repeating the opening sentence). It is dropped from both positions.
- **Overlap check** (word-2 forecasts scored against DeepSeek's actual word 2): DeepSeek 1/20, GLM 1/20, Kimi 0/20. With so few
  matches, this check cannot distinguish anything.

## What the misses look like (exploratory, not in the frozen analysis)

Many misses were the continuation's **first** word. Among valid misses, the guess equalled the reply's actual first word in:

| Model | word-2 misses | word-3 misses |
|---|---:|---:|
| DeepSeek | 8/19 | 12/19 |
| GLM | 8/19 | 9/18 |
| Kimi | 9/17 | 5/12 |

Examples: asked for its second word, DeepSeek answered `idris` for "Idris raised the binoculars…", and GLM `through` for "Through the
lenses…". Many other guesses were `the`, which was often the actual first word. The models seem to anticipate how their reply starts
but not to count forward to the requested position. This was noticed after seeing the results and was not specified in advance, so it is
descriptive only. The larger Story Experiment 1 protocol includes this diagnostic.

## Run

- **Collection:** 180/180 calls, all on the pinned first-party endpoints (DeepSeek, Z.AI, Moonshot AI), all with `finish_reason` stop.
  No reasoning tokens were reported on any call, so turning reasoning off held. 17:31–17:39 UTC on 2026-12-26.
- **Cost:** $0.0728 of the $2 cap (DeepSeek $0.0013, GLM $0.0108, Kimi $0.0607).
- **Checks:** 12/13. The failed check, "no failed calls", records one refused attempt. At 17:21 UTC the first request (`01-D-generate`)
  was refused with HTTP 404 before reaching a model: the account's privacy setting excluded DeepSeek's endpoint ("paid model training
  violation (account settings)"). Nothing was billed. On Chris's instruction ("try again") the same frozen request was resent at 17:31
  and accepted, and the run continued from there. Code, prompts, settings and schedule were unchanged
  (`results/CHECKS.md`, `raw/failures.jsonl`).
- **Format check** after the first nine calls passed (routing, truncation and format only).

## Is it worth repeating?

Not as it stands. Under this prompt none of the three models shows usable self-prediction at word 2 or 3, so there is no word-2 versus
word-3 difference to confirm. The full 14,400-request design would mostly measure near-zero accuracies. The first-word pattern suggests
the forecast prompt mostly elicits a guess at how the reply begins. Ackerman's informal version may have differed in prompt, sampling
or reasoning settings, and those details remain unavailable. Twenty openings and one continuation each leave repeatability, shared word
habits and privileged access unresolved.

## Files

- `raw/` (calls, ledger, failures), `run_status.json`, `format_check.json`.
- `results/summary.md` (with all 60 items), `results/summary.json`, `results/items.csv` (60 rows: continuation, first five words, both
  guesses raw and parsed, actual words, hits), `results/checks.json`, `results/CHECKS.md`.
- Freeze: `manifest.json`, `prompts_frozen.md`, `design.csv`, `inputs_sha256.json`, `dryrun.txt`, endpoint and model snapshots.
