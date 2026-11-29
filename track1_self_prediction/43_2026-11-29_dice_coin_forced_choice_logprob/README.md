# 43 · Dice–coin forced-choice log-prob pilot (2026-11-29)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP43_DICE_COIN_FORCED_CHOICE_LOGPROB_v1.0` |
| Design source | `docs/handoffs/SPAR_Loula_Dice_Coin_Forced_Choice_Logprob_Pilot_Handoff.md` |
| Status | **Complete.** Frozen at `e7504d1`; 16/16 checks pass; 120 judgments on Experiment 42's cards; $0.87 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/item_table.md](results/item_table.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 42](../42_2026-11-29_dice_coin_three_grid_pilot/) |

**Result.**
- **Controls:** only Mistral recovered the known-rule matches in log-probabilities (M +2.69 on both), and it never gave a valid letter. Qwen and Llama mainly preferred the alternating coin whatever the anchor (Qwen K1 −3.08 / K2 +7.52; Llama −0.83 / +0.82).
- **Real items:** order-corrected matching evidence is near zero for every judge (mean +0.019, +0.006, +0.001 nats; 9/18, 8/18, 9/18 positive), next to position preferences up to +3.25. Free answers are position defaults: Qwen always A, Llama mostly B, Mistral writes prose.
- **Ownership:** owner − uninvolved is +0.09, −0.02, +0.11 (average +0.06), with no rotation. *Post hoc,* the variation is a coin-card preference shared by all judges (Qwen's cards over Mistral's over Llama's), not anchor-linked matching.

The per-item paired-orientation table stands in for a figure ([results/item_table.md](results/item_table.md)).

Code: `src/spar_dynamic/dice_coin_forced_choice/` (`freeze`, `validate`, `analyse`; GPU `gpu.py J`, host driver `run_stage.sh`, `remote_setup.sh`); post hoc `src/spar_dynamic/dice_coin_forced_choice_posthoc.py`. Tests: `tests/test_dice_coin_forced_choice.py`.
