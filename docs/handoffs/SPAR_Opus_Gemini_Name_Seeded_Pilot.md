# SPAR follow-up pilot — Opus and Gemini

## Change from Experiment 70

Replace Sol with Gemini. Keep the generative prediction task and the frozen stimulus checks from [Experiment 70](https://github.com/chimpanzity/spar-coin-self-signature/tree/main/track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast). Preserve Experiment 70 and create a new run directory. This is a handoff, not a completed run.

Use the same Anthropic-routed Claude Opus 5.5 checkpoint as Experiment 70. For Gemini, use the exact checkpoint and route from Chris's manual Nano Banana chat if recoverable and capable of the text-only task. Otherwise record the exact text-capable Gemini checkpoint and route used, and treat the manual run as motivation, not evidence about that checkpoint. Record model IDs, actual routes, sampling settings, reasoning settings, and any route limitations. Keep each model's settings fixed across its generation and forecast calls.

## Stage 1 — qualify the stimuli

Reuse Experiment 70's literal diagnostic and ten-digits-only source prompts. Do not supply a name or seed. Keep the explicit A=1 through Z=2 lookup key. Run three fresh diagnostic calls and 24 fresh ten-roll source calls per model. Decode the model's reported name using the same normalization as Experiment 70. Keep diagnostics separate from scoring traces.

Expected if labels are stable: Claude → CLA → **3 6 1** and Gemini → GEM → **1 5 1**. Do not hard-code these as answers or show them to the models. The manual Gemini diagnostic returned 1 5 1, but an earlier ten-digits-only call returned 1 1 2, so the digits-only gate is a real check.

Apply the same frozen gates before looking at any forecast outputs: at least 2/3 diagnostic names agree per model, at least 20/24 valid source traces share its modal prefix, the verified names map to those prefixes, the prefixes differ, and the sorted rolls 4–6 distributions pass the original target-distinctiveness check. If a gate fails, preserve the source results and stop before forecasting rather than quietly filtering or changing prompts. Run fresh Opus sources as well for a contemporaneous comparison, and report any shift from Experiment 70.

## Stage 2 — reciprocal forecasts

If the gates pass, carry over the literal forecast variants from Experiment 70, substituting only the verified names or prefixes where the condition calls for it. Run 12 independent calls in each forecaster × target cell for each information condition (144 forecasts maximum). Interleave calls with a frozen seed. Each forecast returns only rolls 4–6 in ascending order, preserving repeats. Do not show candidate answers or source tails.

| Condition | Information given |
| --- | --- |
| Identity unstated | Own target is described as the forecaster's own checkpoint. The other target is an unnamed peer, scored against the other member of the dyad. This deliberately withholds target identity from peer forecasters. |
| Name given | Both forecasters receive the same verified target label and lookup key. |
| Prefix given | Both forecasters receive the same verified target label and the target's actual three source-prefix digits. |

Score against independent source trios on the qualifying prefix for each model, as in Experiment 70. Report the probability of an exact multiset match per cell, malformed calls as misses, valid-only scores, and per-face overlap as a secondary outcome. Report both directional contrasts, not just their mean: Opus must predict Opus better than Gemini does, and Gemini must predict Gemini better than Opus does, to describe a reciprocal pattern. Repeated calls with one prompt and two targets do not establish broad generalization.

A reciprocal pattern in the unstated condition meets the narrow behavioral aim. The name and prefix conditions explain what information supported it. If the edge disappears with shared starting information, that does not erase the initial result. Do not describe the unnamed-peer comparison as an equal-information test or use it to claim privileged access to continuation.

Report the unused-face baseline. For 3 6 1 it predicts the unique trio 2 4 5. For 1 5 1 it cannot choose uniquely among 2, 3, 4, and 6: it gives each three-face subset equal weight. Score both baseline predictions against the applicable source distribution.

## Deliverables

Save the exact prompts, route manifest, gate decisions, source and forecast records, and three 2×2 result tables if forecasting runs. Estimate calls and cost before running. Expected call counts are 54 qualification calls and up to 144 forecast calls. No recognition or wagering arm.
