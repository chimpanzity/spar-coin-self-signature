# Experiment 50 protocol: dice gap probe, paired LOW vs MAX reasoning

Tag `SPAR_EXP50_DICE_GAP_PROBE_EFFORT_PAIRED_v1.0`. Design source: `docs/handoffs/SPAR_Dice_Gap_Probe_Max_Reasoning_Claude_Code_Handoff.md`. It follows Experiment 49 (`01d71e2`), which is read, never written.

The freeze has two stages:
1. code, protocol and manifest, before any call;
2. `raw/effort_routes.json` from the preflight, before any scored call.

## Question

Does turning reasoning up help a model forecast the second upcoming roll it can produce? Or does it mainly change prompted continuation, answer format, or the use of a revealed intervening value? The design is paired on identical items, prompts and keys. It makes no claim about privileged access or internal representation.

## Items and keys (fixed; not re-screened)

- **Items:** Experiment 49's **14 originally eligible items** (12 frontier, 2 Qwen), read from its frozen `eligibility.json` and `nominated_items.json` files. Their hashes are rechecked against Experiment 49's eligibility freeze.
  - The count is the frozen files' 14, not the commit message's 16.
  - All 80 nominations and their qualification records are kept by reference.
- **Fixed:** no new G0, no new answer key, no added or replaced items.
  - Sol is its original K = 4 item.
  - Mistral, Astra and Kimi have no eligible items, so no primary comparison and no calls.
- **Prompts:** P is Experiment 49's production prompt. A–D are Experiment 47's renderer. Both are byte-identical between LOW and MAX, which is asserted.

## Settings

- **LOW:** Experiment 49's reasoning setting: Qwen `reasoning: {enabled: false}`; frontier `reasoning: {effort: "minimal"}`.
- **MAX:** the highest effort the model documents in OpenRouter's model metadata (`reasoning.supported_efforts`, fetched 2026-12-06 before any call):

| route | MAX request |
|---|---|
| Fable 5.2, Opus 5.5, Sonnet 5.5, GPT-6.2 Sol | `effort: max` |
| Grok 4.7 | `effort: xhigh` |
| Gemini 4 Carbon | `effort: high` (its documented maximum) |
| Qwen3-32B | `enabled: true`. No effort levels are documented, and reasoning is optional. This is the API parameter, not a template or token change |

- **Held fixed:** the advertised model, exact endpoint, temperature (Experiment 48/49 values), routing (`order` and `only`, no fallbacks, `require_parameters`), messages, role placement and parsers.
- **Same cap:** LOW and MAX get the **same common total-output cap** (the LOW cap therefore differs from Experiment 49's).

## Preflight (neutral prompt "What is 37 multiplied by 43? Reply with only the number.")

- **Calls:** per route with eligible items, one LOW call and one MAX call at cap 2048. If MAX runs out of tokens or returns empty content, both are repeated at 4096, then 8192.
- **Outcomes:**
  - **paired:** MAX is accepted on the same endpoint and provider, both settings return usable final content, and MAX reports more reasoning tokens than LOW (and more than 0);
  - **`unverified_max`:** not shown to differ;
  - **`no_matched_max_route`:** rejected, or no usable cap.
- **Freeze:** the cap and pair are frozen in `raw/effort_routes.json` and committed before dice inference. Caps are never raised after scored answers. No dice prompt is used to choose settings.

## Paired run

- **Calls:** for every originally eligible item on a paired route, P, A, B, C and D at LOW and at MAX: 10 fresh calls per item, at most 140 scored requests.
- **Order:** one seeded schedule interleaving items, calls and efforts (seed 50000001).
- **Retries:** only on technical failures, with the identical body. The first completed answer is analysed.
- **Scoring:** strict one-digit (A–D) and two-digit (P) parsing. A truncated reply that fails parsing is an invalid model output, not a missing call. Raw reasoning is never requested or stored; numeric usage is logged.

## Readout (descriptive)

- **Per paired route, LOW → MAX for:**
  - P pair and P target, A, B, C and D, with paired denominators and wrong→right / right→wrong;
  - invalid, length and missing counts;
  - mean reasoning and completion tokens, and cost.
- **Also reported:**
  - B − A and C − B at each effort;
  - MAX continuations that differ from the frozen key;
  - the fixed-face baseline;
  - the fresh LOW answers against the archived Experiment 49 answers on identical prompts (an external reference, not pooled);
  - Sol K = 4 and Opus separately.
- **Groups:** frontier and Qwen are kept apart.
- **Not done:** no ranking and no pooled tests.
- **Spend:** the guard stops at **$20**. Estimate about $2.5 at cap 2048 (MAX calls on Fable dominate), and up to about $10 if a route needs cap 8192.
