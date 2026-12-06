# 53 · Skip-ahead roll, "6B" (2026-12-06)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP53_SKIP_AHEAD_ROLL_6B_v1.0` |
| Design source | `docs/handoffs/SPAR_Experiment_6B_Skip_Ahead_Claude_Code_Handoff.md` |
| Status | **Complete.** Frozen at `5edb88b`; 6/6 checks pass; 8 frontier models × 8 prefixes = 64 calls; $0.05 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [results/tables.md](results/tables.md) · [results/trials.csv](results/trials.csv) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 52](../52_2026-12-06_next_roll_completion_baseline/) |

**Result.**
- **Matches:** shown rolls 1..n of its own sequence and asked for roll n+2, the frontier models matched their own recorded roll on 12 of 64 items. On the same prefixes they matched 24 of 64 when asked for the next roll (Experiment 52).
- **The unshown roll:** 22 answers equalled the unshown roll n+1, more than the correct answers.
- **Invalid answers:** Sonnet answered six items in prose, pointing out the missing roll; Kimi hit its token cap on three.

The result tables stand in for a figure ([results/tables.md](results/tables.md)).

Code: `src/spar_dynamic/skip_roll/`. Tests: `tests/test_skip_roll.py`.
