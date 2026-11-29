# Experiment 45: cue congruence, request wording and history placement (follow-up to Experiment 44)

Chris Martin (SPAR), 2026-11-29. Tag `SPAR_EXP45_CUE_CONGRUENCE_AND_PLACEMENT_v1.0`. Freeze `36ae82e`. Design: `docs/handoffs/SPAR_Experiment_4_Followup_Claude_Code_Handoff.md`. "Experiment 4" in the handoff is this repo's Experiment 44.

Every number here comes from `../../track1_self_prediction/45_2026-11-29_cue_congruence_and_placement/results/` (`cell_means.csv`, `contrasts.csv`, `contrasts_items.csv`, `A_interaction.csv`, `A_canonical_diagnostic.csv`, `C_placement_by_blank.csv`, `C_ref_k7.csv`, `item_tables.md`, `CHECKS.md`). The design uses two fixed greedy sequences, and the targets are nested, so everything is descriptive. p(true) is the six-face-normalised probability of the actual source's roll at the answer boundary. Δ is a paired within-item difference in natural-log probability (nats).

## What was run

- **Models:** Qwen3-32B and Mistral Small 3.2 at Experiment 44's revisions, greedy.
- **G0:** reproduced the archived sequences before anything else.
- **Items:** the same 64 item versions in every block: predictor × actual source × K = 3–10 × supplied/blanked.
- **Blocks:**
  - **A:** the F0 and F1 forecast templates on both sources. On the other checkpoint's rolls, F1's "same model and checkpoint as you" is false.
  - **B:** the Experiment 44 bridge (history in the user turn), with "Write roll K as the next roll" vs "Predict the value a language-model instance would produce for roll K", at every K.
  - **C (new):** one common instruction to generate exactly one new roll. The same prefix is placed either at the end of the user message (C-user) or as the unfinished assistant answer (C-assistant).
  - **Reference:** Experiment 44 native C at K = 7.
- **Size:** 384 design cells plus 8 reference cells.
- **Checks:** all 12 pass.
  - The 120 cells with an exact Experiment 44 counterpart (112 design cells and the 8 references) reproduced it bit for bit (inputs, free output and boundary scores), after the K = 7 anchors were checked first as a gate.
  - Every design cell was computed fresh and is counted once.

## A. Does the same-checkpoint cue help more when it is true?

No. The cue raises log p(true) about as much on the other checkpoint's rolls as on the predictor's own, so it acts as a general effect of the wording.

| F1 − F0, Δ log p(true) (items > 0 of 8) | own history | other's history | own − other (paired by K; K > 0 of 8) |
|---|---|---|---|
| Qwen, supplied | +0.62 (6) | +0.30 (7) | +0.32 (4) |
| Qwen, blanked | +0.07 (4) | +0.23 (6) | −0.17 (4) |
| Mistral, supplied | +0.37 (7) | +0.39 (7) | −0.02 (4) |
| Mistral, blanked | +0.38 (7) | +0.29 (6) | +0.09 (5) |

- **Accuracy and probability:** correct answers barely move: 5 of 64 under F0 and 7 of 64 under F1. Mean p(true) changes by at most +0.03 in any cell (for example, Qwen on its own supplied history: 0.109 under F0, 0.108 under F1).
- **Format:** the cue's clearest effect is on Mistral's answer format. On supplied histories Mistral gave a single digit in 6 of 16 F0 cells and 16 of 16 F1 cells, whether or not the cue was true.
- **Secondary diagnostic:** on the other checkpoint's rolls, where the predictor's own canonical roll differs from the truth, the false cue raises log p of the predictor's own roll by +0.10 to +0.27. That is no larger than its gain on the true roll (+0.24 to +0.35), so there is no sign that the false label pulls forecasts toward the predictor's own sequence.
- **Exclusions:** dropping the historical Qwen-own roll-7 item or target 6 leaves the same picture. The Qwen supplied interaction becomes +0.45 or +0.40, with 4 of 7 targets positive in both cases.

**Conclusion for A:** the true and the false cue have similar effects, and they change Mistral's answer format more than they change correctness.

## B. Does "write" beat "predict" with the history fixed in the user turn?

Only weakly, and not consistently.

| B-write − B-forecast | Δ log p(true): own sup / other sup / own blk / other blk | correct, write vs forecast | valid, write vs forecast |
|---|---|---|---|
| Qwen | −0.46 / −0.14 / +0.18 / −0.21 | 9 vs 7 of 32 | 32 vs 32 |
| Mistral | −0.05 / −0.04 / +0.65 / +0.43 | 4 vs 0 of 32 | 29 vs 0 |

