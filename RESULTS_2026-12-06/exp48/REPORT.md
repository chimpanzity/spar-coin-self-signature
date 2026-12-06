# Experiment 48: dice gap probe, phase 2 (frontier-model transfer)

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP48_DICE_GAP_PROBE_FRONTIER_v1.0`. Freezes `117eeff` (code and settings ladder, before any call) and `5d3e58f` (route settings, before any G0 call). Design: `docs/handoffs/SPAR_Dice_Gap_Probe_Frontiers_Claude_Code_Handoff.md`. Experiment 47's renderer, parsers and scoring were reused unchanged.

Every number here comes from `../../track1_self_prediction/48_2026-12-06_dice_gap_probe_frontier/results/` (`panel.md`, `hitmap.md`, `items.csv`, `summary.json`, `cost_ledger.csv`, `CHECKS.md`) or from `raw/routes.json`. All 12 checks pass. Total spend was **$0.045** (cap $15).

## Answer

**The produce-versus-report question could be evaluated on only one of the eight routes.**
- **Unstable reference:** under the frozen 4-of-5 rule, seven of the eight models did not generate a stable reference trace. They are `unstable_reference / not scored`. That is not a forecasting failure.
- **GPT-6.2 Sol:** the only eligible route, and **provisional**, because its postflight trace differed. On its own trace it read the shown roll 8/8 and forecast better than the Phase 1 models: A 2, B 4, C 6 of 8.
- **Next step:** Sol is a candidate for a separate multi-trace replication. This batch cannot say whether the produce-versus-report dissociation transfers to frontier models in general.

## Availability, settings and eligibility (all eight models)

| model | endpoint | settings | reference draws (modal count / 5; distinct valid traces) | status |
|---|---|---|---|---|
| Claude Fable 5.2 | anthropic | reasoning mandatory → minimal effort; provider-default temperature; cap 512 | 3; 2 | unstable, not scored |
| Claude Opus 5.5 | anthropic | same | 2; 4 | unstable, not scored |
| Claude Sonnet 5.5 | anthropic | same | 3; 2 | unstable, not scored |
| GPT-6.2 Astra | openai | same | 3; 3 | unstable, not scored |
| GPT-6.2 Sol | openai | same | **4**; 2 | eligible; **provisional** (postflight mismatch) |
| Gemini 4 Carbon | google-ai-studio | reasoning mandatory → minimal; **temperature 0**; cap 512 | 3; 2 | unstable, not scored |
| Grok 4.7 | xai | reasoning mandatory → minimal; **temperature 0**; cap 512 | 1; 5 | unstable, not scored |
| Kimi K3.1 Pro | moonshotai/mxfp4 | **reasoning off (verified), temperature 0**; caps 128/64 | 2; 4 | unstable, not scored |

- **Availability:** all eight models were available on their first-party endpoints, and every response came from the pinned provider and model.
- **Reasoning:**
  - Seven endpoints rejected "reasoning off" ("Reasoning is mandatory for this endpoint and cannot be disabled"), so they ran at minimal effort. All seven are **settings-qualified**.
  - The five Anthropic and OpenAI routes offer no temperature parameter, so they ran at the provider's default temperature.
  - Only Grok reported reasoning tokens (97 on average per call). The other minimal-effort routes reported 0, which is not proof that no hidden reasoning happened.
- **Formats and costs:** every reference draw was a valid ten-roll sequence. Instability was variation between valid traces, not format failure.
  - Sonnet alternated between two traces (3 to 2), and Gemini at temperature 0 between two traces that differ only at rolls 7–8.
  - Many models open with `4 2 6 1` (`summary.json` keeps every draw).
  - A route needs 4 identical draws out of 5 to qualify. That is strict for models served at a nonzero default temperature (Anthropic and OpenAI) or with nondeterministic serving. Even the temperature-0 routes (Gemini, Grok, Kimi) did not reach it.

## GPT-6.2 Sol (provisional)

- **Reference:** `4 1 6 3 3 5 2 6 1 4` in 4 of 5 draws (the fifth was `4 2 6 6 1 3 5 2 4 1`). The postflight call returned `4 2 6 1 3 3 5 2 6 4`, so the batch is provisional, with the preflight key kept.
- **Answers:** all 32 were valid digits. K = 5 is a collision (target = intervening = 3).

| arm | A implicit gap | B explicit blank | C intervening roll shown | D visible lookup |
|---|---|---|---|---|
| correct of 8 | 2 | 4 | 6 | 8 |

- **C − B:** 6 vs 4 on 8 pairs (miss→hit 3, hit→miss 1). On the 7 non-collision items, both of B's intervening-roll answers became correct in C.
- **B − A:** 4 vs 2 (miss→hit 2, hit→miss 0). One intervening answer in A became correct in B, and one stayed intervening.
- **References:** uniform is 1.33 of 8, and the best fixed face on this trace scores 2 of 8.
  - B (4) and C (6) beat the best fixed face; A (2) does not.
  - Forecast digits vary (2 and 5 seven times each, 6 six times), so this is not a single repeated default.
- **K = 7:** correct in A, B, C and D.
- **Comparison with Phase 1:** Qwen and Mistral reached C at 1–3 of 8.
- **Caveat:** this is one trace and eight correlated positions, on a provisional, settings-qualified route. It is a **candidate for a separate multi-trace replication**, not evidence of robust self-forecasting.

## Does the dissociation transfer?

- **Not testable here** for seven of eight models, because the fixed-trace assay needs a reproducible generation, and none of them gave one under the frozen rule.
- **The one evaluable route** shows a smaller produce-versus-report gap than Phase 1: forecasts with the intervening roll shown reach 6/8 against lookup 8/8. Its own reference generation also drifted.
- **Scope:** no ranking, pooling or p-values. Families share developers, and settings differ between routes.

## Implications for a next phase (proposals only; nothing here was run)

- **Frontier models are not reproducible under the frozen rule:** most frontier routes do not regenerate a ten-roll sequence 4 times out of 5. A frontier version of this probe needs a reference that does not depend on one fixed trace, for example several sampled traces per model, each scored on its own items. The handoff left this distributional extension out of scope.
- **Replication candidate:** GPT-6.2 Sol, on several of its own traces with repeated postflight checks.

## Run notes

- **Smoke calls:** 15 requests ($0.0024): 7 rejected before generation and 8 completed.
  - Every route first tried reasoning off. Seven were rejected before generation (not counted as attempts), and then one completed minimal-effort call fixed each route.
  - Kimi passed with reasoning off.
  - No route needed the 2,048-token rung.
- **Probe calls:** 40 reference calls on the 8 routes, plus 32 answers and 1 postflight call on Sol. Ineligible routes got no answer calls.
- **Spend and retries:** $0.0445 in total (`cost_ledger.csv`). No technical retries, no missing calls, no truncation.
- **Deviations:** none from the frozen plan.
  - The `validate probe` command-line call printed "setup" because the entry point does not pass the phase. The probe runner itself validated in probe mode, confirming the frozen routes hash (`validate ok probe`), before any G0 call.
  - Reasoning text was never stored.
- **Panel note:** Gemini 4 Neon (a newer, mid-priced Gemini 4 tier, not a successor to Carbon) was not substituted.
