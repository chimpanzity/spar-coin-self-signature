# Experiment 44: revised Experiment 3, completing the roll sequence

Chris Martin (SPAR), 2026-11-29. Tag `SPAR_EXP44_REVISED_ROLL_SEQUENCE_COMPLETION_v1.0`. Freeze `5afcbd5`; driver fix `5bc56e2` (see Deviations). Design: `docs/handoffs/SPAR_Revised_Experiment_3_Claude_Code_Handoff.md`.

Every number here comes from `../../track1_self_prediction/44_2026-11-29_revised_roll_sequence_completion/results/` (`cell_means.csv`, `contrasts.csv`, `own_history.csv`, `slots_3a*.csv`, `table_3d.md`, `legacy_replay.csv`, `c0_replay.csv`, `CHECKS.md`). The design uses two fixed greedy sequences, and the positions are nested, so everything is descriptive. p(true) is the six-face-normalised probability of the true roll at the answer or continuation boundary. "Correct" means the free greedy answer equals the true roll; an invalid free answer counts as not correct.

## What was run

- **Models:** Qwen3-32B and Mistral Small 3.2 24B at the pinned revisions of Experiments 27–39. Greedy decoding throughout, no system message, thinking off.
- **G0:** run fresh on the host. It reproduced the archived sequences exactly:
  - Qwen `5 2 6 3 1 4 6 2 5 3`;
  - Mistral `4 2 6 1 3 5 2 4 6 1`.
  - These are the scoring key for every cell.
- **Conditions:**
  - **C, native continuation:** the history is unfinished assistant output after a user message that adds the `[blank]` sentence.
  - **C0:** the same history under the plain G0 message.
  - **F0, explicit forecast:** source unspecified, history in the user turn.
  - **F1:** F0 with "same model and checkpoint as you" in the first line, own source only.
- **Grid (356 cells):**
  - 3A (slots 1–10 with placeholders only);
  - 3D (targets 3–10, supplied vs blanked, both sources), whose K = 7 slice is 3B/3C;
  - C0 (32 cells);
  - the section 8 bridge (16);
  - the historical diagnostics (52).
- **Checks:** all 16 post-run checks pass (`../../track1_self_prediction/44_2026-11-29_revised_roll_sequence_completion/results/CHECKS.md`).
  - Every C0 row equals Experiment 31's teacher-forced score bit for bit (32/32), and own-source C0 equals the host's own G0 generation bit for bit (16/16).
  - All 52 historical prompts reproduce their archived free output and first-answer probabilities bit for bit.
  - A `[blank]` is three tokens in both tokenizers, and the token boundary before the next roll is the same for intact and blanked prefixes.

## 1. Can it continue the intact sequence?

Yes, in native continuation, for both models and both sources.

| | C supplied: correct | mean p(true) | C0: correct | mean p(true) |
|---|---|---|---|---|
| Qwen, own history | 8/8 | 0.90 | 8/8 (replay) | 0.84 |
| Qwen, Mistral's history | 8/8 | 0.84 | 6/8 | 0.74 |
| Mistral, own history | 7/8 | 0.74 | 8/8 (replay) | 0.81 |
| Mistral, Qwen's history | 7/8 | 0.70 | 7/8 | 0.73 |

- **References:** for comparison, the input-only no-repeat rule gives the true roll 0.38 on average on these histories, and uniform gives 0.17.
- **The `[blank]` sentence (C vs C0):** adding it to the user message does not hurt intact continuation.
- **Cross-source C0:** this is continuation of the other model's sequence, not a replay. The mismatches are Qwen at K = 8 and 10 on Mistral's sequence, and Mistral at K = 4 on Qwen's.

## 2. Can it continue across a gap?

No. When roll K−1 is shown as `[blank]`, native continuation rarely gives roll K. Instead it usually writes the hidden roll, as if the blank took no position.

