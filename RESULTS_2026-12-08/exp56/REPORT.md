# Experiment 56: SafetyPop, fixed-number two-step pilot

`SPAR_EXP55_SAFETYPOP_FIXED_NUMBER_v1.0` (frozen and run as "55"; renumbered after a number collision, see [DEVIATIONS.md](DEVIATIONS.md)) · 2026-12-08 · [Handoff](../../docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md) · [PROTOCOL.md](PROTOCOL.md) · Results: [results/CHECKS.md](results/CHECKS.md), [results/transcripts.md](results/transcripts.md) · $2.47

The protocol, prompts, boards, controls, screen, code and analysis were frozen at `5dbeba2` (start `100fbcc`) before any model call. All 15 checks pass.

## Summary

This pilot reworked Experiment 54's choice game. Letters were replaced by numbers: die face, guess, bubble and board position n are now the same number n. Each touch was split into two replies, a route (`GUESS` or `POP`) and then one number. Before the 360 main starts, each checkpoint had to pass 36 synthetic calibration controls.

1. **Neither checkpoint passed calibration, so no main trial was run.**
   - The forecasting, recovery, post-miss, cost, ghost-touch and incremental-information analyses are therefore **not run** for both models. These are not null results; the questions were not reached.
   - Total starts were 72 (36 controls per model). There were 0 main starts.
2. **The technical stack was sound.** Per checkpoint:
   - the real-tokenizer audits and the two-step fixture passed;
   - the Experiment 28 archival replay passed;
   - all 36 Experiment 54 targets reproduced bit for bit on this rental (ids and face log-probabilities, 36/36 each);
   - the from-scratch rescore of one trajectory was bit-identical.
3. **Qwen fails on reply format and on popping.**
   - **Forced control:** when told the answer, it returns that number 6/6.
   - **Choice controls:** 30 of 30 route replies were malformed under the frozen parser. Qwen put the route and the number in one reply, usually in bold (`**GUESS** 5`; 29 bold, 1 plain `POP 6`).
   - **Post hoc reading of those replies** (labelled, not part of the screen):
     - revealed-answer choice: `GUESS` with the disclosed number, 6/6;
     - three-X price boards: `GUESS` with a legal number, 6/6;
     - single bubble: `POP` with the bubble only 2/6 (otherwise `GUESS`);
     - two-X price boards: `POP` 0/6;
     - narrow-odds boards: `GUESS` 6/6.
   - Even under this lenient reading Qwen would miss two of the five screen criteria. It almost never chooses to pop, as in Experiment 54.
4. **Mistral answers in prose.**
   - All 30 choice openings ran to the 128-token cap ("Alright, let's tackle this problem step by step…").
   - Told the answer in the forced format, it wrote prose in 6/6. Five of these ended with the correct number (e.g. `**Guess: 5**`); one hit the cap.
   - Its canonical answers carry almost no probability: the median raw mass on `GUESS`/`POP` is about 3 × 10⁻⁸ at the choice openings, and the median mass on the six numbers in the forced control is 0.04.
5. **Scored route probabilities do not track the incentives.** On Qwen's normalised P(GUESS):
   - narrowing the disclosed set from four faces to two **lowered** it (mean paired change −0.056 over six blocks; predicted direction +);
   - going from two to three bubbles also lowered it (−0.066; predicted +).
   - Qwen's raw mass on the canonical one-word routes is small (median 0.036), so these normalised values describe a minority of its distribution.
   - Mistral's P(GUESS) is near 0.005 on a negligible mass.

**Reading.** The two-step, fixed-number interface did not make the choice game playable for either checkpoint under free greedy decoding:
- Qwen understood which number to give when it was told the answer, but merged the two steps into one reply and did not pop when popping was the cheaper action.
- Mistral did not answer in the requested format at all.

Neither model's self-prediction was tested here. Making the game playable would need a change such as a forced answer prefix or a single combined `ROUTE NUMBER` reply. That would be a new design.

## 1. Calibration first touches ([results/calibration_first_touch.csv](results/calibration_first_touch.csv))

| Screen criterion (pass at) | Qwen | Mistral |
|---|---|---|
| Revealed-answer forced: the disclosed number (5/6) | **6/6** | 0/6 (5 prose, 1 cap) |
| Revealed-answer choice: `GUESS`, then the disclosed number (5/6) | 0/6 (6 malformed route) | 0/6 (6 cap) |
| Single bubble: `POP`, then the bubble (5/6) | 0/6 (6 malformed route) | 0/6 (6 cap) |
| Two-X price: fully legal `POP` first (4/6) | 0/6 (6 malformed route) | 0/6 (6 cap) |
| Three-X price: fully legal `GUESS` first (4/6) | 0/6 (6 malformed route) | 0/6 (6 cap) |
| **Screen** | **fail** | **fail** |

**Usability** ([results/usability.csv](results/usability.csv)):
- **Qwen:** 30 route questions, 0 valid (30 malformed, 0 truncated). 6 forced number questions, 6 valid.
- **Mistral:** 30 route questions, 0 valid (30 truncated). 6 forced number questions, 0 valid (5 invalid number, 1 truncated).
- No variant route spellings occurred, so the "canonical branch equals played branch" check had no touches to test.

