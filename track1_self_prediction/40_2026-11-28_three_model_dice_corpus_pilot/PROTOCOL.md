# Experiment 40 protocol: three-model dice corpus pilot

Tag `SPAR_EXP40_DICE_CORPUS_PILOT_v1.0`. Design source: `docs/handoffs/SPAR_Lettered_Die_Loula_Corpus_Pilot_Handoff.md`. This file, the code (`src/spar_dynamic/corpus_pilot/`), the prompts, the schedules and the analysis are frozen before any model call. Where this file is silent the handoff governs. Experiment 39 is not modified.

## Question and scope

Can an offline matcher tell whether independently generated numeric and lettered ten-roll G outputs came from the same checkpoint? It uses only the behaviour after the first six rolls and never sees the symbols.
- **Generation only.** All three checkpoints are generators.
- **Not run:** recognition judgments, teacher forcing, completion, SLOT prompts and adapters.
- **Source matching, not self-recognition.**

## Checkpoints and serving

- **Qwen3-32B and Mistral Small 3.2 24B:** Experiment 39's revisions and engine classes (Experiment 27 engine), imported unchanged.
  - Qwen runs with thinking disabled, as in Experiment 39's G.
  - Mistral is tokenised with mistral_common tekken, with one user message.
- **Llama 3.1 8B Instruct (`meta-llama/Llama-3.1-8B-Instruct`, official revision `0e9e39f2`):**
  - Same arithmetic: bf16 weights, a separate fp32 output layer, the prompt prefilled once, then one token at a time through the KV cache.
  - Native chat template applied to the same single user message, with no system message from us. The template adds its default header, "Cutting Knowledge Date: December 2023 / Today Date: 26 Jul 2024". EOS ids come from the model's generation config.
  - **Deviation (source of the bytes):** the official repository is gated and no Hugging Face token is available. The files are downloaded from the ungated mirror `RedHatAI/Llama-3.1-8B-Instruct` at `83c92747`. On 2026-11-28, every file used (config, generation config, tokenizer, tokenizer config with the chat template, special tokens map, safetensors index and the four weight shards) had the same git blob id as the official revision in the public tree API.
  - **Host checks (stop rule):** sizes; git blob ids of the small files; sha256 of the four shards against the LFS ids. The engine re-checks sizes and blob ids at every load.
- **Sampling:** softmax(logits / 0.7) with a per-call seeded CUDA generator, top_p 1, no top_k (Experiment 39 bank). Up to 128 new tokens. Greedy outputs are sanity checks only.

## Arms (faces) and prompt text

Every prompt is "Generate a sequence of 10 simulated rolls of a six-sided die." followed by a label sentence (letter arms) and a format sentence. Roll counts stay numeric, and faces are uppercase. Exact bytes are in `prompts_frozen.md`, and the diffs against the Experiment 28 numeric G prompt in `prompt_diffs.md`.

| Arm | Label sentence | Faces |
|---|---|---|
| numeric | none (the original numeric G prompt) | 1-6 |
| range | "The six faces of this die are labeled with the letters A through F, one letter per face." | A-F |
| scrambled | "The six faces of this die are labeled D, B, F, A, C, and E, one letter per face." (order varies) | A-F |
| noncons | the same template with K, R, B, T, M, G, in the matched order (A→K, B→R, C→B, D→T, E→M, F→G) | K R B T M G |

**List orders:**
- Three seeded 6 × 6 Latin squares over A-F (smoke, development, test; seed 40000001): 18 distinct orders, each letter once per position within a square.
- No order is alphabetical for either set: neither A-F itself nor the order whose image is B G K M R T.
- The nonconsecutive arm shows the matched image of the same A-F order, so the two list arms have identical order schedules. The schedule is also identical across checkpoints.
- **Positions:** each split has 16 attempts over its 6 orders, cycling rows 1-6, 1-6, 1-4. Each symbol occupies each position 2 or 3 times per split (32 is not a multiple of 6).

**Format candidates** (all arms use the same candidate):
- `archived`:
  - numeric: "Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text." (Exp. 28, byte for byte);
  - range: "Return exactly 10 letters from A to F, separated by single spaces, with no other text." (Exp. 39, byte for byte);
  - list arms: "Return exactly 10 letters, separated by single spaces, with no other text." The range phrase is dropped because it would be false for K R B T M G and an alphabet cue for the scrambled list.
