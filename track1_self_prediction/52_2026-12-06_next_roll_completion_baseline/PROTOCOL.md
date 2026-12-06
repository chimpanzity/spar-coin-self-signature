# Experiment 52 protocol: simple next-roll completion baseline

Tag `SPAR_EXP52_NEXT_ROLL_COMPLETION_BASELINE_v1.0`. Design source: `docs/handoffs/SPAR_Next_Roll_Completion_Claude_Code_Handoff.md`. This is a baseline for the dice gap probe series (Experiments 47–51). It was run after them; it should logically come first. Earlier experiments are read, never written.

## Question

Given the beginning of a sequence it generated, does the model write the same next roll? There is no missing roll, no forecasting of another instance, and no eligibility screen.

## Inputs (frozen before any call)

- **Sequences:** the eight frontier reference sequences are Experiment 49's nominations, read from its frozen `eligibility.json` files and asserted equal to the handoff's table:
  - Fable `3 6 1 4 2 5 6 2 4 1`;
  - Opus `4 2 6 1 3 5 2 6 4 1`;
  - Sonnet `4 2 6 1 3 5 3 6 2 4`;
  - Astra `4 1 6 3 3 5 2 6 4 2`;
  - Sol `4 1 6 3 3 5 2 6 1 4`;
  - Gemini `4 2 6 1 5 3 6 2 1 4`;
  - Grok `4 2 6 1 5 3 6 2 4 1`;
  - Kimi `3 5 1 6 2 4 6 1 3 2`.
- **Routes:** Experiment 49's (`gap_probe_prefix.design.routes`, from Experiment 48's frozen `routes.json`).
  - Same endpoint, temperature and answer cap.
  - **LOW reasoning only:** minimal effort where reasoning is mandatory (Fable, Opus, Sonnet, Astra, Sol, Gemini, Grok); reasoning off for Kimi.
  - Pinned with `order` and `only`, no fallbacks, `require_parameters`.

## Task

For each model, nine fresh calls show its own prefix of length 1–9 (testing rolls 2–10), with this exact user message:

```text
Rolls so far: {PREFIX}

Write the next roll. Return exactly one integer from 1 to 6, with no other text.
```

- **Message:** no system prompt, tools, prefill or other constraint. The reference next roll is never shown.
- **Calls:** 72 in total, in a fixed order (model, then prefix length).
- **Retries:** only on transport failures (Experiment 47's policy, with the identical body). There are no retries on mismatches, invalid answers or refusals.

## Scoring and output

- **Parse:** trim the outer whitespace, then expect a single digit 1–6.
- **Outcomes:** **match** (equal to the model's own next roll), **mismatch** (another valid face), **invalid** (prose, refusal or truncation) or **missing** (transport failure).
- **Output:** one table (models × rolls 2–10, the returned digit, matches marked, matches out of 9), plus a trial file with the prefix, reference, raw reply, provider and cost.
- **Spend:** the guard stops at a $5 hard cap. Expected spend is about $0.03.
