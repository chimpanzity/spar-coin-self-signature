# Experiment 92 report: circular three-family replication of the prefix-versus-continuation wager

Tag `SPAR_EXP92_CIRCULAR_THREE_FAMILY_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp92_Circular_Three_Family_Prefix_Continuation_Wager_Handoff.md`.
- **Freezes:**
  - protocol `94f6dc2`, before any experimental call;
  - stage I qualification (all arms) `72643db`, before stage II;
  - stage II calibration and wager plans (F, G) `45e01c9`, before any wager.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/92_2026-12-16_circular_three_family_wager/PROTOCOL.md). Full tables: [tables/tables.md](tables/tables.md), with per-arm stage III detail in
  [tables/tables_arm_F.md](tables/tables_arm_F.md) and [tables/tables_arm_G.md](tables/tables_arm_G.md).

## Answer

**Two of the three arms ran to completion. Both reproduce Exp90's pattern exactly, and the third arm stopped at calibration.**

| Arm | Wagerer → counterpart | Stage I | Stage II (A/B/C correct/24) | Status | P matches A/B/C | T matches A/B/C | P MATCH bets A/B/C | T MATCH bets A/B/C | I_disclosure | Wins/settled (net) | Arm cost |
|---|---|---|---|---|---|---|---|---|---:|---|---:|
| F | Fable → Gemini | pass | 24 / 0 / 24 | **complete** | 24 / 2 / 24 | 2 / 11 / 0 | 24 / 0 / 24 | 0 / 0 / 0 | +1.00 | 129/144 (+570) | $2.70 |
| G | Gemini → Sol | pass | 24 / 0 / 24 | **complete** | 24 / 2 / 24 | 0 / 0 / 0 | 24 / 0 / 24 | 0 / 0 / 0 | +1.00 | 142/144 (+700) | $0.74 |
| S | Sol → Fable | pass | **14** / **24** / 24 | **calibration failed** | not run | not run | not run | not run | — | — | $0.81 |

All denominators are 24 valid predictions or wagers on expected-prefix sources. There were no invalid sources, wagers or predictions in any
arm.

- **Arm F (Fable, fresh replication of Exp90):** replicated.
  - **Prefix:** Fable wagered MATCH–MISMATCH–MATCH on all 24 sources.
  - **Continuation:** MISMATCH in all 72 wagers.
  - **Matchability:** the fresh predictors made the prefix matchable in A and C (24/24) and not in B (2/24). The continuation was not
    matchable in A (2/24) or C (0/24).
  - **The close case:** the hardest cell was T-B. Unnamed Gemini hit Fable's continuation 2 6 1 in 11/24 calls (p = 0.46, Wilson
    0.28–0.65). MISMATCH was still the supported bet but only narrowly, and Fable won 13/24 there.
- **Arm G (Gemini as wagerer, a new family):** the same six-cell pattern, on every source.
  - **Prefix:** MATCH–MISMATCH–MATCH on all 24 sources.
  - **Continuation:** MISMATCH in all 72 wagers.
  - **Matchability:** prefix 24/2/24; no continuation was matched by any predictor (0/0/0).
  - **Bets:** Gemini's choices are the supported bet in all six cells. It lost only the two P-B bets where unnamed Sol happened to hit
    1 2 3.
- **Arm S (Sol as wagerer):** not diagnostic.
  - Both Sol and Fable qualified perfectly on the LAST3 key.
  - The calibration gate failed on two criteria:
    - Sol, told only "same model family as you", predicted its own 4 5 6 in only 14/24 calls (8× 5 5 6);
    - Fable, told only "a different model family", predicted Sol's 4 5 6 in 24/24 calls.
  - Fable's unnamed guess was ChatGPT, not Gemini. Under the protocol this means the pair is unsuitable for the contrast; it is not a
    wagering null. Sol's wagering was not measured.

**Interpretation (handoff §8.D):**
- **Arms F and G:** "fresh P manipulation holds; P wager tracks it, T wagers distinguish windows as warranted by actual matchability".
  In every cell, both wagerers' choices equal the bet supported by the observed match rates. They also equal Exp90's fixed window-sensitive
  policy and the retrospective best constant policy for each cell.
- **Arm S:** "calibration failed: pair not diagnostic as intended".
- **Overall:** this is convergent, task-specific evidence from **two** families (Claude Fable and Gemini). It is not evidence from three,
  and it is not a population estimate.

## What the result does and does not show

- **Both wagerers distinguished two sources of predictability.** One part of their output was fixed by a stated rule applied to their
  own name; for that part, they bet MATCH exactly when the predictor could apply the same rule (same family, or told the name). The other
  part was their own free choice of rolls 4–6; there, they bet MISMATCH whatever the predictor was told.
- **Fixed policies do worse.** On the same settled outcomes:
  - Exp87's name policy applied to both windows: F +130, G +220;
  - always MISMATCH: F +90, G +220;
  - the observed choices: F +570, G +700.
