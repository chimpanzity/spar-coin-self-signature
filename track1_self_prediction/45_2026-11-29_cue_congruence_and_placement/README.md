# 45 · Cue congruence, request wording and history placement (2026-11-29)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP45_CUE_CONGRUENCE_AND_PLACEMENT_v1.0` |
| Design source | `docs/handoffs/SPAR_Experiment_4_Followup_Claude_Code_Handoff.md` (follow-up to Experiment 44) |
| Status | **Complete.** Frozen at `36ae82e`; 12/12 checks pass; 384 design cells + 8 native-C anchors on Qwen3-32B and Mistral Small 3.2; all 120 archived counterparts bit for bit; rental shared with Experiment 46 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/item_tables.md](results/item_tables.md) · [results/CHECKS.md](results/CHECKS.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 44](../44_2026-11-29_revised_roll_sequence_completion/) |

**Result.**
- **A (cue):** "same model and checkpoint as you" raises log p(true) by about as much on the other model's rolls as on the predictor's own (own − other: +0.32, −0.17, −0.02, +0.09 nats). Correct answers barely change (5 vs 7 of 64). Its clearest effect is that Mistral answers in digits.
- **B (wording, user-turn history):** "write" vs "predict" is weak and mixed in log p. Mistral answers "predict" in prose (0/32 valid).
- **C (placement, one shared next-roll instruction):** with the prefix as unfinished assistant output, the first new roll is correct in 20/32 intact cells, against 8/32 with the same prefix in the user turn (Δ log p +0.09 to +1.39). The models then keep generating rather than stopping, and the gap does not help. The handoff's rule therefore favours placement over wording; the one-roll instruction lowers the native advantage on some K = 7 items.

![Mean p(true) by block, arm, predictor and history](figures/fig45_blocks.png)

Code: `src/spar_dynamic/cue_placement/` (`freeze`, `validate`, `dryrun`, `analyse`; GPU `gpu.py`, host driver `run_stage.sh`, `remote_setup.sh`; figure `figures.py`). Tests: `tests/test_cue_placement.py`.
