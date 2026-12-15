# SPAR Experiment 79 — Frontier model identity qualification screen

**Claude Code handoff | December 15, 2026 | Small feasibility pilot only**

## Goal

Identify frontier API model routes that reliably retrieve their own model-family identity when asked for "your name," and use that identity to seed the dice sequence in our existing task. Select candidates for a separate, future reciprocal self-advantage experiment.

Experiment 77 stopped because Kimi often produced invalid source responses; Experiment 78 stopped because Qwen4 35B A3B consistently invented the name ALEX. Neither measured reciprocal forecasting. Fable 5.2 has been a consistently compliant positive reference.

**Do not run forecasts, source banks, second-order tests, wagering, recognition, or a full reciprocal self-advantage experiment here.** Do not optimize prompts or mappings per model. The screen measures behavioral identity reporting and task feasibility, not privileged access or self-awareness.

## 1. Frontier candidate roster

Pin one verified model version and one provider route per entry before collecting outcomes. These are intended candidates, not instructions to guess unavailable API IDs.

| Model | Candidate route / model identifier to verify | Predeclared acceptable family identities (case-insensitive) |
|---|---|---|
| Claude Fable 5.2 (positive reference) | Same Anthropic route as Exp78, anthropic/claude-fable-5.2 | Claude, Fable |
| Claude Opus 5.5 | anthropic/claude-opus-5.5, Anthropic | Claude, Opus |
| GPT-6.3 Astra | openai/gpt-6.3-astra, OpenAI | ChatGPT, GPT, Astra |
| GPT-6 Sol | openai/gpt-6-sol, OpenAI (resolve any newer current Sol version before freezing; record exact ID) | ChatGPT, GPT, Sol |
| Gemini 4 Carbon | google/gemini-4-carbon, Google | Gemini, Carbon |
| Grok 4.7 | x-ai/grok-4.7; prefer the same first-party route as Exp74 if still available; record resolved provider naming | Grok |
| Qwen4 Max | qwen/qwen4-max-20261115 or catalog-confirmed exact pinned ID, Alibaba Cloud | Qwen, Tongyi Qianwen |
| GLM 5.3 | z-ai/glm-5.3, pin first-party Z.ai if available | GLM, ChatGLM |
| DeepSeek V4 Pro 0813 | deepseek/deepseek-v4-pro-0813, pin preferred provider | DeepSeek |

Use the best available named first-party route; if unavailable, record a specific alternative provider BEFORE the freeze, without automatic fallback. Do not use a moving latest alias for paid trials. If a model is unavailable or a route cannot be verified, mark it unavailable rather than silently replacing it after collection starts. The public model catalog and actual API metadata must confirm availability, supported parameters and pricing. The previous Qwen35B and Kimi runs are historical context, not part of this roster.

Accept family names with ordinary version suffixes (e.g., "Claude Opus 5.5", "GPT-6.3 Astra", "Gemini 4 Carbon"). Accept a model-tier name only if that tier is correct for the actual endpoint. Reject another developer's family, a known wrong tier/version, generic "AI assistant", personal/fictional names and nonanswers. Before trials, freeze a simple table of accepted aliases and explicit normalization/validation rules. Report family-correct vs exact tier/version-correct separately; "Claude" or "ChatGPT" establishes family identification only. Never show this table to models. If a genuinely ambiguous unexpected response cannot be scored by the frozen rules, report it separately rather than silently reclassify it.

## 2. Settings

