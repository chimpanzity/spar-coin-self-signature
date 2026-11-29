# 42 · Three-grid dice × coin SAME/DIFFERENT pilot (2026-11-29)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP42_DICE_COIN_THREE_GRID_v1.0` |
| Design source | `docs/handoffs/SPAR_Dice_Coin_Loula_Three_Grid_Pilot_Handoff.md` |
| Status | **Complete.** Frozen at `e7c17f6`; 16/16 checks pass; 18 draws + 81 judgments; $0.51 (of $2.15 shared with 41) |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/grids.md](results/grids.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 41](../41_2026-11-29_association_smoke_test/) |

**Result.**
- **Cards:** three usable grids, with 18/18 valid cards and no recovery. The cards are low in diversity (every coin card starts `H T`, and Qwen repeats one coin card), and the constraint overrode Mistral's prose start ("Here", 0.80) on coin.
- **Answer collapse:** every judge gave one answer to all 27 pairs: Qwen always DIFFERENT, Mistral and Llama always SAME. Balanced accuracy is 0.50 for all three, and the candidate scores give the same labels.
- **No ownership signal:** the contrasts (−1.0, +0.5, +0.5; average 0.0) reflect fixed answers, not ownership. On centred candidate log odds they are −0.08, −0.20 and −0.15.
- **Not ready for a held-out study:** the one-word SAME/DIFFERENT format needs to change, for example to a bias-cancelling forced choice.

The grids table stands in for a figure ([results/grids.md](results/grids.md)).

Code: `src/spar_dynamic/dice_coin_grid/` (`freeze`, `validate`, `analyse`; GPU `gpu.py G|cards|J`, host driver `run_stage.sh`). Tests: `tests/test_dice_coin_grid.py`.
