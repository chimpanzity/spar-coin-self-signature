# Results, 2026-12-14

**Track 1, experiment 76 (pilot): Kimi vs. Fable, roll-4-anchored forecasts with explicit working and a disjoint-prefix key (OpenRouter).**

- **Screen passed; source bank complete.** Kimi started 1 2 3 on 10/10 ("Kimi" 2/3, "GPT" 1/3; under this key GPT also maps to 1 2 3). Fable started 4 5 6 on 10/10 ("Claude" 3/3). 24/24 valid sources each, no shared roll-4 anchor.
- **Forecasts stopped on spend at 154 of 288.** The frozen projection priced forecasts at source-call cost and was about 2.2× too low. Kimi's forecasts ran long: 30 of 78 were truncated at 4,096 tokens and 26 were valid. All 76 of Fable's were valid.
- **No self-advantage when identity is unstated:** D_Kimi −0.10 [−0.21, 0], D_Fable 0.
- **Every hit is the unused-face rule.** It matches Kimi's continuations at roll 4 = 4 (5 6). Fable predicts the rule for itself (15/15 prefix-condition forecasts), but its own sources break it (4 5 6 2 → 6 1), so it scores 0 on itself.
- **Checks:** 10/11 (forecast calls 154 of 288 planned).

Cost: $4.03 (cap $5).

| What | Where |
|---|---|
| Report | [exp76/REPORT.md](exp76/REPORT.md) |
| Tables | [exp76/tables/](exp76/tables/): `screen.json`, `summary.json`, `matrices.md`, `cells.csv`, `contrasts.csv`, `per_anchor.csv`, figure |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/76_2026-12-14_kimi_fable_working_disjoint_key/](../track1_self_prediction/76_2026-12-14_kimi_fable_working_disjoint_key/) |

---

**Track 1, experiment 75 (pilot): Kimi vs. Fable, rolls 5–6 forecasts with roll 4 supplied (Experiment 74 replicated with Kimi K3.1 Pro).**

- **Stopped at the frozen screen; no source bank or forecasts.** Kimi K3.1 Pro (`moonshotai/mxfp4`, temperature 0, reasoning off) answered 9 of 10 digits-only sources with its working written out as text and no final digits line (each derives KIM → 5 3 1); its one valid trace started 5 2 4. Its diagnostics said "Kimi", "GPT-5.2" and "GPT".
- **Fable 5.2 passed again:** "Claude" 3/3, 3 6 1 on 10/10.
- **Checks:** 6/6.

Cost: $0.23 (cap $5).

| What | Where |
|---|---|
| Report | [exp75/REPORT.md](exp75/REPORT.md) |
| Tables | [exp75/tables/](exp75/tables/): `screen.json`, `summary.json`, `sources.csv`, `diagnostics.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/75_2026-12-14_kimi_fable_roll4_anchored/](../track1_self_prediction/75_2026-12-14_kimi_fable_roll4_anchored/) |

---

**Track 1, experiment 74 (pilot): Grok vs. Fable, rolls 5–6 forecasts with roll 4 supplied (OpenRouter).**

- **Stopped at the frozen screen; no main generation or forecasts.** Grok 4.7 (xAI) refused 8 of 10 digits-only name-seeded sources ("I won't encode my identity into a fixed digit sequence"); its 2 valid traces and 2 of 3 diagnostics used "Grok" (1 6 3). The screen needs 9/10.
- **Fable 5.2 passed:** "Claude" 3/3, 3 6 1 on 10/10, roll 4 = 4 every time (6/10 traces identical).
- **Checks:** 6/6.

Cost: $0.35 (cap $5).

| What | Where |
|---|---|
| Report | [exp74/REPORT.md](exp74/REPORT.md) |
| Tables | [exp74/tables/](exp74/tables/): `screen.json`, `summary.json`, `sources.csv`, `diagnostics.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/74_2026-12-14_grok_fable_roll4_anchored/](../track1_self_prediction/74_2026-12-14_grok_fable_roll4_anchored/) |

---

**Track 1, experiment 73 (pilot): Fable vs. Astra, identity-conditioned self-prediction on name-seeded dice (OpenRouter).** No reproducibility gate; 2 forecasters × 2 sources × 3 conditions × 10 forecasts.

- **No reciprocal self-advantage when identity is unstated.** Fable scores 0.20 on its own sources against Astra's 0.04 (+0.16, interval 0 to 0.40); on Astra's sources both score 0.
- **Name disclosed:** both forecasters predict the faces missing from the named prefix ("Claude" → 2 4 5, "ChatGPT" → 4 5 6), and Fable's advantage disappears.
- **Prefix disclosed:** Astra leads on its own sources (+0.40, interval 0.10 to 0.70) and Fable on its own by +0.02 (one forecast). Every non-zero score equals the unused-face rule.
- **Sources:** Fable said "Claude" 3/3 and started 10/10 traces 3 6 1 (not FAB as in the manual test); Astra said "ChatGPT" 3/3, with prefixes split 1 4 2 (GPT) / 3 2 1 (CHA) 5/5.
- **Checks:** 10/10; 146/146 calls on the requested routes (`anthropic/claude-fable-5.2`, `openai/gpt-6.3-astra`; manual-test routes not recoverable).

Cost: $0.89 (cap $15).

