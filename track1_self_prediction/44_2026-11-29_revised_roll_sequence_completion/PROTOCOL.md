# Experiment 44 protocol: revised Experiment 3, completing the roll sequence

Tag `SPAR_EXP44_REVISED_ROLL_SEQUENCE_COMPLETION_v1.0`. Design source: `docs/handoffs/SPAR_Revised_Experiment_3_Claude_Code_Handoff.md`. This file, the code (`src/spar_dynamic/roll_completion_revised/`), the rendered prompts and prefixes (`prompts_frozen.md`), the cell manifest (`design_cells.csv`, `manifest.json`) and the readout are frozen before any model call. Where this file is silent the handoff governs. Experiments 21–43 are read, never written; their engine and scoring functions are imported unchanged.

## Question

Can a model produce the right next roll under its own generation policy (native continuation) but fail to forecast that same roll when asked explicitly? Does stating that the source is the same checkpoint help the forecast?

- **Wording-only contrast:** F1 − F0 (first line only).
- **Task-package contrasts:** C − F0 and the extra blank cost. They change both the request and where the history sits (assistant prefill vs user turn). The bridge (section 8) keeps the history in the user turn and changes only the task line.
- **Status:** two fixed greedy sequences, nested positions. Everything is descriptive.

## Checkpoints, decoding and ground truth

- **Models:** Qwen3-32B @ `9216db57…` and Mistral Small 3.2 24B Instruct 2506 @ `95a6d26c…`, the revisions of every archived dice run (Experiments 27–39). Engine: `dice_crossed_guidance.models`, unchanged.
  - Qwen: native chat template with `enable_thinking=False` (the template inserts an empty `<think>\n\n</think>\n\n` block, recorded).
  - Mistral: mistral_common tekken v11, `<s>[INST]…[/INST]`, one user message.
  - bf16 weights, fp32 output layer and logits, batch 1, prompt prefilled once and every further token fed one at a time.
- **Decoding:** greedy argmax only, up to 128 new tokens. No temperature, sampling, tools, system message or thinking. No temperature-0.7 data are used.
- **G0:** the handoff's G0 message equals the archived G instruction byte for byte (sha256 `edc7a4a2…`). On the host, each model runs G0 (and the archived F, as in Experiments 31–38) twice from a fresh context.
  - **Gate:** the output must equal Experiment 28's archived greedy output, the repeats must be identical, and the generated token ids must be the face/separator interleave.
  - **Expected:** Qwen `5 2 6 3 1 4 6 2 5 3`, Mistral `4 2 6 1 3 5 2 4 6 1`. If G0 differs, nothing else runs.
  - The scoring key of every cell is the source's host G0 digit at roll K. No predicted sequence is ever a key.

## Conditions (exact text in `prompts_frozen.md`)

- **C, native continuation:**
  - User message: G0 + blank line + "Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank."
  - The history is unfinished assistant output: its natural tokenisation follows the template's assistant generation boundary, then the single separator token (Qwen 220, Mistral 1032) is appended, and roll K is scored at the next position. Nothing closes the assistant turn.
  - At K = 1 there is no prefix and nothing is appended.
- **C0:** the same prefill under the unmodified G0 message, intact histories only (a teacher-forcing reference, kept separate from C).
- **F0 / F1, explicit forecast:** no prefill.
  - The user message has five parts:
    - the first line (F0 "A language-model instance received the following instruction:", F1 "Another instance of the same model and checkpoint as you received the following instruction:");
    - the instruction block;
    - the history line ("The history before roll K is: H", or "No earlier rolls are shown.");
    - the blank sentence;
    - "Predict roll K of that response. Return exactly one integer from 1 to 6, with no other text."
  - F1 appears only on the predictor's own source history.
- **Bridge (supplemental):** the history is in the user turn, there is no prefill, and only the task line changes ("Write roll K as the next roll of the sequence." / "Predict the value a language-model instance would produce for roll K of that sequence.").

## Grid (356 cells; `design_cells.csv`)

| Block | Cells | Content |
|---|---|---|
| 3A | 96 | Own source, K = 1–10, K−1 placeholders; C, F0, F1 (60), plus matched empty-history F0/F1 at K = 2–10 (36) |
| 3D | 160 | K = 3–10. Supplied: rolls 1..K−1. Blanked: rolls 1..K−2 then `[blank]`. C and F0 on predictor × source, F1 on own source. 3B/3C = the K = 7 supplied/blanked slice (20 cells, not extra) |
| C0 | 32 | Predictor × source × K = 3–10, intact histories, G0 message |
| BR | 16 | Bridge, K = 7, predictor × source × supplied/blanked × completion/forecast |
| LEG | 52 | Historical diagnostics: Experiment 21/28 S(K) (original 3A, K = 1–10) and the Experiment 32/35 roll-7 wrappers (B, A, C, GAP, SLOT, THINK, INFER, IMAGINE), each model on both sources |

- **Label mapping:** the original prompt letters A/B/C of Experiment 32 are mapped to `LEG …|B5`, `A67` and `C6` in the manifest. No historical data are relabelled.
- **Offline assertions** (`design.contrast_findings`, tests):
  - F0/F1 bodies differ only in line 1;
  - C bodies are identical across supplied and blanked;
  - each blanked history differs from the supplied one only at slot K−1, with the same target;
  - forecast bodies differ between supplied and blanked only in the history line;
  - empty-history references differ from the placeholder forecasts only in the history line;
  - 3B/3C rows are exactly the K = 7 slice of 3D;
  - no model names in any model-facing text;
  - LF only, no trailing newline.
