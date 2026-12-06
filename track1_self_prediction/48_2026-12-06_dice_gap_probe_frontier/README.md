# 48 · Dice gap probe, phase 2: frontier transfer (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP48_DICE_GAP_PROBE_FRONTIER_v1.0` |
| Design source | `docs/handoffs/SPAR_Dice_Gap_Probe_Frontiers_Claude_Code_Handoff.md` |
| Status | **Complete.** Freezes `117eeff` (code) and `5d3e58f` (routes, before G0); 12/12 checks pass; 8-model panel via OpenRouter; $0.045 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [results/panel.md](results/panel.md) · [results/hitmap.md](results/hitmap.md) · [raw/routes.json](raw/routes.json) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 47](../47_2026-12-06_dice_gap_probe/) |

**Result.**
- **Availability and settings:** all eight models were available on first-party endpoints. Seven require reasoning (run at minimal effort); only Kimi ran with reasoning off.
- **Eligibility:** seven of eight routes did not regenerate a stable ten-roll trace (fewer than 4 of 5 identical), so they are not scored. That is not a forecasting failure.
- **GPT-6.2 Sol:** the only eligible route, and provisional (postflight drift). Correct of 8: A 2, B 4, C 6, D 8. Its B and C beat the best fixed face (2). It is a candidate for a separate multi-trace replication.
- **Implication:** whether the produce-versus-report dissociation transfers cannot be judged from this batch. The fixed-trace assay needs a multi-trace reference for frontier models.

The panel table and hit map stand in for a figure.

Code: `src/spar_dynamic/gap_probe_frontier/` (reuses `spar_dynamic.gap_probe` unchanged). Tests: `tests/test_gap_probe_frontier.py`.
