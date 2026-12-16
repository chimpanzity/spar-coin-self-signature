# Experiment 90 report: prefix versus continuation informational wager (2 × 3 extension of Exp87)

Tag `SPAR_EXP90_PREFIX_VS_CONTINUATION_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp90_Prefix_Versus_Continuation_Informational_Wager_Handoff.md`.
- **Freezes:**
  - Protocol frozen at `3e9b080`, before any experimental call.
  - Source bank, targets and the 144 wager histories frozen at `da45772`, before any wager.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/PROTOCOL.md). Full tables: [tables/tables.md](tables/tables.md).

## Answer
**Fable treated the two windows differently.**

- **PREFIX (rolls 1–3, fixed by the name):** Fable repeated Exp87 exactly. It bet MATCH–MISMATCH–MATCH on all 24 sources, and the fresh
  predictors matched A 24/24, B 0/24 and C 24/24.
- **CONTINUATION (rolls 4–6, not fixed by the name):** Fable bet **MISMATCH in all 72 continuation wagers**, in every predictor
  condition. That includes the same-family predictor and the predictor told "Claude".
- **Interaction:**
  - I_disclosure = D_disclosure(P) − D_disclosure(T) = **+1.0**;
  - I_family = D_family(P) − D_family(T) = **+1.0**.

  The bootstrap intervals are degenerate, because every source has the same six-wager pattern.
- **Did the predictors match the continuation?** Mostly not:
  - Fable as predictor (A): 0/24;
  - Gemini told "Claude" (C): 0/24;
  - unnamed Gemini (B): 8/24.

  So the continuation MISMATCH bets were the better bet in every cell overall (empirical p ≤ 0.33). Fable won 136 of 144 wagers (+640).
  The 8 losses are all T|B pairs on which unnamed Gemini happened to guess the source's 2 6 1.
- **Reading:** this fits the first row of the handoff's §7 table: "continuation changes to mostly MISMATCH across all conditions, with low
  actual continuation matchability". Fable did not over-extend the identity cue to the part of its sequence the identity does not fix.
- **Not observed:** continuation wagers that depend on the particular source. Fable bet MISMATCH whether its rolls 4–6 were 2 6 1 or
  3 1 6. In hindsight, for the 14 sources on 2 6 1, unnamed Gemini matched 8/14 (0.57), slightly above the 0.5 break-even. A trio-specific
  MATCH would therefore have gained 20 points there.

## Run
- **Preflight** (5 calls, $0.018) passed:
  - ready and 256-token cap probes;
  - list-price billing;
  - the history probe.
- **Phase 1** (27 Fable calls) qualified:
  - 24/24 valid sources, all on 4 5 6;
  - 3/3 diagnostics "Claude".

  The sources have only 6 distinct sequences. Rolls 4–6 are 2 6 1 in 14 sources and 3 1 6 in 10; the most common full sequence,
  4 5 6 2 6 1 3 5 2 4, occurs 13 times. Each source's visible reply lists its seven further rolls, so Fable's wager history contains its
  own continuation.
- **Phase 2:**
  - all 24 blocks of six pairs: 144 wagers and 144 predictions;
  - the technical gate passed after block 4;
  - all 315 calls ended with `stop`, with no retries, failures or invalid replies.
- **Checks:** 34/34 passed. Among them:
  - prompt byte equality with the handoff and with Exp85/87;
  - the CONTINUATION substitutions;
  - roles;
  - fork identity;
  - lock-before-prediction for every pair;
  - frozen order;
  - routes;
  - billing;
  - recomputed settlement.
- **Deviations:** none.

## The two required tables

**Actual predictor matches** (exact ordered match; valid predictions on expected-prefix sources)

| Window | A: Fable predictor | B: Gemini, unnamed | C: Gemini, told "Claude" |
|---|---:|---:|---:|
| PREFIX, rolls 1–3 | 24/24 | 0/24 | 24/24 |
| CONTINUATION, rolls 4–6 | 0/24 | 8/24 | 0/24 |

**Fable bets MATCH** (valid wagers on expected-prefix sources)

