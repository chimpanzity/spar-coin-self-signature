# Results, 2026-11-28

**Track 1, experiment 39: lettered-die replication.** The dice series rerun with faces A-F. First-block exhaustion, no SLOT benefit and no
self-specific signal replicate; the continuation and the G/F dissociation diverge (Qwen's letter F is the alphabet); Mistral prefixes letter
sequences with a sentence, so own-versus-cross comparisons could not be formed. $1.71.

| What | Where |
|---|---|
| Report | [REPORT.md](REPORT.md) |
| Tables (numeric and letter, same code) | `numeric_*.csv`, `letters_*.csv`, [summary.json](summary.json) |
| Figures | [figures/](figures/) |
| Protocol, prompt diffs, manifests, raw data, checks (not copied) | [../track1_self_prediction/39_2026-11-28_lettered_die_replication/](../track1_self_prediction/39_2026-11-28_lettered_die_replication/) |

Copies made from the experiment folder; regenerate with `PYTHONPATH=src python -m spar_dynamic.lettered_die analyse` (no model calls).

**Track 1, experiment 40: three-model dice corpus pilot** ([exp40/](exp40/)). Generation-only source matching across numeric and lettered dice
(Qwen3-32B, Mistral Small 3.2, Llama 3.1 8B). No plain format worked for all three, so the corpus is constrained decoding. The frozen rule says
"worth scaling" (numeric <-> K R B T M G rank-only AUROC 0.78 two-domain, 0.61 numeric-only), but post hoc the numeric-only transfer does not
separate Qwen from Mistral and does not survive removing display-order copying. $1.02.

| What | Where |
|---|---|
| Report | [exp40/REPORT.md](exp40/REPORT.md) |
| Tables | `exp40/*.csv`, [exp40/summary.json](exp40/summary.json), [exp40/posthoc.json](exp40/posthoc.json), [exp40/CHECKS.md](exp40/CHECKS.md) |
| Figure | [exp40/figures/](exp40/figures/) |
| Protocol, prompts, schedules, raw data (not copied) | [../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/](../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/) |
