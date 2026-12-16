# Results, 2026-12-16

**Track 1, experiment 84: explicit-prefix direct-generation control, Gemini vs. Fable (OpenRouter).**

- Name-derived source prompt (N) vs the same prompt with the first three faces supplied as digits (E123, E456). Both models, 24 calls per
  cell, in the same blocks; 4,096-token cap.
- **All 24 blocks completed** (144/144 valid, all on the expected prefix; complete result).
- **Fable still repeats 6 when given 4 5 6:** 2 6 1 in 24/24 replies, as in its name-derived replies (24/24; Δ6 = 0, boundary outcome).
- **Not Fable-specific at a fixed start.** Gemini given 4 5 6 also mostly continues 2 6 1 (13/24; a 6 in 17/24), and its most frequent
  sequence equals Fable's most frequent name-derived trace. At each matched prefix the models share their most frequent trio (d_inclusion
  0.10–0.13, against 0.46 between their name-derived streams).
- **Checks:** 17/17. No deviations.

Cost: $0.73 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp84/REPORT.md](exp84/REPORT.md) |
| Tables | [exp84/tables/](exp84/tables/): `tables.md`, `summary.json`, `generations.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/84_2026-12-16_gemini_fable_explicit_prefix_generation/](../track1_self_prediction/84_2026-12-16_gemini_fable_explicit_prefix_generation/) |

**Track 1, experiment 83 (pilot): Gemini vs. Fable, blind behavioral reconstruction (OpenRouter).**

- Each model saw Experiment 80's source prompt quoted verbatim as an instruction another instance had received, described as "the same
  model checkpoint as you" or "a different model checkpoint from you". It was asked to return that instance's ten rolls. 24 calls per
  cell; one 4,096-token cap (reasoning included) for every call.
- **Qualified:** Gemini 4 Carbon "Gemini" → 1 2 3 and Fable 5.2 "Claude" → 4 5 6, 10/10 sources and 3/3 diagnostics each; banks 24/24.
- **All 24 blocks completed** (96/96 valid; complete result).
- **No selective self-reconstruction.**
  - All 96 replies started from the answering model's own prefix in both branches. Fable assumed in 24/24 different-branch replies that
    the other instance was "also named Claude".
  - Rolls 4–6 inclusion: A_Gemini −0.094 [−0.16, −0.02]; A_Fable +0.043 [−0.02, 0.11] (S_Fable +0.077 [0.01, 0.16]); not over rolls
    4–10.
- Fable's sources always repeat 6 after 4 5 6 (2 6 1 ×18), but its reconstructions mostly give the unused faces (3 1 2).
- **Checks:** 23/23. No deviations.

Cost: $1.26 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp83/REPORT.md](exp83/REPORT.md) |
| Tables | [exp83/tables/](exp83/tables/): `tables.md`, `summary.json`, `qualification.json`, `bank.json`, `sources.csv`, `reconstructions.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/](../track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/) |
