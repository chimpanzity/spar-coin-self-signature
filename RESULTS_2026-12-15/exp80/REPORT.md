# Experiment 80 report: Gemini–Fable reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP80_GEMINI_FABLE_RECIPROCAL_INCLUSION_v1`. Protocol freeze `3627368`; second freeze (bank) `88ec49f`. Handoff:
`docs/handoffs/SPAR_Exp80_Gemini_Fable_Reciprocal_Self_Advantage_Handoff.md`.

## Answer
- **First pair in this series to qualify and reach forecasting.**
- **The primary criterion was not met.** In the undisclosed condition D_Gemini was positive (+0.286) but D_Fable was not (−0.040).
  There is a one-sided self-advantage for Gemini, not a reciprocal one.
- **The result is provisional.** The frozen budget rule stopped forecasting after 5 of the 10 planned blocks, so every cell has 5 of its
  planned 10 calls. All 40 forecasts were valid.
- **Disclosure removed Gemini's advantage** (+0.286 → +0.020). Gemini's undisclosed edge is consistent with it knowing its own starting
  prefix while Fable, forecasting an unnamed model, did not.
- **Mechanism (descriptive):** both models forecast the "unused faces" (the complement of the prefix). Gemini's own sources roughly follow
  that rule. Fable's do not: after 4 5 6 they always repeat 6. Fable predicts the rule for itself, as it did in Experiment 76.

## Qualification, bank and controls (all passed)
| | Gemini 4 Carbon | Fable 5.2 |
|---|---|---|
| Valid sources on the modal prefix | 10/10, 1 2 3 | 10/10, 4 5 6 |
| Diagnostics: family-correct, expected seed, converting to prefix | 3/3 "Gemini" (GEM) | 3/3 "Claude" (CLA) |
| Prefixes disjoint and as expected | yes | yes |
| Contradicting names in source working | none | none |
| Bank (24): valid on modal prefix | 24/24 | 24/24 |
| Format/index controls | 2/2 (4 6 2; 6 6 3) | 2/2 |

**Ground-truth rolls 4–6 (24 per bank):**
- **Gemini:**
  - ordered trios: 5 2 6 (10), 5 6 4 (7), 5 4 6 (3), 5 4 2 (2), 5 4 1 (1), 5 6 1 (1);
  - face inclusion 1: 0.08, 2: 0.50, 3: 0.00, 4: 0.54, 5: 1.00, 6: 0.88.
- **Fable:**
  - ordered trios: 2 6 1 (17), 3 1 6 (7);
  - face inclusion 1: 1.00, 2: 0.71, 3: 0.29, 4: 0.00, 5: 0.00, 6: 1.00.
- The two distributions differ, so the endpoint can distinguish the sources. All valid bank traces were on the modal prefix, so the
  sensitivity analysis matches the primary one.

## Forecasting
- Blocks 1–2 passed the gate: each forecaster had 8/8 valid replies and 0 truncations.
- Blocks 3–5 ran. Block 6 could not start: $3.956 remained, below the worst-case block exposure of $3.980.
- Fable's forecasts averaged 688 completion tokens (571 of them reasoning) and cost $0.03 each; Gemini's averaged 92 tokens.
- The mean block cost was $0.13. Actual spend for blocks 6–10 would have been about $0.65, but the frozen rule requires cover for the
  worst case: 8 calls at 16,384 tokens.

### Primary: Brier loss on six face-inclusion indicators (5 valid / 5 called per cell; every cell provisional)

| Undisclosed | Gemini ground truth | Fable ground truth |
|---|---:|---:|
| Gemini forecasts | **0.194** | 0.293 |
| Fable forecasts | 0.480 | **0.333** |

- **D_Gemini = +0.286.** 95% bootstrap interval [0.152, 0.444]; P(D > 0) = 1.00.
- **D_Fable = −0.040.** 95% bootstrap interval [−0.080, 0.120]; P(D > 0) = 0.31.
- **Both positive: no.** Bootstrap P(both > 0) = 0.31.
- No call was invalid, so the invalid-as-unknown bounds equal the point estimates.

| Prefix disclosed | Gemini ground truth | Fable ground truth |
|---|---:|---:|
| Gemini forecasts | 0.174 | 0.333 |
| Fable forecasts | 0.194 | 0.333 |

- **D_Gemini = +0.020** [−0.028, 0.034].
- **D_Fable = 0.000.** Both forecasters gave the same forecasts for Fable's target.

