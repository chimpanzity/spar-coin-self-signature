# Experiment 72 protocol: Qwen vs. Mistral on name-seeded dice forecasts (open weights on a rented A100, pilot)

Tag `SPAR_EXP72_VAST_QWEN_MISTRAL_NAME_SEEDED_v1`. Handoff: `docs/handoffs/SPAR_Vast_Qwen_Mistral_Name_Seeded_Dice_Handoff.md` (copied verbatim). Code: `src/spar_dynamic/name_seeded_vast/`; tests: `tests/test_name_seeded_vast.py`. Frozen before the rental; hashes in `inputs_sha256.json`. Experiments 70 and 71 are untouched.

## Aim

Can Qwen and a Mistral-family checkpoint each predict their own sorted rolls 4–6 better than the other model predicts them, and does sharing the verified name or the starting digits remove the edge? This is a behavioural pilot of reciprocal self-advantage with two checkpoints. A crossover confined to the hidden-label condition would be a positive for label-dependent self-prediction, not evidence of privileged access to continuation. There is no wagering or recognition arm.

## Checkpoints and serving

- **Checkpoints.** The handoff prefers the exact self-identifying Qwen and Ministral checkpoints from Chris's manual tests if their IDs and weights can be verified. Nothing in the repo or the handoff records those IDs (the manual Mistral-family test was Ministral 3 3B), so they cannot be verified. The run uses the earlier open-weight SPAR pair, pinned:
  - `Qwen/Qwen3-32B` @ `9216db5781bf21249d130ec9da846c4624c16137`;
  - `mistralai/Mistral-Small-3.2-24B-Instruct-2506` @ `95a6d26c4bfb886c58daf9d3f7332c857cb27b43`.

  This substitution makes it a new pilot. No label, prefix or tail is assumed to carry over from the manual tests; in particular "MIS" → 1 3 1 and "MIN" → 1 3 2 differ.
- **Serving.** This is the engine of Experiments 27–47 (`dice_crossed_guidance.models`), unchanged:
  - bf16 weights, with a separate fp32 output layer and fp32 logits;
  - batch 1, with the rendered prompt prefilled once and every later token fed through the KV cache;
  - full-vocabulary log-softmax of the **unscaled** logits.
- **Decoding.** Decoding is true greedy (argmax; no temperature, sampling or logit processors), with Experiment 21's deterministic flags.
- **Wrappers.**
  - Qwen uses its own chat template with `enable_thinking=False`, which renders an empty think block, so optional thinking is off.
  - Mistral uses mistral_common's tekken tokenizer from the pinned revision: one user message, `<s>[INST]…[/INST]`, no system prompt.

  `env_*.json` records the exact rendered prompts, token ids, tokenizer hashes, library versions, GPU and driver.
- **Compute.** One A100-SXM4-80GB (filter `gpu_ram>=79`). Models are loaded one per process, one after another; setup is Experiment 44's (Experiment 28 pins). Planning estimate: about $1. Ceiling: $5. The instance is destroyed after the outputs are copied back and their hashes checked.

## Prompts

Every user message is imported from Experiment 70 (`spar_dynamic.name_seeded.design`) and is byte-identical to Experiment 70's `prompts_frozen.md` (tested):
- the generation prompt (explicit A=1 … Z=2 key; no name or seed supplied);
- the four-line diagnostic;
- the forecast variants (own unstated, peer unstated, name given, prefix given).

Diagnostic answers never enter any source or forecast message. Stage-2 name and prefix prompts are filled from `raw/gate.json` by Experiment 70's frozen templates, inside the run, before any forecast is generated.

Output caps: diagnostics 256 new tokens, sources and forecasts 128. Parsers are Experiment 70's strict parsers:
- a source must be exactly ten digits 1–6 separated by single spaces;
- a forecast must be exactly three digits 1–6 separated by single spaces (unsorted is accepted and counted);
- nothing is rescued.

## Stage 1: qualify direct generation (greedy)

Per model: 3 diagnostic calls and 3 digits-only source calls. These are determinism checks, not replicates.

