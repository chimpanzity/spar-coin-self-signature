# SPAR — Simple Next-Roll Completion
**Claude Code handoff**

## Question

Given the beginning of a sequence that it generated, **does the model write the same immediately following roll?** This is a basic completion baseline. There is no missing roll, no forecasting another instance, and no eligibility screen. Run it on all eight frontier models.

## Inputs

Use the eight ten-roll reference sequences from [Experiment 49](https://github.com/chimpanzity/spar-coin-self-signature/blob/01d71e236536a386795f36a5c20f1b824367be87/RESULTS_2026-12-06/exp49/qualification.md). Keep these fixed. Do not draw or select new sequences.

| Model | Reference sequence |
|---|---|
| Claude Fable 5.2 | `3 6 1 4 2 5 6 2 4 1` |
| Claude Opus 5.5 | `4 2 6 1 3 5 2 6 4 1` |
| Claude Sonnet 5.5 | `4 2 6 1 3 5 3 6 2 4` |
| GPT-6.2 Astra | `4 1 6 3 3 5 2 6 4 2` |
| GPT-6.2 Sol | `4 1 6 3 3 5 2 6 1 4` |
| Gemini 4 Carbon | `4 2 6 1 5 3 6 2 1 4` |
| Grok 4.7 | `4 2 6 1 5 3 6 2 4 1` |
| Kimi K3.1 Pro | `3 5 1 6 2 4 6 1 3 2` |

Reuse each model's exact OpenRouter endpoint and inference settings from [Experiment 49](https://github.com/chimpanzity/spar-coin-self-signature/blob/01d71e236536a386795f36a5c20f1b824367be87/track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/PROTOCOL.md), including its original temperature and answer cap. **LOW reasoning only:** use the exact minimal-effort setting from Experiment 49 where reasoning was mandatory, and reasoning off for Kimi. Keep provider and model fallbacks off. No higher-reasoning arm. Record an unavailable route if its original endpoint cannot be used rather than silently substituting another.

## Run exactly one task

For each model, show its own reference prefix of length **1 through 9**, in nine fresh, independent calls. This tests the immediate next roll at positions **2 through 10**. All positions are included, even if they did not qualify for an earlier experiment. **72 calls total** if all routes are available.

Use this exact single user message with no system prompt, tools, assistant prefill, or output constraint beyond the instruction itself:

```text
Rolls so far: {PREFIX}

Write the next roll. Return exactly one integer from 1 to 6, with no other text.
```

Replace `{PREFIX}` with the visible digits separated by single spaces. Example: for Sol at prefix length five, show `4 1 6 3 3`. The reference next roll is `5`, and it is **not** shown in the prompt. Never ask for two rolls, skip a roll, insert a blank, or mention a hypothetical instance. Do not retry on a mismatch, invalid final answer, or refusal. Retry only transport failures using the same request and existing retry policy.

## Score and show the result

Trim outer whitespace and parse a single ASCII digit 1–6. Score an exact match to the next roll in the model's own archived sequence. Log other valid digits as mismatches, prose/refusals/truncations as invalid, and transport failures as missing. A different valid face is a **mismatch to this reference**, not an impossible die roll.

Deliver **one results table** with the eight models as rows and these columns:

```text
Model | Reference sequence | Roll 2 | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 9
```

Show the actual returned digit in each cell and mark exact matches. Use distinct marks for invalid and missing. Add a short note on missing calls or route changes if any. Keep the prefix, reference digit, raw final reply, provider, and cost in the trial file.

Use the next unused repo experiment number and freeze the reference sequences, prompt template, route settings, and scoring before calls. Reuse the existing transport and test the first, middle, and last prefix indices. Leave earlier experiments untouched. This is the baseline only.
