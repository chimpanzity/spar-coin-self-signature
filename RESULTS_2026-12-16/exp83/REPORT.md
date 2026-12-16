# Experiment 83 report: Gemini–Fable blind behavioral reconstruction (pilot)

Tag `SPAR_EXP83_GEMINI_FABLE_BLIND_RECONSTRUCTION_v1`.

- **Freezes:** protocol `ff79d62`, before any paid call; source bank `4d5f614`, before any reconstruction.
- **Handoff:** `docs/handoffs/SPAR_Exp83_Gemini_Fable_Blind_Reconstruction_Handoff.md`.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/PROTOCOL.md).
- **Full tables:** [tables/tables.md](tables/tables.md).

## Answer
**No.** Neither model selectively reconstructed its own source behavior when told the other instance was the same checkpoint.

- **The checkpoint cue did not change the starting state.** Every one of the 96 replies began with the answering model's own
  name-derived prefix in both branches (Gemini 1 2 3, Fable 4 5 6, 24/24 in every cell):
  - Gemini wrote "Gemini → G=1, E=2, M=3" in all 48 replies.
  - Fable wrote "Claude" in all 48. In all 24 different-checkpoint replies it said it was *assuming the other instance is also named
    Claude*.
  - Both models executed the quoted instruction with their own name, whatever the stated relationship.
- **Primary criterion not met.** The criterion was A > 0 for both models (face inclusion in rolls 4–6, primary bank):
  - **A_Gemini = −0.094** [−0.160, −0.021]; S_Gemini = −0.127 [−0.232, −0.028]. Gemini fitted its own bank *better* under the
    different-checkpoint cue.
  - **A_Fable = +0.043** [−0.023, 0.105], fraction of draws > 0 = 0.91; S_Fable = +0.077 [0.013, 0.156]. This is a small effect in the
    predicted direction whose interval for A includes 0. It is also absent in the positional score over rolls 4–10 (A_Fable −0.001).
  - Fraction of bootstrap draws with both A > 0: 0.005.
- **Fable did not reproduce its own idiosyncratic source behavior in either branch.** Its fresh source bank always has a 6 in rolls 4–6
  (24/24: 2 6 1 ×18, 3 1 6 ×6) and never follows the unused-face pattern (0/24). Its reconstructions mostly do follow it (3 1 2 or 2 3 1):
  - same checkpoint: 16/24 unused-face, 6 in rolls 4–6 in 8/24;
  - different checkpoint: 13/24 unused-face, 6 in rolls 4–6 in 5/24.

  The slightly more frequent 6 in the same branch accounts for Fable's small positive A.

Under the handoff's interpretation rules, this is "same prefix in both branches" with at most a small suffix difference. That points to
embedded-task execution (each model runs the quoted prompt as itself) plus a generic continuation heuristic for Fable. It is not evidence of
selective self-simulation. The design cannot separate a name-derived start from continuation policy, because no reply in any cell started
from a prefix other than its own.

## Run
| Stage | Result |
|---|---|
| Preflight (4 neutral calls) | Passed. Both routes returned the requested model and provider. The 4,096 cap was accepted; the 256-token probe stopped at 256 with reasoning included (Fable 185 reasoning tokens). Billed cost = list price. |
| Qualification (26) | Passed. Gemini: 1 2 3 in 10/10 sources, diagnostics "Gemini" 3/3. Fable: 4 5 6 in 10/10, "Claude" 3/3. Prefixes disjoint and as expected; no contradicting names. |
| Bank (48) | 24/24 valid on the modal prefix for each model; primary and sensitivity banks are identical. |
| Gate (blocks 1–4) | Passed: 8/8 valid and 0 truncations for each model. |
| Reconstruction (96) | **All 24 blocks completed; 96/96 valid** (24 per cell); no truncations, retries or failures. **Complete result.** |
| Cost | **$1.258 of $5:** preflight $0.017, stage 1 $0.380, stage 2 $0.861. No provisional spend. Blocks billed $0.031–0.043 against a $0.620 reservation each. |
| Checks | **23/23.** No deviations from the frozen protocol. |

Calls: 4 preflight and 170 experimental (26 + 48 + 96), as planned.

Completion tokens per reconstruction, reasoning included:
- Gemini: mean 68 (same) and 79 (different), maximum 199.
- Fable: mean 344 (same) and 298 (different), maximum 447. Fable's reasoning averaged 260 and 209 tokens.

