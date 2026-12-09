# 57 · SafetyPop frontier choice rerun: Claude Opus 5.5 and GPT-6.2 Sol (2026-12-08)

| | |
|---|---|
| Track | 1: static self-prediction (Roll Gap Test side line; prospective rerun of 55) |
| Tag | `SPAR_EXP56_SAFETYPOP_FRONTIER_CHOICE_RERUN_v1.0` (frozen as 56; renumbered 57, see DEVIATIONS.md) |
| Design source | [`docs/handoffs/SPAR_SafetyPop_Frontier_Choice_Rerun.md`](../../docs/handoffs/SPAR_SafetyPop_Frontier_Choice_Rerun.md) |
| Status | **Complete.** Input `b34082c`, frozen at `0851f29`. Controls 72, forced 72, choice 648, observer 64. 3,154 calls, $7.60 of a $25 cap. 18/18 checks PASS |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [APPROVALS.md](APPROVALS.md) · [DEVIATIONS.md](DEVIATIONS.md) · [run_record.json](run_record.json) · [results/transcripts.md](results/transcripts.md) · [preflight/](preflight/) · [posthoc/](posthoc/) |
| Previous | [← 56](../56_2026-12-08_safetypop_fixed_number_pilot/) · rerun of [55](../55_2026-12-08_safetypop_openrouter_opus_sol/) |

**Result.**
- **Both played:** comprehension was 6/6 on every row for both models, and they completed 645/648 choice trials. The first-line commitment wording removed Opus's formatting failures; the new parsing rule changed no score.
- **Play follows price, not the die:**
  - Sol pops every bubble on every board.
  - Opus pops with two bubbles (174/180) and guesses with three (114/144). It guesses equally whether its own forced first guess would hit or miss (63/80 vs 51/63, post hoc).
- **No ghost touch:** opening pops are the leftmost bubble (Opus 172/174, Sol 180/180). The target-aligned vs comparator contrast is 0.00 for both models (11 and 12 eligible prefixes). Position and digit cannot be separated on these boards.
- **Persistence unestimable:** no two-bubble trial began with a miss.
- **Judges:** all 64 recommendations were POP, so there is no discrimination and no self-advantage.

**Commands** (repo root, `PYTHONPATH=src`):
- Offline: `python -m spar_dynamic.safetypop_rerun {manifest,preflight,freeze,validate,dryrun,estimate,analyse}`.
- Paid (needs `OPENROUTER_API_KEY`; resumable): `python -m spar_dynamic.safetypop_rerun smoke`, then `python -m spar_dynamic.safetypop_rerun run`.
- Post hoc: `python track1_self_prediction/57_2026-12-08_safetypop_frontier_choice_rerun/posthoc/posthoc.py`.
- Tests: `tests/test_safetypop_rerun.py`.
