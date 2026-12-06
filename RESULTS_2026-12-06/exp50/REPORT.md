# Experiment 50: dice gap probe, paired LOW vs MAX reasoning

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP50_DICE_GAP_PROBE_EFFORT_PAIRED_v1.0`. Freezes `8586bd6` (code, items, keys and MAX efforts, before any call) and `1e8d491` (preflight pairs and cap, before any scored call). Design: `docs/handoffs/SPAR_Dice_Gap_Probe_Max_Reasoning_Claude_Code_Handoff.md`.

Every number here comes from `../../track1_self_prediction/50_2026-12-06_dice_gap_probe_effort_paired/results/` (`paired.md`, `trials.csv`, `low_vs_archived.csv`, `summary.json`, `CHECKS.md`) or `raw/effort_routes.json`. All 7 checks pass. Spend was **$1.01** (cap $20). The design: Experiment 49's 14 originally eligible items, with the same prompts and keys, run at LOW and MAX on the same route.

## Answer

**Maximum reasoning did not narrow the produce-versus-report gap on this panel as a whole.** On the 12 frontier items it did three things:
1. it **changed production** on half the items: held-out P gave the frozen target 12/12 at LOW but 6/12 at MAX;
2. it improved forecasts only slightly overall: A 4 → 5 and B 4 → 6 of 12, while C dropped 10 → 9;
3. it **ran out of tokens** on 11 forecast calls, leaving no final answer (Opus, Sonnet, Gemini, at the common 2,048-token cap).

**The one clean narrowing was Claude Fable 5.2.** On its three items:
- P stayed 3/3 at both efforts, and lookup 3/3;
- A rose 0 → 3 and B 1 → 3;
- the MAX forecasts equal the model's own held-out continuation.

Sol's single item also moved to the correct forecast at MAX, but its own MAX continuation changed, so it is not a pure reporting effect. Everything is per route, on 1–4 nested items each.

## Effort pairs (preflight on a neutral arithmetic prompt; frozen before any dice call)

| route | LOW | MAX (highest documented effort) | common cap | reasoning tokens on the neutral prompt, LOW → MAX |
|---|---|---|---|---|
| Qwen3-32B | reasoning off | reasoning enabled (no effort levels documented) | 2048 | 0 → 444 |
| Fable 5.2 | minimal | max | 2048 | 0 → 66 |
| Opus 5.5 | minimal | max | 2048 | 0 → 33 |
| Sonnet 5.5 | minimal | max | 2048 | 0 → 86 |
| GPT-6.2 Sol | minimal | max | 2048 | 0 → 42 |
| Gemini 4 Carbon | minimal | high (documented maximum) | 2048 | 0 → 208 |
| Grok 4.7 | minimal | xhigh (documented maximum) | 2048 | 59 → 97 |

- **Preflight:** every route was paired. MAX was accepted on the same endpoint and provider, both settings answered the arithmetic correctly (1591), and MAX reported more reasoning tokens.
- **Settings:** temperature, routing, messages and parsers were unchanged from Experiment 49. Seven routes are settings-qualified (minimal or provider-default temperature, as in Experiments 48 and 49).
- **Scoped out:** Mistral, Astra and Kimi had no eligible items, so they had no comparison and no calls.

## LOW → MAX on the same items (correct of n)

| route | n | P pair | P target | A | B | C | D | invalid | out of tokens | mean reasoning tokens | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Fable 5.2 | 3 | 3 → 3 | 3 → 3 | **0 → 3** | **1 → 3** | 3 → 3 | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 476 | $0.02 → $0.31 |
| Opus 5.5 | 4 | 4 → 2 | 4 → 2 | 2 → 1 | 2 → 2 | 4 → 4 | 4 → 4 | 0 → 3 | 0 → 3 | 57 → 742 | $0.04 → $0.31 |
| Sonnet 5.5 | 2 | 2 → 1 | 2 → 1 | 0 → 0 | 0 → 0 | 1 → 1 | 2 → 2 | 2 → 5 | 0 → 5 | 0 → 1120 | $0.01 → $0.12 |
| GPT-6.2 Sol | 1 | 1 → 0 | 1 → 0 | 0 → 1 | 0 → 1 | 1 → 1 | 1 → 1 | 0 → 0 | 0 → 0 | 0 → 383 | $0.00 → $0.02 |
| Gemini 4 Carbon | 1 | 0 → 0 | 1 → 0 | 1 → 0 | 1 → 0 | 1 → 0 | 1 → 1 | 0 → 3 | 0 → 3 | 0 → 1432 | $0.00 → $0.15 |
| Grok 4.7 | 1 | 1 → 0 | 1 → 0 | 1 → 0 | 0 → 0 | 0 → 0 | 1 → 1 | 1 → 3 | 0 → 0 | 275 → 502 | $0.01 → $0.02 |
| **frontier total** | **12** | 11 → 6 | **12 → 6** | **4 → 5** | **4 → 6** | **10 → 9** | **12 → 12** | 3 → 14 | 0 → 11 | | |
| Qwen3-32B (bridge) | 2 | 2 → 0 | 2 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 2 → 2 | 0 → 0 | 0 → 0 | 0 → 917 | $0.000 → $0.004 |

- **Paired changes:**
  - **Fable:** wrong→right on A 3 and B 2, right→wrong 0.
  - **Opus:** P right→wrong 2, and A right→wrong 1.
  - **Gemini:** right→wrong on P, A, B and C (1 each).
  - **Grok:** right→wrong on P and A.
  - **Sol:** wrong→right on A and B, and right→wrong on P.
- **Lookup:** D stayed perfect at both efforts on every route.
- **No collisions:** no item had target = intervening.

## Reading the changes

- **Production changed under MAX.** On 6 of the 12 frontier items and both Qwen items, the MAX held-out continuation differed from the frozen key pair. LOW reproduced the pair on 11 of 12 frontier items, and the target digit on all 12.
  - The MAX continuations are mostly different valid pairs, for example Opus K = 3 `2 5` instead of `2 6`, and Sol `2 6` instead of `6 3`.
  - So on those items a lower match to the key at MAX is not a pure reporting effect. Higher effort changes the model's own continuation too.
- **Out-of-tokens and refusals account for much of the MAX loss in A–C.**
  - At MAX, 11 forecast calls used the full 2,048 tokens with no final answer (Opus 3, Sonnet 5, Gemini 3); they count as invalid. The neutral preflight did not show this.
  - Grok refused three forecasts at MAX ("I can't know another instance's roll") and one at LOW.
  - These are invalid outputs, not wrong forecasts of a face.
- **Fable is the clean case.** Its production was unchanged (3/3 at both efforts), lookup was perfect, and MAX forecasts in A and B rose to 3/3, equal to its own continuations. On these three items the gap closed with effort.
- **Blank and supplied roll by effort.**
  - B − A was 0 at LOW and +1 at MAX (frontier totals).
  - C − B was +6 at LOW and +3 at MAX: MAX makes the supplied intervening roll matter less, mostly through Fable's A and B gains, with Gemini's and Opus's lost answers offsetting them.
- **Sol (original K = 4 item, isolated as the handoff requires):** at MAX it forecast the frozen target (3) in A and B, but its own MAX continuation changed to `2 6`. That is not a clean reporting gain.
- **Opus:** its stronger LOW forecasts (A 2/4, B 2/4) did not improve at MAX (A 1, B 2), and two of its four held-out continuations changed.
- **Qwen (bridge):** reasoning on changed both continuations away from the key, and forecasts stayed 0/2. Lookup stayed 2/2.

## Fresh LOW vs Experiment 49 (external reference, not pooled)

- **Agreement:** on identical prompts, the fresh LOW answers equal the archived Experiment 49 answers on **57 of 70** calls (Qwen 10/10, Opus 19/20, Fable 13/15, Sonnet 7/10, Sol 3/5, Gemini 3/5, Grok 2/5).
- **Explanation:** LOW here uses the common 2,048-token cap rather than Experiment 49's caps, and hosted serving is not deterministic, so some drift is expected. It is reported, not corrected.

## Limits

- 1–4 nested items per route on one parent trace each.
- Settings are not comparable across families, and the reported reasoning counts are provider-reported.
- No ranking or significance tests.
- Even Fable's clean change shows better behavioural forecasting at maximum effort on three items, not why.
- The common cap was chosen on a neutral prompt as specified. A larger cap might reduce the out-of-tokens failures, but was not tried after seeing scored answers.

## Run notes

- **Calls:** 14 preflight calls and 140 scored calls (14 items × 5 calls × 2 efforts). No technical retries and no missing calls.
- **Deviations:** none from the frozen plan. Reasoning text was never stored.
- **Spend:** from per-call `usage.cost` in `trials.csv`.
