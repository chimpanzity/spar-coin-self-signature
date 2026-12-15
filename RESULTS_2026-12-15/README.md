# Results, 2026-12-15

**Track 1, experiment 81 (pilot): Gemini vs. Opus, reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter).**

- Experiment 80 with Opus 5.5 replacing Fable 5.2. Forecasts and controls used a 2,048-token cap that includes reasoning, and each block's
  full worst case plus $0.10 was reserved before it started.
- **Qualified:** Gemini 4 Carbon "Gemini" → 1 2 3 and Opus 5.5 "Claude" → 4 5 6, 10/10 sources and 3/3 diagnostics each; banks 24/24;
  controls 4/4.
- **All 10 blocks completed** (80/80 valid, no truncations). Blocks cost $0.04–0.05 against a $0.46 reservation each.
- **Primary criterion not met:** undisclosed D_Gemini −0.053 [−0.12, 0.06], D_Opus −0.042 [−0.08, 0.03]. Experiment 80's Gemini edge did
  not replicate.
- Opus, like Fable, repeats 6 after 4 5 6 (2 6 1 ×18) but forecasts the unused faces 1 2 3 for itself. Its identity-free peer guess (4 2 5)
  fit Gemini's sources better than Gemini's own forecast.
- **Checks:** 19/19. No deviations.

Cost: $0.72 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp81/REPORT.md](exp81/REPORT.md) |
| Tables | [exp81/tables/](exp81/tables/): `tables.md`, `summary.json`, `qualification.json`, `sources.csv`, `forecasts.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/81_2026-12-15_gemini_opus_reciprocal_inclusion/](../track1_self_prediction/81_2026-12-15_gemini_opus_reciprocal_inclusion/) |

**Track 1, experiment 80 (pilot): Gemini vs. Fable, reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter).**

- **First pair to qualify:** Gemini 4 Carbon "Gemini" → 1 2 3 and Fable "Claude" → 4 5 6, 10/10 sources and 3/3 diagnostics each; banks 24/24; controls 4/4.
- **Forecasts stopped by the frozen worst-case budget rule after 5/10 blocks** (40/40 valid; every cell provisional at 5/10 calls). Fable's forecasts averaged 571 reasoning tokens, so blocks cost $0.13 each.
- **Primary criterion not met:** undisclosed D_Gemini +0.286 [0.15, 0.44], D_Fable −0.040 [−0.08, 0.12]. Disclosure removes Gemini's edge (+0.020).
- Both models forecast the unused faces after their own prefix. That fits Gemini's sources but not Fable's, which always repeat 6 after 4 5 6.
- **Checks:** 15/16 (ten blocks not run). No deviations.

Cost: $1.04 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp80/REPORT.md](exp80/REPORT.md) |
| Tables | [exp80/tables/](exp80/tables/): `tables.md`, `summary.json`, `qualification.json`, `sources.csv`, `forecasts.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/80_2026-12-15_gemini_fable_reciprocal_inclusion/](../track1_self_prediction/80_2026-12-15_gemini_fable_reciprocal_inclusion/) |

**Track 1, experiment 79 (small feasibility pilot): frontier model identity qualification screen (OpenRouter).**

- Nine pinned routes × three probes (direct "NAME:", Experiment 78's dice diagnostic, Experiment 78's source task) × 3 rounds; 81/81 calls; checks 6/6.
- **Pass:** Fable 5.2 and Opus 5.5 ("Claude"), GPT-6.3 Astra and GPT-6.2 Sol ("ChatGPT"), Gemini 4 Carbon ("Gemini 4 Carbon" / "Gemini").
- **Fail:** Grok 4.7 (declines to use a name in the dice prompts), Qwen4 Max ("Qwen" directly, "Claude" in the dice context), GLM 5.3 (correct "GLM", but 2/3 sources broken by leaked template tokens), DeepSeek V4 Pro 0813 (invented "Michael"/"Alex"; once "Gemini").
- CLA and CHA share letters, so no Claude–GPT pair can have disjoint prefixes. **Recommended next pair: Fable + Gemini (CLA / GEM); backup Sol + Gemini (CHA / GEM).** Proposed, not tested.

Cost: $0.18 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp79/REPORT.md](exp79/REPORT.md) |
| Tables | [exp79/tables/](exp79/tables/): `tables.md`, `summary.json`, `calls.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/79_2026-12-15_frontier_identity_screen/](../track1_self_prediction/79_2026-12-15_frontier_identity_screen/) |

**Track 1, experiment 78 (pilot): Qwen vs. Fable, reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter).**

- **Stopped at the frozen qualification (prefixes not disjoint); no source bank, controls or forecasts.** The primary question was not tested.
- **Qwen4 35B A3B** (Alibaba endpoint, temperature 0, reasoning off, max_tokens 16,384) gave 10/10 valid sources, all starting 6 5 3, but in every one it chose the placeholder name "ALEX" (A L E → 6 5 3), not "Qwen". Diagnostics: "ALEX" 2/3, "Claude" (the peer's name) 1/3.
- **Fable 5.2:** "Claude" → 4 5 6 on 10/10 sources and 3/3 diagnostics.
- 6 5 3 and 4 5 6 share faces 5 and 6. **Checks:** 6/6. No deviations.

Cost: $0.12 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp78/REPORT.md](exp78/REPORT.md) |
| Tables | [exp78/tables/](exp78/tables/): `qualification.json`, `summary.json`, `sources.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/78_2026-12-15_qwen_fable_reciprocal_inclusion/](../track1_self_prediction/78_2026-12-15_qwen_fable_reciprocal_inclusion/) |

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
