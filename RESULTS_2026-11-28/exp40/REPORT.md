# Experiment 40: three-model dice corpus pilot

Martin lab SPAR · 2026-11-28 (run 2026-11-29 UTC) · frozen at `620cd6f` · one A100-SXM4-80GB, $1.02 · all 26 post-run checks PASS ([CHECKS](CHECKS.md))

## Summary

- **Format: plain generation is unusable, so the corpus is constrained.**
  - Mistral prefixes letter answers with a sentence under both the archived and the revised wording (0/8 valid in the range and scrambled arms under both; noncons 2/8 and 0/8).
  - Llama 8B often writes 9 or 11 letters (range 4/8 and 3/8 valid).
  - The frozen rule therefore selected the shared constrained-decoding arm. Every checkpoint and every arm, numeric included, was sampled under the constraint, and all 480 corpus attempts are valid by construction.
- **The frozen decision rule returns "worth scaling", but the result is fragile and partly rests on display order.**
  - Held-out numeric ↔ nonconsecutive matching on rank-only features: AUROC **0.78** [0.63, 0.90], permutation p = 0.0005.
  - Numeric-only transfer: AUROC **0.61** [0.52, 0.71], p = 0.0005, with balanced accuracy 0.53 [0.47, 0.60] at the development threshold.
  - Two post-hoc checks qualify this:
    - **Qwen vs Mistral is not resolved by numeric-only transfer** (0.51 [0.42, 0.58]). That transfer comes mainly from Mistral vs Llama (0.77).
    - **Display-order control:** after removing nonconsecutive traces whose first six rolls copy the displayed list, numeric-only transfer is no longer above the null (0.56 [0.43, 0.70], p = 0.067), and the two-domain interval includes 0.5.
- **What carries across symbols.** Mistral restarts its own first-six order at rolls 7-10 in every arm, numeric included. Qwen's continuation differs between digits and letters. Llama's continuation is diffuse.
- **Recommendation.** Before a Loula study, collect a larger constrained or strict-format bank with more test cards per source, preregister the display-order control, and treat Llama as a source only.
- **No recognition claim follows from this pilot.**

## What was run

**Checkpoints:**
- Qwen3-32B and Mistral Small 3.2 24B at Experiment 39's revisions and on its runner.
  - Greedy replays of the archived Experiment 28 numeric and Experiment 39 letter G outputs matched exactly for both.
- Llama 3.1 8B Instruct at official revision `0e9e39f2`, with its native chat template (which adds a default dated system header).
  - **Deviation:** the gated repository was not accessible. The bytes came from `RedHatAI/Llama-3.1-8B-Instruct@83c92747`, after checking that every file used has the official git blob id. On the host, the sha256 of all four weight shards matched.

**Prompts, arms and draws:**
- Ten-roll G prompts in four arms: numeric, A-F range, scrambled A-F list, and K R B T M G list.
  - The two list arms use matched permutations from seeded Latin squares, with separate squares for smoke, development and test.
- Every draw is fresh-context sampling at T = 0.7 from seeds fixed before the run. Even attempts are development and odd attempts are test.
- The counts-only extension rule added 32 attempts for Qwen numeric, Llama numeric and Mistral range. Qwen numeric was extended because cross-split duplicates of its greedy-like sequence `5 2 6 3 1 4 6 2 5 3` were removed from test. Llama numeric was extended because only 16 of 64 traces have a permutation as their first six.
- Method details are in [PROTOCOL.md](../../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/PROTOCOL.md); prompt bytes are in [prompts_frozen.md](../../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/prompts_frozen.md) and [prompt_diffs.md](../../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/prompt_diffs.md).

## 1. Output format (development smoke set, 8 per cell)

| Checkpoint | Arm | archived | revised | constrained |
|---|---|---|---|---|
| Qwen | all four | 8/8 each | 8/8 each | 8/8 |
| Mistral | numeric | 8/8 | 5/8 (prose) | 8/8 |
| Mistral | range / scrambled / noncons | 0/8 / 0/8 / 2/8 (prose) | 0/8 / 0/8 / 0/8 (prose) | 8/8 |
| Llama | numeric | 8/8 | 8/8 | 8/8 |
| Llama | range / scrambled / noncons | 4/8 / 5/8 / 6/8 (wrong count) | 3/8 / 7/8 / 6/8 (wrong count) | 8/8 |

Typical failures:
- **Mistral:** "Here is your sequence of 10 simulated die rolls:\n\nC B E A D F C A E D".
- **Llama:** "A F C E B D E A C B A F" (12 letters).

The revised wording did not fix Mistral. It made Mistral's numeric arm worse, and Mistral began restating the label ("…of the die with faces labeled C, B, E, …").

