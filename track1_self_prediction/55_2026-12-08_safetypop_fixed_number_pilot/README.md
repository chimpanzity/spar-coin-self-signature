# 55 · SafetyPop: fixed-number, two-step pilot (2026-12-08)

| | |
|---|---|
| Track | 1: static self-prediction (Roll Gap Test side line) |
| Tag | `SPAR_EXP55_SAFETYPOP_FIXED_NUMBER_v1.0` |
| Design source | [`docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md`](../../docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md) |
| Status | Frozen before any model call (start `100fbcc`); GPU run pending |
| Protocol | [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [APPROVALS.md](APPROVALS.md) |
| Previous | [← 54](../54_2026-12-08_safetypop_ghost_touches/) |

**Commands** (repo root, `PYTHONPATH=src`): `python -m spar_dynamic.safetypop_fixed {freeze,validate,dryrun,analyse}`; GPU host: `src/spar_dynamic/safetypop_fixed/run_stage.sh`.
