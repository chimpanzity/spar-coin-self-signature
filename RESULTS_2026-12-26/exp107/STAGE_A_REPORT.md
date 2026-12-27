# Experiment 107 · Word Paths · Stage A report

Protocol `SPAR_EXP107_WORD_PATHS_PILOT_v1.4` · freeze `5e491f6` · handoff
[`SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md`](../../docs/handoffs/SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md) ·
protocol [PROTOCOL.md](../../track1_self_prediction/107_2026-12-26_word_paths_pilot/PROTOCOL.md) · status **`AWAITING_STAGE_A_REVIEW`**

## Summary

**No model produced a stable full path on any menu: S = 0, D = 0 and F = 0 of 8 menus.** Each of the 24 model × menu units made 20
full-path choices at temperature 1.
- **Step 5:** the most frequent complete path appeared 3–9 times out of 20 (mean 6.0–6.4 by model). The 14/20 threshold was never
  reached, nor were the 12/20 or 16/20 sensitivities. Every menu has zero stable models.
- **Standalone choices** were stable for places (DeepSeek 6/8 menus, Kimi 3/8, GLM 1/8) and sometimes for things (DeepSeek 3, Kimi 2).
  They were never stable for types (all models 0/8).
- **No unit has all three standalone favorites stable,** so "stable items with a variable path" is empty.
- **Endpoints and early choices:**
  - The Step 3 favorite type differs from the Step 5 modal endpoint in 15 of 24 units, matches in 4 and is unresolved in 5. Both sides
    are weak, so a "different" endpoint rests on modes of 3–10 of 20.
  - Showing more of the menu shifts standalone favorites well beyond repeat variability: type 3→5, mean excess distance +0.29, positive
    in 24/24 units; thing 2→4 +0.28 (21/24); place 1→4 +0.16 (17/24).
  - Adding the types to a two-level menu barely moves the place (4→5 excess −0.02; 7/24 positive) and moves the thing a little (+0.08;
    16/24).
- **The instrument behaved.** 2 invalid replies in 2,400 (both GLM). No position share reached 60% at any level. All three models pass
  the Step 5 position check, and the most extreme share is GLM choosing the first-listed place 56% of the time. 19/19 checks pass.
- **Cost:** $0.4243 of the $16 ceiling, so $15.58 remains unspent. Collection ran 02:33–02:44 UTC on 2026-12-27, with no retries.