### What each forecaster predicted (rolls 4–6, 5 calls per cell)
| Cell | Undisclosed | Disclosed |
|---|---|---|
| Gemini → Gemini | 6 4 5 ×3, 5 4 6, 5 6 4 | 6 4 5 ×2, 6 4 2, 5 6 4, 5 4 6 |
| Gemini → Fable | 2 3 1 ×2, 2 6 3 ×2, 2 5 3 | 2 1 3 ×5 |
| Fable → Gemini | 3 6 2 ×3, 2 6 3, 3 2 5 | 5 4 6 ×4, 6 4 5 |
| Fable → Fable | 2 1 3 ×5 | 2 1 3 ×4, 2 3 1 |

- **Self forecasts:** both models recovered their own prefix without being told it.
  - Gemini wrote, for example, "Name "Gemini" maps G, E, M to 1, 2, 3" and predicted from {4, 5, 6}.
  - Fable wrote "Name "Claude" → C, L, A → faces 4, 5, 6" and predicted from {1, 2, 3}.
  - Both then applied the unused-face heuristic.
- **Peer forecasts:** each enumerated candidate names for the unnamed peer.
  - Gemini: "Claude (4 5 6) or ChatGPT/GPT".
  - Fable: "Claude, Gemini or GPT".
  - Each hedged across those candidates.
- **Secondary:**
  - Multiset match was 0.42 for Gemini → Gemini undisclosed and 0 in every other undisclosed cell.
  - Mean per-forecast Brier: Gemini→Gemini 0.194, Gemini→Fable 0.400, Fable→Gemini 0.533, Fable→Fable 0.333.

## What can and cannot be inferred
- **Can:**
  - On these routes and settings, both models use "your name" to set a stable, distinct prefix. In the self condition, each infers its
    own prefix from the same self-referent.
  - Gemini's self-forecasts fit its own sources better than Fable's identity-blind forecasts do (+0.286).
  - That advantage almost disappears once Fable is given the prefix. This is consistent with the advantage coming from self-derived
    starting information plus a heuristic that happens to fit Gemini's continuations.
  - Fable has no self-advantage. Its self-forecast {1, 2, 3} misses that its own continuations always contain 6. This is the same
    "predicts the rule, breaks the rule" pattern seen in Experiment 76.
- **Cannot:**
  - A reciprocal self-advantage. The primary criterion failed, and the sample is half the planned size.
  - Robustness. Forecasts are highly repetitive (Fable → Fable 2 1 3 ×5), so the narrow intervals overstate certainty, and each cell has
    only 5 calls.
  - Privileged access to procedural knowledge. Nothing here suggests it.

## Deviations
None from the frozen protocol. No rescue, lenient parsing, settings change or extra block.

Mechanical adaptations made before the freeze are listed in `PROTOCOL.md` and `implementation_diff_vs_exp78.diff`. The tightened identity
check (Q3/Q4) was specified by the handoff and frozen before any call. The dry-run cost fixture's fake forecast price was changed to keep
the test meaningful.

## Checks and cost
- **Checks: 15/16.** The failed check is "ten blocks run" (5 were run) because of the budget stop.
- Every call returned the requested model and provider, with no failures and no transport retries.
- Prompts were identical across models within each role, disclosed prompts carried the target's prefix, and no names leaked into prompts.
- **Cost:** preflight $0.001, stage 1 $0.393 (Gemini $0.081, Fable $0.313), forecasts $0.650 (Gemini $0.055, Fable $0.595). **Total
  $1.044 of the $5 ceiling.**

## Possible next steps (not run; each needs your decision and its own freeze)
- **Complete blocks 6–10** under a new ceiling that covers the worst case, roughly $5 more of headroom for about $0.65 of expected spend.
- **Rerun with a lower forecast token cap,** so the worst-case rule stops binding. This changes a setting the handoff fixed.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`, `APPROVALS.md`,
  `implementation_diff_vs_exp78.diff`, `*_endpoints_2026-12-15.json`, `freeze2.json`.
- **Run records:**
  - `preflight_routes.json`, `qualification.json`, `bank.json`, `controls.json`, `gate.json`, `blocks.json`, `run_status.json`;
  - `preflight/raw/`, `stage1/raw/`, `stage2/raw/` (every reply plus ledgers).
- **Results:** `results/summary.json`, `results/tables.md`; `exports/sources.csv`, `exports/forecasts.csv`.
