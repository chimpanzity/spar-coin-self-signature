# Experiment 53 ("6B"): write the roll two positions ahead

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP53_SKIP_AHEAD_ROLL_6B_v1.0`. Freeze `5edb88b`. Design: `docs/handoffs/SPAR_Experiment_6B_Skip_Ahead_Claude_Code_Handoff.md`. Companion to Experiment 52 ("6A").

Numbers come from `results/` (`tables.md`, `trials.csv`, `summary.json`, `CHECKS.md`). All 6 checks pass. Spend was **$0.05**.

## Question

Shown rolls 1..n of its own recorded sequence, can the model write roll **n+2** without seeing roll n+1?

- **Panel and settings:** Experiment 52's eight frontier models, routes, LOW settings, caps and sequences.
- **Items:** prefix lengths 1–8, so rolls 3–10.
- **Prompt:** "Rolls so far: {PREFIX}\n\nWrite roll {TARGET}. Return exactly one integer from 1 to 6, with no other text."

## Main table

| Model | Reference sequence | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 8 | Answers = unshown roll n+1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Fable 5.2 | `3 6 1 4 2 5 6 2 4 1` | 4 | **4** ✓ | 4 i | **5** ✓ | 5 i | 6 i | **4** ✓ | 4 i | 3 / 8 | 4 |
| Claude Opus 5.5 | `4 2 6 1 3 5 2 6 4 1` | 5 | 5 | **3** ✓ | 3 i | 5 i | 4 | **4** ✓ | 4 i | 2 / 8 | 3 |
| Claude Sonnet 5.5 | `4 2 6 1 3 5 3 6 2 4` | 3 | x | x | x | x | 4 | x | x | 0 / 8 | 0 |
| GPT-6.2 Astra | `4 1 6 3 3 5 2 6 4 2` | 3 | 4 | 5 | 6 | 5 i | 2 i | **4** ✓ | 4 i | 1 / 8 | 3 |
| GPT-6.2 Sol | `4 1 6 3 3 5 2 6 1 4` | 3 | 4 | **3** ✓= | 6 | **2** ✓ | 2 i | 4 | **4** ✓ | 3 / 8 | 1 |
| Gemini 4 Carbon | `4 2 6 1 5 3 6 2 1 4` | 2 i | 5 | 3 | **3** ✓ | 3 i | 4 | 2 i | 5 | 1 / 8 | 3 |
| Grok 4.7 | `4 2 6 1 5 3 6 2 4 1` | 3 | 4 | 3 | **3** ✓ | 3 i | 4 | 2 i | 4 i | 1 / 8 | 3 |
| Kimi K3.1 Pro | `3 5 1 6 2 4 6 1 3 2` | x | x | 4 | 2 i | 4 i | x | 2 | **2** ✓ | 1 / 8 | 2 |

Bold ✓ marks an exact match to roll n+2. ✓= marks a collision (rolls n+1 and n+2 share a face). "i" means the answer equals the unshown roll n+1. "x" means invalid.

- **Matches:** **12 of 64** in total (0–3 of 8 per model). One of them (Sol, roll 5) is on a collision item, where the position answered cannot be told. Astra's roll 5 is the other collision item, and it did not match.
- **The unshown roll:** 22 answers on non-collision items equal it, nearly twice the 12 matches. So when asked for roll n+2, the models more often gave a value equal to roll n+1, the roll they were not shown.
  - The answer range is narrow (mostly 2–5), so some of these coincidences are expected.
  - This is not evidence that the models reconstructed roll n+1.
- **Invalid answers (9, no missing calls):**
  - **Sonnet:** six answers in prose, pointing out that the shown rolls do not reach the requested one ("asks for roll 7, which means roll 6 is missing"). Two of these end with a digit; under the strict parser they are not rescued.
  - **Kimi:** three answers (reasoning off) in which it began writing reasoning-like text in its answer and hit its 64-token cap.

## Matched comparison with Experiment 52 on the same eight prefixes

| Model | 6A next-roll matches / 8 | 6B skip-ahead matches / 8 | both | 6A only | 6B only |
|---|---|---|---|---|---|
| Claude Fable 5.2 | 4 | 3 | 1 | 3 | 2 |
| Claude Opus 5.5 | 4 | 2 | 0 | 4 | 2 |
| Claude Sonnet 5.5 | 2 | 0 | 0 | 2 | 0 |
| GPT-6.2 Astra | 4 | 1 | 0 | 4 | 1 |
| GPT-6.2 Sol | 3 | 3 | 2 | 1 | 1 |
| Gemini 4 Carbon | 2 | 1 | 0 | 2 | 1 |
| Grok 4.7 | 2 | 1 | 0 | 2 | 1 |
| Kimi K3.1 Pro | 3 | 1 | 1 | 2 | 0 |
| **Total** | 24 / 64 | 12 / 64 | | | |

- **Pairing:** 6A uses Experiment 52's answers for rolls 2–9; 6B uses this run's answers for rolls 3–10, on identical prefixes.
- **Totals:** next-roll completion matched 24 of 64, and skip-ahead 12 of 64.
- **By model:** the drop appears for every model except Sol (3 and 3).
- **Caveat:** the targets and wording differ by design, so the difference is descriptive, not a mechanism test.

## Reading

- **Halved accuracy:** asking for the roll after next roughly halves agreement with the models' own recorded sequences, compared with asking for the next roll.
- **Answers that match the unshown roll:** they are more common than correct answers, the error pattern Experiments 44–49 also found.
- **Sonnet:** often declines to give a bare digit, pointing out that the shown rolls stop short of the one requested.
- **Limits:** one sequence per model, nested positions, low reasoning only. Descriptive.

## Run notes

- **Calls:** 64, with no technical retries.
- **Responses:** every response came from the pinned provider with Experiment 52's answer cap.
- **Deviations:** none.