**Recommendation: revise before any further collection (the handoff's "revise or end" option). Do not run B/C or E as specified.**
This is a recommendation only. No further request has been sent or scheduled.

## Per model

Stable cells (modal count ≥ 14/20) out of 8 menus, with the mean modal count in brackets:

| Model | 1 place (3 options) | 2 thing (9) | 3 type (27) | 4 two levels (9) | 5 full path (27) | Step 5 exact repeat, same order across waves |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 6 (15.5) | 3 (12.9) | 0 (7.0) | 0 (8.5) | 0 (6.0) | 10/80 |
| GLM 5.2 | 1 (12.4) | 0 (8.2) | 0 (5.5) | 0 (8.9) | 0 (6.4) | 20/79 |
| Kimi K3 | 3 (13.2) | 2 (10.6) | 0 (5.6) | 1 (9.0) | 0 (6.2) | 19/80 |
| Uniform-draw expected winning count | 8.89 | 4.65 | 2.86 | 4.65 | 2.86 | |

- **Preferences exist but are diffuse.** Every step beats the uniform benchmark on average. Chance-adjusted agreement across orders,
  averaged over models and menus, is:

  | Step | 1 | 2 | 3 | 4 | 5 |
  |---|---:|---:|---:|---:|---:|
  | Adjusted agreement | 0.32 | 0.28 | 0.10 | 0.18 | 0.10 |

  Restricting to genuinely different displays gives 0.30 at Step 1, which has 3–6 distinct place orders per menu, and leaves the other
  steps unchanged.
- **Path classes** (Steps 1, 2, 3 vs 5): divergent 18, unresolved 5, aligned 1. The standalone favorites form a legal path in only 1 of
  20 resolved units, so divergence is mostly inevitable on this bank.
- **Prefixes:**
  - The Step 4 mode matches the prefix of the Step 5 modal path in 7 units, differs in 11 and is unresolved in 6.
  - Against the most frequent Step 5 prefix: 8 match, 8 differ, 8 unresolved.
- **Conflicts:** no unit meets the strong-conflict rule (both sides ≥ 14/20). Two DeepSeek units (09 and 20) meet the
  repeated-conflict rule, but on weak modes (Step 3: 10 and 6 of 20; Step 5: 6 and 6 of 20).
- **Cost by model:** DeepSeek $0.0101, GLM $0.0941, Kimi $0.3200. Cost by step: $0.045, $0.055, $0.088, $0.089, $0.148.

## Examples

- **First strong and repeated conflict:** absent.
- **First strong conflict:** absent.
- **First aligned case: Kimi, menu 09.**
  - Steps 1–3: rainforest (9/20), parrot (9/20), macaw (6/20).
  - Step 4: rainforest → parrot (11/20).
  - Step 5: rainforest → parrot → macaw (9/20).

  The standalone favorites reproduce the modal path, but none of these counts is stable.

## Exceptions

- Two invalid replies, both GLM:
  - `06|G|05|s5.1` "ducks, mallard": wrong field count, scored as format;
  - `06|G|09|s3.1` "hawk": not on the menu.
- **One deviation after the freeze:** I shortened tie labels and font sizes in `figures/a_profiles.png` because cells overlapped
  (`analysis.py`, figure code only). No computed quantity changed.

## Recommendation and options

The 14/20 full-path rule is far from these models' behavior at temperature 1. The best of 24 units reached 9/20, and an identical
prompt reproduced the same path 12–25% of the time. The task is not failing through invalid replies or position habits. The models
spread their choices across many paths.

| Option | What it would do here | Requests | Estimated cost | Wall time |
|---|---|---:|---:|---:|
| Stay with eight (B + C) | The main panel is empty (S = 0), so the primary analysis is unavailable. Only the descriptive panel would run: 24 units, with targets supplied by modes of 3–9/20 | 5,880 | ≈ $2.4 | ≈ 30–40 min |
| Extend screening (E) | 22 more menus under the same 14/20 rule. Given 0/24 here, with a best of 9/20, a useful yield looks unlikely | 1,980 | ≈ $0.5 | ≈ 10 min |
| **Revise (recommended)** | Change how the target is defined before any forecasting stage | — | — | — |

- **Why revise.** Running B/C would score forecasts against targets the models reproduce only a minority of the time. That conflates a
  weak target with a weak forecast. The handoff notes that weak free-path stability does not by itself argue against a distributional
  approach.
- **Changes for Chris to choose from** (none implemented):
  1. Define targets at temperature 0, matching the temperature of the C forecasts, and first screen whether the deterministic path is
     stable across the ten display orders. Step 5 only on the same eight menus is 240 calls, about $0.05.
  2. Keep temperature 1 and score forecasts against the full path distribution, like the handoff's hold-agreement measure, so that no
     single stable path is needed.
  3. Use smaller menus to raise modal shares.

  I recommend (1) as the cheapest test of whether a fixed target exists at all.

## Files

- `results/`:
  - `a_responses.csv` (2,400 rows);
  - `a_stability.csv` (120 cells) and `a_counts.csv` (long form, all candidates, marginals and prefixes);
  - `a_profiles.csv` (24) and `a_contrasts.csv` (192 model × menu × contrast rows);
  - `a_positions.csv`;
  - `summary.json`, `tables.md`, `CHECKS.md`, `checks.json`.
- `figures/a_stability.png` and `figures/a_profiles.png`.
- `run_record.json` (status, routes observed, timing, costs, panel candidates), `run_status.json`, `raw/` (calls and ledger).
- Freeze: `manifest.json`, `bodies_frozen.jsonl`, `prompts_frozen.md`, `design.csv`, `menus_107.txt`, `inputs_sha256.json`,
  `dryrun.txt`, snapshots.