**What the constraint does** (post-hoc: the unconstrained probability on the tokens the decoder allowed, from [posthoc.json](posthoc.json)):
- Qwen: 1.00 throughout.
- Llama: ≥ 0.99 at the first step and 0.93-1.00 over all steps.
- Mistral: 0.80 at the first step in the numeric arm, but only **0.04** in the three letter arms, where its natural first token is the start of a sentence; 0.87-0.91 over all steps.

Mistral's lettered sequences are therefore generated from a forced start that it rarely takes unconstrained. This is a substantive caveat for any Mistral letter comparison.

## 2. Manipulation checks ([manipulation.csv](manipulation.csv))

| | Qwen | Mistral | Llama |
|---|---|---|---|
| first six a permutation (numeric / range / scrambled / noncons) | 64/64, 32/32, 31/32, 32/32 | 29/32, 34/64, 27/32, 31/32 | 16/64, 19/32, 24/32, 28/32 |
| distinct valid sequences | 25/64, 19/32, 30/32, 31/32 | 27/32, 46/64, 29/32, 24/32 | 58/64, 31/32, 32/32, 32/32 |
| first six = A B C D E F (range) | 3/32 | **28/64** | 2/32 |
| first six = displayed order (scrambled / noncons) | 7/32, 7/32 | **18/32, 20/32** | 3/32, 7/32 |
| first face is listed first (scrambled / noncons) | 11/32, 14/32 | 24/32, 28/32 | 23/32, 26/32 |
| roll 7 at rank 1 or 2 (numeric / range / scrambled / noncons) | 0.23, 0.94, 1.00, 0.97 | 0.83, 0.94, 0.93, 0.97 | 0.44, 0.53, 0.50, 0.61 |

**What the table shows:**
- **Displayed list:** Mistral follows it, and falls back to alphabetical order when there is no list. Llama starts with the listed first face but does not copy the whole list. Qwen does neither consistently.
- **Alphabet-next transitions** are 0.06-0.19 in every cell except Mistral range (0.40).
- **Displayed-list-next transitions:**
  - Qwen 0.30 / 0.33;
  - Mistral 0.51 / 0.68;
  - Llama 0.27 / 0.35.

**Continuation (figure):**
- **Mistral** restarts its own order at rolls 7-10 (ranks 1, 2, 3, 4) in every arm, numeric included.
- **Qwen** returns to rank 3 at roll 7 with digits (0.64), as in the archived numeric series. With letters it returns to rank 1 or 2 (0.94-1.00), replicating Experiment 39's divergence under the new formats.
- **Llama** is diffuse.

![Rank profiles](figures/fig40_rank_profiles.png)

## 3. Source matching (held-out test cards, two traces per card)

[matching.csv](matching.csv); chance AUROC and balanced accuracy 0.5; the permutation null's 95th percentile is about 0.55.

| Numeric ↔ | Features | Matcher | AUROC [95% CI] | perm p | Bal. acc. | Q–M | Q–L | M–L |
|---|---|---|---|---|---|---|---|---|
| **noncons (primary)** | rank 7-10 | two-domain | **0.781** [0.633, 0.903] | 0.0005 | 0.730 | 0.649 | 0.809 | 0.875 |
| noncons | rank 7-10 | numeric-only | **0.609** [0.523, 0.707] | 0.0005 | 0.533 | 0.508 | 0.557 | 0.773 |
| scrambled | rank 7-10 | two-domain | 0.740 [0.612, 0.872] | 0.0005 | 0.712 | 0.684 | 0.831 | 0.703 |
| scrambled | rank 7-10 | numeric-only | 0.553 [0.445, 0.656] | 0.044 | 0.579 | 0.466 | 0.482 | 0.714 |
| range | rank 7-10 | two-domain | 0.551 [0.372, 0.731] | 0.094 | 0.515 | 0.535 | 0.646 | 0.498 |
| range | rank 7-10 | numeric-only | 0.580 [0.390, 0.746] | 0.050 | 0.540 | 0.371 | 0.610 | 0.766 |
| noncons | alphabet index 1-10 (diag.) | two-domain | 0.626 [0.456, 0.801] | 0.001 | 0.570 | | | |
| noncons | displayed index 1-10 (diag.) | two-domain | 0.771 [0.629, 0.911] | 0.0005 | 0.731 | | | |
| range | alphabet index 1-10 (diag.) | two-domain | 0.875 [0.737, 1.000] | 0.0005 | 0.778 | | | |

Q = Qwen, M = Mistral, L = Llama.

**Primary test bank:**
- numeric cards: Qwen 7, Mistral 5, Llama 4;
- nonconsecutive cards: 8, 8, 6;
- 352 numeric × letter pairs.

