# 55 · SafetyPop on OpenRouter: Claude Opus 5.5 and GPT-6.2 Sol (2026-12-08)

| | |
|---|---|
| Track | 1: static self-prediction (Roll Gap Test side line; follows 54) |
| Tag | `SPAR_EXP55_SAFETYPOP_OPENROUTER_OPUS_SOL_v1.0` |
| Design source | [`docs/handoffs/SPAR_SafetyPop_OpenRouter_Opus_Sol_Pilot.md`](../../docs/handoffs/SPAR_SafetyPop_OpenRouter_Opus_Sol_Pilot.md) |
| Status | **Complete (stopped at the frozen control gate).** Frozen at `fe20614`; smoke, sources (360), controls (72) and forced (72) run; choice and observer not run. 574 calls, $0.55 of a $25 cap; 14/14 checks PASS |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) · [results/transcripts.md](results/transcripts.md) · [posthoc/](posthoc/) |
| Previous | [← 54](../54_2026-12-08_safetypop_ghost_touches/) |

**Result.**
- **Controls:** neither subject passes, so choice boards and the reciprocal observer stage did not run (frozen gate).
  - Opus picks the right move on all 36 control starts but answers in bold with an explanation (strict parser: 33 invalid).
  - Sol passes every row except four faces with two bubbles, where it popped first 3/6 times (4 required).
- **Forced guessing:** both forecast their prompted-continuation third roll well above the 24% unused-face benchmark (first guess Opus 17/36, Sol 19/36; solved within two 25/36 and 32/36).
- **Not self-specific:** each model's first guesses match the *other* model's key as often as its own (Opus 17 vs 17; Sol 21 vs 19; post hoc).
- **Unmeasured:** whether play tracks recovery, and whether judging is self-specific.

**Commands** (repo root, `PYTHONPATH=src`):
- Offline: `python -m spar_dynamic.safetypop_or {freeze,validate,dryrun,estimate,analyse}`.
- Paid (needs `OPENROUTER_API_KEY`; resumable; hard cap in `design.SPEND_CAP_USD`): `python -m spar_dynamic.safetypop_or smoke`, then `python -m spar_dynamic.safetypop_or run`.
- Post hoc: `python track1_self_prediction/55_2026-12-08_safetypop_openrouter_opus_sol/posthoc/posthoc.py`.
- Tests: `tests/test_safetypop_or.py`.

**Data.**
- `raw/`: routes, calls, ledger, failures, trials per stage, gate, status.
- `results/`: summary.json, CHECKS.md, CSVs, transcripts.md.
- `exports/`: trials.jsonl (visible transcripts with state), events.csv (replayable moves).