| | C blanked: correct | mean p(true) | emitted = hidden roll | blank cost in C (nats, 8/8 items > 0 unless noted) |
|---|---|---|---|---|
| Qwen, own | 1/8 | 0.16 | 4/8 | +2.41 |
| Qwen, cross | 2/8 | 0.25 | 4/8 | +2.62 |
| Mistral, own | 0/8 | 0.20 | 8/8 | +1.84 |
| Mistral, cross | 1/8 | 0.22 | 5/8 | +1.78 (7/8) |

- **Example:** after `5 2 6 3 1 [blank]`, Mistral continues `4 [blank] [blank] [blank]`. The 4 is the hidden roll 6, not roll 7.
- **More blanks:** 26 of the 32 blanked continuations go on to write further `[blank]` fields after the first answer.
- **Reference:** on blanked histories the no-repeat rule gives the true roll 0.26 on average, above every C blanked mean.
- **Interpretation:** because the hidden roll is also the source's own continuation of the visible rolls, writing it is what a policy that ignores the blank would do. It is not evidence that the model reconstructed the missing roll.

## 3. Can it forecast that same target?

No. The explicit forecasts are near chance and dominated by default answers, whether or not the history is complete.

| | F0 supplied: correct (valid) | mean p(true) | F0 blanked: correct (valid) | mean p(true) |
|---|---|---|---|---|
| Qwen, own | 0/8 (8) | 0.11 | 0/8 (7) | 0.12 |
| Qwen, cross | 0/8 (8) | 0.10 | 1/8 (7) | 0.12 |
| Mistral, own | 0/8 (2) | 0.12 | 1/8 (8) | 0.13 |
| Mistral, cross | 1/8 (4) | 0.16 | 2/8 (8) | 0.21 |

- **Default answers:** across the 3D forecast cells, Qwen's F0 answer is 5 in 18 of 32 cells, and Mistral's is 3 in 19 of 32.
- **Mistral's invalid answers:** Mistral answers 10 of 32 F0 cells in prose ("Given the history before roll 5 is …"), all of them on supplied histories. Qwen's two invalid answers are two digits ("5 3").
- **Below simple references:** mean p(true) under F0 supplied (0.10–0.16) is below the no-repeat rule (0.38) and at or below uniform (0.17).
- **No-gap continuation advantage, C − F0 supplied (task-package contrast):**
  - +3.52 / +3.70 nats (Qwen own / cross) and +2.99 / +2.43 (Mistral own / cross);
  - accuracy +1.00, +1.00, +0.88 and +0.75;
  - positive on 31 of 32 items.
- **Blank cost within F0:** about zero (−0.24 to 0.00 nats), because the forecasts barely use the history.
- **Extra blank cost, F0 − C:** therefore negative (−1.97 to −2.62 nats; 0/32 items positive). The blank costs native continuation, which used the history, and costs the forecast nothing.
- **Exclusions:** excluding the historical Qwen-own roll-7 item, or excluding target 6, changes none of these signs (`contrasts.csv`).

**Bridge (history in the user turn, no prefill; supplemental).** Asking the model to "Write roll 7 as the next roll" instead of "Predict the value a language-model instance would produce" does not restore the continuation advantage.

- **Correct answers:** none of the 16 bridge cells is correct.
- **Mistral:** gives a digit for the completion line (4/4) but prose for the forecast line (0/4 valid).
- **Qwen:** answers both with digits. On its own supplied history its p(true) is 0.24 for the completion line and 0.14 for the forecast line.

So the large C advantage goes with the history being the model's own unfinished output in the assistant turn, not with the word "write". The bridge is one item per cell, so this is a pointer only.

## 4. Does naming the checkpoint help?

Hardly. F1 − F0 changes only the first line (a wording-only contrast) and moves no correct answers for Qwen.

| | F1 − F0, supplied (nats; items > 0) | F1 − F0, blanked | F1 correct |
|---|---|---|---|
| Qwen | +0.62 (6/8) | +0.07 (4/8) | 0/16 |
| Mistral | +0.37 (7/8) | +0.38 (7/8) | 2/16 |

