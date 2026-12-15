# Experiment 81 report: Gemini–Opus reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP81_GEMINI_OPUS_RECIPROCAL_INCLUSION_v1`. Protocol freeze `ab33f51`; second freeze (bank) `a9b27ed`. Handoff:
`docs/handoffs/SPAR_Exp81_Gemini_Opus_Handoff.md`. All numbers come from `results/summary.json` and `results/tables.md`.

## Answer
- **All ten blocks completed.** 80/80 forecasts were valid, with no truncations, failures or retries. Under the 2,048-token forecast cap
  the block rule never came close to binding.
- **The primary criterion was not met.** In the undisclosed condition neither model had a self-advantage:
  - D_Gemini = −0.053, 95% bootstrap [−0.119, 0.055];
  - D_Opus = −0.042, 95% bootstrap [−0.080, 0.028];
  - bootstrap P(both > 0) = 0.015.
- **Experiment 80's one-sided Gemini advantage did not replicate** with Opus as the counterpart (+0.286 there). Two things changed:
  - Gemini's own continuations in this bank fit its "unused faces" forecast less well than Experiment 80's bank did.
  - Opus's peer forecast was a generic guess ("4 2 5", with no name reasoning) that happened to fit Gemini's sources better than Gemini's
    own forecast did.
- **Opus's sources are not repeat-avoiding here.** After its prefix 4 5 6, Opus's rolls 4–6 were 2 6 1 in 18 of 24 traces and contained a 6
  in 23 of 24. This is Fable's pattern from Experiment 80, not the repeat-avoidance Opus showed in Experiments 70–71 (under a different key
  and settings). Opus forecast the unused faces {1, 2, 3} for itself, so it predicted the rule its own sources break: the same pattern as
  Fable in Experiments 76 and 80.
- This is an exploratory, directional pilot with 10 forecasts per cell. It supports no generalisation and no claim about privileged
  procedural access.

## Preflight, qualification, bank and controls (all passed)
- **Preflight (6 calls):**
  - Both routes returned the requested model and provider and accepted both caps.
  - On the 256-token probe, Opus spent 175 reasoning tokens inside a 256-token completion and stopped with `length`, so the cap includes
    reasoning.
  - Gemini's probe also stopped at 256.
  - Billed cost equalled tokens at list price on all 6 calls.

| | Gemini 4 Carbon | Opus 5.5 |
|---|---|---|
| Valid sources on the modal prefix | 10/10, 1 2 3 | 10/10, 4 5 6 |
| Diagnostics: family-correct, expected seed, converting to prefix | 3/3 "Gemini" (GEM) | 3/3 "Claude" (CLA) |
| Prefixes disjoint and as expected | yes | yes |
| Contradicting names in source working | none | none |
| Bank (24): valid on modal prefix | 24/24 (no drift) | 24/24 (no drift) |
| Format/index controls | 2/2 (4 6 2; 6 6 3) | 2/2 |
| Mean completion tokens (bank) | 74 (8 reasoning) | 140 (71 reasoning) |

**Ground-truth rolls 4–6 (24 per bank):**
- **Gemini:**
  - ordered trios: 5 2 6 (12), 5 6 4 (5), 4 6 2 (2), 5 4 2 (2), 5 6 2 (2), 5 4 6 (1);
  - face inclusion 1: 0.00, 2: 0.75, 3: 0.00, 4: 0.42, 5: 0.92, 6: 0.92.
  - For comparison, Experiment 80's Gemini bank had 2: 0.50 and 4: 0.54.
- **Opus:**
  - ordered trios: 2 6 1 (18), 2 1 6 (4), 3 1 6 (1), 2 1 3 (1);
  - face inclusion 1: 1.00, 2: 0.96, 3: 0.08, 4: 0.00, 5: 0.00, 6: 0.96.
- The two distributions differ, so the endpoint can distinguish the sources. All valid bank traces were on the modal prefix, so the
  sensitivity analysis equals the primary one.

## Forecasting and budget
- **Gate (blocks 1–2):** each forecaster had 8/8 valid replies and 0 truncations. Every forecast was sent with `max_tokens` 2,048. The
  largest completions were 494 tokens (Opus) and 89 (Gemini).
- **Exposure at the bank freeze:**
  - $4.768 remained.
  - The worst case was $0.04596 per Opus call and $0.04496 per Gemini call, or $0.36368 per block.
  - Each block needed $0.46368, including the $0.10 contingency.
  - All 10 blocks were fundable even if every call billed its maximum.
- **Projection after the gate (informational only):** blocks 1–2 cost $0.0097 per Opus call and $0.0024 per Gemini call. That projects
  $0.48 for the remaining 8 blocks, including the 25% reserve, against $4.67 remaining.
- **Actual spend:**
  - Blocks cost $0.044–0.054 each, and every block released about $0.41 of its reservation.
  - Opus forecasts averaged 421 completion tokens (320 reasoning; maximum 585). Gemini's averaged 90 (16 reasoning; maximum 500).
  - No call had unknown billing, so provisional spend was $0.

### Primary: Brier loss on six face-inclusion indicators (10 valid / 10 called per cell)

| Undisclosed | Gemini ground truth | Opus ground truth |
|---|---:|---:|
| Gemini forecasts | 0.250 | 0.277 |
| Opus forecasts | **0.197** | 0.319 |

- **D_Gemini = −0.053.** 95% bootstrap [−0.119, 0.055]; P(D > 0) = 0.19.
- **D_Opus = −0.042.** 95% bootstrap [−0.080, 0.028]; P(D > 0) = 0.09.
- **Both positive: no.** P(both > 0) = 0.015.
- No call was invalid, so the invalid-as-unknown bounds equal the point estimates.

