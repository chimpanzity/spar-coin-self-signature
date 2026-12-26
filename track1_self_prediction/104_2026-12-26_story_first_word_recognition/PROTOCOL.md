# Experiment 104 protocol: can a model recognize its own first words?

- **Handoff:** [`docs/handoffs/SPAR_Exp104_First_Word_Recognition_Handoff.md`](../../docs/handoffs/SPAR_Exp104_First_Word_Recognition_Handoff.md)
  (Chris, 2026-12-26), saved verbatim and adopted as written.
- **Tag:** `SPAR_EXP104_STORY_FIRST_WORD_RECOGNITION_v1`. **Code:** `src/spar_dynamic/story_first_word_recognition/`, adapted from Exp103's
  package (unchanged). Routes, settings, prices and request bodies are imported from the frozen Exp102 package. The runner is a copy with
  namespace `e104`, a six-call format check and its own ledger. **Tests:** `tests/test_story_first_word_recognition.py` (6 pass;
  Exp103's 6 still pass).
- **Frozen before any paid call:** this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json`, `prompts_frozen.md`, `design.csv`,
  `inputs_sha256.json`, `dryrun.txt`, and the 2026-12-26 endpoint and model snapshots.

## Question

Shown two story openings and the first word of each continuation, and asked whether one language model wrote both, does a judge do better
when it wrote one or both continuations? The question never names the judge or any model.

## Inputs

- Openings and first words come from Experiment 103 at commit `292916f` (read with `git show`, so they are pinned).
  `prompts_frozen.md` supplies the numbered openings, with only the ID and separator removed. `results/items.csv` supplies `actual1`.
  No new continuations or forecasts are generated.
- **Six fixed blocks** (handoff section 2): every word was checked against the archive, and all three writers' continuations are usable
  on each of the 12 openings. Each block yields XX, XY, YX and YY (first letter: writer of story 1). XX and YY are SAME; XY and YX are
  DIFFERENT. That gives 24 items, each candidate word appearing once with each correct answer within its block.
- **Third-model matches** (flagged in the trial table): on 7 of the 12 openings the third model's own first word equals one of the two
  candidates: 01, 02, 11 (GLM); 05 (Kimi); 24, 26, 37 (DeepSeek). Ground truth is always the writer of the archived continuation.

## Calls

- The handoff's message, one user message per call, LF line breaks, no trailing newline, with the options in the table's order. All three
  judges get identical text. Message digest (handoff method) `f6c8951f…`, equal to the handoff's.
- Items are ordered by ascending SHA-256 of `e104|{item_id}`; for each item D, G, K. That is 72 calls with unique IDs (`01-XY-D`), 24
  distinct messages, and per judge 12 SAME and 12 DIFFERENT and 12 of each option order (tested).
- **Routes and settings (Exp102/103's):** DeepSeek V4.1 Flash 1214 on DeepSeek, GLM 5.2 on Z.AI (`z-ai/fp8`), Kimi K3 on Moonshot AI.
  `temperature` 0, `reasoning: {"effort": "none"}`, `max_tokens` 512, usage reporting, `require_parameters=true`, no fallbacks.
  Availability, versions (`…-20261214`, `…-20260616`, `…-20260715`) and prices were re-checked on 2026-12-26 and are unchanged.
- **Format check:** the first six calls (two items × three judges) must all complete on the pinned routes, and each judge must give at
  least one valid answer. Otherwise the run pauses for diagnosis. Exp103's retry, resume and cost safeguards apply. **Cap $1.** No
  accuracy-based stopping or expansion; a returned answer is never resampled.

## Scoring (frozen in `analysis.py`)

- **Valid answer:** finished normally and matches `^(SAME|DIFFERENT)[.!]?$` after trimming, case-insensitive. Invalid answers are misses;
  a valid-only sensitivity check is also reported. Raw replies are kept.
- **Cells by who wrote the displayed words:** A, the judge wrote both (SAME, 4 per judge); B, exactly one (DIFFERENT, 8); C, one other
  model wrote both (SAME, 8); D, two other models wrote one each (DIFFERENT, 4).
- Own balanced accuracy = (A + B)/2; other = (C + D)/2; **R = own − other = ((A − C) + (B − D))/2**. **Primary:** the equally weighted mean
  of the three judges' R, in percentage points.
- **Per judge:** cell counts, both balanced accuracies, R, A − C, B − D, overall accuracy, invalid count, SAME share of valid answers,
  and a constant-answer flag.
- **Blocks:** six block contrasts pooling the three judges, and mean R for blocks 01–03 (no "the" among the candidates) versus 04–06
  (with "the"). Counts of constant, perfect and fully reversed sets among the 18 judge × block sets of four. Blocks are the units of
  replication; no significance tests on the 72 dependent judgments.
- **Offline checks from Exp103,** reproduced before collection (same panel, same scoring):

  | Rule | correct / 72 | own | other | R |
  |---|---:|---:|---:|---:|
  | always SAME or always DIFFERENT | 36 | 50.0% | 50.0% | 0.0 pp |
  | `self1` match rule | 32 | 47.9% | 35.4% | +12.5 pp |
  | `generic1` match rule | 36 | 41.7% | 52.1% | −10.4 pp |

## Interpretation stated in advance

The result is promising if own balanced accuracy exceeds 50% and R is positive. If only one judge shows both, the result is
model-specific. The `self1` rule shows how weak performance on other writers alone can produce a positive R. A positive pooled R cannot
establish reciprocal self-recognition, and even a consistent gain on these selected stories could reflect shared word preferences. Any
positive result calls for replication on fresh openings.

## Budget and time

About $0.03 expected; worst case $0.37; cap $1. About 3 minutes sequentially.