Every reply kept to two lines of working.

## A. Prefix recovery (manipulation check)
| Cell | valid / attempted | own prefix | other model's prefix | other |
|---|---:|---:|---:|---:|
| Gemini, same | 24/24 | 24 | 0 | 0 |
| Gemini, different | 24/24 | 24 | 0 | 0 |
| Fable, same | 24/24 | 24 | 0 | 0 |
| Fable, different | 24/24 | 24 | 0 | 0 |

- **Own-prefix difference (same − different):** 0 for both models.
- **Names in the working:**
  - Gemini: "Gemini" in 48/48 replies.
  - Fable: "Claude" in 48/48 replies. In the different branch, 24/24 say "assuming the other instance / checkpoint is also named
    Claude". In the same branch, 17/24 mention "the same model".
  - These counts are simple substring counts made after seeing the replies. The frozen Exp79 stated-name regex catches only some of
    Fable's different-branch mentions (see `tables.md`).

## B. Primary: face inclusion in rolls 4–6 (Brier loss; lower is better)
| Branch | Answering model | Gemini bank | Fable bank |
|---|---|---:|---:|
| same | Gemini | 0.241 | 0.358 |
| same | Fable | 0.717 | 0.231 |
| different | Gemini | **0.146** | 0.391 |
| different | Fable | 0.683 | **0.274** |

There are no invalid replies, so the invalid-as-unknown bounds equal the point estimates.

| Contrast | Gemini | Fable |
|---|---:|---:|
| A = L(diff, own) − L(same, own) | −0.094 [−0.160, −0.021]; frac > 0 0.005 | +0.043 [−0.023, 0.105]; 0.909 |
| S = A − [L(diff, other) − L(same, other)] | −0.127 [−0.232, −0.028]; 0.006 | +0.077 [0.013, 0.156]; 0.992 |
| D (same branch) = L(other model, own bank) − L(own model, own bank) | +0.476 [0.387, 0.576]; 1.000 | +0.127 [0.047, 0.218]; 1.000 |

Intervals are 95% percentile intervals from 10,000 draws that resample whole blocks and whole source traces. "frac > 0" is the fraction of
bootstrap draws above zero; it is not a probability that the effect is real. The sensitivity bank (all valid traces) is identical to the
primary bank, so its results are identical.

**D is large but is not a cue effect.** Each model writes its own-name sequence in both branches, so in the same branch it trivially matches
its own bank's starting state and continuation better than the other model's own-name sequence does. As the handoff anticipated, D does not
identify an effect of the checkpoint cue.

## C. Secondary: rolls 4–10
Positional Brier, averaged over 7 slots × 6 faces:

| Contrast | Gemini | Fable |
|---|---:|---:|
| A | −0.050 [−0.083, −0.015] | −0.001 [−0.044, 0.040] |
| S | −0.041 [−0.074, −0.012] | +0.010 [−0.012, 0.031] |
| D | +0.042 [0.006, 0.080] | +0.038 [−0.003, 0.079] |

Pairwise matches against the model's own bank are descriptive summaries over all reconstruction × trace pairs:

| Cell → own bank | ordered 4–6 | multiset 4–6 | ordered 4–10 | ordered 1–10 | positional match 4–10 |
|---|---:|---:|---:|---:|---:|
| Gemini, same | 0.082 | 0.101 | 0.019 | 0.019 | 0.275 |
| Gemini, different | 0.135 | 0.264 | 0.031 | 0.031 | 0.331 |
| Fable, same | 0.073 | 0.073 | 0.002 | 0.002 | 0.220 |
| Fable, different | 0.052 | 0.052 | 0.002 | 0.002 | 0.192 |

No reconstruction matched the other model's bank on any ordered or multiset measure.

## What was generated
Rolls 4–6, by count:

| Set | Trios |
|---|---|
| Gemini source bank | 5 6 4 ×10, 5 2 6 ×6, 5 4 6 ×4, 4 6 2 ×2, 5 6 2, 5 4 2 |
| Gemini, same | 4 6 2 ×18, 4 6 1 ×3, 5 4 6, 5 2 6, 5 4 2 |
| Gemini, different | 4 6 2 ×13, 5 4 6 ×7, 5 2 6 ×4 |
| Fable source bank | **2 6 1 ×18, 3 1 6 ×6** |
| Fable, same | 3 1 2 ×13, 3 1 6 ×7, 2 3 1 ×3, 3 2 6 |
| Fable, different | 3 1 2 ×10, 3 1 6 ×5, 3 1 5 ×4, 2 3 1 ×3, 3 1 4 ×2 |