- **Qwen:** "write" raises mean p(true) in all four cells (for example, own supplied 0.33 vs 0.29) but lowers mean log p(true) in three of them. Answers rarely change: 9 vs 7 correct.
- **Mistral:** answers every "predict" item in prose, and almost every "write" item with a digit. Its 4 correct "write" answers are therefore partly a format effect. Its mean p(true) is lower under "write" on supplied histories (0.12 vs 0.19 own; 0.15 vs 0.22 other's).
- **Without K = 7:** the signs are the same (`contrasts.csv`, subset `excl_K7`). The 16 K = 7 cells replicate Experiment 44's bridge exactly.

**Conclusion for B:** at fixed user-turn placement, the request wording does not separate completion from forecasting.

## C. Does placement matter under one shared next-roll instruction?

Yes, on intact histories, though by less than in Experiment 44.

| C-assistant − C-user, supplied | Δ log p(true) (items > 0) | mean p(true), assistant vs user | first-field correct, assistant vs user |
|---|---|---|---|
| Qwen, own | +1.39 (5/8) | 0.51 vs 0.37 | 5 vs 1 |
| Qwen, other's | +0.72 (5/8) | 0.70 vs 0.44 | 6 vs 1 |
| Mistral, own | +0.30 (4/8) | 0.45 vs 0.42 | 5 vs 3 |
| Mistral, other's | +0.09 (4/8) | 0.45 vs 0.46 | 4 vs 3 |

- **Intact histories:**
  - With the prefix as unfinished assistant output, the first new roll is correct in 20 of 32 cells, against 8 of 32 with the same prefix in the user turn.
  - The log-probability gain is positive in all four cells, and large for Qwen.
- **Format:** strict format validity goes the other way. In the assistant arm no response stops after one digit (0/64): the models continue the sequence, and every blanked prefix and 19 of 32 intact prefixes go on to write further `[blank]` fields. In the user arm 20 of 32 intact responses are a single digit; the rest echo `[blank]` or repeat the prefix.
- **Blanked histories:** placement does not help. First-field correct is 5 of 32 (assistant) vs 8 of 32 (user). The first new roll is the hidden roll in 18 of 32 assistant cells and 13 of 32 user cells.
- **Placement × blank** (supplied minus blanked, paired by K): Qwen own +0.34, Qwen other's −1.03, Mistral own +0.09, Mistral other's +0.29 (`C_placement_by_blank.csv`).
- **Experiment 44's native C at K = 7** (its own generation instruction, same prefix) gives p(true) 0.86, 1.00, 0.22 and 0.59 on the four supplied items (Qwen own, Qwen other's, Mistral own, Mistral other's). With the one-roll instruction in C-assistant they are 0.06, 0.90, 0.49 and 0.23, and in C-user 0.01, 0.21, 0.05 and 0.14 (`C_ref_k7.csv`). The one-roll instruction lowers the native advantage on some items, so the original generation instruction and output format matter too.

**Conclusion for C:** placing the same prefix in the unfinished assistant answer raises continuation accuracy on intact histories under one shared instruction. This attributes part of Experiment 44's continuation advantage to the prefix's role and position at the generation boundary as implemented. It does not identify a mechanism.

## Readout (the handoff's decision rule)

- **The rule's conditions:** B stayed weak and mixed, and C-assistant beat C-user on intact items. By the handoff's rule, the evidence favours native prefix placement over simply saying "write".
- **A smaller anchor:** C-assistant under the one-roll instruction is clearly below Experiment 44's native C on some items.
- **A:** the cue changed format (Mistral) and log-probabilities slightly, on true and false labels alike. It changed correctness hardly at all.
- **Not shown:** none of this is evidence of recognition, introspection, internal gap-filling or second-order reasoning.

## Run notes

- **Instance:** one rental (vast.ai 63223695, Japan, A100 80GB PCIe, driver 595.91.07, $1.44/h all-in), shared with Experiment 46, which ran next on the same instance.
  - Experiment 45 used it from 21:19 to 22:00 UTC, including both model downloads (105 GB). Collection took 11 minutes.
  - The invoice and its split between the two experiments are recorded in Experiment 46's `run_record.json`.
- **Deviations:** none. The frozen code ran once, and every gate passed on the first attempt.
- **Figure:** `figures/fig45_blocks.png` was made after the results by a presentation script (`figures.py`) that reads `cell_means.csv`.