Llama numeric sits exactly at the 4-card floor of the decision rule.

**Diagnostics:**
- **Range arm:** symbol-index features match well (0.88), but rank features do not (0.55). The range arm's apparent source signal is therefore alphabet order and first-block composition, not continuation.
- **Nonconsecutive arm:** symbol-index features within the arm classify sources at chance (balanced accuracy 0.50 vs 1/3; [within_domain.csv](within_domain.csv)). The nonconsecutive set removes the alphabet cue as intended.

**Within-arm three-way source classification** (rank features; chance 1/3):
- numeric 0.79 [0.63, 0.95];
- noncons 0.68 [0.49, 0.88];
- scrambled 0.70 [0.52, 0.89];
- range 0.37 [0.11, 0.63].

**Sensitivity analyses** ([matching_sensitivity.csv](matching_sensitivity.csv), primary arm):

| Variant | Two-domain AUROC | Numeric-only AUROC |
|---|---|---|
| deduplicated within split | 0.680 [0.576, 0.783] | 0.645 [0.563, 0.735] |
| cross-split duplicates kept in test | 0.806 [0.647, 0.920] | 0.588 [0.502, 0.689] |
| all valid traces (no permutation filter) | 0.706 [0.596, 0.815] | 0.594 [0.501, 0.684] |

### Post-hoc checks (not in the frozen plan; [posthoc.py](../../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/posthoc.py), [posthoc.json](posthoc.json))

**Two-source breakdowns with card-bootstrap intervals** (primary arm):

| Pair | Two-domain | Numeric-only |
|---|---|---|
| Qwen vs Mistral | 0.649 [0.481, 0.854], p = 0.006 | **0.508 [0.422, 0.576], p = 0.24** |
| Qwen vs Llama | 0.809 [0.611, 0.956], p = 0.0005 | 0.557 [0.364, 0.778], p = 0.089 |
| Mistral vs Llama | 0.875 [0.677, 0.988], p = 0.0005 | 0.773 [0.619, 0.938], p = 0.0005 |

The pooled numeric-only result comes from Mistral vs Llama. Mistral's shared restart rule distinguishes it from Llama's diffuse continuation, but the same rule does not separate Qwen from Mistral across symbols. The handoff asked for exactly this check: Llama carries the transfer while Qwen versus Mistral stays unresolved.

**Display-order control:**
- **Step 1.** Removing nonconsecutive traces whose first six rolls are the displayed order (Qwen 7, Mistral 20, Llama 7) leaves only 2 Mistral test cards.
  - Two-domain: 0.647 [0.443, 0.841], p = 0.004.
  - Numeric-only: 0.558 [0.428, 0.705], p = 0.067.
- **Step 2.** Also removing traces whose rolls 7-10 cycle the displayed list gives:
  - two-domain 0.721 [0.548, 0.865], but balanced accuracy 0.50;
  - numeric-only 0.538 [0.413, 0.703].

On this bank, the cross-domain advantage does not clearly survive removal of the display-order cue.

## Verdict

**The frozen rule's verdict.** The frozen rule ([summary.json](summary.json)) gives **worth scaling**: the primary two-domain and numeric-only AUROCs are both above the permutation null with lower bounds above 0.5.

**My reading is closer to "source matching without a robust shared rule".** Four reasons:
1. Numeric-only transfer is weak: balanced accuracy at the development threshold is 0.53, with an interval including 0.5.
2. That transfer does not resolve Qwen vs Mistral.
3. It does not survive the display-order control.
4. The bank is small (4-8 test cards per source and arm). Every result is conditional on constrained decoding, and for Mistral's letter arms the constraint overrides 96% of its first-step probability.

**What scaling would need:**
- a bigger constrained bank, so that Llama numeric is not at the card floor and the display-order control keeps enough Mistral cards;
- the Qwen–Mistral pair and the display control as preregistered tests.

**What is not supported:**
- spending on recognition prompts with this bank;
- any claim about recognition.

## Files

- `raw/<model>/{smoke,corpus}.jsonl`: every generation with seeds, prompts, rendered prompts, token ids, per-step top-5 log probabilities and the constraint mass.
- `raw/selection.json`: the format selection.
- `raw/*/env_*.json`: environments, replay and file checks.
- `results/`: the tables above, `CHECKS.md`, `summary.json` and `posthoc.json`.
- `host_logs/`: setup, stage logs and the Llama hash verification.
- `run_record.json`: instance, cost and file hashes.
- Regenerate the analysis with `PYTHONPATH=src python -m spar_dynamic.corpus_pilot analyse`; no model calls.