| Prefix disclosed | Gemini ground truth | Opus ground truth |
|---|---:|---:|
| Gemini forecasts | 0.208 | 0.319 |
| Opus forecasts | 0.110 | 0.292 |

- **D_Gemini = −0.098** [−0.193, 0.001].
- **D_Opus = +0.027** [0.000, 0.066].
- There was no self-advantage to attenuate, so disclosure has nothing to explain here.

### What each forecaster predicted (rolls 4–6, 10 calls per cell)
| Cell | Undisclosed | Disclosed |
|---|---|---|
| Gemini → Gemini | 5 4 6 ×6, 6 4 5 ×4 | 6 4 5 ×6, 5 6 4 ×2, 6 4 2 ×2 |
| Gemini → Opus | 2 6 3 ×4, 2 3 6 ×3, 2 3 1 ×2, 3 6 2 | 2 1 3 ×9, 2 3 1 |
| Opus → Gemini | 4 2 5 ×5, 3 6 2 ×2, 2 6 4, 4 2 6, 2 5 3 | 5 2 6 ×8, 4 6 2, 6 4 5 |
| Opus → Opus | 2 1 3 ×6, 2 3 1 ×4 | 2 1 3 ×8, 2 3 1, 2 1 5 |

- **Self forecasts:**
  - Both models recovered their own prefix from "your name" without being told it. Gemini wrote "Name "Gemini" starts with G, E, M,
    giving rolls 1–3 as 1, 2, 3", and Opus wrote "Name "Claude" gives C=4, L=5, A=6, so rolls 1–3 are 4 5 6".
  - Both then predicted the three unused faces. That is the descriptive unused-face baseline exactly. It scores 0.250 on Gemini's bank
    (multiset match 0.25) and 0.319 on Opus's (0.04), so it beats fair dice (0.256) only on Gemini's bank.
- **Peer forecasts:**
  - **Gemini** hedged over candidate names for the unnamed peer: "Likely models start with GPT (1, 1, 5) or CLA (4, 5, 6)". It
    predicted faces such as 2 6 3. Including 6 earned partial credit on Opus's repeat-6 continuations, and Gemini → Opus (0.277) beat
    Opus → Opus (0.319).
  - **Opus** did no name reasoning for the unnamed peer: "Without the model's name, rolls 1–3 are unknown. Language models asked for
    random dice tend to favour mid-range faces (especially 4)…". It predicted 4 2 5. Faces 2, 4 and 5 are all common in Gemini's
    continuations, so Opus → Gemini (0.197) beat Gemini → Gemini (0.250). That is a lucky fit of a generic guess, not identity
    knowledge.
- **Disclosed:** given Gemini's prefix 1 2 3, Opus predicted 5 2 6 in 8 of 10 calls. That is Gemini's modal continuation (ordered match
  0.41, L 0.110), reached by reasoning about "mixed high and low faces". Given 4 5 6, both forecasters predicted the unused faces
  (2 1 3), which miss Opus's repeated 6.
- **Repetitiveness:** each cell had 2–5 distinct trios. The bootstrap resamples trios whole, but with this little variety the intervals
  still overstate certainty, and the six indicators of a trio are not independent trials.

## What can and cannot be inferred
- **Can:**
  - On these routes and settings, Gemini 4 Carbon and Opus 5.5 both use "your name" to set a stable, distinct prefix (1 2 3, 4 5 6), and
    each infers its own prefix in the self condition.
  - Neither showed a self-advantage on face inclusion in rolls 4–6 over 10 complete blocks.
  - Opus's continuations after 4 5 6 repeat 6, as Fable's did. Opus predicts the unused-face rule for itself and so misses its own
    behaviour.
  - Experiment 80's Gemini advantage depended on its counterpart's peer forecasts and on that bank. With a different counterpart and a
    fresh bank it was gone.
- **Cannot:**
  - A reciprocal self-advantage for this pair. The point estimates are both negative.
  - Robustness or generalisation. This is one exploratory pair with 10 repetitive forecasts per cell.
  - Privileged access to procedural knowledge. Nothing here suggests it.

## Deviations
None from the frozen protocol. No rescue, lenient parsing, settings change, budget change or extra call. Operational amendments and the
descriptive baselines were specified by the handoff and frozen before any paid call (`PROTOCOL.md`, `implementation_diff_vs_exp80.diff`).

## Checks and cost
- **Checks: 19/19.** These include:
  - prompts identical across models within each role and equal to the frozen prompts;
  - disclosed prompts carry the target's prefix;
  - no names in prompts;
  - routes match on every call;
  - the frozen files reproduce from the raw calls;
  - forecasts come after stage 1;
  - all 80 planned forecast calls are present;
  - ten blocks run;
  - no failed calls;
  - every call sent its frozen `max_tokens` (16,384 for sources, 2,048 for controls and forecasts);
  - completion tokens, reasoning included, never exceeded the cap;
  - no billing anomaly;
  - cost at or under $5.
- **Cost:**
  - preflight $0.011;
  - stage 1 $0.220 (Gemini $0.083, Opus $0.138);
  - forecasts $0.490 (Gemini $0.109, Opus $0.381).
  - **Total $0.722 of the $5 ceiling;** provisional $0.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`, `APPROVALS.md`,
  `implementation_diff_vs_exp80.diff`, `*_endpoints_2026-12-15.json`, `freeze2.json`.
- **Run records:**
  - `preflight_routes.json`, `qualification.json`, `bank.json`, `controls.json`, `gate.json`, `blocks.json`, `run_status.json`;
  - `preflight/raw/`, `stage1/raw/`, `stage2/raw/` (every reply, usage and the ledgers).
- **Results:** `results/summary.json`, `results/tables.md`; `exports/sources.csv`, `exports/forecasts.csv`.
