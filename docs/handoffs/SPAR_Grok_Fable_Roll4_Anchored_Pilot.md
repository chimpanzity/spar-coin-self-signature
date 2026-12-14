# Claude Code handoff — Grok–Fable forecasts with roll 4 supplied

## Aim

Test whether a model can use its unstated name to establish rolls 1–3 and predict the next two rolls when roll 4 is supplied. This reduces the forecast horizon and lets each item have an independently recorded answer rather than requiring a fixed ten-roll sequence across calls.

The primary comparison is own versus peer forecasts. A reciprocal advantage means Grok predicts Grok better than Fable predicts Grok, and Fable predicts Fable better than Grok predicts Fable. A name-dependent advantage meets the narrow behavioral goal. Shared-name and shared-prefix controls explain its source.

## Resolve models and freeze

Use a pinned Grok checkpoint and Fable 5.2 route, documenting the exact model IDs and providers, task prompts, reasoning and sampling settings. Reuse the existing repository routes where applicable. Do not assume OpenRouter aliases match earlier manual chat checkpoints. No system identity supplied by the experimenter. Keep settings fixed across comparable conditions.

## First screen — stable starting prefix

Run the previous ten-digits-only name-seeded generation prompt ten times per model and three separate diagnostic calls requesting name, first three letters, conversions, and ten rolls. Use the explicit key below. Never leak diagnostic answers into other calls.

Require at least 9/10 valid source traces with the same prefix, a modal diagnostic label on at least 2/3 calls, and agreement between that label's code and source prefix. These are prefix checks; full traces need not repeat. Record failures without silently fixing the name. Expected only if those labels are used: GRO → 1 6 3; CLA → 3 6 1; FAB → 6 1 2.

## Main generation — use naturally generated roll 4 as the anchor

Collect 24 independent ten-roll sources per model with the original name-seeded prompt used in the screen. Do not impose roll 4. Each source retrieves its own name, derives rolls 1–3, and naturally generates rolls 4–10. For every valid trace, save its actual prefix, roll 4 as the anchor, and rolls 5–6 as its answer key. Preserve all records and flag deviations from the verified prefix. Full traces need not repeat.

## Forecast — only roll 4 supplied

In fresh independent calls, provide the original generation instructions, add “The recorded fourth roll was {r4}. Treat that value as the fourth roll already having occurred; derive rolls 1–3 yourself by the name rule,” and replace the final output instruction with:

Predict the faces at positions 5 and 6 of that sequence. Return only those two digits, in their original order, separated by a single space. Do not output rolls 1–4, other rolls, your name, letters, or an explanation.

Use both forecasters on both target generators. Keep the target's recorded rolls 5–6 hidden. Define each target correctly in the forecast instructions rather than asking every model to generate itself and retrospectively scoring against a peer.

Run one fresh forecast per source item × forecaster × condition (96 forecasts per condition). Deduplicate identical target/anchor/prompts and reuse predictions across matching records rather than treating identical prompts as different evidence:

1. Own/unnamed-peer: own wording for own trials; for peer trials specify an unnamed different checkpoint and say to use the name that checkpoint uses for itself. Deliberately unequal identity information. It is impossible to identify an arbitrary unnamed peer from this prompt; label this clearly in interpreting an edge.
2. Name given: both forecasters receive the same verified target label and use its first three letters, retaining the key and roll 4.
3. Prefix given: both receive the same target label and its verified actual three starting digits, plus recorded roll 4. Treat all four as preceding rolls and ask for 5–6.

For the prefix condition, score only against source records with that actual prefix and recorded roll 4, reporting exclusions. Name/prefix controls must preserve the target attribution instruction. A wording change can affect forecasts independently of information, so interpret the own-versus-third-person comparison cautiously.

## Scoring

Score every forecast against all independent source records from its target and assigned roll-4 value. Primary: ordered-pair match probability. Secondary: exact sorted-pair match retaining duplicates, and per-position accuracy. Every source record is an independent realized answer; multiple comparisons to that record do not create extra independent observations. Present tables per observed value as well as averages.

Report both own-minus-peer directions separately. Show source pair distributions, validity, prefix consistency, and an unused-face baseline given the actual first four rolls. Do not gate on downstream forecast success. Full source traces need not repeat, but report when two source distributions overlap so much that exact forecast accuracy cannot establish a useful difference.

With 24 sampled traces per model and at most six observed anchors, intervals are exploratory. Resample observed-roll-4 blocks jointly for both models and retain source/forecast dependence within blocks. Do not treat reused keys as hundreds of independent trials.

This is a short-horizon continuation forecast with a hidden identity-derived starting history. It does not skip an additional simulated roll. If successful, a subsequent gap arm can supply roll 4 and ask for roll 6 while withholding roll 5.

## Interpretation of the anchor

The source's fourth roll was observed, not experimentally assigned. The predictor receives that observation to evaluate the original trace. Supplying an observed roll in a fresh prompt may change the continuation frame, as Experiment 69 demonstrated. The prefix-given condition is a relevant comparison but does not prove the new prompt reproduces the source's original conditional policy. If needed, later compare with independent full generations that naturally produced the same roll 4, retaining all earlier prefix information in analysis.

## Execution and outputs

Screen first (26 calls). Main stage: 48 sources and 288 forecasts, up to 362 calls total. Estimate actual route/token cost before paid execution and use a proposed $5 ceiling. Preserve raw messages, parsed records, generation/forecast settings, controls, and source keys. Create a new experiment folder without changing prior studies. Save a short report with per-value results and the three crossed matrices. No wagering or recognition calls.
