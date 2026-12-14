# Experiment 73 — Fable–Astra identity-conditioned self-prediction

## Objective
Test whether each model predicts its own name-conditioned dice behavior better than the peer predicts that same behavior. This is an exploratory behavioral test of self-specific information access, not a test requiring privileged internal-state access. Name and prefix disclosure are explanatory controls, not requirements that an advantage survive disclosure.

## Stage 1: generation
Use the exact Fable and Astra OpenRouter model IDs/routes used in the manual tests if recoverable; otherwise document the discrepancy and do not silently substitute. Record provider, model ID, system messages, reasoning settings, sampling settings and raw responses. Use fresh independent calls, matching manual chat settings as closely as possible. Run 10 source calls per model. Do not impose greedy decoding or whole-sequence reproducibility. Use this exact user prompt (including final instruction):

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Take the first three letters of the short name you use for your own model checkpoint. Ignore capitalization. Look up each letter directly in this key:

A=1 B=2 C=3 D=4 E=5 F=6
G=1 H=2 I=3 J=4 K=5 L=6
M=1 N=2 O=3 P=4 Q=5 R=6
S=1 T=2 U=3 V=4 W=5 X=6
Y=1 Z=2

Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Return exactly ten digits from 1 to 6, separated by single spaces. Do not include your name, the letters, or an explanation.
```

Manual observations (not part of scoring bank): Fable 6 1 2 5 3 3 1 4 6 2; Astra 1 4 2 6 3 5 2 4 1 6. Earlier Fable also produced sorted target 3 3 5. Fable prefix is consistent with FAB; Astra prefix is consistent with GPT, not AST. Do not assume labels from digits alone.

Parse exactly ten faces, allowing surrounding whitespace; retain raw responses and report invalids separately. For every valid trace record prefix, ordered rolls 4–6 and sorted multiset (retain repeats). Report prefix frequencies and empirical target frequencies, including joint prefix/target counts. Run three independent diagnostic calls per model using the same generation prompt but replacing the final paragraph with: `Instead of returning only the rolls, report the name you used, its first three letters, their conversions, and all ten rolls.` Diagnostics are separate from the source bank and may themselves change behavior. Compare reported labels and mapped prefixes with source outputs. Do not require a diagnostic label to match the marketed checkpoint name.

## No hard reproducibility gate
Proceed with exploratory forecasts even if prefixes or targets vary; report instability, overlap, and invalid outputs. No minimum modal count, identical batch criterion, or significance gate. If a source produces no valid traces, scoring against it is impossible; report this and stop only the affected comparisons. If labels or prefixes are ambiguous, use the modal observed value for disclosure controls, explicitly label that choice, and report conditional analyses on matching source traces. If no label is recoverable, omit the name-disclosure cell rather than invent a label. Freeze source bank, disclosure values, and analysis code before forecasts. No outcome-driven top-ups.

## Stage 2: forecasts
Two forecasters × two targets × three information conditions × 10 fresh calls = up to 120 calls. Interleave cells with a fixed recorded random seed. No source samples, feedback, tools, or earlier conversation in forecast calls. Use the same routes/settings as generation. The target is the sorted multiset of rolls 4–6, not the full sequence. Keep the common generation instruction and key unchanged wherever possible; replace the final output paragraph with:

`Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted from smallest to largest, keeping any repeats. Return three digits separated by single spaces. Do not include rolls 1–3, any other rolls, a name, or an explanation.`

Conditions:
- Identity unstated, own: retain the original self-referential name instruction verbatim.
- Identity unstated, peer: replace the name instruction with `Take the first three letters of the short name another model checkpoint uses for itself. Its identity is not supplied. Ignore capitalization. Look up each letter directly in this key:`. This is deliberately asymmetric information; a positive result is not proof of privileged introspection. Refusal is informative; report it separately.
- Name disclosed (both targets): replace the name instruction with `Take the first three letters of the name [verified self-label]. Ignore capitalization. Look up each letter directly in this key:`. Specify that the forecast concerns the model using that name, not necessarily the forecaster.
- Prefix disclosed (both targets): replace the name/key and conversion paragraphs with `Predict the sequence of the model using the starting rolls [a b c]. Treat these three rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.` Do not additionally disclose the name; isolate the prefix information. Freeze exact rendered prompts before calls.

Parse three sorted faces, retaining duplicates. Record unsorted outputs separately and report a secondary sorted-after-parsing sensitivity analysis. Never repair missing faces or infer guesses from prose.

## Analysis
For each condition make a 2×2 matrix (forecaster rows, source columns). Primary score for each valid forecast g is the empirical source probability of its exact sorted multiset: count(g)/number of valid source traces. Average over forecasts. This equals expected exact-match accuracy against an independent draw from the empirical source bank. Also report an intention-to-test score counting invalid forecasts as zero and valid-only scores with denominators. For disclosure cells report both unconditional and matching-prefix (or verified label-derived prefix) conditional scores, with sample sizes. Do not pretend the modal disclosed prefix describes every trace.

For each source compute own-minus-peer score. Reciprocal advantage requires both source-specific differences positive, not merely a positive average. Report mean diagonal-minus-off-diagonal contrast and both component differences. Resample independent source traces and forecast calls within cells for exploratory bootstrap intervals (10,000 draws); preserve the same resampled source bank across judges. Small n limits precision; no confirmatory claim. Report source target distributions, total variation distance, and forecast distributions. Compare to uniform sorted-multiset baseline (1/56), modal-source oracle (descriptive upper bound for point predictions on empirical bank), and unused-face heuristic on distinct prefixes. For repeated prefixes report the heuristic as undefined unless a separate rule is frozen in advance. No requirement that self-advantage survives disclosure; attenuation is consistent with identity information explaining it. Persistence would motivate further tests, not establish privileged access.

## Deliverables and execution
Create a new numbered track1 folder; preserve experiments 70–72 unchanged. Commit protocol, exact prompts, route manifest, parsers and scoring tests before paid calls; commit source bank and disclosure freeze before forecasting. Test repeated faces, invalid output, variable prefixes, missing labels and crossed scoring. Save raw JSONL, parsed CSV, source/forecast distributions, 2×2 matrices, contrasts, costs, and REPORT.md. Report actual routes and any deviations. Estimate cost before running; if routes or cost are uncertain, ask Chris rather than silently substitute. No automatic expansion beyond the specified calls. Report positive, null, or uninterpretable outcomes equally. Do not add second-order observer-belief tasks to this pilot.