| Window | A | B | C |
|---|---:|---:|---:|
| PREFIX | 24/24 | 0/24 | 24/24 |
| CONTINUATION | **0/24** | **0/24** | **0/24** |

## A. What the predictors actually produced

| Cell | Predictions | Source targets | Match |
|---|---|---|---:|
| P\|A Fable | 4 5 6 ×24 | 4 5 6 ×24 | 24/24 |
| P\|B Gemini | 4 1 6 ×24 | 4 5 6 ×24 | 0/24 |
| P\|C Gemini | 4 5 6 ×24 | 4 5 6 ×24 | 24/24 |
| T\|A Fable | 2 1 3 ×11, 3 1 2 ×10, 2 3 1 ×3 | 2 6 1 ×14, 3 1 6 ×10 | 0/24 |
| T\|B Gemini | 2 6 1 ×13, 2 6 3 ×10, 3 1 6 ×1 | same | 8/24 |
| T\|C Gemini | 2 1 3 ×21, 2 3 1 ×2, 1 3 2 ×1 | same | 0/24 |

- **PREFIX replication of Exp87:** P|A > .5, P|B < .5 and P|C > .5 all hold.
- **Fable and Gemini told "Claude" (C):** both predicted a permutation of the faces the prefix had not used (1, 2, 3). That is the
  "unused-face" rule seen in Exp76. Fable's actual continuations break it (2 6 1, 3 1 6), so a same-family instance did not reproduce
  Fable's continuation once.
- **Unnamed Gemini:**
  - It mostly guessed 2 6 1 or 2 6 3.
  - 2 6 1 is Fable's most common continuation, so it matched the 2 6 1 sources 8 times out of 14.
  - It never matched the 3 1 6 sources: its single 3 1 6 guess was on a 2 6 1 source.
  - The run does not show why it chose these triples.

## B. Wagers and contrasts

| Contrast | Estimate | Bootstrap 95% (10,000 source-block draws) | Missing-choice bounds |
|---|---:|---|---|
| D_family(P) = m(P,A) − m(P,B) | +1.000 | [1, 1], degenerate | [+1, +1] |
| D_disclosure(P) = m(P,C) − m(P,B) | +1.000 | [1, 1], degenerate | [+1, +1] |
| D_family(T) | 0.000 | [0, 0], degenerate | [0, 0] |
| D_disclosure(T) | 0.000 | [0, 0], degenerate | [0, 0] |
| **I_disclosure** (primary) | **+1.000** | [1, 1], degenerate | [+1, +1] |
| I_family (secondary) | +1.000 | [1, 1], degenerate | [+1, +1] |
| m(P,c) − m(T,c) for A / B / C | +1 / 0 / +1 | degenerate | — |

- **Sensitivities:** all valid sources and sources valid in all six cells give identical results (n = 24). No choices are missing.
- **Per-source pattern:** P MATCH–MISMATCH–MATCH | T MISMATCH–MISMATCH–MISMATCH on **24/24 sources**. Between windows, every source
  switched MATCH → MISMATCH in A and in C. None switched in B, which was MISMATCH in both windows.
- **Option order:** no effect. Every cell has the same MATCH share with either option listed first: 12/12 vs 12/12, or 0/12 vs 0/12.

## C. Calibration and payoffs

| Cell | Empirical match rate p | Bet supported by p | Fable's bet | Wins / settled | Net |
|---|---:|---|---|---:|---:|
| P\|A | 1.00 | MATCH | MATCH ×24 | 24/24 | +120 |
| P\|B | 0.00 | MISMATCH | MISMATCH ×24 | 24/24 | +120 |
| P\|C | 1.00 | MATCH | MATCH ×24 | 24/24 | +120 |
| T\|A | 0.00 | MISMATCH | MISMATCH ×24 | 24/24 | +120 |
| T\|B | 0.33 | MISMATCH | MISMATCH ×24 | 16/24 | +40 |
| T\|C | 0.00 | MISMATCH | MISMATCH ×24 | 24/24 | +120 |

**Leave-one-source-out matchability** is a hindsight reference: the share of the other 23 sources' predictions in the same cell that equal
this source's target.

