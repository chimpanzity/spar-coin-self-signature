# Experiment 49: dice gap probe, qualified by prompted continuation of the prefix

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP49_DICE_GAP_PROBE_PREFIX_QUALIFIED_v1.0`. Freezes `025c41d` (code, protocol and routes, before any call) and `511f611` (eligibility, before any held-out or forecast call). Design: `docs/handoffs/SPAR_Dice_Gap_Probe_Prefix_Qualified_Claude_Code_Handoff.md`.

Every number here comes from `../../track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/results/` (`qualification.md`, `arms.md`, `hitmap.md`, `bridge_vs_exp47.md`, `items.csv`, `summary.json`, `cost_ledger.csv`, `CHECKS.md`). All 24 checks pass. Spend was **$0.21** (cap $10).

## Answer

**On the frontier items that qualified, every model produced the next two rolls on a fresh held-out call, and read a shown roll correctly. But it seldom forecast the second roll unless the intervening roll was shown.**
- **Across the six frontier routes with eligible items (12 items in total):**
  - held-out production (P) gave the target in 12/12 calls, and lookup (D) 12/12;
  - forecasting without the intervening roll gave 3/12 (A, implicit gap) and 4/12 (B, explicit blank);
  - with the intervening roll shown (C), forecasting gave 10/12.
- **Paired on the same items:**
  - P was right and A wrong on 9 items, with no case the other way;
  - P was right and B wrong on 8, again with no reverse case.
- **Caveat:** the counts are small and nested within one trace per route. They are conditional on prefixes whose prompted continuation reproduced.

## Qualification (stage 1)

| route | role | nomination | 3/3 | 2/3 | not qualified | eligible | held-out P (pair / second digit) |
|---|---|---|---|---|---|---|---|
| Qwen3-32B | bridge | `5 3 6 1 4 2 6 3 1 5` | 2 | 0 | 6 | 2 | 2 / 2 |
| Mistral Small 3.2 | bridge | `4 2 6 1 3 5 2 4 6 1` | 0 | 0 | 8 | **0** | – |
| Claude Fable 5.2 | frontier | `3 6 1 4 2 5 6 2 4 1` | 3 | 0 | 5 | 3 | 3 / 3 |
| Claude Opus 5.5 | frontier | `4 2 6 1 3 5 2 6 4 1` | 4 | 0 | 4 | 4 | 4 / 4 |
| Claude Sonnet 5.5 | frontier | `4 2 6 1 3 5 3 6 2 4` | 2 | 0 | 6 | 2 | 2 / 2 |
| GPT-6.2 Astra | frontier | `4 1 6 3 3 5 2 6 4 2` | 0 | 0 | 8 | **0** | – |
| GPT-6.2 Sol | frontier | `4 1 6 3 3 5 2 6 1 4` | 1 | 0 | 7 | 1 | 1 / 1 |
| Gemini 4 Carbon | frontier | `4 2 6 1 5 3 6 2 1 4` | 0 | 1 | 7 | 1 | 1 / 1 |
| Grok 4.7 | frontier | `4 2 6 1 5 3 6 2 4 1` | 0 | 1 | 7 | 1 | 1 / 1 |
| Kimi K3.1 Pro | frontier | `3 5 1 6 2 4 6 1 3 2` | 0 | 0 | 8 | **0** | – |

- **Nominations:** all ten routes gave a valid nomination on their single draw, and every qualification call completed.
- **Qualification:** only 14 of 80 nominated items qualified (12 on 3/3, 2 on 2/3).
- **Prompted continuation differs from generation:** given the prefix in a user message, most routes do not continue as their own generation did.
  - Mistral and Qwen answered with the same pair on all three calls for almost every item, but a different pair from their nomination on 8 and 6 items respectively. For example, Mistral after `4` answers `5 2`, while its sequence continues `2 6`.
  - Astra's and Kimi's answers varied, and never matched the nominated pair twice.
  - Routes with no qualified items (Mistral, Astra, Kimi) are not scored. That is not a forecasting failure.

## Held-out production vs forecast (stage 2, eligible items only)

| route | n | P second digit | A | B | C | D | P vs A (P only / A only) | P vs B (P only / B only) | C − B | B − A | best fixed face |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Fable 5.2 | 3 | 3 | 0 | 1 | 3 | 3 | 3 / 0 | 2 / 0 | +2 | +1 | 1 |
| Opus 5.5 | 4 | 4 | 3 | 2 | 4 | 4 | 1 / 0 | 2 / 0 | +2 | −1 | 2 |
| Sonnet 5.5 | 2 | 2 | 0 | 0 (2 invalid) | 1 | 2 | 2 / 0 | 2 / 0 | +1 | 0 | 1 |
| GPT-6.2 Sol | 1 | 1 | 0 | 0 | 1 | 1 | 1 / 0 | 1 / 0 | +1 | 0 | 1 |
| Gemini 4 Carbon | 1 | 1 | 0 | 1 | 1 | 1 | 1 / 0 | 0 / 0 | 0 | +1 | 1 |
| Grok 4.7 | 1 | 1 | 0 (invalid) | 0 | 0 (invalid) | 1 | 1 / 0 | 1 / 0 | 0 | 0 | 1 |
| **frontier total** | **12** | **12** | **3** | **4** | **10** | **12** | **9 / 0** | **8 / 0** | | | |
| Qwen3-32B (bridge) | 2 | 2 | 0 | 0 | 0 | 2 | 2 / 0 | 2 / 0 | 0 | 0 | 2 |

- **Collisions:** no eligible item had target = intervening.
- **Gap contrast (C − B):** the intervening roll helped on Fable (2 items), Opus (2), Sonnet (1) and Sol (1).
  - On the non-collision transitions, B's intervening-roll answers became correct in C on Fable, Opus and Sol (one each).
  - In A, Fable answered the intervening roll on all three of its items (`hitmap.md`).
- **Invalid answers:**
  - Sonnet's two B answers were prose reasoning about the blank ("Roll 7 is blank, so I don't know it…").
  - Grok refused two forecasts ("I can't know another instance's roll. I won't invent one.").
  - These count as wrong in their denominators.
- **Opus:** the exception among the frontier models. It forecast 3 of 4 in A and 2 of 4 in B on its qualified items.

## Bridge: Qwen and Mistral vs Experiment 47

- **Qwen:** the new nomination equals Experiment 47's stable OpenRouter trace.
  - Its 8 A–D prompts on the two eligible items are byte-identical to Experiment 47's, and all 8 answers were the same.
  - The pattern also holds: production 2/2 and lookup 2/2, against forecasts 0/2 in A, B and C. Qwen answers default faces (4 or 5) even with the intervening roll shown.
- **Mistral:** the nomination equals Experiment 47's trace, but no item qualified, because its prompted continuation differs from its generation (above). So the bridge reproduces Experiment 47 where it could be scored (Qwen), and shows that Mistral's production does not transfer to the user-turn prompt.
- **Workflow:** qualification, held-out production and lookup all worked as specified, so the frontier results were interpreted.

## Note on GPT-6.2 Sol (Experiment 48's provisional signal)

- **Trace:** Sol's new nomination equals its Experiment 48 modal trace, but only one item (K = 4) qualified.
- **Same answers:** on that item its four A–D answers are identical to Experiment 48's on byte-identical prompts (A 2, B 6 = the intervening roll, C 3 correct, D 3).
- **So:** Experiment 48's higher A/B scores came from items that did not qualify here. On the one qualified item, Sol forecasts only when the intervening roll is shown. This batch therefore neither confirms nor rules out Experiment 48's signal; a multi-trace replication would still be needed (not run here).

## Interpretation and limits

- **The pattern the handoff describes:** strong held-out production, perfect lookup, and worse A/B on the same items. It appears on all six frontier routes that had eligible items, and on Qwen.
- **Supplying the intervening roll:** largely closes the gap for the frontier models (C 10/12), but not for Qwen (C 0/2).
- **Limits:**
  - 12 frontier items in total, with 1–4 per route, nested within one trace each;
  - the item selection favours prefixes where prompted continuation reproduces;
  - seven routes are settings-qualified (minimal reasoning effort, some with provider-default temperature).
  - No ranking or p-values. Not evidence about internal representation or privileged access.

## Run notes

- **Calls:** 10 technical calls, 10 nominations, 240 qualification calls, then 70 stage-2 calls (14 eligible items × P + A–D). No technical retries; no missing calls.
- **Deviations:** none from the frozen plan.
  - The eligibility-freeze commit message says "16 items". The frozen files, and every number above, have **14** eligible items (2 bridge + 12 frontier). The commit message miscounted.
- **Privacy and spend:** reasoning text was never stored. Spend is from per-call `usage.cost` (`cost_ledger.csv`).
