# 56 · SafetyPop: fixed-number, two-step pilot (2026-12-08)

| | |
|---|---|
| Track | 1: static self-prediction (Roll Gap Test side line) |
| Tag | `SPAR_EXP55_SAFETYPOP_FIXED_NUMBER_v1.0` |
| Design source | [`docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md`](../../docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md) |
| Status | **Complete: stopped at calibration for both models.** Frozen and run as "55", renumbered ([DEVIATIONS.md](DEVIATIONS.md)). Frozen at `5dbeba2` (start `100fbcc`); all 15 checks PASS; 36 controls per model, 0 main starts; $2.47 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) · [results/transcripts.md](results/transcripts.md) |
| Previous | [← 55](../55_2026-12-08_safetypop_openrouter_opus_sol/) · [54](../54_2026-12-08_safetypop_ghost_touches/) |

**Result.**
- **Design:** Experiment 54's choice game rebuilt with numbers in place of letters and a two-step touch (route, then number), with a calibration screen before the main run.
- **Qwen fails the screen.**
  - It returns a disclosed number in the forced format (6/6).
  - It answers every choice route question with route and number in one reply (`**GUESS** 5`), which the frozen parser rejects (30/30).
  - Read leniently (post hoc), it still pops on only 2/6 single-bubble boards and 0/6 two-X price boards.
- **Mistral fails the screen.** It answers in prose: all choice openings hit the 128-token cap, and 6/6 forced controls are prose.
- **Not run:** the 720 main starts, so self-prediction, ghost touches and the post-miss analysis are untested.
- **Stack:** bit-identical. Exp 54 targets reproduced 36/36 per model, and the rescores are exact.

**Data.**
- `raw/{qwen,mistral}/`: controls, screen, environment and archival replay.
- `exports/`: routes, numeric candidates (both canonical branches), touches, and Exp 54 source positions (copied).
- `results/`: calibration tables, usability, checks, transcripts.
- `posthoc/`: lenient reading of combined replies.

**Commands** (repo root, `PYTHONPATH=src`): `python -m spar_dynamic.safetypop_fixed {freeze,validate,dryrun,analyse}`; GPU host: `src/spar_dynamic/safetypop_fixed/run_stage.sh`.
