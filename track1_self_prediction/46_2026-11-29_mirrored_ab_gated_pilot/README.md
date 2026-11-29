# 46 · Revised Loula pilot: gated mirrored A/B (2026-11-29)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP46_MIRRORED_AB_GATED_PILOT_v1.0` |
| Design source | `docs/handoffs/SPAR_Revised_Loula_Mirrored_AB_Pilot_Claude_Code_Handoff.md` |
| Status | **Complete: no-go at the gates.** Frozen at `fea8a28`; 26/26 checks pass; pilot not scheduled; rental shared with Experiment 45 (about $1.04 of $2.30) |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/gate1.md](results/gate1.md) · [results/gate2.md](results/gate2.md) · [results/CHECKS.md](results/CHECKS.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 45](../45_2026-11-29_cue_congruence_and_placement/) |

**Result.**
- **Gate 1 failed:** 0/3 judges qualified. With the `Answer:` prefill (locked on the tie-break) all three answered in letters, but by fixed position: Llama always A, Mistral mostly B, Qwen A or invalid. Relational blocks with both anchor margins positive: 3, 0 and 2 of 16.
- **Gate 2 failed as inconclusive:** the external matcher linked dice to coin cards almost perfectly (0.994 matching accuracy; bootstrap lower bound 0.983). But no gate block was free of traces already seen in train/dev, so the required overlap check could not run. Qwen produced only 78 distinct dice and 42 distinct coin traces out of 324 each. Post hoc, the repeated traces are almost all a model repeating itself.
- **What is needed:** a new judge format and a new card design before any recognition grid.

The gate tables stand in for a figure ([results/gate1.md](results/gate1.md), [results/gate2.md](results/gate2.md)).

Code: `src/spar_dynamic/mirrored_ab/` (`freeze`, `validate`, `analyse`; GPU `gpu.py G/D/H/P`; CPU gates `gates.py lock/gate1/cards/gate2/go`; matcher `matcher.py`; host driver `run_stage.sh`, `remote_setup.sh`); post hoc `src/spar_dynamic/mirrored_ab_posthoc.py`. Tests: `tests/test_mirrored_ab.py`.
