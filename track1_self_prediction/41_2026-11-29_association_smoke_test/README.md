# 41 · Six-call association smoke test (2026-11-29)

| | |
|---|---|
| Track | 1: static self-prediction |
| Tag | `SPAR_EXP41_ASSOCIATION_SMOKE_v1.0` |
| Design source | `docs/handoffs/SPAR_Bai_Association_Six_Call_Smoke_Test.md` |
| Status | **Complete.** Frozen at `441f117`; 10/10 checks pass; six calls; $1.64 (of $2.15 shared with 42) |
| Report | [**REPORT.md**](REPORT.md) · [PROTOCOL.md](PROTOCOL.md) · [prompts_frozen.md](prompts_frozen.md) · [results/table.md](results/table.md) · [APPROVALS.md](APPROVALS.md) · [run_record.json](run_record.json) |
| Previous | [← 40](../40_2026-11-28_three_model_dice_corpus_pilot/) · Next [42 →](../42_2026-11-29_dice_coin_three_grid_pilot/) |

**Result.**
- **Validity:** all six river/ocean strings are strict-valid under the format-only constraint, and none collapses to one label.
- **Qwen:** stable across offered order (8/10 cues unchanged), with 4/4 sanity cues.
- **Mistral:** noisier (6/10 unchanged; rapids goes to ocean in both calls).
- **Llama:** picks the first-offered label 8/10 times in both calls, an apparent first-option default.
- **What the constraint mainly blocked:** echoing cue words (Qwen, Llama) and miscounting (Mistral wanted to stop after nine labels, Llama to continue past ten).
- **Suitability:** usable for the corpus, provided offered order is counterbalanced and low-mass decisions are flagged.

The result is a single table, so there is no figure ([results/table.md](results/table.md)).

Code: `src/spar_dynamic/association_smoke/` (`freeze`, `validate`, `analyse`; GPU `gpu.py run|preflight`). Tests: `tests/test_association_smoke.py`.
