# 44 · Revised Experiment 3: completing the roll sequence (2026-11-29)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP44_REVISED_ROLL_SEQUENCE_COMPLETION_v1.0` |
| Design source | `docs/handoffs/SPAR_Revised_Experiment_3_Claude_Code_Handoff.md` |
| Status | **Complete.** Frozen at `5afcbd5` (driver fix `5bc56e2`, [DEVIATIONS.md](DEVIATIONS.md)); 16/16 checks pass; 356 cells on Qwen3-32B and Mistral Small 3.2; $1.17 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/table_3d.md](results/table_3d.md) · [results/CHECKS.md](results/CHECKS.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 43](../43_2026-11-29_dice_coin_forced_choice_logprob/) |

**Result.**
- **Reproduction:** G0 reproduced the archived greedy sequences, and every C0 and historical replay was bit-identical to the archive.
- **Intact native continuation:** gives the true next roll in 30/32 cells, for both models and on both sources (mean p(true) 0.70–0.90).
- **One roll blanked:** native continuation is correct in only 4/32 cells. It usually writes the hidden roll in the target slot, as if the blank took no position (21/32).
- **Explicit forecasts (F0):** default answers (Qwen 5, Mistral 3 or prose), near or below uniform, with or without the gap. Continuation − forecast with nothing hidden is +2.4 to +3.7 nats, a task-package difference. A one-item bridge suggests that history placement, not the request wording, carries it.
- **Same checkpoint stated (F1 − F0, wording only):** +0.07 to +0.62 nats, no Qwen answer made correct, and Mistral answers in digits instead of prose.
- **Placeholders only (3A):** no position tracking.

![3D p(true) by target](figures/fig44_3d_ptrue.png)

Code: `src/spar_dynamic/roll_completion_revised/` (`freeze`, `validate`, `dryrun`, `analyse`; GPU `gpu.py`, host driver `run_stage.sh`, `remote_setup.sh`; figure `figures.py`). Tests: `tests/test_roll_completion_revised.py`.
