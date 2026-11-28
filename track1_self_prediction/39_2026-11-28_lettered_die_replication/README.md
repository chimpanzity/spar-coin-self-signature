# 39 · Lettered-die replication (2026-11-28)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP39_LETTERED_DIE_REPLICATION_v1.0` |
| Design source | `docs/handoffs/GPT_SPAR_Lettered_Die_Replication_Handoff.md` |
| Status | **Complete.** Frozen at `42b7337`; all 15 checks PASS; numeric replay on the same runner PASS; $1.71 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompt_diffs.md](prompt_diffs.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 38](../38_2026-11-27_slot_skip_ahead/) · replicates 28, 29, 31, 32, 35, 38 |

**Result.**
- **Replicates:** first-block exhaustion, no SLOT benefit, and no self-specific signal.
- **Diverges:** the second-block continuation (Qwen's letter restart is stereotyped) and the G/F dissociation (Qwen's letter F is `A B C D E F A B C D`).
- **Fails:** Mistral prefixes every letter G/F answer with a sentence (2 of 32 bank samples valid), so own-versus-cross comparisons could not be formed.
- **Fingerprint:** letter policies separate the models more than digits do (JS 0.246 vs 0.165), but partly through alphabet order.

![Continuation](figures/fig39_continuation_first_appearance.png)

Code: `src/spar_dynamic/lettered_die/` (`freeze`, `validate`, `manifests`, `analyse`; GPU `gpu.py A|B`, host driver `run_stage.sh`). Tests: `tests/test_lettered_die.py`.
