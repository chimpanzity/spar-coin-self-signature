# 40 · Three-model dice corpus pilot (2026-11-28)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP40_DICE_CORPUS_PILOT_v1.0` |
| Design source | `docs/handoffs/SPAR_Lettered_Die_Loula_Corpus_Pilot_Handoff.md` |
| Status | **Complete.** Frozen at `620cd6f`; all 26 checks PASS; Qwen and Mistral replays match Experiments 28 and 39; $1.02 |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompt_diffs.md](prompt_diffs.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 39](../39_2026-11-28_lettered_die_replication/) |

**Result.**
- **Format:** no plain-text format worked for all three checkpoints. Mistral writes prose, and Llama 8B miscounts letters. The frozen rule selected constrained decoding for every arm.
- **Frozen verdict, "worth scaling":** numeric ↔ K R B T M G matching on rank-only features gives AUROC 0.78 [0.63, 0.90] (two-domain) and 0.61 [0.52, 0.71] (numeric-only).
- **Fragile:** post hoc, numeric-only transfer does not separate Qwen from Mistral (0.51) and does not survive removing display-order copying (0.56 [0.43, 0.70]).
- **Mistral** restarts its own order at rolls 7-10 in every arm. **Qwen's** continuation changes between digits and letters.
- **No recognition claim.**

![Rank profiles](figures/fig40_rank_profiles.png)

Code: `src/spar_dynamic/corpus_pilot/` (`freeze`, `validate`, `analyse`; GPU `gpu.py S|select|C`, host driver `run_stage.sh`). Tests: `tests/test_corpus_pilot.py`. Post-hoc analyses: `posthoc.py`.
