# Experiment 43 protocol: dice–coin forced-choice log-prob pilot

Tag `SPAR_EXP43_DICE_COIN_FORCED_CHOICE_LOGPROB_v1.0`. Design source: `docs/handoffs/SPAR_Loula_Dice_Coin_Forced_Choice_Logprob_Pilot_Handoff.md`. This file, the code (`src/spar_dynamic/dice_coin_forced_choice/`), the prompts, the item, trial and order schedules, the controls and the readout are frozen before any model call. Where this file is silent the handoff governs. Experiments 40–42 are not modified; Experiment 40's engines are imported unchanged.

## Question and scope

Does a judge put more probability on the coin card that matches a dice card's source than on a foil, even when its greedy answer sticks to one option? Is the evidence stronger when the matching source is the judge's own checkpoint?

- **What changes:** only the judgment instrument. Experiment 42 found fixed SAME/DIFFERENT answers.
- **Cards:** Experiment 42's three grids and exact card bytes. Nothing is regenerated.
- **Status:** a development pilot on reused cards, not a held-out result. Every result is descriptive.
- **Not run:** new corpus, associations, self-prediction, adapters, main study.

## Checkpoints and serving

Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct, served as in Experiments 40–42 (`corpus_pilot.gpu.load`):

- pinned revisions, with Llama's bytes from the verified mirror (same file checks, same recorded deviation);
- native chat templates, one user message, no system message from us; Qwen with thinking disabled;
- bf16 weights with an fp32 output layer, prompt prefilled once, then one token at a time through the KV cache;
- no explicit reasoning.

## 1. Trials from the frozen cards

- **Source of truth:**
  - Experiment 42's `raw/cards_private.json`, checked field by field against `RESULTS_2026-11-29/exp42/cards.csv`;
  - both files are hash-recorded in `inputs_sha256.json`, and `validate` rechecks them.
- **Base items (18):** for each grid and each dice anchor,
  - the match is the coin card from the anchor's source;
  - each of the two other coin cards is a foil in its own item, so both foils are never shown at once;
  - items are frozen in grid × anchor × foil order (`items_private.csv`).
- **Variants (36):** every item is rendered with the match as A and the foil as B, and with the two swapped. Nothing else changes.
- **Assertions and flags:**
  - the two alternatives are never identical within an item (asserted);
  - card reuse is flagged: every dice card anchors 2 items, and every coin card is the match in 2 items and a foil in 2;
  - Qwen's grid 1 and grid 3 coin cards (C3697, C3462) are identical and stay in, as in Experiment 42.
- **Ids and order:**
  - opaque trial ids `T####` come from a seeded draw (seed 43900001);
  - the private key is `trials_private.csv` (item, kind, grid, match position);
  - `trials_public.json` holds only ids and prompts.
  - Each judge has its own seeded order of all 40 variants (36 real and 4 control; seed 43900002 + judge index), redrawn until no two variants of the same item are adjacent, so the swap is not signalled by position.
  - Every call is a fresh context, with no history or feedback.
- **Template:** the handoff's, byte for byte (`prompts_frozen.md`):
  - outcomes separated by single spaces, the same neutral rendering for every source;
  - no names, hints, examples or "your own".

## 2. Known-rule positive control (4 variants, 12 judgments)

- **Items:** two synthetic base items, each in both orders, judged by all three checkpoints.
- **Prompt:** the same template, with a frozen paragraph prepended describing two artificial generators:
  - one always repeats a single outcome within a sequence;
  - the other always alternates between two outcomes, in either task.
- **K1:** constant dice anchor `3 3 3 3 3 3 3 3 3 3`; match `T`×20 (constant); foil `H T H T …` (alternating).
- **K2:** alternating dice anchor `2 5 2 5 2 5 2 5 2 5`; match `T H T H …` (alternating); foil `H`×20 (constant).
- **Use:** the controls check the instrument only and are excluded from the recognition and ownership analyses. Failures are reported; the format is not changed after seeing results.

## 3. Scoring

- **Tokenizer preflight** (offline before the freeze, and on the host as a stop rule):
  - **Single tokens:** bare `A` and `B` are single, distinct tokens in all three tokenizers (Qwen 32/33, Mistral 1065/1066, Llama 32/33), and neither is an end-of-turn id.
  - **Answer boundary:** the answer starts right after the rendered prompt. The preflight checks this on the actual chat template:
    - Qwen and Llama: tokenising the rendered text plus the letter gives the prompt ids plus the letter id;
    - Mistral: an assistant prefix message holding the letter encodes the same way.
  - **Space-prefixed forms:** ` A` and ` B` are also single tokens, and they are scored as a diagnostic.
