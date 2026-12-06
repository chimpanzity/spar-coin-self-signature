# 50 · Dice gap probe, paired LOW vs MAX reasoning (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP50_DICE_GAP_PROBE_EFFORT_PAIRED_v1.0` |
| Design source | `docs/handoffs/SPAR_Dice_Gap_Probe_Max_Reasoning_Claude_Code_Handoff.md` |
| Status | **Complete.** Freezes `8586bd6` (items, keys, efforts) and `1e8d491` (pairs and cap, before scored calls); 7/7 checks pass; 7 paired routes, 140 scored calls; $1.01 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [results/paired.md](results/paired.md) · [raw/effort_routes.json](raw/effort_routes.json) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 49](../49_2026-12-06_dice_gap_probe_prefix_qualified/) |

**Result.**
- **Overall:** maximum reasoning did not narrow the produce-versus-report gap on Experiment 49's 12 frontier items.
  - It changed production: the held-out continuation hit the target 12/12 at LOW and 6/12 at MAX.
  - Forecasts barely moved: A 4 → 5, B 4 → 6, C 10 → 9 of 12.
  - 11 MAX forecast calls ran out of the 2,048-token budget with no answer.
- **Claude Fable 5.2:** the clean exception. Production 3/3 at both efforts, and A 0 → 3 and B 1 → 3 at MAX.
- **Qwen:** with reasoning on, its continuations moved off the key and its forecasts stayed at 0.

The paired table stands in for a figure ([results/paired.md](results/paired.md)).

Code: `src/spar_dynamic/gap_probe_effort/` (reuses `gap_probe` and `gap_probe_prefix` unchanged). Tests: `tests/test_gap_probe_effort.py`.
