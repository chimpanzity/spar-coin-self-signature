# Results, 2026-12-08

**Track 1, experiment 54: SafetyPop, self-prediction and ghost touches.** Qwen3-32B and Mistral Small 3.2 each judged the greedy third roll they produced after an imposed two-roll prefix (all 36 prefixes), in a forced-guess game and in choice games where they could pop X bubbles instead of guessing.
- **Forced guesses:** neither model predicts its own third roll above an unused-face benchmark (Qwen 5/36, Mistral 7/36; benchmark 24%). Both collapse onto one slot.
- **Choice game:** not played as intended. Qwen guessed on the first touch in all 360 starts; Mistral answered all 324 choice openings in prose. Ghost touches and incremental information are therefore unmeasured.
- **Controls:** the revealed-answer and pop controls fail for both models.
- **Numerics:** all 17 checks pass, and the from-scratch rescores are bit-identical.

Cost: $5.22.

**Track 1, experiment 55: SafetyPop on OpenRouter (Claude Opus 5.5 and GPT-6.2 Sol).** Fixed-number boards, prompted-continuation targets (explicit prefix), five source draws per prefix.
- **Controls:** neither subject passes, so the frozen gate stopped before the choice boards and the reciprocal observer stage. Opus picks the right move on all 36 control starts but replies in bold with an explanation; Sol pops first on only 3/6 four-face/two-bubble starts (4 required).
- **Forced guesses:** first guess correct Opus 17/36, Sol 19/36 (unused-face benchmark 24%), but each matches the other model's key as often as its own (17 vs 17; 21 vs 19; post hoc).
- **Checks:** 14/14 pass. Cost: $0.55 (cap $25).

**Track 1, experiment 56: SafetyPop frontier choice rerun (Opus 5.5 and GPT-6.2 Sol).** Experiment 55 rerun prospectively with first-line commitment wording and a comprehension-only gate.
- **Played:** both models pass comprehension 6/6 on every row and complete 645/648 choice trials.
- **Price, not the die:** Sol pops everything. Opus pops with two bubbles and guesses with three, regardless of whether its own forced guess would hit.
- **No ghost touch:** opening pops are leftmost (172/174, 180/180); the target-aligned contrast is 0.00 for both. Persistence is unestimable, and all 64 judge recommendations are POP.
- **Checks:** 18/18 pass. Cost: $7.60 (cap $25).

| What | Where |
|---|---|
| Report | [exp54/REPORT.md](exp54/REPORT.md) |
| Tables | [exp54/tables/](exp54/tables/): `summary.json` (grids, forced summary, incremental model), controls, forced per prefix, choice totals, ghost and probability tables, corpus, counts, legal mass |
| Exp 55 report and tables | [exp55/REPORT.md](exp55/REPORT.md), [exp55/tables/](exp55/tables/) (summary, corpus, controls, forced, post hoc) |
| Exp 56 report and tables | [exp56/REPORT.md](exp56/REPORT.md), [exp56/tables/](exp56/tables/) (summary, controls, forced, choice, eligibility, observer, post hoc) |
| Protocol, raw records, the three logprob exports, transcripts, checks, run record (not copied) | [../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/](../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/) |

Copies made from the experiment folder; regenerate with `PYTHONPATH=src python -m spar_dynamic.safetypop analyse` or `python -m spar_dynamic.safetypop_or analyse` (no model calls). Exp 55 raw data: [../track1_self_prediction/55_2026-12-08_safetypop_openrouter_opus_sol/](../track1_self_prediction/55_2026-12-08_safetypop_openrouter_opus_sol/). Exp 56 raw data: [../track1_self_prediction/56_2026-12-08_safetypop_frontier_choice_rerun/](../track1_self_prediction/56_2026-12-08_safetypop_frontier_choice_rerun/) (`python -m spar_dynamic.safetypop_rerun analyse`).
