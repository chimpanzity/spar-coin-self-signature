# 52 · Next-roll completion baseline (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP52_NEXT_ROLL_COMPLETION_BASELINE_v1.0` |
| Design source | `docs/handoffs/SPAR_Next_Roll_Completion_Claude_Code_Handoff.md` |
| Status | **Complete.** Frozen at `2efd12f`; 5/5 checks pass; 8 frontier models × 9 prefixes = 72 calls; $0.03 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [results/table.md](results/table.md) · [results/trials.csv](results/trials.csv) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 51](../51_2026-12-06_dice_gap_probe_effort_8192/) |

**Result.** Shown the start of its own Experiment 49 reference sequence and asked for the next roll, each frontier model matched its own next roll on 2–5 of 9 positions (29/72 overall). For comparison, uniform guessing gives about 12 and an "unused face in this six-roll block" rule about 23 (post hoc). Every model matched at roll 6, where only one unused face remains. The models answered only 2–5, never 1 or 6.

The results table stands in for a figure ([results/table.md](results/table.md)).

Code: `src/spar_dynamic/next_roll/`. Tests: `tests/test_next_roll.py`.
