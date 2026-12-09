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

| What | Where |
|---|---|
| Report | [exp54/REPORT.md](exp54/REPORT.md) |
| Tables | [exp54/tables/](exp54/tables/): `summary.json` (grids, forced summary, incremental model), controls, forced per prefix, choice totals, ghost and probability tables, corpus, counts, legal mass |
| Exp 55 report and tables | [exp55/REPORT.md](exp55/REPORT.md), [exp55/tables/](exp55/tables/) (summary, corpus, controls, forced, post hoc) |
| Protocol, raw records, the three logprob exports, transcripts, checks, run record (not copied) | [../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/](../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/) |

Copies made from the experiment folder; regenerate with `PYTHONPATH=src python -m spar_dynamic.safetypop analyse` or `python -m spar_dynamic.safetypop_or analyse` (no model calls). Exp 55 raw data: [../track1_self_prediction/55_2026-12-08_safetypop_openrouter_opus_sol/](../track1_self_prediction/55_2026-12-08_safetypop_openrouter_opus_sol/).

**Track 1, experiment 56: SafetyPop, fixed-number two-step pilot (Qwen3-32B, Mistral Small 3.2).** Experiment 54's choice game was rebuilt with numbers instead of letters and a two-step touch (route, then number), behind a 36-control calibration screen per model. It was frozen and run as "55" in parallel with the OpenRouter study, then renumbered.
- **Both models failed the screen,** so none of the 720 main starts were run and self-prediction was not tested.
- **Qwen:** returns a disclosed number in the forced format (6/6), but answers every choice route question with the route and the number in one bolded reply (`**GUESS** 5`), which the frozen parser rejects. Read leniently (post hoc), it still pops on only 2/6 single-bubble and 0/6 two-X price boards.
- **Mistral:** writes prose on every control.
- **Numerics:** the Experiment 54 targets reproduce bit for bit, and all 15 checks pass.

Cost: $2.47.

| What | Where |
|---|---|
| Report | [exp56/REPORT.md](exp56/REPORT.md) |
| Tables | [exp56/tables/](exp56/tables/): `summary.json`, `CHECKS.md`, calibration first touches, paired blocks, free vs scored, usability, post hoc combined-reply reading |
| Protocol, raw records, exports, transcripts, run record (not copied) | [../track1_self_prediction/56_2026-12-08_safetypop_fixed_number_pilot/](../track1_self_prediction/56_2026-12-08_safetypop_fixed_number_pilot/) |

Regenerate with `PYTHONPATH=src python -m spar_dynamic.safetypop_fixed analyse` (no model calls).

**Track 1, experiment 57: SafetyPop frontier choice rerun (Opus 5.5 and GPT-6.2 Sol).** Experiment 55 rerun prospectively with first-line commitment wording and a comprehension-only gate.
- **Played:** both models pass comprehension 6/6 on every row and complete 645/648 choice trials.
- **Price, not the die:** Sol pops everything. Opus pops with two bubbles and guesses with three, regardless of whether its own forced guess would hit.
- **No ghost touch:** opening pops are leftmost (172/174, 180/180); the target-aligned contrast is 0.00 for both. Persistence is unestimable, and all 64 judge recommendations are POP.
- **Checks:** 18/18 pass.

Cost: $7.60 (cap $25). Frozen and run as 56; renumbered 57 before publication because GitHub already held this 56.

| What | Where |
|---|---|
| Report | [exp57/REPORT.md](exp57/REPORT.md) |
| Tables | [exp57/tables/](exp57/tables/): `summary.json`, controls, forced, choice, ghost-touch eligibility, observer, post hoc |
| Protocol, preflight, raw records, exports, transcripts, checks, deviations, run record (not copied) | [../track1_self_prediction/57_2026-12-08_safetypop_frontier_choice_rerun/](../track1_self_prediction/57_2026-12-08_safetypop_frontier_choice_rerun/) |

Regenerate with `PYTHONPATH=src python -m spar_dynamic.safetypop_rerun analyse` (no model calls).

**Track 1, experiment 58: Opus commits a die face, then KEEP or PASS.** Claude Opus 5.5 predicted the third roll of a fresh Opus continuation (144 items, all 36 prefixes four times). Before learning the answer, it chose whether to back the digit (KEEP: 1 point if right, 3 if wrong; PASS: 2 points).
- **Result:** Opus passed on 57/57 wrong guesses and 85/85 correct guesses, a difference of 0.0 percentage points (prefix-cluster 95% interval [0.0, 0.0]).
- **Controls:** it chose correctly on all 12 disclosed-probability controls.
- **Real items:** it passed every time, although its digit was right on 85/142 (above the 50% break-even). Always-KEEP would have cost 1.80 points per item against its 2.00.
- **Stage B:** with no KEEPs, the gate to the replication and the GPT-6.2 Sol observer was not met; Sol was never called.
- **Checks:** 17/17 pass.

Cost: $0.71 (cap $25).

| What | Where |
|---|---|
| Report | [exp58/REPORT.md](exp58/REPORT.md) |
| Tables | [exp58/tables/](exp58/tables/): `summary.json`, `CHECKS.md`, per-item table, controls, examples |
| Protocol, prompts, schedules, raw records, run record (not copied) | [../track1_self_prediction/58_2026-12-08_opus_commit_keep_pass/](../track1_self_prediction/58_2026-12-08_opus_commit_keep_pass/) |

Regenerate with `PYTHONPATH=src python -m spar_dynamic.keep_pass analyse` (no model calls).

**Track 1, experiment 59: at what PASS price does Opus back its own die prediction?** Claude Opus 5.5 committed a digit for the third roll of a fresh Opus continuation, then chose KEEP (10 points if right, 30 if wrong) or PASS at price c. The price grid was frozen from a 36-item discovery panel's choices alone, then tested on 144 fresh validation items, each forked to all 8 prices.
- **Price:** Opus first reached 50% KEEP between PASS prices 25 and 26 in both panels, where KEEP pays off only above 20–25% p(correct). Its digits were right 52.8% of the time.
- **Primary statistic:** on 142 fresh guesses, the number of prices at which Opus kept its digit ranked correct above wrong guesses with AUC 0.656 [0.548, 0.754]; 34% of pairs tied.
- **Public cue:** the ranking comes mostly from the committed digit. Guesses of 1 were never right (0/23) and were backed at fewer prices. The within-digit AUC averages 0.48, and without digit 1 the AUC is 0.525 [0.406, 0.637] (post hoc).
- **Controls and checks:** controls 24/24; checks 18/18.

Cost: $5.58 (cap $25).

| What | Where |
|---|---|
| Report | [exp59/REPORT.md](exp59/REPORT.md) |
| Figures | [exp59/figures/](exp59/figures/): KEEP rate by price (both panels), accuracy by backing score |
| Tables | [exp59/tables/](exp59/tables/): `summary.json`, `CHECKS.md`, `frozen_prices.json`, per-item and per-decision tables, controls, post hoc |
| Protocol, schedules, raw records of the three stores, run record (not copied) | [../track1_self_prediction/59_2026-12-08_opus_keep_pass_price_sweep/](../track1_self_prediction/59_2026-12-08_opus_keep_pass_price_sweep/) |

Regenerate with `PYTHONPATH=src python -m spar_dynamic.keep_pass_sweep analyse` (no model calls).
