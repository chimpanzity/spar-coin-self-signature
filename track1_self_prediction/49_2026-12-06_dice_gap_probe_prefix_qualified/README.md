# 49 · Dice gap probe, qualified by prompted continuation (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP49_DICE_GAP_PROBE_PREFIX_QUALIFIED_v1.0` |
| Design source | `docs/handoffs/SPAR_Dice_Gap_Probe_Prefix_Qualified_Claude_Code_Handoff.md` |
| Status | **Complete.** Freezes `025c41d` (code and routes) and `511f611` (eligibility, before any forecast call); 24/24 checks pass; 10 OpenRouter routes (Qwen and Mistral bridge + 8 frontier); $0.21 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [results/qualification.md](results/qualification.md) · [results/arms.md](results/arms.md) · [results/hitmap.md](results/hitmap.md) · [results/bridge_vs_exp47.md](results/bridge_vs_exp47.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 48](../48_2026-12-06_dice_gap_probe_frontier/) |

**Result.**
- **Qualification:** 14 of 80 nominated items qualified on 7 of 10 routes; Mistral, GPT-6.2 Astra and Kimi had none.
- **Frontier, on 12 eligible items:** held-out production gave the target roll 12/12 and lookup 12/12, but forecasting gave 3/12 (implicit gap) and 4/12 (blank). With the intervening roll shown it gave 10/12.
  - Paired: production right and forecast wrong on 9 (A) and 8 (B) items, with no case the other way.
- **Qwen:** the same pattern, with its Experiment 47 answers reproduced exactly on 8 shared prompts.
- **Sol:** its one qualified item reproduced Experiment 48's answers. Its earlier signal is neither confirmed nor ruled out.

The hit map stands in for a figure ([results/hitmap.md](results/hitmap.md)).

Code: `src/spar_dynamic/gap_probe_prefix/` (reuses `gap_probe` and the Experiment 48 routes unchanged). Tests: `tests/test_gap_probe_prefix.py`.