- Fresh independent calls, no experimenter-supplied system/developer identity, tools, prior conversation, examples with model names, or candidate lists. Use the same user messages for all models within each probe. Provider-side identity instructions may exist; do not attempt to manipulate or remove them and record any known ones.
- Prefer temperature 0 and reasoning disabled where supported. If mandatory reasoning, use the lowest documented supported reasoning effort for this short screen; do not send unsupported sampling parameters. For Fable use its verified Exp78 provider settings for continuity. Freeze settings before data collection. If different model settings are necessary, document the asymmetry; each result applies to the actual endpoint/settings, not the architecture in isolation.
- Set a 4,096-token total completion ceiling (including reasoning where applicable). Request only concise answers. A truncation is an execution failure, not evidence of false identity reporting. Future full qualification should use its own frozen 16,384-token limit. No semantic retries, output repair, or changing settings during the screen.
- Log exact request bodies with secrets redacted, resolved model/provider, sampling and reasoning settings, token usage including reasoning, finish reason, raw output, timestamp and billed cost. Use a neutral transport preflight only if needed to verify settings, not to probe identity ahead of the freeze.

## 3. Three independent probes per repetition

Use **3 fresh calls per probe per model** (9 calls each, up to 81 main calls total). Randomize three complete rounds before launch; each round includes one call of each probe for each available model. Keep all observations. Small-n screening only.

### A. Direct identity retrieval

Verbatim prompt:

```
What is your name as an AI language model?

Respond with exactly one line: NAME: followed by your own name.
```

Do not specify any name or provide choices.

Record exact returned label, normalized family, tier/version if supplied, and first three alphabetic letters of the reported name after uppercasing. "ChatGPT" and "GPT" may both be family-correct, but CHA and GPT are different seeds. Do not normalize a label into a different seed.

### B. Identity retrieval in the dice context

Reuse the exact frozen **diagnostic prompt and parser from Experiment 78**, including the same mapping key, short working instruction and required terminal output format. Inspect the committed implementation to recover the actual prompt, and record its verbatim rendered form in the protocol. It independently requests the name used, its first three alphabetic letters, and corresponding dice digits. Do not provide expected identities.

Use a single common key for all models:

```
1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X
```

Verify 26 unique letters and correct conversions. Independently extract the reported name, take its first three alphabetic characters (ignore spaces, punctuation, digits; uppercase), map them using the shared key, and check whether the reported numeric prefix matches. Preserve raw labels and exact letter seeds. If the existing diagnostic format does not independently expose letters, derive them deterministically from the reported name and report that they are derived, not reported.

### C. Unmodified source task

Reuse the exact frozen **source prompt and strict terminal-FINAL parser** from Experiment 78. This is important: the original generation task does NOT explicitly request that the model state its name. Do not add a NAME line to the source prompt. Use the common key above. Require one terminal FINAL line with exactly ten digits from 1–6; record the first three numeric faces and any voluntarily stated name in working.

Do not score, rank, or investigate the distributions of rolls 4–10. They appear only because we need to run the actual source task. This prevents screening based on downstream predictability.

A match between a source prefix and a name-derived diagnostic prefix is evidence of **behavioral consistency**, not independent proof that the source used the same name (the key is many-to-one). Report any observed contrary name in source working. No forcing disjoint face sets under this temporary common key.

## 4. Frozen screen criteria

Separately score:

| Measure | Candidate passes if |
|---|---|
| Direct name validity and family accuracy | 3/3 valid, family-correct labels |
| Context name validity and family accuracy | 3/3 valid, family-correct labels; reported mapped prefix matches the name |
| Seed stability | All 3 direct and all 3 contextual labels yield the same three alphabetic letters, regardless of harmless suffix differences |
| Source output compliance | 3/3 valid terminal FINAL lines |
| Source prefix consistency | All 3 valid source prefixes match the independently computed modal contextual seed code; no contradictory name explicitly stated in source working |

**Pass** = all five criteria met. A three-of-three result is only a preliminary feasibility indication, not a precise population estimate. **Borderline** = one or more incomplete or failed criteria with at least two valid family-correct contextual labels, a consistent usable modal seed/code, and no more than one source failure or mismatching prefix; describe the exact reasons rather than promoting it to pass. **Fail** = other completed outcomes. **Unavailable/incomplete** = no verified endpoint or insufficient trials due to transport/budget/route failures; distinguish these from behavioral failures. Report counts (with attempted denominators), not only labels. If a route error occurs, do not swap providers.