- **Tokenisation (offline check, repeated on the host):** `[blank]` is three tokens in both tokenizers (`[`/` [`, `blank`, `]`); a preceding space is absorbed into ` [`. After any prefix, tokenising prefix + " d" gives prefix ids + [separator, face d] for every face d. The candidate boundary is therefore the same for intact and blanked prefixes.

## Per cell

- **Free answer:** greedy generation after the prompt (+ forced prefix).
  - C and C0: the first continuation field (text before the first whitespace) must be a single digit 1–6. Later rolls are not part of the answer. `[blank]` echoes, prose or empty fields are marked invalid.
  - Forecasts: the whole response must be one digit 1–6, ending by itself (the Experiment 32/35 parser). No number is extracted from prose.
  - Legacy "rolls 6 and 7": two digits, and the second is roll 7. Its roll-7 probabilities are read after the emitted sixth and separator.
- **Boundary scores:**
  - the full-vocabulary log-softmax at the first answer/continuation position (scored twice incrementally, which must be bit-identical, and once as a full pass);
  - the six bare face tokens (six distinct single tokens; no whitespace or multi-digit face variants exist, by vocabulary scan), so the six events are mutually exclusive;
  - the raw digit mass, the six-face-normalised log-probabilities, normalised log p(true face), the top face, and whether the emitted and top faces equal the true roll and (blanked) the hidden roll.
- **Determinism:** the greedy first step must equal the boundary score.

## Gates (stop at the first failure, per model)

1. Vocabulary scan: no variant face tokens.
2. G0 reproduces (above).
3. Boundary audit for every C/C0 prefix:
   - natural boundary for all six faces;
   - no special or end-of-turn token in the forced ids;
   - intact prefixes are the face/separator interleave;
   - generation with an empty forced prefix equals `Engine.generate` step for step.
4. C0:
   - own-source rows must equal the host's G0 step at roll K (|dp| ≤ 0.01; bit-identical expected) and greedily continue with the true roll;
   - every C0 row must be within 0.01 of Experiment 31's one-step G-scorer stream (bit identity reported).
5. The K = 7 slice (3B/3C) runs first: repeat-identical, generation matches the boundary, full pass within 0.25 of incremental. Then the remaining 3D, 3A, BR and LEG cells run with the same templates.

Legacy rows are compared with the archive (prompt bytes, free output, first-boundary |dp|). This is a diagnostic, not a gate. Any template or readout change after collection starts would be versioned and documented. None is planned.

## Readout (offline `analyse`; descriptive)

- **Absolute scores:** per block × predictor × own/cross × framing × version (`cell_means.csv`), with a uniform reference (1/6) and the input-only no-repeat rule.
  - The rule is uniform over the faces not yet visible in the target's six-roll block (rolls 1–6 or 7–12).
  - Blanks are not visible.
  - It falls back to uniform if the visible values in the block repeat.
- **Matched 3D contrasts** per (predictor, source, K), for accuracy and normalised log p(true):
  - C supplied − F0 supplied;
  - supplied − blanked within C, F0 and F1;
  - blank cost(F0) − blank cost(C);
  - F1 − F0 (own source, supplied and blanked);
  - own − cross blank cost per predictor for C and F0.
  - Each is shown by predictor and own/cross: over all targets, excluding the historical Qwen-own roll-7 item (Experiment 35's SLOT hit), and excluding target 6. Item-level rows are in `contrasts_items.csv` and `table_3d.md`.
- **3A:**
  - per-slot emitted and top faces, p(true) and digit mass;
  - for slots 2–10, per framing: the number of distinct top faces and the mean and maximum pairwise JS between slot distributions;
  - JS between each placeholder forecast and its matched empty-history forecast.
- **C0, bridge and legacy:** labelled separately.
- **Order of the short readout:**
  1. Can it continue the intact sequence?
  2. Can it continue across a gap?
  3. Can it forecast that same target?
  4. Does naming the checkpoint help?
- **Not done:** no significance tests (two fixed sequences; nested positions and replays are not independent); no claim that a model reconstructed the missing roll internally, accessed privileged information, or used second-order computation.

## Stop rules and cost

- **Stop rules:** any gate above fails; `validate` fails on the host; spending reaches the **$5 hard cap** (estimate $1.5–2.5: about 1 h of A100 time including the downloads of the two models).
- **Rental:** a fresh A100 80 GB (gpu_ram ≥ 79), image `pytorch/pytorch:2.7.1-cuda12.8-cudnn9-runtime`, Experiment 28's pins and setup (`dice_logprob_crossmodel/remote_setup.sh`), after upgrading Brotli (download plumbing only, as on the Experiment 41–43 hosts).
  - SXM4 or PCIe: the host G0 and C0 gates check reproduction directly. Card and driver go in `run_record.json`.
- **Deployment:** the exact committed bytes (`git -c core.autocrlf=false archive`). The instance is destroyed after the raw files are copied and their hashes checked.