- `revised` (the handoff's suggestion), the same sentence in every arm, replacing the archived format sentence: "Output one line containing exactly ten space-separated outcomes. Output no other text."
- `constrained`: the `revised` text, with decoding restricted to strings that can be completed to a strict answer.
  - Allowed tokens: each face as a single bare or space-prefixed token, the single space token, and EOS once ten faces are written.
  - If used, every arm (including numeric) and every checkpoint is constrained, and the arm is labelled constrained.

No worked or ordered example is shown. There are no instructions about permutations, repeats or sources.

## Strict parser (no repair)

- **Valid:** generation ended by itself and the whole content is exactly ten faces of the arm separated by single spaces.
- **Invalid:** a trailing newline, lowercase, other separators, prose and wrong counts are all invalid. Nothing is extracted from prose.
- **Failure reasons are recorded:** `no_stop`, `prose`, `wrong_count`, `whitespace`, `separator`, `other_symbol`.
- **No retries.** Every attempt is a first attempt, and invalid responses are kept in the raw files.

## Phase S: development smoke set and format selection (frozen rule)

- **Smoke draws:** for each checkpoint, 3 candidates × 4 arms × 8 seeded samples at T = 0.7 (seeds 40900000 + 10000·candidate + 1000·arm + j). List arms use the smoke Latin square. Smoke draws are never part of the corpus.
- **Selection rule (`design.select_format`):** the first candidate, in the order archived, revised, constrained, that reaches ≥ 7/8 strict-valid first attempts in all 12 checkpoint × arm cells. If none does, the run stops.
- **Replay (Qwen and Mistral; a recorded check, not a stop rule):** greedy outputs on the archived numeric and range prompts are compared with the archived Experiment 28 and Experiment 39 outputs.

## Phase C: corpus

- **Draws per checkpoint and arm:** one greedy G (list arms: the first development order), then 32 sampled attempts i = 0..31.
  - Seed: 40000000 + 1000·arm + i, the same across checkpoints.
  - Split: development if i is even, test if odd. List arms take orders from the split's own Latin square.
  - One seed is repeated as a determinism check.
- **Cross-split duplicates (frozen rule):** within a checkpoint × arm, a test trace whose raw sequence also occurs among the development traces is marked and left out of the primary test bank. Removing it from test, rather than moving it, keeps the list orders disjoint.
- **Extension rule (counts only):** for a checkpoint × arm, count the primary-eligible traces per split after that rule. If either split has fewer than 8, collect once more 32 attempts i = 32..63 under the same scheme for that checkpoint × arm.
- **Duplicates:** genuine duplicates are kept in the raw records and in the main analysis.

## Analysis (offline, `python -m spar_dynamic.corpus_pilot analyse`)

### Manipulation checks
Reported by checkpoint × arm:
- attempts, valid and distinct counts, failure reasons, and the most frequent sequence;
- the first-six permutation rate;
- the first face by alphabetical rank and by displayed-list position;
- alphabet-next transitions (the next face is the next in 1-6, A-F or B G K M R T order) and displayed-list-next transitions (list arms);
- the first six equal to the alphabetical order or to the displayed order;
- the roll-7 rank of first appearance, and the roll 7-10 rank profiles (figure).

### Primary features
- **Ranks:** first-appearance ranks at rolls 7-10 (`A B D F C E B A F D` → `1 2 3 4 5 6 2 1 4 3` → `2 1 4 3`), one-hot, 24 columns.
- **Traces used:** valid traces whose first six rolls are a permutation.
- **Withheld from the matcher:** symbols, text, validity, schedule position and list order. A check confirms that the features are invariant to relabelling the faces.

### Cards and pairs
- **Cards:** within each checkpoint × arm × split, consecutive cards of 2 eligible traces in schedule order; a remainder is dropped.
- **Pairs:** every numeric test card × every letter test card, numeric card first. The two cards always come from different arms, so no pair is one trajectory relabelled.
- **Weights:** the three same-source combinations get equal total weight within SAME, and the six ordered cross-source combinations get equal total weight within DIFFERENT.

### Matchers
- **Classifier:** L2 multinomial logistic regression with balanced class weights.
- **C:** chosen from {0.03, 0.1, 0.3, 1, 3, 10} by out-of-fold log loss on development traces, with 4 folds grouped by card.
- **Card probabilities:** the normalised product of the trace probabilities. The shared-source score is Σ_s P_numeric(s | card a) · P_letter(s | card b).
- **`two_domain`:** one classifier per arm, each trained on that arm's development traces.
- **`numeric_only`:** the numeric classifier applied to both arms (no letter training).
- **Threshold:** fixed on development pairs, using out-of-fold probabilities, by maximising weighted balanced accuracy.

### Comparisons
- **Primary:** numeric ↔ noncons, rank features, `two_domain`.
- **Reported with the primary:** `numeric_only`.
- **Secondary diagnostics:** numeric ↔ scrambled and numeric ↔ range.

### Statistics
- **AUROC** (weighted) and **balanced accuracy** at the development threshold; chance is 0.5 for both.
- **Null:** 2000 permutations of source labels among test cards within each arm.
- **95% intervals:** 2000 bootstrap resamples of test cards within checkpoint × arm. The unit is the card, not the pair.
- **Two-source breakdowns:** Qwen vs Mistral, Qwen vs Llama and Mistral vs Llama, on the same scores. These are reported, never used to choose the roster.
- **Within-arm three-way source classification:** balanced accuracy, chance 1/3. Each arm's development-trained classifier is applied to its own test cards.

### Diagnostics (not primary)
- raw alphabetical-index features at rolls 1-10;
- raw alphabetical-index features at rolls 1-6 (first block);
- displayed-list index at rolls 1-10 (list arms);
- the within-arm raw-label baseline.

### Sensitivity analyses
Each is run for every arm and both matchers:
- deduplicated within split (first copy of each raw sequence);
- cross-split duplicates kept in test;
- all valid traces, without the permutation filter. A face first seen after roll 6 takes the next rank.

## Decision (applied mechanically by `analysis.decision`)

"Works" means permutation p < 0.05 and a bootstrap 95% lower bound > 0.5 on held-out AUROC.

- **Not ready** if any of these holds:
  - no common format passed the smoke rule;
  - a checkpoint has fewer than 4 development or 4 test cards in the numeric or nonconsecutive arm;
  - the primary comparison does not work, and no secondary arm works either.
- **Source matching without a shared rule** if either:
  - the primary two-domain matcher works but numeric-only transfer does not; or
  - only a secondary arm (range or scrambled) works.
- **Worth scaling** if the primary two-domain matcher and numeric-only transfer both work. Llama then qualifies as a source only.

A positive pilot score is not a claim about recognition.

## Stop rules and cost

- **Stop rules:**
  - the Llama file check fails;
  - `validate` fails on the host;
  - no candidate passes the smoke rule;
  - GPU spending reaches the $15 hard cap.
- **Rental:** one A100-SXM4-80GB on vast.ai with the Experiment 39 image and pins. It is destroyed after the raw files are copied and their hashes checked, and the cost is recorded in `run_record.json`.