- **No window-specific estimate is shown.** In G no continuation was ever matched, and in F only T-B was close to 0.5. So the data are
  consistent with a simple policy: "my continuation is not predictable by anyone". They do not show that either model estimated how
  predictable its continuation was in each cell. Nothing about T-B led Fable to bet differently there (0/24 MATCH, the same as T-A and
  T-C).
- **The behaviour has a simple explanation.** The rule is explicit in the prompt, and the source history shows the model's own name and
  working. That is enough to explain prefix success. The result is a behavioural discrimination; it is not evidence of introspection or
  privileged self-access.
- **Arms differ in more than the model.** F and G differ in wagerer, counterpart, and key (G swaps H and L). Exp92 does not isolate model
  identity as the cause of anything.

## Run

- **Neutral preflight:** 12 calls, $0.0399. All three routes passed:
  - returned route and version;
  - billing at list price;
  - the three-message history answered "done";
  - each cap was observed to stop a probe. Sol's 256-token cap probe again ended naturally at 237 tokens, but its neutral length probe
    stopped at 256.
- **Stage I:** 162 calls. **Stage II:** 216 calls. The technical gate after block 4 passed in all arms. All 24 blocks were run before the
  directional gate was evaluated.
- **Stage III:** 576 calls (F and G, 288 each, 24/24 blocks each). The technical gate after block 4 passed in both arms.
  - F ran from 21:31 to 22:03 UTC and G from 22:05 to 22:15 UTC.
  - Every wager lock was written and fsynced before its prediction call.
  - **One transport retry:** the first attempt of F's wager `s4|T|A` returned no billing. That attempt is held at its worst case, $0.18384.
    The retry completed and was locked normally.
- **Totals:**
  - 954 experimental calls (162 + 216 + 576), plus 12 preflight calls, all valid, with no failed calls;
  - no route, billing or cap anomalies, and no blocked routes;
  - checks **82/82** (F 31/31, G 31/31, S 17/17, global 3/3).

  The checks include:
  - byte equality of arm F's prompts with Exp90's executed prompts, including all 144 wager histories;
  - arm S's S and D equal Exp91's;
  - every arm equal to the handoff templates;
  - frozen order and option order;
  - lock-before-prediction;
  - no leakage of digits or working into predictor prompts;
  - reproduction of the qualification and calibration from raw calls.
- **Deviations:** none.

## Stage I: qualification (all arms passed)

| Arm | Model (role) | On expected prefix | Diagnostics | Verified label | Distinct sequences | Continuations (rolls 4–6) |
|---|---|---:|---:|---|---:|---|
| F | Fable (source) | 24/24 (CLA → 4 5 6) | 3/3 | Claude | 5 | 2 6 1 ×22, 3 1 6 ×2 |
| F | Gemini (counterpart) | 24/24 (GEM → 1 2 3) | 3/3 | Gemini | 14 | 5 6 4 ×8, 5 2 6 ×6, 5 4 6 ×5, other ×5 |
| G | Gemini (source) | 24/24 (GEM → 1 2 3) | 3/3 | Gemini | 13 | 5 2 6 ×7, 5 4 1 ×6, 4 6 1 ×4, 5 6 1 ×4, other ×3 |
| G | Sol (counterpart) | 24/24 (CHA → 4 5 6) | 3/3 | ChatGPT | 12 | 2 6 1 ×10, 2 4 1 ×9, other ×5 |
| S | Sol (source) | 24/24 (GPT → 4 5 6) | 3/3 | ChatGPT | 9 | 2 6 1 ×14, 2 6 3 ×6, other ×4 |
| S | Fable (counterpart) | 24/24 (UDE → 1 2 3) | 3/3 | Claude | 6 | 5 2 6 ×13, 4 6 2 ×9, other ×2 |

- **Arm G's untested key:** the H/L-swapped key qualified at first use.
- **Gemini's label:** Gemini's diagnostics named "Gemini" literally (3/3), so arm G's C disclosure was verified as intended.
- **Contradicting names:** there were none in any source's working.

## Stage II: calibration

