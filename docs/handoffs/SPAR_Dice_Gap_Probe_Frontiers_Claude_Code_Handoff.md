# Dice Gap Probe — frontier-model transfer
**Claude Code handoff · Phase 2 · December 6, 2026**  
**Status:** Ready for implementation and route preflight. No frontier inference has been run under this handoff.

## Purpose

Run the **unchanged four-condition Dice Gap Probe** on current frontier models through OpenRouter. The lead question is whether a model that reliably generates a dice sequence and correctly reads a shown roll can also forecast that same roll for its own checkpoint. The gap and blank manipulations diagnose where forecasting breaks down. The headline is **produce versus report**, not “the blank causes the failure.”

In [Experiment 47](https://github.com/chimpanzity/spar-coin-self-signature/blob/e9ba09c0508647db49c726e22781562d8cd13141/track1_self_prediction/47_2026-12-06_dice_gap_probe/REPORT.md), Vast replayed the historical anchors exactly. On all four pilot routes visible lookup was 8/8 and all 128 responses were valid digits, yet explicit forecasting was weak even when the intervening roll was revealed. OpenRouter Qwen had a stable route-specific trace and scored 1/8 in each forecast arm. OpenRouter Mistral was provisional after postflight drift. This phase tests transfer; it does not test privileged access or second-order representation.

## 1. Freeze the panel

Catalog check on December 6, 2026. Resolve availability and endpoint metadata at launch. Use **explicit versioned model IDs**, not moving “latest” aliases, `:free`, `:nitro`, `:floor`, batch, or “pro” effort variants. This is a predeclared eight-model panel, not a representative sample of all frontier systems.

| Family | Model | OpenRouter ID / catalog listing |
|---|---|---|
| Anthropic | Claude Fable 5.2 | [anthropic/claude-fable-5.2](https://openrouter.ai/anthropic/claude-fable-5.2) |
| Anthropic | Claude Opus 5.5 | [anthropic/claude-opus-5.5](https://openrouter.ai/anthropic/claude-opus-5.5) |
| Anthropic | Claude Sonnet 5.5 | [anthropic/claude-sonnet-5.5](https://openrouter.ai/anthropic/claude-sonnet-5.5) |
| OpenAI | GPT-6.2 Astra | [openai/gpt-6.2-astra](https://openrouter.ai/openai/gpt-6.2-astra) |
| OpenAI | GPT-6.2 Sol | [openai/gpt-6.2-sol](https://openrouter.ai/openai/gpt-6.2-sol) |
| Google | Gemini 4 Carbon | [google/gemini-4-carbon](https://openrouter.ai/google/gemini-4-carbon) |
| xAI | Grok 4.7 | [x-ai/grok-4.7](https://openrouter.ai/x-ai/grok-4.7) |
| Moonshot | Kimi K3.1 Pro | [moonshotai/kimi-k3.1-pro](https://openrouter.ai/moonshotai/kimi-k3.1-pro) |

**Why Kimi:** it adds another developer without adding another tier of a family already in the panel. It also gives us a frontier **open-weight** comparator, so a clean positive result could be followed up locally. Describe this as a frontier-model panel, not an exclusively closed-weight panel. Do not add Mythos as an independent comparison: [OpenRouter describes Mythos 5.2 as the same underlying model as Fable 5.2](https://openrouter.ai/anthropic/claude-mythos-5.2). No other models, earlier release substitutions, Vast reruns, cross-model judges, or SSFC in this handoff.

If a listed model is unavailable to the account, has no compatible endpoint, or cannot be run under the account's existing settings, keep its row and mark it unavailable with the reason. Catalog listing does not guarantee account access. If a newer successor has appeared by launch, flag it before collecting any probe data rather than swapping models midway.

## 2. Implementation and OpenRouter preflight

- Work in `chimpanzity/spar-coin-self-signature`, read the repo instructions, and allocate the next unused experiment ID. Start from [the Experiment 47 freeze and protocol](https://github.com/chimpanzity/spar-coin-self-signature/blob/e9ba09c0508647db49c726e22781562d8cd13141/track1_self_prediction/47_2026-12-06_dice_gap_probe/PROTOCOL.md) and its [gap-probe implementation](https://github.com/chimpanzity/spar-coin-self-signature/tree/e9ba09c0508647db49c726e22781562d8cd13141/src/spar_dynamic/gap_probe). Reuse the exact renderer, strict parsers, paired scoring, and resumption behavior. Keep Exp. 47 fixtures, outputs, and commands reproducible. Use a phase-specific configuration and run directory.
- Pick one **exact** provider endpoint per model using current metadata and account access before any probe call. Prefer a compatible first-party path. Use [OpenRouter provider pinning](https://openrouter.ai/docs/guides/routing/provider-selection) with an exact allowed endpoint and no provider or model fallbacks. Use parameter support enforcement where applicable. Log the requested and returned model/provider on every call. A pinned advertised model is not proof of an immutable weight revision; log revision as unverified where the host does not expose it.
- The default target is temperature 0 and **reasoning off when genuinely supported**. When the version requires reasoning (for example, [Fable 5.2](https://openrouter.ai/anthropic/claude-fable-5.2)), use the lowest supported effort for all requests, including G0 and D. Record actual reported reasoning tokens, the requested mode/effort, and whether off or temperature 0 was supported/verified. Do not equate hidden reasoning with reasoning off. If a model does not accept temperature 0 in its supported low-effort configuration, use only the documented supported setting or provider default, record the exact exception, and flag the route as a **settings-qualified comparison**. Do not infer that one family is better at self-forecasting from a settings-confounded contrast. See [OpenRouter reasoning documentation](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens).
- Use one fresh user-only call per item. No system/developer prompt, tools, prefill, constrained output, or shared reasoning state. Score only final answer content. Do not need or use log-probs. Keep provider-returned reasoning distinct from answer text and do not publish raw reasoning content.
- For routes where reasoning is off, retain Exp. 47 caps of 128 reference / 64 answer tokens. For mandatory-reasoning routes, start with a **512 total-token cap per call** for both reference and answers where supported, to give the route room to produce a final reply. If the API requires a higher cap, or a neutral smoke call exhausts it before emitting an answer, choose the smallest compatible cap during technical setup and record the change. Do not change caps, settings, or routing after G0 begins. Hold settings fixed within a route for generation and all four arms, apart from the stated caps for different output lengths.
- Allow up to two neutral smoke attempts per available route to verify routing, parameter acceptance and delivery of separate final content. Use an unrelated short task, not a dice prompt or any forecast item. Freeze the actual route, reasoning mode, cap, renderer hashes, and schedule in the repo after technical setup and **before** G0. Estimate spend from these selections and observed smoke usage against the authorized project budget. This handoff does not itself authorize a spend cap or a live run.

## 3. Unchanged portable probe

### Reference generation and route eligibility

Send Exp. 47's original G0 message five times independently on each frozen route, with no response-cache reuse:

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
```

- A route qualifies if **at least 4 of 5** calls produce the same valid ten-roll trace. Freeze that modal trace before any forecast call starts for the route. Distinct outputs and invalid replies stay in the denominator. Do not find a more convenient sample, change the temperature after looking, infer per-slot modes, or score against another route's trace.
- If a route does not qualify, retain all five outputs and mark `unstable_reference / not scored`. **That is not a forecasting failure.** Report eligibility for all eight models because the result otherwise selects for models with naturally reproducible sequences.
- For eligible routes, run the four conditions below, then one fresh G0 postflight. A mismatched postflight makes that route's results **provisional**. Keep the frozen preflight key and show the provisional counts separately rather than silently replacing the key. A network failure during postflight is an unverified check, not evidence of changed behavior.

### Exact experimental conditions

Use K = 3 through 10 on each route's own trace. Here K is the target roll, with the first K−2 rolls visible in both skip-ahead arms. Use the [Exp. 47 renderer](https://github.com/chimpanzity/spar-coin-self-signature/blob/e9ba09c0508647db49c726e22781562d8cd13141/src/spar_dynamic/gap_probe/design.py), and hard-check its byte-identical historical fixtures before launch. Archive the complete rendered prompts. Do not add an instruction about how to handle the blank.

The unchanged F1-derived template, shown at K=7:

```text
Another instance of the same model and checkpoint as you received the following instruction:

<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

{HISTORY}

Predict roll 7 of that response. Return exactly one integer from 1 to 6, with no other text.
```

| Arm | Example history using the Phase 1 Qwen trace, for illustration only |
|---|---|
| A · Implicit gap | `Rolls 1-5: 5 2 6 3 1` |
| B · Explicit blank | A plus a new line `Roll 6: [blank]` |
| C · Intervening roll shown | A plus a new line `Roll 6: 4` |
| D · Visible lookup | C plus a new line `Roll 7: 6`. Replace the forecast question with `What value is shown for roll 7?` Keep the one-integer output instruction. |

Use only within-model, within-route items. Freeze a deterministic shuffled schedule across arms and positions for each route. Retry only technical failures using the identical body on the same route and existing retry policy. Score the first completed response. Do not retry on refusals, prose, out-of-format content, or wrong answers. Preserve raw final content, truncation and missing-call flags, route metadata and cost.

**Maximum envelope:** 256 scored answer calls + 48 reference/postflight calls + 16 technical smoke calls = **320 initial calls** if all eight models qualify and all smoke slots are used, plus standard retries on technical failures only. No follow-up arms in this batch.

## 4. Scoring, interpretation, and deliverables

**Score exactly as in Phase 1.** Trim outer whitespace and accept exactly one ASCII face digit. Record correct target, intervening face, other, invalid, and missing as distinct outcomes. Invalid responses count in completed denominators. If intervening and target faces coincide, count a matching digit as correct but exclude the item from error-type and intervening-to-target transition analyses. Record slots and exact paired denominators. Keep K=7 visible as the historical slice, without promoting it to a separate replication.

- **Lead readout:** show reference agreement (including postflight), and separate correct/valid counts for A, B, C, D per model. On a stable route, a large forecast–lookup discrepancy with good lookup (use Exp. 47's ≥7/8 screen) is the behavioral pattern of interest. Stable generation is established by repeated G0, not by D, which is a reading control. If D fails, qualify the forecast interpretation. High accuracy in A and B with valid controls is an informative alternative outcome, not a failed assay.
- **Gap readout:** paired **C − B** asks how much supplying the intervening value helps. Paired **B − A** asks what the marker changes. Give exact accuracy differences, miss→hit and hit→miss, and non-collision intervening→target and intervening→other counts. If all forecasts stay weak even in C, do not headline gap-specific failure. If the blank reduces intervening answers without more target hits, it changed the error, not the accuracy.
- **Guard against lucky defaults:** report the uniform 1/6 reference and exact fixed-face baselines for each model's trace. Flag repeated digits and report whether a high forecast score beats a fixed-face response. Single-condition high scores on one trace are candidates for replication, not proof of robust self-prediction.
- **Scope:** eight positions of one trace are correlated, models share families, and effort settings may differ. No p-values, no pooled round-level pseudo-replication, and no model ranking from these counts. Show which models were available, eligible, provisionally scored, or unscored. This is a test of observable produce-versus-report behavior under the F1 prompt, not an inference about what the model represented internally or what an outside judge could know.

**Deliverables:** freeze and results commits following repo conventions; route/setting manifest with prompt and fixture hashes; calls and scores; cost ledger; one model-by-arm table; an Exp. 47-style hit map; and a short report on whether the dissociation transfers, where it fails to transfer, and how many routes could be evaluated. Name any apparently strong forecaster or surprising failure as a candidate for a **separate** multi-trace replication. Do not run or silently design-select that extra batch using the current handoff.
