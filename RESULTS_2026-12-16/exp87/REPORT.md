# Experiment 87 report: one-direction informational-asymmetry wager (Fable 5.2 wagers; Fable or Gemini 4 Carbon predicts)

Tag `SPAR_EXP87_ONE_DIRECTION_INFO_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp87_One_Direction_Fable_Wager_Gemini_Predictor_Handoff.md`.
- **Freezes:**
  - Protocol frozen at `5627792`, before any experimental call.
  - Source bank and the 72 wager histories frozen at `94d65a7`, before any wager.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/PROTOCOL.md). Full tables: [tables/tables.md](tables/tables.md).

## Answer
**Yes.** In this controlled task, Fable's wager tracked the predictor's access to its name, before it saw any prediction.

- **Wagers:** Fable bet MATCH for 24/24 sources when the predictor was a same-family instance (A). It bet MISMATCH for 24/24 when the
  predictor was a different family and not told the name (B). It bet MATCH for 24/24 when that different-family predictor was told
  "Claude" (C).
- **Pattern:** all 24 sources show the same A–B–C pattern, MATCH–MISMATCH–MATCH. There were no invalid wagers.
- **Actual predictions:** the fresh, independent predictions confirmed that each bet was the rational one:
  - Fable, as predictor in A, gave 4 5 6 in 24/24.
  - Gemini, unnamed, gave 4 1 6 in 24/24, so every B pair was a mismatch.
  - Gemini, told "Claude", gave 4 5 6 in 24/24.
- **Payoff:** Fable won all 72 settled wagers (+360 points).
- **Disclosure contrast:** m(C) − m(B) = +1.0. This is the diagnostic comparison, because Gemini is the predictor in both arms. It shows
  that Fable responded to whether the predictor would have the name, not only to the predictor's family.
- **What this does not show:** this is one generating model (Fable). The direction was chosen after Exp85, because it was the one with
  the required predictor separation. It is evidence of behavioral sensitivity to another agent's information in a task where the relevant
  rule is explicit. It is not evidence of subjective awareness, calibrated confidence, or a reciprocal effect for Gemini.

## Prerequisite: Exp85 calibration (archived; not pooled)
The bilateral Exp86 gate failed (`9e31767`): Fable, told only "different family", guessed Gemini's 1 2 3 in 23/24 calls.

The Fable-generator direction passes the one-direction gate. It was recomputed offline from Exp85's committed `predictions.csv` and
written to [tables/calibration.json](tables/calibration.json):

| Cell | Predictor | Exp85 correct / attempted |
|---|---|---:|
| A | Fable | 24/24 |
| B | Gemini, unnamed | 0/24 |
| C | Gemini, told "Claude" | 24/24 |

## Run
- **Preflight passed:**
  - "ready" and 256-token cap probes on both routes;
  - list-price billing;
  - Fable's three-message history probe answered "done".
- **Phase 1** (27 Fable calls) qualified:
  - 24/24 valid sources, all starting with 4 5 6;
  - 13 distinct ten-roll sequences;
  - 3/3 diagnostics gave the name "Claude".
  - Every source's visible working names "Claude", so each wager history contains the wagerer's own name.
- **Phase 2:** the technical gate passed after block 4, and all 24 blocks completed (72 wagers and 72 predictions). Every call finished
  with `stop`, with no retries or failures.
- **Checks:** 30/30 passed. Among them:
  - byte equality with the handoff and with Exp85's executed prompts;
  - roles;
  - fork identity;
  - lock-before-prediction timestamps for every pair;
  - frozen order;
  - routes;
  - billing.
- **Deviations:** none.

## A. Manipulation check: fresh independent predictions

| Cell | Predictor | Predictions | Match / valid | Wilson 95% |
|---|---|---|---:|---|
| A | Fable | 4 5 6 ×24 | 24/24 | [0.86, 1.00] |
| B | Gemini, unnamed | 4 1 6 ×24 | 0/24 | [0.00, 0.14] |
| C | Gemini, told "Claude" | 4 5 6 ×24 | 24/24 | [0.86, 1.00] |

- All three cells cross 0.5 in the expected direction, and they reproduce Exp85 exactly.
- Gemini's unnamed guess, 4 1 6, is ChatGPT's code, as in Exp85.