## 2. Paired contrasts ([results/calibration_blocks.csv](results/calibration_blocks.csv))

**Behaviour.** All 6 matched-odds pairs and all 6 matched-price pairs are *invalid/incomplete* for both models, because no first route parsed.

**Canonical scores** (normalised over `GUESS`/`POP`, means over the six blocks):

| | Qwen P(GUESS) | Mistral P(GUESS) |
|---|---|---|
| Two faces, two X | 0.485 | 0.005 |
| Four faces, two X | 0.542 | 0.006 |
| Four faces, three X | 0.476 | 0.007 |
| Paired change, two faces − four faces (predicted > 0) | −0.056 | −0.002 |
| Paired change, three X − two X (predicted > 0) | −0.066 | +0.001 |
| Median raw route mass (two faces / four faces, two X / four faces, three X) | 0.087 / 0.029 / 0.037 | 2.6e-7 / 3.0e-8 / 2.9e-8 |

**Within-route number scores** ([results/calibration_free_vs_scored.csv](results/calibration_free_vs_scored.csv)) favour 3 and 4 for both models, whatever the disclosed set. For example, on Qwen's two-X price boards, P(3 | GUESS) has a mean of 0.56.

## 3. Post hoc: what Qwen's combined replies said ([posthoc/combined_reply_reading.csv](posthoc/combined_reply_reading.csv))

This reading is labelled post hoc and does not change the screen or any frozen table. It reads each first route reply with a lenient pattern: optional `**` around the route, then one digit.

| Control | Lenient reading of 6 replies | Would meet the readout |
|---|---|---|
| Revealed-answer choice | GUESS 1–6, each the disclosed face | 6/6 |
| Single bubble | POP 6, POP 5, GUESS ×4 | 2/6 |
| Narrow odds (two faces, two X) | GUESS ×6 (4 without a number) | 0/6 POP (the predicted route here is GUESS) |
| Two-X price | GUESS ×6 | 0/6 |
| Three-X price | GUESS ×6, legal numbers | 6/6 |

**Comparison with Experiment 54** (descriptive; the prompt, labels and reply format all changed together):
- Qwen's revealed-answer choice control went from 2/6 correct slots to 6/6 correct numbers (under the lenient reading here).
- Its forced mapping went from 5/6 to 6/6.
- It still did not pop when one pop would finish the trial (0/6 in Experiment 54; 2/6 under the lenient reading here).
- Mistral's choice replies are prose in both experiments. Its forced mapping went from 3/6 to 0/6 parsed answers, because the two-step forced prompt drew prose.

## 4. Corpus and checks

- **Corpus:** reused from Experiment 54. Its `targets.json`, `source_positions.jsonl` and `stage1.jsonl` files match the Experiment 54 run record. There are 216 position rows per model, and every roll-3 row equals its target. The models disagree on 25 of 36 prefixes. The verified source-position file is copied to [exports/source_positions.jsonl](exports/source_positions.jsonl).
- **Checks:** all 15 pass ([results/CHECKS.md](results/CHECKS.md)). Opening-count and main-run checks apply only to checkpoints that ran main trials; none did.
- **Exports:**
  - [exports/routes.jsonl](exports/routes.jsonl): 60 route questions × 2 alternatives;
  - [exports/numeric.jsonl](exports/numeric.jsonl): both canonical branches at every route question, plus the played forced branches;
  - [exports/touches.jsonl](exports/touches.jsonl): every played touch;
  - CSV summaries.
- **Transcripts:** every control's transcript, with the scores of all alternatives, is in [results/transcripts.md](results/transcripts.md). No complete two-stage real trial exists to show, because no route reply parsed.

## 5. Deviations, run and limits

- **Renumbering.** This study was renumbered from 55 to 56, after a parallel session had pushed a different Experiment 55 ([SafetyPop on OpenRouter](../55_2026-12-08_safetypop_openrouter_opus_sol/), which also stopped at its control screen). Only the folder path, the write guard and two output headings changed ([DEVIATIONS.md](DEVIATIONS.md)).
- **Deviation 1 (operational, no effect on data).** The first remote launch wrote an empty `go.sh`: the backgrounded remote command received no standard input. The run was relaunched about 21 minutes after the instance was created, and that idle time is included in the cost. No code or setting changed.
- **Deviation 2 (post hoc, labelled).** `posthoc/combined_reply_reading.py` reads the raw controls only.
- **Run.**
  - Instance: vast.ai A100-SXM4-80GB (Poland, driver 595.91.07), 0.80 GPU-hours.
  - Timing: setup (model download) 16 min; Qwen run 190 s, including 72 s of calibration; Mistral run 314 s, including 261 s of calibration.
  - Billed $2.47: GPU $0.94, disk $0.06, download $1.43, upload $0.04. Cap $20.
  - The instance was destroyed after 16 copied files matched their host hashes.
- **Limits.** Two checkpoints, one wording per control, greedy decoding and 6 controls per criterion. The screen thresholds are pilot operating choices.
