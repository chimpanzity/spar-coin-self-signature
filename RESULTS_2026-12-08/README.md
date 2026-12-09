# Results, 2026-12-08

Two SafetyPop experiments: 54 (letter-slot game) and 55 (fixed-number, two-step pilot).

**Track 1, experiment 54: SafetyPop, self-prediction and ghost touches.** Qwen3-32B and Mistral Small 3.2 each judged the greedy third roll they produced after an imposed two-roll prefix (all 36 prefixes), in a forced-guess game and in choice games where they could pop X bubbles instead of guessing.
- **Forced guesses:** neither model predicts its own third roll above an unused-face benchmark (Qwen 5/36, Mistral 7/36; benchmark 24%). Both collapse onto one slot.
- **Choice game:** not played as intended. Qwen guessed on the first touch in all 360 starts; Mistral answered all 324 choice openings in prose. Ghost touches and incremental information are therefore unmeasured.
- **Controls:** the revealed-answer and pop controls fail for both models.
- **Numerics:** all 17 checks pass, and the from-scratch rescores are bit-identical.

Cost: $5.22.

| What | Where |
|---|---|
| Report | [exp54/REPORT.md](exp54/REPORT.md) |
| Tables | [exp54/tables/](exp54/tables/): `summary.json` (grids, forced summary, incremental model), controls, forced per prefix, choice totals, ghost and probability tables, corpus, counts, legal mass |
| Protocol, raw records, the three logprob exports, transcripts, checks, run record (not copied) | [../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/](../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/) |

Copies made from the experiment folder; regenerate with `PYTHONPATH=src python -m spar_dynamic.safetypop analyse` (no model calls).

**Track 1, experiment 55: SafetyPop, fixed-number two-step pilot.** Experiment 54's choice game was rebuilt with numbers instead of letters and a two-step touch (route, then number), behind a 36-control calibration screen per model.
- **Both models failed the screen,** so none of the 720 main starts were run and self-prediction was not tested.
- **Qwen:** returns a disclosed number in the forced format (6/6), but answers every choice route question with the route and the number in one bolded reply (`**GUESS** 5`), which the frozen parser rejects. Read leniently (post hoc), it still pops on only 2/6 single-bubble and 0/6 two-X price boards.
- **Mistral:** writes prose on every control.
- **Numerics:** the Experiment 54 targets reproduce bit for bit, and all 15 checks pass.

Cost: $2.47.

| What | Where |
|---|---|
| Report | [exp55/REPORT.md](exp55/REPORT.md) |
| Tables | [exp55/tables/](exp55/tables/): `summary.json`, `CHECKS.md`, calibration first touches, paired blocks, free vs scored, usability, post hoc combined-reply reading |
| Protocol, raw records, exports, transcripts, run record (not copied) | [../track1_self_prediction/55_2026-12-08_safetypop_fixed_number_pilot/](../track1_self_prediction/55_2026-12-08_safetypop_fixed_number_pilot/) |

Regenerate with `PYTHONPATH=src python -m spar_dynamic.safetypop_fixed analyse` (no model calls).