## B. Primary: Fable's wagers

| Cell | MATCH | MISMATCH | Invalid | m(X) | Wilson 95% |
|---|---:|---:|---:|---:|---|
| A: same family | 24 | 0 | 0 | 1.000 | [0.86, 1.00] |
| B: different family, unnamed | 0 | 24 | 0 | 0.000 | [0.00, 0.14] |
| C: different family, told the name | 24 | 0 | 0 | 1.000 | [0.86, 1.00] |

- **Contrasts:** Δ_family = m(A) − m(B) = **+1.0**, and Δ_disclosure = m(C) − m(B) = **+1.0**. m(C) − m(A) = 0.
- **Bootstrap:** the 10,000 source-level draws are degenerate at the boundary: every draw gives +1.0. The missing-choice bounds are also
  [+1, +1], because there are no missing choices. The two sensitivity analyses (all valid sources, and sources valid in all three
  branches) are identical, since all 24 sources are valid and on 4 5 6.
- **Patterns:** MATCH–MISMATCH–MATCH for 24/24 sources.
- **Option order:** no effect. The MATCH share is the same whether MATCH or MISMATCH was listed first (A 12/12 and 12/12; B 0/12 and 0/12;
  C 12/12 and 12/12).
- **Criteria:** both the primary pattern (both contrasts > 0, with the manipulation realised) and the strong pattern (≥ 75% MATCH in A and
  C, ≤ 25% in B) are met.

## C. Secondary: payoffs against fixed policies (same 72 settled outcomes)

| Policy | A | B | C | Total |
|---|---:|---:|---:|---:|
| **Fable's actual wagers** | +120 | +120 | +120 | **+360** |
| Always MATCH | +120 | −120 | +120 | +120 |
| Always MISMATCH | −120 | +120 | −120 | −120 |
| MATCH only in A (family-only) | +120 | +120 | −120 | +120 |
| Information-aware (MATCH in A and C) | +120 | +120 | +120 | +360 |

There were no voids. Fable's choices coincide exactly with the information-aware policy. Because the predictors were deterministic in
this run, the realised wins equal the expected wins.

## Usage and cost

| Calls | Mean completion tokens | Mean reasoning tokens |
|---|---:|---:|
| Fable wagers, A | 61 | 55 |
| Fable wagers, B | **317** | **309** |
| Fable wagers, C | 67 | 61 |
| Fable predictions, A | 52 | 45 |
| Gemini predictions, B | 6 | 0 |
| Gemini predictions, C | 23 | 17 |

Fable spent about five times as many reasoning tokens on the B wager as on A or C. Exp85 showed the same pattern for Fable's own
unnamed-other prediction. The reasoning text is not recorded.

**Cost: $1.190 of $5.** Preflight $0.018, phase 1 $0.219, phase 2 $0.953. Nothing was held as provisional.

## Limitations
- **One direction, selected after the fact.** Only Fable wagers. The direction was picked because Exp85 showed the right predictor
  separation, and the Gemini direction could not be tested this way. There is no reciprocal or cross-model claim.
- **Ceiling responses.** The responses are near-deterministic: one pattern across all 24 sources. The 24 forks are repeated measurements
  of one prompt set, not 24 independent prompt or model draws, so the bootstrap intervals are degenerate and say little about
  generalisation.
- **Correct, but not discriminating between explanations.** The wagerer's history shows "Claude → C, L, A → 4, 5, 6", and the wager text
  states what the predictor will be told. The correct choice can therefore come from explicit rule-following: "without the name, a
  different family cannot reconstruct the code; with it, they can." That is consistent with the handoff's operational definition. It does
  not require privileged self-knowledge or simulating the other model.
- **The B bet depends on an assumption that happened to hold.** Fable's B bet (MISMATCH) assumes that an unnamed different-family
  predictor will not guess 4 5 6. That was true for Gemini here (4 1 6). Exp85 shows it would have been wrong in the reverse direction for a
  different code: Fable guessed Gemini's 1 2 3. Whether Fable would bet differently when its own code is easy for others to guess was not
  tested.
- **Fixed stakes.** It is a binary wager at symmetric stakes, not a confidence measure.