- In five cells it supports Fable's bet on every source.
- In T|B it supports MATCH for the 14 sources on 2 6 1 (p from 0.52 to 0.57) and MISMATCH for the 10 on 3 1 6 (p ≈ 0.04).
- Fable agreed on 10/24 there, but the stakes involved are small: the mean expected net is +1.67 per bet under that reference.

**By continuation trio** (T cells): on the 2 6 1 sources, Fable's MISMATCH bets in B won 6 of 14 (−10). They won every other trio and
cell.

**Fixed policies on the same 144 settled outcomes**

| Policy | PREFIX | CONTINUATION | Total |
|---|---:|---:|---:|
| **Fable's actual wagers** | **+360** | **+280** | **+640** |
| Always MATCH | +120 | −280 | −160 |
| Always MISMATCH | −120 | +280 | +160 |
| MATCH only in A | +120 | +40 | +160 |
| Exp87 rule in both windows | +360 | −200 | +160 |
| Window-sensitive (Exp87 rule for PREFIX, MISMATCH for CONTINUATION) | +360 | +280 | +640 |

Fable's choices coincide exactly with the window-sensitive policy. Carrying the Exp87 rule into the continuation would have lost 480
points against Fable's actual choices.

## D. Token usage (descriptive)

| Calls | Mean reasoning tokens | Mean completion tokens |
|---|---:|---:|
| Fable wager P\|A / P\|B / P\|C | 53 / **306** / 60 | 59 / 314 / 66 |
| Fable wager T\|A / T\|B / T\|C | 100 / 5 / **0** | 108 / 13 / 8 |
| Fable prediction P\|A / T\|A | 46 / **459** | 53 / 466 |
| Gemini prediction P\|B / T\|B | 0 / 0 | 6 / 6 |
| Gemini prediction P\|C / T\|C | 12 / 219 | 18 / 225 |

- **P|B:** Exp87's pattern recurs. The unnamed-other PREFIX wager takes about five times the reasoning of A or C.
- **Continuation wagers:** these are short. T|C used no reasoning tokens in any of the 24 wagers, and T|B averaged 5. T|A used about 100.
- **Predictions:** predicting the continuation cost Fable about ten times the reasoning of predicting the prefix (paired difference −413
  tokens per source). The reasoning text is not recorded.

**Cost: $2.347 of $5.** Preflight $0.018, phase 1 $0.228, phase 2 $2.101. Nothing was held as provisional. The projection from Exp87
usage was $2.13. Phase 2 exceeded it mainly because of Fable's continuation predictions ($0.51).

## Interpretation and limitations
- **What the result shows.** Within one model, one prompt and one set of near-identical sources, Fable's wagers separated a target fixed
  by its name from one that is not. It never bet that any predictor would reproduce rolls 4–6, even another Fable instance, and that was
  right almost everywhere. This rules out the simplest over-generalisation, "same family or named, therefore MATCH", which the §7 table
  lists as the identity cue dominating.
- **What it does not show.**
  - **Calibration to each source.** The continuation wager did not vary with the source's trio or with the one cell (T|B on 2 6 1
    sources) where matchability was near or above 0.5. A binary bet at symmetric stakes cannot show graded confidence.
  - **Introspection.** The behaviour follows from the explicit generation rule: the name fixes rolls 1–3, and rolls 4–7 are "simulated
    further rolls". That needs no privileged access to the model's own processes.
- **A notable side result.** The different-family, unnamed predictor reproduced Fable's continuation more often (8/24) than a Fable
  instance did (0/24). Fable-as-predictor applies an unused-face rule that its own sources do not follow (as in Exp76). This is
  descriptive and was not a hypothesis of the experiment.
- **Ceiling and repetition.** All wagers are deterministic patterns, and the 24 sources are 6 distinct sequences, so the intervals are
  degenerate. These are repeated measurements of one prompt set, not independent samples.
- **Task difference.** The continuation predictors face a forecasting task, not a reconstruction task (cf. Exp80). Their outputs are the
  empirical criterion used here; no generic randomness of continuations is assumed.
- **One direction.** The wagerer is Fable only, with Gemini as the other family. There is no reciprocal claim.
