# Results, 2026-12-16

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