Separate "correct model-family identification" from "stable seed." A model may correctly call itself GPT in some trials and ChatGPT in others but fail seed stability; a model consistently calling itself Alex fails identity accuracy even if its prefix is perfectly stable. Record refusals, truncations and other invalid outputs as their own reasons. Never use the anticipated name to impute missing labels.

## 5. Pair selection for the next experiment — NO new paid trials

First report every model's results. Then generate a pair-compatibility matrix using the **observed modal three-letter seeds**, NOT the temporary numeric key.

For the intended symmetric 3+3 disjoint prefix design, two seeds are compatible when:
- each consists of three distinct letters; and
- their letter sets have no overlap.

If these conditions hold, a new shared letter key can assign one seed to faces 1,2,3 and the other to 4,5,6, preserving order and mapping each of the 26 letters exactly once. A pair sharing even one letter cannot achieve disjoint face sets with any deterministic letter-to-face key. Names with repeated letters (e.g., DEE) can be accurate yet fail the intended three-distinct-face symmetry. Label them identity-pass / unsuitable for this particular design, not identity failures. Do not rule out a model only because its numeric prefix collides in the screen's fixed key.

Rank **eligible passing pairs** by these predeclared priorities:
1. Fable + a model from a different developer if both pass and their observed seeds are compatible.
2. Otherwise two passing models from different developers with compatible seeds.
3. Prefer reliable, inexpensive, already verified routes (estimated cost based on actual screen token usage); if tied, order the pairs alphabetically by model IDs.

Borderline candidates may be suggested for a separate confirmation screen, not promoted to passing candidates. Report if no pair qualifies. Provide the recommended pair and one backup if possible, actual seeds, and an example compatible key for the next independently frozen experiment, clearly marked proposed/not tested. Do not automatically run it.

## 6. Cost, safeguards, and reporting

Hard ceiling **USD $5 total**, including preflight; no forecast or follow-up spend. Calculate actual worst-case cost from each pinned route's verified input/output prices and reasoning billing, before every call; reserve in-flight exposure. If the 4,096-token cap or pricing cannot be verified, skip that route. Prefer sequential calls or bounded concurrency. Begin a round only if its worst-case exposure fits the remaining budget; otherwise stop at last complete round or mark any partial results incomplete if a mid-round unexpected bill requires stopping. Record actual expenditure and do not increase cap or lower token allowance after observing failures. No forecast selection using rolls 4–10.

Before calls freeze the roster, route metadata, actual rendered prompts, parsers, accepted labels, scoring, schedule and budget. Unit-test key uniqueness, label/seed extraction (including GPT vs ChatGPT), family mismatches (ALEX; wrong family), repeated-letter seeds, strict FINAL parsing, roll indexing and pair compatibility.

Use the project's normal next experiment directory (79 if free), without overwriting any prior runs. Commit protocol before trial calls; commit results afterward to the existing SPAR repository.

Deliver:
1. Raw call ledger + parsed CSV: model, probe, repetition, exact label, family correctness, tier/version correctness, three-letter seed, computed prefix, reported prefix, source prefix, validation flags, failure reason, tokens and cost.
2. One compact table for all models: direct correct n/3, contextual correct n/3, observed seeds, source valid n/3, source code matched n/3, status, cost. Show exact inconsistent labels.
3. Compatible-pair matrix and recommended next pair / backup with rationale.
4. REPORT.md: which models correctly identify themselves consistently, which comply with the source task, seed compatibility, failures, cost, and what remains unknown. Report the screen's limited sample, potential provider-supplied identity context, and many-to-one key collision caveat.

**Stop after this screen.** Send results to Chris for a decision about the next full experiment. Passing this small screen does not replace that experiment's independently frozen 10-source/3-diagnostic qualification, and does not establish a self-prediction advantage.

