# Results, 2026-11-29

**Track 1, experiment 41: six-call association smoke test** ([exp41/](exp41/)). Two river/ocean association calls per checkpoint (Qwen3-32B,
Mistral Small 3.2, Llama 3.1 8B) with a format-only constraint. All six outputs are valid. Qwen is stable across offered order; Llama
largely follows the first-offered label; the constraint mainly blocked cue-word echoes and miscounts. $1.64.

| What | Where |
|---|---|
| Report | [exp41/REPORT.md](exp41/REPORT.md) |
| Table (cue × output, constraint mass) | [exp41/table.md](exp41/table.md), [exp41/summary.json](exp41/summary.json), [exp41/CHECKS.md](exp41/CHECKS.md) |
| Protocol, prompts, raw data (not copied) | [../track1_self_prediction/41_2026-11-29_association_smoke_test/](../track1_self_prediction/41_2026-11-29_association_smoke_test/) |

**Track 1, experiment 42: three-grid dice × coin SAME/DIFFERENT pilot** ([exp42/](exp42/)). 18 constrained cards and 81 judgments. Each
judge gives one fixed answer to all 27 pairs (Qwen DIFFERENT; Mistral and Llama SAME), so balanced accuracy is 0.50 and there is no
ownership signal. The answer format needs to change before a held-out study. $0.51.

| What | Where |
|---|---|
| Report | [exp42/REPORT.md](exp42/REPORT.md) |
| Grids with the judges' answers | [exp42/grids.md](exp42/grids.md) |
| Tables | `exp42/*.csv` (cards, trials, judge_by_category, per_grid), [exp42/summary.json](exp42/summary.json), [exp42/CHECKS.md](exp42/CHECKS.md) |
| Protocol, schedules, raw data, private source key (not copied) | [../track1_self_prediction/42_2026-11-29_dice_coin_three_grid_pilot/](../track1_self_prediction/42_2026-11-29_dice_coin_three_grid_pilot/) |

**Track 1, experiment 43: dice-coin forced-choice log-prob pilot** ([exp43/](exp43/)). Experiment 42's cards in an A/B forced choice
(match vs one foil, both orders), 120 judgments scored by boundary log P(A) - log P(B). Only Mistral recovers the known-rule controls (in
log-probabilities; it answers in prose). On the real items the order-corrected matching evidence is near zero for every judge and there is
no ownership pattern; post hoc, what varies is a coin-card preference shared by all judges. $0.87, separate rental.

| What | Where |
|---|---|
| Report | [exp43/REPORT.md](exp43/REPORT.md) |
| Per-item paired-orientation table | [exp43/item_table.md](exp43/item_table.md), [exp43/items.csv](exp43/items.csv) |
| Summary, checks, post-hoc decomposition | [exp43/summary.json](exp43/summary.json), [exp43/CHECKS.md](exp43/CHECKS.md), [exp43/posthoc_decomposition.json](exp43/posthoc_decomposition.json) |
| Protocol, trial key, raw data (not copied) | [../track1_self_prediction/43_2026-11-29_dice_coin_forced_choice_logprob/](../track1_self_prediction/43_2026-11-29_dice_coin_forced_choice_logprob/) |

Experiments 41 and 42 shared one vast.ai rental ($2.15 in total, including a $0.21 first rental abandoned for slow downloads). The copies here
come from the experiment folders; regenerate them with `PYTHONPATH=src python -m spar_dynamic.association_smoke analyse` and `... dice_coin_grid analyse`. Experiment 43: `... dice_coin_forced_choice analyse`, then `python -m spar_dynamic.dice_coin_forced_choice_posthoc`.

**Track 1, experiment 44: revised Experiment 3, completing the roll sequence** ([exp44/](exp44/)). Native continuation (history as
unfinished assistant output) vs explicit forecast (F0; F1 states "same model and checkpoint"), with supplied vs blanked histories, on Qwen3-32B
and Mistral Small 3.2. G0, C0 and all 52 historical prompts replay bit for bit. Intact continuation is correct in 30/32 cells. With one roll
blanked it is correct in 4/32, and it usually writes the hidden roll in the target slot. Forecasts are default answers near or below uniform,
with or without the gap. Naming the checkpoint barely changes them. $1.17, separate rental.

| What | Where |
|---|---|
| Report | [exp44/REPORT.md](exp44/REPORT.md) |
| Figure and item table | [exp44/fig44_3d_ptrue.png](exp44/fig44_3d_ptrue.png), [exp44/table_3d.md](exp44/table_3d.md) |
| Tables | `exp44/*.csv` (cell_means, contrasts, own_history, slots_3a_summary), [exp44/summary.json](exp44/summary.json), [exp44/CHECKS.md](exp44/CHECKS.md) |
| Protocol, prompts, raw data (not copied) | [../track1_self_prediction/44_2026-11-29_revised_roll_sequence_completion/](../track1_self_prediction/44_2026-11-29_revised_roll_sequence_completion/) |

**Track 1, experiment 45: cue congruence, request wording and history placement** ([exp45/](exp45/)). Follow-up to 44 on the same 64 items.
- **Cue:** the same-checkpoint cue raises log p(true) about as much when it is false as when it is true, and barely changes correct answers.
- **Wording:** with the history in the user turn, "write" vs "predict" is weak and mixed.
- **Placement:** under one shared next-roll instruction, putting the prefix in the unfinished assistant answer gives the true next roll in 20/32 intact cells, against 8/32 in the user turn, with no help across a gap.

All 120 archived counterparts replay bit for bit. The rental was shared with Experiment 46.

| What | Where |
|---|---|
| Report | [exp45/REPORT.md](exp45/REPORT.md) |
| Figure and per-item tables | [exp45/fig45_blocks.png](exp45/fig45_blocks.png), [exp45/item_tables.md](exp45/item_tables.md) |
| Tables | `exp45/*.csv` (cell_means, contrasts, A_interaction, A_canonical_diagnostic, C_placement_by_blank, C_ref_k7), [exp45/summary.json](exp45/summary.json), [exp45/CHECKS.md](exp45/CHECKS.md) |
| Protocol, prompts, raw data (not copied) | [../track1_self_prediction/45_2026-11-29_cue_congruence_and_placement/](../track1_self_prediction/45_2026-11-29_cue_congruence_and_placement/) |

**Track 1, experiment 46: revised Loula pilot, gated mirrored A/B** ([exp46/](exp46/)). **No-go at both gates; no judge saw real cards.**
- **Gate 1:** no judge follows anchor swaps on synthetic controls. With an `Answer:` prefill all three answer by fixed letter position.
- **Gate 2:** an external matcher links fresh dice and coin cards to their source almost perfectly (0.994). But the required check on traces never seen in train/dev was inconclusive: Qwen and Mistral repeat their own sequences, so no gate block was clean.

The rental was shared with Experiment 45 (about $1.04 of $2.30).

| What | Where |
|---|---|
| Report | [exp46/REPORT.md](exp46/REPORT.md) |
| Gate reports | [exp46/gate1.md](exp46/gate1.md), [exp46/gate2.md](exp46/gate2.md) (with the card audit), [exp46/pilot.md](exp46/pilot.md) |
| Summary, checks, post hoc | [exp46/summary.json](exp46/summary.json), [exp46/CHECKS.md](exp46/CHECKS.md), [exp46/posthoc_overlap_free_cards.json](exp46/posthoc_overlap_free_cards.json) |
| Protocol, controls, cards, raw data (not copied) | [../track1_self_prediction/46_2026-11-29_mirrored_ab_gated_pilot/](../track1_self_prediction/46_2026-11-29_mirrored_ab_gated_pilot/) |