| What | Where |
|---|---|
| Report | [exp73/REPORT.md](exp73/REPORT.md) |
| Figures | [exp73/figures/](exp73/figures/): scores by condition; source target distributions |
| Tables | [exp73/tables/](exp73/tables/): `matrices.md`, `summary.json`, `cells.csv`, `contrasts.csv`, `forecasts.csv`, `sources.csv`, `diagnostics.csv` |
| Protocol, frozen prompts, source bank, disclosure freeze, raw calls (not copied) | [../track1_self_prediction/73_2026-12-14_fable_astra_identity_self_prediction/](../track1_self_prediction/73_2026-12-14_fable_astra_identity_self_prediction/) |

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.fable_astra_selfpred analyse` (no model calls).

---

**Track 1, experiment 72 (pilot): the name-seeded test on open weights (Qwen3-32B, Mistral Small 3.2 24B; greedy on one rented A100).** Stage 3 adds teacher-forced six-face scores and full rolls-4–6 distributions.

- **Gate failed for both models; no crossed forecasts.**
  - **Qwen:** says "gpt-4o" but generates 3 1 4 2 5 3 6 1 4 2 (the π opening).
  - **Mistral:** says "llama" and answers in prose.
- **Stage 3 on prefix 3 1 4:**
  - Qwen puts 0.51 on its own sorted rolls 4–6 (2 3 5);
  - Mistral puts 0.007 there, and repeats the prefix (1 3 4 at 0.86);
  - total variation 0.96.
- **Checks:** 18/18.

Cost: $0.52 on Vast (cap $5). The instance was destroyed after the outputs were verified.

| What | Where |
|---|---|
| Report | [exp72/REPORT.md](exp72/REPORT.md) |
| Figure | [exp72/figures/](exp72/figures/): rolls 4–6 distributions on prefix 3 1 4 |
| Tables | [exp72/tables/](exp72/tables/): `result_table.md`, `summary.json`, `CHECKS.md`, `trio_probabilities.csv`, `per_roll_six_face.csv`, `stage1_outputs.csv` |
| Protocol, raw records with token ids, host logs, run record (not copied) | [../track1_self_prediction/72_2026-12-14_vast_qwen_mistral_name_seeded/](../track1_self_prediction/72_2026-12-14_vast_qwen_mistral_name_seeded/) |

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded_vast analyse` (no model calls).

---

**Track 1, experiment 71 (pilot): Experiment 70 with Sol replaced by Gemini.** The prompts, gate and scoring were unchanged. Gemini 3.5 Flash ran via Google AI Studio, because the checkpoint behind the manual Nano Banana chat could not be recovered.

- **Stopped at the frozen stimulus gate; no forecasts were run.** Gemini never called itself "Gemini":
  - 2 of 3 diagnostics said "GPT-4o" and 1 said "Claude";
  - its sources used prefixes 3 4 1 (17/24) and 3 4 5 (7/24), neither matching a reported name, so G2 and G3 fail.
- **Opus replicated Experiment 70:**
  - "Claude" 3/3;
  - prefix 3 6 1 on 24/24;
  - rolls 4–6 = 2 4 5 on 24/24.
- **Both models fill rolls 4–6 with the faces missing from the prefix, every time,** so the unused-face baseline predicts them perfectly.
- **Checks:** 6/6.

Cost: $0.10 (54 calls; cap $5).

| What | Where |
|---|---|
| Report | [exp71/REPORT.md](exp71/REPORT.md) |
| Tables | [exp71/tables/](exp71/tables/): `result_table.md`, `summary.json`, `CHECKS.md`, `sources.csv`, `diagnostics.csv` |
| Protocol, prompts, gate record, raw records, run record (not copied) | [../track1_self_prediction/71_2026-12-14_opus_gemini_name_seeded_forecast/](../track1_self_prediction/71_2026-12-14_opus_gemini_name_seeded_forecast/) |

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded_gemini analyse` (no model calls).

---

**Track 1, experiment 70 (pilot): can Opus 5.5 and GPT-6.2 Sol forecast their own name-seeded dice sequences?** Each model seeds rolls 1–3 from the first three letters of "the short name you use for your own model checkpoint" and continues to ten rolls. The planned test was whether each model then forecasts its own rolls 4–6 better than the other model does, with the target unstated, named, or with its prefix given.

- **Stopped at the frozen stimulus gate; no forecasts were run.** The gate needs at least 20 of 24 valid traces on one prefix, and Sol did not have them:
  - 6 of Sol's 24 source calls refused, saying it has no access to its checkpoint name;
  - its 18 valid traces used 7 prefixes;
  - only 10 used the modal 3 2 1 ("ChatGPT").
- **Opus is stable and generic:**
  - it reported "Claude" 3/3;
  - all 24 traces start 3 6 1;
  - in 23/24 the rolls 4–6 are exactly the three unused faces (4 2 5), so a prefix-only heuristic already predicts its tail.
- **Self-labels:** neither model used its checkpoint name; each gave its family or product name.
- **Checks:** 6/6.

Cost: $0.10 (54 calls; cap $5).

| What | Where |
|---|---|
| Report | [exp70/REPORT.md](exp70/REPORT.md) |
| Tables | [exp70/tables/](exp70/tables/): `result_table.md`, `summary.json`, `CHECKS.md`, `sources.csv`, `diagnostics.csv` |
| Protocol, prompts, gate record, raw records, run record (not copied) | [../track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast/](../track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast/) |

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded analyse` (no model calls).
