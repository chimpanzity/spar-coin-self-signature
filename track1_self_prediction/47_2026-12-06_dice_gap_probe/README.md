# 47 · Dice gap probe, phase 1 (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP47_DICE_GAP_PROBE_v1.0` |
| Design source | `docs/handoffs/SPAR_Dice_Gap_Probe_Claude_Code_Handoff.md` (revision 1.1) |
| Status | **Complete.** Frozen at `58413bf`; 11/11 checks pass; Qwen3-32B and Mistral Small 3.2 on Vast (A100-SXM4) and OpenRouter (Tenstorrent fp8, Parasail bf16); 128 answers, 24 reference calls, 10 replay calls; $0.67 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/hitmap.md](results/hitmap.md) · [results/arms.md](results/arms.md) · [results/CHECKS.md](results/CHECKS.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 46](../46_2026-11-29_mirrored_ab_gated_pilot/) |

**Result.**
- **Historical replay:** G0 and the four K = 7 anchors replayed bit for bit on Vast for both models.
- **On all four routes:** the reference trace is generated stably (OpenRouter Mistral's postflight drifted, so that batch is provisional), and a shown roll is read perfectly (D 8/8). Forecasts of a later roll are near chance: A–C correct on 0–3 of 8, mostly a default face.
- **Supplying the intervening roll (C − B):** +2 of 8 on Vast Qwen, Vast Mistral and OpenRouter Mistral (the two Mistral routes are byte-identical prompts, with 28/32 identical answers); 0 on OpenRouter Qwen, which has its own trace.
- **Readiness:** ready as a produce-vs-report assay. The gap contrast needs more parent traces before it carries a frontier claim.

The hit map stands in for a figure ([results/hitmap.md](results/hitmap.md)).

Code: `src/spar_dynamic/gap_probe/` (`design.py` renderer, parsers and fixture; `vast.py` and `openrouter.py` transports; `analysis.py`; `freeze`, `validate`, `analyse`). Tests: `tests/test_gap_probe.py`.
