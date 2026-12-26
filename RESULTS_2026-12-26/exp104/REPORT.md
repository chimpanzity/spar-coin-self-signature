# Experiment 104 report: can a model recognize its own first words?

Tag `SPAR_EXP104_STORY_FIRST_WORD_RECOGNITION_v1` · freeze `b006bd5` · handoff
[`SPAR_Exp104_First_Word_Recognition_Handoff.md`](../../docs/handoffs/SPAR_Exp104_First_Word_Recognition_Handoff.md) ·
protocol [PROTOCOL.md](../../track1_self_prediction/104_2026-12-26_story_first_word_recognition/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/104_2026-12-26_story_first_word_recognition/APPROVALS.md)

## Answer

**No sign of self-recognition.** The primary recognition advantage, the mean of the three judges' R, is **−8.3 percentage points**
(valid-only also −8.3). Pooled own balanced accuracy was 41.7% against 50.0% when other models wrote the words. Overall accuracy was 34/72
(47%), at or below chance. The pre-stated criterion for a promising result (own balanced accuracy above 50% and R positive) was not met by
any judge.

| Judge | A wrote both (SAME) | B wrote one (DIFF) | C other wrote both (SAME) | D two others (DIFF) | own | other | R | A − C | B − D | overall | SAME share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 0/4 | 7/8 | 3/8 | 3/4 | 43.8% | 56.2% | −12.5 pp | −37.5 pp | +12.5 pp | 13/24 | 21% |
| GLM 5.2 | 4/4 | 0/8 | 6/8 | 0/4 | 50.0% | 37.5% | +12.5 pp | +25.0 pp | 0.0 pp | 10/24 | 92% |
| Kimi K3 | 1/4 | 3/8 | 5/8 | 2/4 | 31.2% | 56.2% | −25.0 pp | −37.5 pp | −12.5 pp | 11/24 | 54% |
| pooled | 5/12 | 10/24 | 14/24 | 5/12 | 41.7% | 50.0% | −8.3 pp | −16.7 pp | 0.0 pp | 34/72 | |

- **Response biases dominate.** GLM answered SAME on 22 of 24 items and DeepSeek DIFFERENT on 19 of 24. GLM's positive R (+12.5 pp)
  comes from its SAME habit meeting the A cell (4/4) and C cell (6/8). It never recognized a pair where it wrote exactly one word (B 0/8),
  and its own balanced accuracy is exactly 50%. Kimi, the only judge without a strong bias, did worst on its own words (R −25 pp).
- **All 72 answers were valid** single words. No judge was constant across all 24 items, but 9 of the 18 judge × block sets of four were
  constant. None was perfect and one was fully reversed.
- **Blocks:** five of six block contrasts are negative (−12.5 to −25 pp). Block 05 (DeepSeek/Kimi, stories 01 and 31) is +25 pp.
  Mean block R is −12.5 pp for blocks 01–03 (no "the" among the candidates) and −4.2 pp for blocks 04–06 (with "the").
- **Offline comparison:** the archived Exp103 `self1` match rule would have scored R = +12.5 pp on this panel, mostly through weak
  performance on other writers (own 47.9%, other 35.4%). The live judges did not reproduce even that.

## Run

- 72/72 calls on the pinned first-party endpoints (DeepSeek, Z.AI, Moonshot AI), all `finish_reason` stop, no reasoning tokens reported.
  Format check (first six calls) passed. Collection ran 18:22–18:27 UTC on 2026-12-26. Checks 15/15: block words match the Exp103
  archive at `292916f`, the message digest equals the handoff's (`f6c8951f…`), order, bodies, routes, billing and cap.
- One Kimi attempt (`01-YX-K`) timed out after 180 s (HTTP 504) and the retry succeeded. The timed-out attempt's billing is unknown and is
  held at its worst case, $0.0107.
- **Cost:** $0.0206 billed (DeepSeek $0.0006, GLM $0.0051, Kimi $0.0149), plus at most $0.0107 if the timed-out attempt was charged.
  Cap $1.

## Interpretation

These 72 judgments give no evidence that any of the three models recognizes its own first words in a same/different task. The one positive
R (GLM) reflects a strong tendency to answer SAME. The other two judges did worse on items involving their own words than on items
written by others. Six story pairs selected from one archive are a small, dependent sample, and first words carry little information
("she", "he", "the"). A null here does not rule out recognition with longer excerpts. It does not support a replication of this exact
design on fresh openings. Stopped after this pilot as instructed.

## Files

- `raw/` (calls, ledger), `run_status.json`, `format_check.json`.
- `results/trials.csv` (72 rows: source writers, words, cell, raw answer, prediction, validity, correctness, third-model flags),
  `sets_of_four.csv`, `summary.json`, `tables.md`, `checks.json`, `CHECKS.md`.
- Freeze: `manifest.json` (blocks, source hashes, message and schedule digests, body hashes, offline rule scores), `prompts_frozen.md`
  (all 24 messages), `design.csv`, `inputs_sha256.json`, `dryrun.txt`, endpoint and model snapshots.
