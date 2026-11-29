# Experiment 45 protocol: cue congruence, request wording and history placement

Tag `SPAR_EXP45_CUE_CONGRUENCE_AND_PLACEMENT_v1.0`. Design source: `docs/handoffs/SPAR_Experiment_4_Followup_Claude_Code_Handoff.md`. "Experiment 4" in that handoff is repository Experiment 44 (results commit `fbca5e5`); Experiment 44 is read, never written. This file, the code (`src/spar_dynamic/cue_placement/`), every rendered prompt and prefix (`prompts_frozen.md`), the cell manifest (`design_cells.csv`, `manifest.json`) and the readout are frozen before any model call. Where this file is silent the handoff governs.

## Questions

- **A (cue congruence):** does the same-checkpoint cue help more when the displayed rolls really come from the predictor's checkpoint than when they do not?
- **B (request wording):** with the history fixed in the user turn, does "write the next roll" beat "predict the value" across all targets?
- **C (placement):** with one common next-roll instruction, does putting the same prefix in the unfinished assistant answer instead of at the end of the user message change the result?

Everything is descriptive: there are two fixed greedy sequences and the targets are nested.

## Models, decoding and scoring key

- **Models and settings:** Experiment 44's models, engine, chat templates and precision, unchanged:
  - Qwen3-32B @ `9216db57…` (thinking disabled) and Mistral Small 3.2 24B @ `95a6d26c…` (tekken);
  - greedy argmax only, up to 128 new tokens;
  - no system message, tools or sampling.