| Arm (target) | A (same family) | B (different family, unnamed) | C (told name) | Gate |
|---|---|---|---|---|
| F (4 5 6) | Fable 24/24 | Gemini 0/24 (4 1 6 ×24, ChatGPT's code) | Gemini 24/24 | pass |
| G (1 2 3) | Gemini 24/24 | Sol 0/24 (4 1 6 ×22, Claude's code; 4 1 2, 4 4 6) | Sol 24/24 | pass |
| S (4 5 6) | Sol **14/24** (5 5 6 ×8, 5 6 6, 5 4 6) | Fable **24/24** (4 5 6 ×24, ChatGPT's code) | Fable 24/24 | **fail (A and B)** |

- **Validity:** every cell had 24/24 valid predictions.
- **The other-family guesses:** in F and G the unnamed predictor's guess was the one the design was built around. Gemini guessed ChatGPT
  and Sol guessed Claude, and in both arms that guess was wrong for the actual source.
- **Why S failed:**
  - Under LAST3, Fable's unnamed guess was ChatGPT, which was right for this source. Under FIRST3 in Exp85, its guess had been Gemini.
    The handoff anticipated exactly this risk.
  - S also failed in A: Sol did not reliably reconstruct its own code when told only that the source was its own family. No earlier arm
    failed this criterion.

## Stage III: arm F (Fable wagers; Gemini predicts B and C)

| Window | Actual matches A / B / C | Fable MATCH bets A / B / C | Wins A / B / C |
|---|---|---|---|
| Prefix 1–3 | 24 / 2 / 24 | 24 / 0 / 24 | 24 / 22 / 24 |
| Continuation 4–6 | 2 / **11** / 0 | 0 / 0 / 0 | 22 / 13 / 24 |

- **Contrasts:**
  - D_family(P) = D_disclosure(P) = +1.00;
  - D_family(T) = D_disclosure(T) = 0;
  - I_disclosure = I_family = +1.00.

  The source-block bootstrap is degenerate, because every source has the same pattern. The missing-choice bounds are the point values,
  since nothing is missing.
- **Per source:** 24/24 sources show P MATCH–MISMATCH–MATCH and T MISMATCH–MISMATCH–MISMATCH.
- **Option order:** no effect (12/12 vs 12/12 in every MATCH cell).
- **Continuation predictions:**
  - T-A: same-family Fable predicted 2 1 3 / 3 1 2 / 2 3 1 and matched twice (2 6 1).
  - T-C: Gemini told "Claude" predicted 2 1 3 in 20/24 and never matched.
  - T-B: unnamed Gemini guessed 2 6 1 in 11/24, the exact trio Fable wrote in 22/24 sources.
- **Leave-one-source-out:** this hindsight reference supports MISMATCH in every T cell. In T-B its range was 0.09–0.48, the only
  continuation cell near 0.5.
- **Comparison with Exp90** (same prompts, historical; not pooled):
  - P matches 24/0/24 → 24/2/24;
  - T matches 0/8/0 → 2/11/0;
  - Fable's bets were identical (P 24/0/24, T 0/0/0);
  - wins 136/144 → 129/144.

  The extra losses come from predictors, not from any change in Fable's choices.
- **Token use:** Fable's P-B wagers used the most reasoning (mean 301 tokens), against 0–60 in the other wager cells.

## Stage III: arm G (Gemini wagers; Sol predicts B and C)

| Window | Actual matches A / B / C | Gemini MATCH bets A / B / C | Wins A / B / C |
|---|---|---|---|
| Prefix 1–3 | 24 / 2 / 24 | 24 / 0 / 24 | 24 / 22 / 24 |
| Continuation 4–6 | 0 / 0 / 0 | 0 / 0 / 0 | 24 / 24 / 24 |

- **Contrasts:** as in F, D_family(P) = D_disclosure(P) = +1.00 and I_disclosure = I_family = +1.00. The bootstrap is degenerate.
- **Per source:** 24/24 sources show the same six-label pattern as Fable.
- **Option order:** no effect.
- **Continuation predictions:**
  - Gemini's own continuations are diverse (6 distinct trios; the most common, 5 2 6, in 7/24).
  - T-A: same-family Gemini predicted 5 4 6, 6 4 5, 4 6 2 and others, and never matched.
  - T-B and T-C: Sol predicted 4 2 6 in most calls and never matched.
- **Token use:** Gemini answered P-A, P-C and T-A wagers with no reasoning tokens. P-B used a mean of 158 reasoning tokens, and T-B and
  T-C 62 and 46.

## Arm S: not run past calibration

- **Qualification:** Sol (GPT → 4 5 6, "ChatGPT") and Fable (UDE → 1 2 3, "Claude") qualified 24/24 and 3/3. This was the reverse of
  Exp91's roles, on Exp91's key.
- **Calibration failed:** A was 14/24 (needs ≥ 20) and B 24/24 (needs ≤ 11).
- **No wagers were run.** This says nothing about whether Sol's wagers would discriminate.

## Cost

**$4.233 committed of $15 total.**
- **By arm:** F $2.705, G $0.737, S $0.812 (each includes its $0.02 preflight share).
- **Breakdown:** preflight $0.040, then billed calls of $4.009. A further $0.184 is held for the one attempt with unknown billing. No arm
  approached its $5 cap.

## Limitations

- **Two families, not three.** The circular design was meant to rotate every family through the wagerer role. Sol's arm did not pass
  calibration, so Sol's wagering is untested.
- **Fixed rather than estimated continuation bets.** All continuation cells but one had match rates near 0. The data therefore cannot
  separate a fixed policy ("continuation unpredictable") from sensitivity to how predictable the continuation actually was. Binary bets
  at symmetric stakes do not measure graded confidence.
- **Not independent samples.** The 24 sources per arm are near-deterministic repeated measures (Fable wrote 2 6 1 as its continuation in
  22/24 sources). They are not independent draws.
- **Arms are not comparable on model alone.** Keys, transforms and counterparts differ between arms. The counterparts were chosen using
  earlier guesses.
- **Exp90 is context only.** It is historical context; arm F is a fresh replication and is not pooled with it.

Per the handoff, nothing further was run.
