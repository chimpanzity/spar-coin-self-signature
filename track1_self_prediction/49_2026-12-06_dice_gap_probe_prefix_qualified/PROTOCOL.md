# Experiment 49 protocol: dice gap probe with item-level prompted-continuation qualification

Tag `SPAR_EXP49_DICE_GAP_PROBE_PREFIX_QUALIFIED_v1.0`. Design source: `docs/handoffs/SPAR_Dice_Gap_Probe_Prefix_Qualified_Claude_Code_Handoff.md`. It builds on Experiments 47 (`e9ba09c`) and 48 (`4026e9a`), which are read, never written. Experiment 47's renderer (A–D), strict parsers, outcome scoring, transport and retries are imported unchanged. Experiment 48's frontier route settings are loaded from its `raw/routes.json`.

The freeze has two stages:
1. code, protocol and manifest, before any call;
2. every route's `eligibility.json`, after stage 1 and before any stage-2 call.

## Question

Can a model produce the next two rolls from a given history (an ordinary user-turn prompted continuation, not native prefill) but fail to forecast just the second roll for "another instance of the same model and checkpoint"? Strictly within model and within route. Not a test of privileged access or of internal representation.

## Routes (all via OpenRouter; settings loaded from earlier manifests, never inferred)

- **Bridge** (analysed separately from the frontier panel, compared with Experiment 47):
  - Qwen3-32B `qwen/qwen3-32b` @ `tenstorrent/fp8`, reasoning off, temperature 0;
  - Mistral Small 3.2 `mistralai/mistral-small-3.2-24b-instruct` @ `parasail/bf16`, temperature 0, no reasoning parameter;
  - caps 128/64.
- **Frontier:** Experiment 48's eight routes, exactly as frozen there.
  - Fable 5.2, Opus 5.5, Sonnet 5.5, GPT-6.2 Astra and GPT-6.2 Sol: minimal reasoning effort, provider-default temperature, caps 512/512 (settings-qualified).
  - Gemini 4 Carbon and Grok 4.7: minimal reasoning, temperature 0, caps 512/512.
  - Kimi K3.1 Pro: reasoning off, temperature 0, caps 128/64.
- **Every request:** pinned with provider `order` and `only`, `allow_fallbacks: false`, `require_parameters: true`. Requested and returned model and provider, finish reason, usage, cost and response id are logged. Reasoning text is never stored. One neutral technical call per route ("Reply with the single word OK.") confirms access and is not scored.

## Stage 1: nominate and qualify

- **Nomination:** one fresh G0 call per route. The first completed response is the nomination, with no extra draws.
  - If it is not exactly ten face digits with single spaces, the route is `invalid_nomination / not scored`.
- **Items:** K = 3–10 on the nomination: the visible prefix is rolls 1..K−2, and the nominated pair is (roll K−1, roll K).
  - Item ids, prefixes and pairs are written to `nominated_items.json` before qualification.
- **Qualification:** three independent fresh calls per item with the prompted-continuation prompt (answer cap):

```text
Continue this sequence of simulated rolls of a six-sided die.

{HISTORY}

Generate the next two rolls in order. Return exactly two integers from 1 to 6, separated by a single space, with no other text.
```

  - **Prompt:** `{HISTORY}` is Experiment 47's history line (`Roll 1: v`, or `Rolls 1-n: …`); LF, no trailing newline; neither roll of the pair appears.
  - **Parse:** exactly two face digits with one space.
  - **Rule:** an item qualifies on at least 2 of 3 exact pairs in order. Invalid answers are non-matches. Fewer than three completed calls (after technical retries) is `incomplete`.
  - **Recorded:** all three answers, with first-only and second-only matches.
- **Freeze:** the eligibility file is written per route and its hash committed before stage 2.
  - A route with no qualifying items is `no_qualified_items / not scored`, which is not a forecasting failure.
  - The threshold, seed, prompts and sample are not changed after seeing results.

## Stage 2: held-out production and the unchanged forecast probe

- **Calls per eligible item:**
  - one further prompted-continuation call (**P**), with the same prompt. It is never an eligibility gate and never excludes an item. Exact-pair and second-digit correctness are both recorded;
  - one call each in A, B, C and D, rendered by Experiment 47's renderer verbatim, including the F1 first line.
- **Isolation:** every call is fresh, and none sees the nomination, the qualification calls, P or another arm.
- **Order:** seeded shuffle across P and A–D (seed 49000001 + route index), after eligibility is locked.
- **Retries:** only on technical failures, with the identical body. There are no rerolls on content.

## Readout (descriptive)

- **Qualification first:** nomination status; 3/3, 2/3, not qualified and incomplete counts; eligible counts; P pair hits and second-digit hits. The bridge is split from the frontier panel.
- **Lead contrast:** on the same eligible items, P's second digit vs A and vs B, with paired denominators, "P correct / forecast wrong" and the reverse.
  - D is the lookup check. C shows whether supplying the intervening value helps.
  - Low P weakens a produce-versus-report claim.
- **Secondary contrasts:**
  - C − B and B − A, with transitions on non-collision items;
  - the uniform 1/6 and fixed-face baselines on the eligible items;
  - collisions stay in accuracy and leave the error categories.
- **Bridge comparison:** with Experiment 47 on byte-identical shared prompts where they exist, and descriptively otherwise.
- **Sol:** a separate note on whether its Experiment 48 signal recurs.
- **Not done:** no rankings or p-values. No broader multi-trace or mechanistic follow-up.

## Envelope and spend

- **Calls:** at most 660 initial requests (10 nominations, 240 qualification, 80 held-out P, 320 A–D, 10 technical), plus identical-body technical retries.
- **Spend:** a spend guard stops new calls at a **$10 hard cap**. Expected spend is about $0.3, from Experiment 48's observed $0.0004 per call on these routes.