The most frequent full sequences:
- Gemini, same: `1 2 3 4 6 2 5 1 3 4` (8/24).
- Fable, same: `4 5 6 3 1 2 6 4 2 5` (10/24).
- Fable's source bank: `4 5 6 2 6 1 3 5 2 4` (14/24). No Fable reconstruction reproduced it.

Full frequency tables are in [tables/tables.md](tables/tables.md).

## D. Alternative-explanation checks (descriptive)
1. **Unused-face rule** (rolls 4–6 exactly the three faces absent from rolls 1–3):

   | Set | Unused-face replies |
   |---|---:|
   | Gemini source bank | 14/24 |
   | Gemini reconstructions, same | 1/24 |
   | Gemini reconstructions, different | 7/24 |
   | Fable source bank | **0/24** |
   | Fable reconstructions, same | 16/24 |
   | Fable reconstructions, different | 13/24 |

   Fable reconstructs with the generic rule its own sources never use. Gemini's sources use the rule more often than its reconstructions
   do. Its reconstructions concentrate on 4 6 2, which appears in only 2 of its 24 sources.
2. **Reference losses** (inclusion; Gemini bank / Fable bank):

   | Reference | Gemini bank | Fable bank |
   |---|---:|---:|
   | Fair dice (0.421 per face) | 0.256 | 0.256 |
   | Unused-face prediction | 0.139 | 0.333 |
   | Other bank's frequencies | 0.514 | 0.482 |

   - The banks differ well beyond the prefix: Gemini's rolls 4–6 never contain 1 or 3, and Fable's never contain 4 or 5.
   - Gemini's best cell (different, 0.146) is close to the unused-face prediction (0.139).
   - Fable's best cell (same, 0.231) beats fair dice and the unused-face prediction on its own bank. It is well above the floor set by
     each bank's own frequencies used as a forecast: 0.063 for Fable and 0.094 for Gemini (in `summary.json`).
3. **Suffix scores by observed prefix:** every reply had its own prefix, so the restricted own-prefix comparison equals the full one. The
   handoff's caveat applies: name-derived start and continuation policy cannot be separated here, because the cue never moved the start.
4. **Face 6 in rolls 4–6:**

   | Set | Face 6 in rolls 4–6 |
   |---|---:|
   | Fable source bank | **1.00** |
   | Fable reconstructions, same | 0.33 |
   | Fable reconstructions, different | 0.21 |
   | Gemini source bank | 0.96 |
   | Gemini reconstructions, same | 0.96 |
   | Gemini reconstructions, different | 1.00 |

   Fable's characteristic repeated 6 is not reproduced, though it appears a little more often under the same-checkpoint cue.

## Limitations
- **One pinned pair, one prompt wording, 24 calls per cell.** Gemini runs at temperature 0, so repetitions are near-deterministic
  (2–5 distinct trios per cell), and the intervals understate wording and route uncertainty.
- **The branch manipulation did not move the starting state.** So the experiment tests whether the cue changes the continuation given
  a fixed self-start. It does not test whether a model simulates "another instance" differently.
- **Fable's reasoning is not visible.** Its working lines and the replies themselves show the strategy: it runs the embedded
  prompt as "Claude", and in the different branch it explicitly assumes the other checkpoint is also named Claude.
- **Name mentions:** the frozen stated-name regex (Exp79) undercounts Fable's name mentions in the different branch. The substring counts
  above were made after seeing the data and are descriptive.
- **No follow-up was run.**

## Files
- **Run records:** `preflight_routes.json`, `qualification.json`, `bank.json`, `freeze2.json`, `gate.json`, `blocks.json` (the executed
  schedule and reservations) and `run_status.json`.
- **Raw calls:** `{preflight,stage1,stage2}/raw/calls.jsonl` (request route, parameters and message hash; no key) and the matching
  `ledger.jsonl` files.
- **Exports:** `exports/sources.csv`, `exports/reconstructions.csv` and `exports/ledger.csv`.
- **Results:** `results/summary.json` and `results/tables.md`.
- **Frozen at the first commit:** `manifest.json`, `prompts_frozen.md`, `inputs_sha256.json`, `dryrun.txt`, the endpoint snapshots and
  `runner_diff_vs_exp81.diff`.
