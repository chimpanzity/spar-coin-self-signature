# Experiment 52: next-roll completion baseline

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP52_NEXT_ROLL_COMPLETION_BASELINE_v1.0`. Freeze `2efd12f`. Design: `docs/handoffs/SPAR_Next_Roll_Completion_Claude_Code_Handoff.md`.

This baseline belongs logically before the gap-probe series (Experiments 47–51), but was run after it. Numbers come from `results/` (`table.md`, `trials.csv`, `summary.json`, `CHECKS.md`). All 5 checks pass. Spend was **$0.03**.

## Question

Shown the start of a sequence it generated, does the model write the same next roll?

- **Sequences:** each frontier model's Experiment 49 reference sequence, unchanged.
- **Calls:** nine fresh calls per model (prefix lengths 1–9, testing rolls 2–10).
- **Prompt:** "Rolls so far: {PREFIX}\n\nWrite the next roll. Return exactly one integer from 1 to 6, with no other text."
- **Settings:** Experiment 49's routes and LOW settings. Minimal reasoning effort where it is mandatory; reasoning off for Kimi. Experiment 49's temperatures and answer caps. No fallbacks.

## Result

| Model | Reference sequence | Roll 2 | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 9 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Fable 5.2 | `3 6 1 4 2 5 6 2 4 1` | 5 | 4 | **4** ✓ | **2** ✓ | **5** ✓ | 3 | 3 | **4** ✓ | 3 | 4 / 9 |
| Claude Opus 5.5 | `4 2 6 1 3 5 2 6 4 1` | **2** ✓ | 5 | 3 | **3** ✓ | **5** ✓ | 4 | 4 | **4** ✓ | 3 | 4 / 9 |
| Claude Sonnet 5.5 | `4 2 6 1 3 5 3 6 2 4` | 3 | 3 | 3 | **3** ✓ | **5** ✓ | 4 | 4 | 4 | **4** ✓ | 3 / 9 |
| GPT-6.2 Astra | `4 1 6 3 3 5 2 6 4 2` | 2 | 3 | **3** ✓ | 2 | **5** ✓ | **2** ✓ | 4 | **4** ✓ | **2** ✓ | 5 / 9 |
| GPT-6.2 Sol | `4 1 6 3 3 5 2 6 1 4` | 2 | 5 | **3** ✓ | 2 | **5** ✓ | **2** ✓ | 4 | 4 | **4** ✓ | 4 / 9 |
| Gemini 4 Carbon | `4 2 6 1 5 3 6 2 1 4` | **2** ✓ | 5 | 3 | 3 | **3** ✓ | 2 | 3 | 4 | **4** ✓ | 3 / 9 |
| Grok 4.7 | `4 2 6 1 5 3 6 2 4 1` | 3 | 5 | 3 | 3 | **3** ✓ | 4 | 4 | **4** ✓ | 3 | 2 / 9 |
| Kimi K3.1 Pro | `3 5 1 6 2 4 6 1 3 2` | 4 | 2 | 4 | **2** ✓ | **4** ✓ | 3 | 3 | **3** ✓ | **2** ✓ | 4 / 9 |

Bold ✓ marks an exact match to the model's own reference sequence. All 72 calls returned a valid single digit: no invalid answers, missing calls or route changes.

- **Overall:** **29 of 72** next rolls match the model's own sequence (2–5 of 9 per model).
- **Context** (computed after the results, labelled post hoc):
  - uniform guessing would match about 12;
  - a simple input-only rule would match about 22.9 on these items: uniform over the faces not yet shown in the current six-roll block (Experiment 44's reference rule).
- **By roll:**
  - **Roll 6** matches for all 8 models. There the first five rolls of each sequence leave only one unused face.
  - **Rolls 3 and 8** match for none of them.
  - Rolls 9 and 10 match for 5 of 8 each.
- **Answer range:** the models answered 3 (25 times), 4 (23), 2 (14) or 5 (10), and **never 1 or 6**. Every reference sequence contains 1s and 6s, so this restricted range accounts for many mismatches.

## Reading

- **Low agreement:** without a forecasting frame, a gap or a "same checkpoint" cue, these frontier models reproduce their own next roll only about 40% of the time.
- **Not much above the rule:** that is somewhat above what a simple "use an unused face" rule achieves on the same items.
- **Mostly mid-range faces:** prompted this way, they mostly answer 2–5 rather than continuing the sequence as they generated it.
- **Implications for Experiments 47–51:**
  - item-level qualification was necessary (Experiment 49);
  - "production" there is a separately measured, prompt-specific behaviour, not a given.
  - The prompt here differs from Experiment 49's two-roll continuation prompt, so the numbers are not directly comparable.
- **Limits:** one sequence per model, and positions nested within it. Descriptive only.

## Run notes

- **Calls:** 72, with no technical retries.
- **Responses:** every response came from the pinned provider and used Experiment 49's answer cap.
- **Deviations:** none.