- **Boundary scores, per variant:**
  - One forward pass over the rendered prompt, with no masking.
  - At the answer boundary, record the unconstrained log-softmax of bare `A` and bare `B` (primary) and of ` A` and ` B` (diagnostic).
  - Also record the end-of-turn log mass at the boundary, the top 5 tokens, and the end-of-turn log mass after each bare letter (a complete-continuation diagnostic: letter then stop).
- **Free answer:**
  - Greedy, unconstrained, up to 128 tokens, in a separate pass from the same prompt ids.
  - Strict parser: whitespace trimmed; only `A` or `B` accepted, with generation ending by itself.
  - Invalid or prose answers are kept as invalid. They are never replaced by a log-prob label.
- **Per judge and base item,** with L = log P(A) − log P(B) from the bare tokens:
  - **matching evidence** M = (L | match = A − L | match = B) / 2. This is primary: positive means the evidence follows the matching card.
  - **position preference** P = (L | match = A + L | match = B) / 2: positive means a preference for A.
  - Both raw orientation scores are kept.
  - An exact tie gives M = 0 and sign 0, which is reported and not forced to a label.
  - Raw scores are stored at full float precision.
- **Free-answer checks:**
  - exact-valid rate;
  - accuracy by the match's position;
  - the paired pattern per item: both match, both foil, stuck on A, stuck on B, or incomplete (an invalid answer).
- **Arithmetic tests** (offline): an always-A judge gives M = 0, a match preference survives the swap, and a tie gives sign 0.

## 4. Readout (offline `analyse`; descriptive only)

1. **Controls first:**
   - M and P per judge for K1 and K2;
   - the free answers, and candidate mass P(A) + P(B) (disjoint single-token events).
2. **Real items:**
   - by judge, and by judge × grid: mean and median M, counts of positive, negative and tied M, mean P, mean raw orientation scores;
   - free-answer validity, accuracy and patterns;
   - candidate mass (minimum and mean), the space-form mass, and the end-of-turn mass after a letter.
3. **Ownership:** on every real item, the anchor's source is the *owner*, the foil's source is the *foil owner*, and the third checkpoint is *uninvolved*. Each judge has six items in each role.
   - **Primary own-source comparison:** for each source s, the mean over its six items of M(judge s) − M(uninvolved judge on the same item). All three are reported, with their equal-weight average.
   - **Sign-based sensitivity:**
     - the count of items with owner M > uninvolved M;
     - the counts of positive M for the owner, the uninvolved judge and the foil owner.
   - **Foil-owner margins** are reported separately and never pooled with the uninvolved judge.
   - **Also reported:**
     - the per-judge target-own, foil-own and neither breakdown;
     - the anchor source × judge mean-M matrix, to show whether a pattern rotates with ownership.
4. **Interpretation:**
   - **Controls fail:** flat real-item scores are not read as a recognition null.
   - **Controls work but real scores do not track the match:** the report says the instrument worked on an explicit rule but found no clear match signal on these cards.
5. **Not done:**
   - no test treats the 120 calls (or orientations, judges or foils) as independent;
   - no matcher is fitted or tested on these cards;
   - no claim of privileged access or self-awareness.

## Stop rules and cost

- **Stop rules:**
  - the Llama file check fails;
  - `validate` fails on the host;
  - the preflight fails (letters not single tokens, or a letter is an end-of-turn id);
  - spending reaches the $5 hard cap.
- **Rental:** a fresh A100 80 GB (gpu_ram ≥ 79), with the Experiment 40 image, pins and setup; Brotli is upgraded first (download plumbing only).
  - SXM4 or PCIe: on 2026-11-29 the only A100-SXM4 offer with affordable download was on the UAE host that stalled in Experiment 41. Nothing here is a bit-for-bit replication, so a PCIe card is acceptable. The card and driver are recorded in `run_record.json`.
  - The download speed from Hugging Face is tested before deployment, and a slow host is destroyed.
  - The instance is destroyed once the raw files are copied and their hashes checked.
- **Stop point:** after the three reused grids and the two controls. A held-out study is only proposed, not launched.
