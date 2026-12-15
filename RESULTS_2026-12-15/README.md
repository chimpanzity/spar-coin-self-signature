# Results, 2026-12-15

**Track 1, experiment 77 (pilot): Kimi vs. Fable, reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter).**

- **Stopped at the frozen qualification; no source bank, controls or forecasts.** The primary question was not tested.
- **Kimi K3.1 Pro** (`moonshotai/mxfp4`, temperature 0, reasoning off, max_tokens 16,384) gave 2 valid sources in 10. In the other 8 it wrote its deliberation into the reply, with draft FINAL lines (1,687 tokens on average; one reached 10,905). Its valid sources used "Kimi" (1 2 3) and "ChatGPT" (C H A → 4 5 6, the same as Fable's prefix), so there is no modal prefix. Its diagnostics were clean: "Kimi" → 1 2 3, 3/3.
- **Fable 5.2 qualified:** "Claude" → 4 5 6 on 10/10 sources and 3/3 diagnostics.
- **Checks:** 6/6. No deviations.

Cost: $0.33 (ceiling $5). Six maximum-reasoning probe calls from 2026-12-14 ($0.53, for the plan this handoff replaced) are kept in the experiment folder and are not counted.

| What | Where |
|---|---|
| Report | [exp77/REPORT.md](exp77/REPORT.md) |
| Tables | [exp77/tables/](exp77/tables/): `qualification.json`, `summary.json`, `sources.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/77_2026-12-15_kimi_fable_reciprocal_inclusion/](../track1_self_prediction/77_2026-12-15_kimi_fable_reciprocal_inclusion/) |