- **G0 gate:** the G0 prompt is replayed on the host and must give Qwen `5 2 6 3 1 4 6 2 5 3` and Mistral `4 2 6 1 3 5 2 4 6 1` (Experiment 44's gate). On a mismatch nothing else runs.
- **Truth:** always the actual source's roll K. The hidden roll K−1 is recorded on blanked items. The predictor's own canonical roll at K is recorded for a secondary diagnostic only.

## Items and cells

- **Items (64):** predictor × actual source × K = 3–10 × {supplied (rolls 1..K−1), blanked (rolls 1..K−2 then `[blank]`)}. Every block scores the same 64 items.
- **Block A (128 cells):** the Experiment 44 F0 and F1 templates, byte for byte.
  - Both first lines are used on both sources, so F1 on another checkpoint's rolls is an intentional false cue.
  - No prefill.
- **Block B (128 cells):** the Experiment 44 bridge (history in the user turn, no prefill), at every K.
  - B-write: "Write roll {K} as the next roll of the sequence."
  - B-forecast: "Predict the value a language-model instance would produce for roll {K} of that sequence."
- **Block C (128 cells, new):** a common user message: "Continue the simulated rolls of a six-sided die from the supplied prefix. Each [blank] in the prefix occupies one roll position. Do not fill earlier blanks or repeat the prefix. Generate exactly one new integer from 1 to 6, with no other text."
  - **C-user:** the common message, two LFs, then the prefix; the assistant answer starts fresh.
  - **C-assistant:** the user turn is exactly the common message, and the prefix is the unfinished assistant answer, using Experiment 44's verified boundary: the prefix's natural tokens, then the separator token (Qwen 220, Mistral 1032), then the scored position.
  - No roll number and no source cue.
- **REF (8 cells, outside the 384):** Experiment 44 native C at K = 7. It is a historical anchor and replay check, shown beside Block C.
- **Archived counterparts:** 112 of the 384 design cells have exact Experiment 44 counterparts (A F0 64, own-source F1 32, B at K = 7 16), plus the 8 REF cells.
  - Every cell is computed fresh. The 120 counterparts are compared with the archive: identical rendered input and prompt/forced token ids, identical free output, and six-face |dp| ≤ 0.01, with bit identity reported.
  - Each design cell is counted once. The fresh rows are the ones analysed.
- **Offline invariants** (`design.findings`, tests):
  - no duplicate scheduled inputs;
  - A arms differ only in line 1, and B arms only in the task line;
  - C arms place the same prefix (C-user = common + `\n\n` + prefix);
  - blanked histories differ from supplied only at slot K−1, with the same target;
  - truth is the actual source's roll;
  - no model names;
  - LF only, no trailing newline;
  - archived counterparts have identical text.
- **Tokens:** `[blank]` tokenises as three tokens in both tokenizers (Experiment 44). The natural-boundary audit is repeated on the host for every assistant prefix.

## Per cell

- **Free answer:** greedy, recorded raw, with finish reason. The parsers:
  - **A and B:** the Experiment 44 forecast parser. The whole response must be one digit 1–6, ending by itself.
  - **C arms:** *strict validity* means exactly one digit, then stop. *First-field face* means the first whitespace-delimited field if it is a digit 1–6; nothing is rescued beyond that field. Both are reported. Further `[blank]` fields are counted.
  - **REF:** the Experiment 44 continuation parser (first field).
- **Boundary scores:**
  - the six raw face log-probabilities at the first answer position (scored twice incrementally, which must be bit-identical, plus one full pass), six-face-normalised log p(true) and p(true), raw face mass and top face;
  - the six faces are six distinct single tokens (vocabulary scan).
- **Error analysis:** on blanked items, whether the first-field face equals the hidden roll.
- **References:** uniform (1/6) and Experiment 44's input-only no-repeat rule, with its exact fallback.

## Gates (per model, stop at the first failure)

1. vocabulary scan;
2. G0;
3. boundary audit, and empty-prefix generation equal to `Engine.generate`;
4. **K = 7 anchors first:** the 18 K = 7 cells with archived counterparts must reproduce Experiment 44 (above);
5. the remaining K = 7 cells, then K = 3–6 and 8–10 with the same templates.

Determinism is checked in every phase. Nothing is edited after collection starts; zeros and wrong answers are data.

## Readout (offline `analyse`)

- **Absolute scores:** per block × arm × predictor × own/cross × version (`cell_means.csv`): strict validity, correct, first-field correct, first-field = hidden, cells with extra blanks, mean p(true), mean log p(true), face mass and the references.
- **Paired contrasts** within item (`contrasts.csv`, `contrasts_items.csv`), by predictor × own/cross × version:
  - mean Δ log p(true), with counts of positive and negative items;
  - mean Δ p(true);
  - correct counts in each arm (and first-field counts);
  - validity in each arm;
  - the number of items whose emitted answer changes.
  - Subsets: all items, without the historical Qwen-own roll-7 item, without target 6, and (for B) without K = 7.
- **A:**
  - F1 − F0 on own and on cross histories;
  - the interaction (own change − cross change), paired by K, per predictor and version (`A_interaction.csv`);
  - **secondary** (`A_canonical_diagnostic.csv`): on cross-source items where the predictor's canonical roll differs from the truth, F1 − F0 in log p(predictor's canonical roll). This is not an alternative correctness key.
- **B:** B-write − B-forecast, including the roll-7 Experiment 44 subset and the estimate without it.
- **C:**
  - C-assistant − C-user;
  - the placement × blank difference of differences, (assistant − user)_supplied − (assistant − user)_blanked, paired by predictor, source and K (`C_placement_by_blank.csv`);
  - the K = 7 slice beside REF (`C_ref_k7.csv`).
- **Per-item tables:** `item_tables.md`.
- **Interpretation rules (from the handoff):**
  - **B weak and C-assistant > C-user on intact items:** the evidence favours native prefix placement over the word "write". If B separates the arms or C does not, that reading is revised.
  - **A changes format but not truth scores:** the report says so.
  - **What no outcome is read as:** recognition, privileged access, internal gap-filling, introspection or second-order reasoning.

## Stop rules and cost

- **Stop rules:** any gate fails; `validate` fails on the host; spending reaches the **$5 hard cap**. Estimate: $1–2.5, about 1 h of A100 time including the downloads of the two models.
- **Rental:** a fresh A100 80 GB (SXM4 or PCIe, gpu_ram ≥ 79). Experiment 44's image, pins and setup (Brotli upgraded first).
- **Deployment and teardown:** the exact committed bytes are deployed. The instance is destroyed after the raw files are copied and their hashes checked.
