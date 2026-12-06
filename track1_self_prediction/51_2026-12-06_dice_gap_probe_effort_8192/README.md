# 51 · Experiment 50 rerun at an 8,192-token cap (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP51_DICE_GAP_PROBE_EFFORT_8192_v1.0` |
| Design source | `docs/handoffs/SPAR_Dice_Gap_Probe_8192_Full_Rerun_Claude_Code_Handoff.md` |
| Status | **Complete.** Freezes `864c258` and `0554131`; 8/8 checks pass; 7 routes, 140 scored calls; $1.57 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [results/cells.md](results/cells.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 50](../50_2026-12-06_dice_gap_probe_effort_paired/) |

**Result.**
- **Out-of-tokens:** with four times the token budget at both efforts, MAX calls that ran out of tokens fell from 11 to 4 (Gemini still did on 3 calls).
- **Forecasts:** frontier MAX forecasts rose a little: A 7, B 5, C 10 of 12 (LOW: 3, 4, 10).
- **Production:** MAX still changed the model's own continuation on half the items (P target 11 → 6 of 12; exact pairs 11 → 4).
- **Fable:** its A and B gains recur (0 → 3, 1 → 3), but one of its MAX continuations now differs from the key.
- **Sol:** its changed-production caveat recurs.

The four-cell table stands in for a figure ([results/cells.md](results/cells.md)).

Code: `src/spar_dynamic/gap_probe_effort8k/` (reuses Experiment 50's code and files unchanged). Tests: `tests/test_gap_probe_effort8k.py`.