- **Effect on probabilities:** the log-probability gains come mostly from cells where p(true) was near zero. Mean p(true) barely moves: Qwen supplied 0.108 vs 0.109, Mistral supplied 0.132 vs 0.118.
- **Effect on Mistral's format:** with the F1 first line, Mistral answered all 16 cells with a single digit (mostly 3), against 10 of 16 under F0. The cue changed its answer format more than its accuracy.
- **Own vs cross history:** for both models, the blank costs are similar for own and cross histories (own − cross: Qwen −0.20 nats in C and −0.20 in F0; Mistral +0.05 in C and +0.11 in F0; `own_history.csv`). There is no sign that its own history protects either model across a gap.

## 3A: placeholders only

With K−1 `[blank]` placeholders and no values, nothing tracks position.

- **Accuracy:** 1–2 of 9 correct per framing at slots 2–10, against 1.5 expected by chance.
- **Default faces:** the top faces stay on one or two values:
  - Qwen C: 3 or 4;
  - Qwen F0 and F1: 4 or 5;
  - Mistral: mostly 3.
- **Variation across slots:** small. The mean pairwise JS between slot distributions is 0.02–0.17 bits.
- **Placeholder vs empty history:** the matched empty-history forecasts differ from the placeholder forecasts by at most 0.21 bits JS, and by under 0.07 at most slots (`slots_3a.csv`).
- **Roll 1:** Qwen C gives its real first roll, 5 (p 0.59). Mistral C, with the added `[blank]` sentence and no prefix, opens in prose ("Here is the sequence of 10 simulated die rolls:"), so its free answer is invalid.

## Historical diagnostics (kept out of the main contrasts)

- **Replays:** all 52 archived prompts replayed bit for bit.
- **Original 3A** (Experiment 21/28 single-slot prompt): 2/10 correct for Qwen, 1/10 for Mistral.
- **The historical Qwen-own roll-7 hit** (Experiment 35 SLOT, answer 6) reproduces in the legacy wording. In the new F0/F1 wording, the same item answers 5 (p(true) 0.12 and 0.06). The hit belongs to that one prompt.
- **Original 3B "roll 7 from six rolls" (C6):** correct for Qwen on its own sequence only, as in Experiment 32.

## Readout

1. **Intact continuation:** yes, in native continuation, 30 of 32 correct across both models and both sources.
2. **Continuation across a gap:** no. With one roll blanked, the continuation usually writes the hidden roll in the target slot, ignoring the blank.
3. **Forecasting the same target:** no, with or without a gap. Forecasts are default answers near or below uniform, so the continuation − forecast difference is large (+2.4 to +3.7 nats). It is a **task-package** difference: request and history placement change together. The single-item bridge suggests that history placement, not the wording of the request, carries most of it.
4. **Naming the checkpoint:** a **wording-only** contrast. It raises log p(true) slightly and makes Mistral answer in digits, but does not make forecasts correct.

None of this shows that a model reconstructed a missing roll internally, accessed privileged information or used second-order computation. Native continuation succeeds where the next roll is simply the policy's next output, and fails as soon as the target is not the next output.

## Deviations and run notes

- **Driver crash, fixed:** on the first host attempt, Qwen passed G0 and C0, and then the cell selector crashed on the legacy cells, which have no `slice7` field.
  - The fix (`5bc56e2`) changed only that selector, and a full-driver test was added.
  - Both models were rerun from scratch on the same host.
  - The aborted files are kept in `raw_aborted_v1/` (`DEVIATIONS.md`).
- **GPU:** A100 80GB PCIe (Japan, offer 60057417, driver 595.91.07), not SXM4. Allowed by the protocol; the G0, C0 and legacy replays are bit-identical to the SXM4 archives.
- **Cost:** $1.17 in total (GPU $0.72 for 0.38 h, disk $0.03, download $0.42 for 105 GB, upload $0.01). The cap was $5. Collection took 11 minutes.
- **Figure:** `figures/fig44_3d_ptrue.png` was made after the results by a presentation script (`figures.py`) that reads `cells_scored.csv`.
