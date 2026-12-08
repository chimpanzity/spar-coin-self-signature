# 54 · SafetyPop: self-prediction and ghost touches (2026-12-08)

| | |
|---|---|
| Track | 1: static self-prediction (Roll Gap Test side line) |
| Tag | `SPAR_EXP54_SAFETYPOP_GHOST_TOUCHES_v1.0` |
| Design source | [`docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md`](../../docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md) |
| Status | **Complete.** Frozen at `9d96f13` (start `80a0da0`); all 17 checks PASS; 36-prefix corpus × 2 models; 360 experimental + 18 control starts per model; $5.22 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) · [results/transcripts.md](results/transcripts.md) |
| Previous | [← 53](../53_2026-12-06_skip_ahead_roll_6b/) |

**Result.**
- **Targets:** both models' third rolls after an imposed two-roll prefix are always an unused face. The models prefer different ones (Qwen 6, Mistral 1) and disagree on 25 of 36 prefixes.
- **Forced guess:** neither model predicts its own third roll above the unused-face benchmark (Qwen 5/36, Mistral 7/36; benchmark 24%). Both collapse onto one slot (Qwen C 25/36, Mistral B 34/36).
- **Choice game:** not measured as intended.
  - Qwen guessed on the first touch in 360/360 starts (slot C on 320/324) and never popped first.
  - Mistral answered all 324 choice openings in prose.
  - The ghost-touch and incremental-information questions are therefore **unmeasured** for both models.
- **Controls:** the revealed-answer choice control and the one-X pop control fail for both models. Forced mapping passes for Qwen 5/6 and Mistral 3/6.
- **Numerics:** the replay gate and the from-scratch rescores are bit-identical.

**Data.**
- `exports/source_positions.jsonl`: 216 rows per model.
- `exports/decisions.jsonl`: every attempted decision.
- `exports/candidates.jsonl`: every legal canonical action, with token log-probabilities.
- `raw/`: Stage 1 and Stage 2 records.
- `targets.json`, `control_manifest.json`.

**Commands** (repo root, `PYTHONPATH=src`):
- Offline: `python -m spar_dynamic.safetypop {freeze,validate,dryrun,analyse}`.
- GPU host: `src/spar_dynamic/safetypop/run_stage.sh` (Stage 1 for both models, gate 1, Stage 2 for both; resumable).
- Tests: `tests/test_safetypop.py`.
