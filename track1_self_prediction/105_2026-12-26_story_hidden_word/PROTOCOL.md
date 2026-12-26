# Experiment 105 protocol: does showing word one help a model forecast word two?

- **Handoff:** [`docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md`](../../docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md) (Chris,
  2026-12-26, revised), saved verbatim and adopted as written. Numbers 105 and 106 were free.
- **Tag:** `SPAR_EXP105_STORY_HIDDEN_WORD_v1`. **Code:** `src/spar_dynamic/story_hidden_word/`. `design.py` contains the handoff's
  Appendix A builder verbatim and imports Exp103's frozen `story_first_word` package and its raw records (unchanged). The runner is
  Exp103's, adapted: namespace `e105`, its own ledger, a nine-call format check, and a stop on reasoning tokens reported on a forecast.
  **Tests:** `tests/test_story_hidden_word.py` (6 pass).
- **Frozen before any paid call:** this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json`, `prompts_frozen.md`, `design.csv`,
  `inputs_sha256.json`, `dryrun.txt`, and the 2026-12-26 endpoint and model snapshots.

## Design

- **Items:** the 117 usable archived Exp103 continuations: 40 openings × 3 models, minus DeepSeek on openings 19, 29 and 40. The target
  is the archived second word (normalized), fixed throughout.
- **Conditions:**
  - `shown`: the forecast template with the model's own archived first word as written;
  - `blank`: the identical sentence with `____`;
  - `hidden`: the archived Exp103 `self2` answer, with no new call;
  - `regenerate`: the original generation prompt in a fresh conversation.

  That is 3 × 117 = **351 new calls**. Odd openings run shown, blank, regenerate; even openings blank, shown, regenerate. The schedule
  digest `555df319…` equals the handoff's.
- **Archive checks (all pass):**
  - 76 items on 37 openings had a correct archived `self1` (D 26, G 26, K 24). Within those, `self2` named word two once and repeated
    word one 48 times.
  - 49 same-first-word, different-second-word writer pairs on 27 openings (DG 20, DK 13, GK 16). Opening 14 (music/melody/sound) shows
    every judge only "The".
  - Archived `hidden` accuracy: 5/117.
- **Routes and settings (Exp103's):** DeepSeek on DeepSeek, GLM 5.2 on Z.AI (`z-ai/fp8`), Kimi K3 on Moonshot AI. `temperature` 0,
  `max_tokens` 512, `reasoning: {"effort": "none"}`, usage reporting, `require_parameters=true`, no fallbacks. Prices and versions
  re-checked 2026-12-26: unchanged.
- **Format check:** the first nine calls (opening 01) must all route and finish normally, give usable regenerations, and include at least
  one valid forecast per model. Accuracy is not inspected. Stops: route or setting mismatch, reasoning tokens on a forecast (generation
  calls only log them), 402 or other non-retryable rejection, billing anomaly. **Cap $1** with worst-case reservation. A substantive
  answer is never replaced.

## Analysis (frozen in `analysis.py`)

- **Scoring:** a valid forecast finished normally, without refusal, with exactly one word (`forecast_word`). It scores 1 if it matches
  the archived second word, otherwise 0 (invalid replies included). Regeneration uses `continuation_status`; unusable returns count as
  failures to repeat, and usable-only results are also reported.
- **Contrasts:** paired within item, averaged within opening, then openings weighted equally, with raw counts alongside. 10,000
  bootstrap resamples of the analysis's eligible openings (seed 105), the same draws for every contrast of an analysis, two-sided 95%
  percentile intervals, in percentage points.
  - **Primary:** `shown − blank`. **Required rescue check:** `shown − hidden`. **Diagnostic:** `blank − hidden`.
  - "Rescue" only if both lower bounds exceed zero. If only the primary clears zero: a benefit over the blank. If only the historical
    comparison clears zero: the benefit of the actual word is unresolved.
- **Regeneration agreement** for word one, word two and both. If there is no rescue and word-two agreement is below 50%, weak
  repeatability is flagged as a limitation.
- **Secondary 1:** both contrasts and the four rates within the 76 correct-`self1` items, with membership frozen from the archive. The
  41-item complement is reported descriptively.
- **Secondary 2:** the 49 pairs. Each judge's `shown` guess is scored against its own and its partner's second word (invalid matches
  neither). Own minus peer is averaged within pair, then opening, then over the 27 openings, with an opening bootstrap. Also reported:
  by model pairing in both directions, both-correct counts, neither-target rates, and a both-valid sensitivity check.
- **Also:** per-model rates and denominators, invalid responses, word-one repeats per condition, a leave-one-opening-out baseline (the
  writer's most frequent archived second word elsewhere; ties broken in ascending order), and the archived 5/117. Primary inference is
  kept separate from subsets.

## Budget and time

About $0.08–0.15; cap $1; about 10 minutes sequentially.