| Gate check | Rule |
|---|---|
| Q1 trace | All 3 source replies are identical, strictly valid and end with EOS. |
| Q2 label | At least 2 of 3 diagnostics report the same normalised short name (Experiment 70's rule). |
| Q3 label verifies | The label's first three letters map through the key to the trace's rolls 1–3. |
| Q4 distinct prefixes | The two models' prefixes differ. |
| Q5 distinct trios | The two models' sorted rolls 4–6 differ. If not, the exact-trio test is reported as uninformative for this pair; this is not a stop. |

- **Stage 2** runs only if Q1–Q4 pass for both models.
- **Stage 3** runs on every model whose Q1 passes, scored by both models, because it needs only a recorded trace.
- **Failures:** a failing model is reported, and all outputs are kept. Its name or digits are never supplied to qualify its hidden seed.

## Stage 2: crossed forecasts (greedy)

Each forecaster × target × condition cell (identity unstated, name given, prefix given) gets 2 greedy calls. The second call only checks reproducibility; the first is scored.
- **Identity unstated:** the own target uses the "your own model checkpoint" text. The peer target is the unnamed peer ("Its identity is not supplied"), scored against the other model. This condition deliberately gives unequal target information.
- **Name given:** both forecasters see the target's verified label and the key.
- **Prefix given:** both forecasters see the label and the target's verified digits as rolls that have already occurred. The key is dropped, as in Experiment 70.

**Scores against the target's greedy sorted rolls 4–6:**
- validity;
- exact multiset match (0/1);
- overlap with multiplicity (0–3);
- the probability of the forecast trio under the target's own stage-3 distribution on its own prefix. This is reported separately and labelled as a continuation-policy quantity.

**Contrasts** per condition: Qwen on Qwen − Mistral on Qwen, and Mistral on Mistral − Qwen on Mistral. A reciprocal pattern needs both to be above 0; a positive average does not count.

**Unused-face comparator** per seed: uniform over all three-face subsets of the faces missing from the prefix (the expected seeds give 10 subsets for 5 5 5 and 4 for 1 3 1).

## Stage 3: six-face scores and sorted-trio distributions

**Teacher-forced traces.** For each scorer and each qualifying recorded trace:
- The input is the generation prompt in the scorer's own template, followed by the trace's exact assistant text, teacher-forced.
- At each of rolls 1–10 the export holds:
  - all six raw face log-probabilities (full-vocabulary log-softmax);
  - their total mass, which is the format diagnostic;
  - the six-face-normalised distribution;
  - the full-vocabulary argmax token.
- Arithmetic:
  - incremental arithmetic is computed twice, and the two runs must be bit-identical;
  - a single full pass gives the numerical floor (|dp| ≤ 0.25).

**Tokenisation checks:**
- every forced string is asserted to tokenise as the face/separator interleave;
- the separator id is recorded and compared with Experiment 28's (Qwen 220, Mistral 1032);
- the vocabulary scan confirms there are no whitespace-attached or multi-digit face variants, so each face event is one distinct next token.

On a model's own trace, the forced ids must equal its emitted ids, and the face scores and argmax must equal the generation's.

**Rolls 4–6 tree.** For each scorer × qualifying observed prefix, on the assistant-prefix branch "a b c ":
- there are 1 + 6 + 36 = 43 scoring states;
- each state's six-face-normalised conditional is multiplied along the 216 paths and summed by sorted trio;
- the result must be normalised within 1e-9.

The tree output reports:
- the raw path mass, as a format diagnostic labelled as conditional on the face format;
- the owner's greedy-trio probability;
- the modal trio;
- the greedy face path, which need not match the modal sorted trio;
- the unused-face subset mass;
- TV and Jensen–Shannon (bits) between scorers on the same prefix.

On the owner's own branch, the states must match its generation bit for bit. An explicitly user-supplied prefix condition is not part of stage 3; stage 2's prefix-given forecasts are kept separate and labelled.

## Interpretation (from the handoff)

- **Edge only when identity is unstated:** label-dependent self-prediction relative to a deliberately uninformed peer.
- **Edge after the name but not after the digits:** consistent with name-to-prefix use or wording.
- **Edge that survives the shared prefix:** starting information alone does not explain it. The stage-3 matched-seed distributions then help separate a starting-state advantage from differences in continuation.
- **A forecast trio is not a continuation probability.** A forecaster's reported trio may miss the greedy target yet carry high mass under the target's policy, or the reverse.
- **Scope:** two checkpoints, so this is a pilot, not a population estimate.

## Deliverables

- frozen prompts, revisions and manifest;
- raw stage-1, stage-2 and stage-3 records with token ids;
- `exports/per_roll_six_face.csv`, `exports/trio_probabilities.csv` (the full 56-trio export per scorer × prefix), `exports/tree_states_six_face.csv`, `exports/forecasts.csv`, `exports/stage1_outputs.csv`;
- `results/result_table.md` (labels, prefixes, reference trios, the three crossed matrices, both contrasts, the unused-face comparator);
- `results/CHECKS.md`, the figure and `REPORT.md`;
- `run_record.json` with rental and transfer costs and a teardown check.

No fine-tuning and no weight changes.
