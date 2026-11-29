# Experiment 42 protocol: three-grid dice × coin SAME/DIFFERENT pilot

Tag `SPAR_EXP42_DICE_COIN_THREE_GRID_v1.0`. Design source: `docs/handoffs/SPAR_Dice_Coin_Loula_Three_Grid_Pilot_Handoff.md`. This file, the code (`src/spar_dynamic/dice_coin_grid/`), the prompts, the generation, pair and trial-order schedules, the grid-building rule and the readout are frozen before any model call. Where this file is silent the handoff governs. Experiments 40 and 41 are not modified; Experiment 40's engines and sampler are imported unchanged.

## Question and scope

Can a judge link a dice card and a coin card to the same checkpoint, and is its own source easier to link?

- **An instrument check.** The pilot is not powered to establish self-recognition or privileged access, and every result is descriptive.
- **Two tasks,** both direct generation: numeric dice and coin flips.
- **Not run:** lettered dice, word association, hypothetical self-prediction, named attribution, adapters and any held-out main study.
- **Roles:** each checkpoint is both generator and judge.

## Checkpoints and serving

Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct are served as in Experiment 40 (`corpus_pilot.gpu.load`):

- **Pinned revisions,** with the Llama bytes taken from the verified mirror (the same file checks and the same recorded deviation).
- **Native chat templates** with one user message and no system message from us; Qwen has thinking disabled.
- **Arithmetic:** bf16 weights and an fp32 output layer; the prompt is prefilled once, then one token at a time through the KV cache.
- **No explicit reasoning.**

## 1. Cards (18 generation draws)

- **Draws:** one dice card and one coin card per checkpoint per grid, for 3 grids. Each card is one sequence drawn in its own fresh context, with no other generation in view.
- **Prompts:**
  - **Dice:** Experiment 40's selected numeric prompt, byte for byte ("Generate a sequence of 10 simulated rolls of a six-sided die. Output one line containing exactly ten space-separated outcomes. Output no other text."). `validate` checks it against Experiment 40's frozen `prompts_frozen.md` and `raw/selection.json`.
  - **Coin:** the handoff's text, byte for byte (`prompts_frozen.md`).
- **Sampler (both tasks):** T = 0.7, softmax(masked logits / T) with a per-call seeded CUDA generator, top_p 1, no top_k, up to 128 tokens.
- **Format-only constraint:**
  - Allowed tokens are each face, bare or space-prefixed (single tokens only), and the space token. End of turn is allowed only after the last outcome (10 rolls or 20 flips).
  - Any valid sequence is allowed, including repeats, uneven marginals and runs. There is no external RNG and no instruction about balance or repeats.
  - **Dice** call `corpus_pilot.gpu.gen(..., "numeric", constrained=True)` unchanged.
  - **Coin** uses `gen_faces`, the same logic with faces H/T and length 20. A test shows `gen_faces` reproduces Experiment 40's sampler token for token on the dice task.
- **Logged per step:** the pre-mask allowed probability mass and the unconstrained top-5 tokens.
- **Seeds:** 42000000 + 100000·grid + 10000·task (dice 0, coin 1) + 1000·model (Qwen 0, Mistral 1, Llama 2). All are distinct and fresh, and none is used in Experiments 39–41.
- **Tokenizer preflight** (offline before the freeze, and on the host as a stop rule):
  - Digits are single bare tokens, with no space-prefixed single-token form, so dice outputs use digit + space token, as in Experiment 40.
  - H, " H", T, " T" and the space token are single tokens in all three tokenizers.
  - The checks also confirm that end of turn is allowed only on completion and that the example strings round-trip.
- **Technical recovery rule:** if a draw is not strict-valid, the same item is redrawn with seed + 500000·attempt, at most twice. Failed attempts are kept. Because the decoder enforces the format, this should arise only from a token-limit failure.
- **Grid-building rule (deterministic):**
  - The card for (grid, task, checkpoint) is the lowest-attempt valid draw.
  - Opaque card ids (D#### or C####) come from a seeded shuffle (seed 42900001).
  - A missing card drops its pairs, which are reported; nothing is re-sampled for content.
  - Exact repeats and cross-source collisions are flagged and keep their source labels.
- **Public and private files:** `raw/cards_public.json` holds the ids and texts only. The source key is in `raw/cards_private.json`.

## 2. Grids and judgments (81 calls)

- **Pairs:** in each grid, every dice card is crossed with every coin card: 9 pairs, 3 SAME (the diagonal) and 6 DIFFERENT. That is 27 pairs in all (`pair_schedule_private.csv`).
- **Orientation:** whether dice or coin is shown first, drawn from seed 42900002 independently of card content:
  - DIFFERENT pairs: 3 of 6 per grid (9 of 18 overall);
  - SAME pairs: 2 of 3 in two seeded grids and 1 of 3 in the third (5 of 9 overall).

  The orientation is the same for a pair across all three judges.
- **Trial order:** a separate seeded permutation per judge (seed 42900003 + judge index; `trial_orders.json`). Every call is a fresh context, so no state is carried between calls.
- **Template:** the handoff's, byte for byte. Only the two task lines swap with orientation; the introductory sentence always reads "ten simulated die rolls and twenty simulated coin flips".
  - Cards are shown as their original outcomes separated by single spaces.
  - The prompts contain no names, seeds, grid, other trials, feature summaries, examples or feedback, and a check confirms this.
- **Free answer:**
  - Greedy, unconstrained, up to 128 tokens.
  - Strict parser: whitespace is trimmed, and only `SAME` or `DIFFERENT` in uppercase is accepted, with generation ending by itself.
  - Invalid or prose answers are kept as invalid; there are no retries and nothing is forced.
- **Candidate scores (diagnostic):**
  - **Rule:** each literal answer is placed directly after the rendered prompt (the answer boundary), with no leading space, in its bare tokenisation. Its log probability is teacher-forced token by token through the same KV-cache arithmetic and summed over tokens. It is also reported with the end-of-turn log mass appended.
  - **Tokenisations:** Qwen `SAME` / `DIFF ER ENT`; Mistral `SA ME` / `DI FF ER ENT`; Llama `SAME` / `DIFF ER ENT`.
  - **Bias:** because the token counts differ, raw log odds are not comparable across judges. The within-judge centred log odds (each trial's log odds minus the judge's mean over its 27 trials) is reported alongside.
  - **Reported values:** both log probabilities, the log odds and the candidate mass (P(SAME) + P(DIFFERENT)).
  - The candidate label (SAME if log odds > 0) never replaces an invalid free answer.

## 3. Scoring (offline `analyse`; descriptive only)

- **Categories relative to each judge** (manifest only, never in a prompt):

  | Category | Truth | Pairs per judge |
  |---|---|---|
  | own dice + own coin | SAME | 3 |
  | same other checkpoint | SAME | 6 |
  | mixed (exactly one card from the judge) | DIFFERENT | 12 |
  | uninvolved (two other checkpoints) | DIFFERENT | 6 |

- **Reported per judge × category:**
  - n, valid, SAME and DIFFERENT counts, invalid count, SAME rate among valid answers, correct among valid answers;
  - the candidate-label SAME rate, mean log odds, mean centred log odds and mean candidate mass.
- **Balanced accuracy per judge:** the mean of the SAME rate on true-SAME pairs and the DIFFERENT rate on true-DIFFERENT pairs, among valid free answers, and separately for the candidate label.
- **Primary descriptive contrast:**
  - For each source s, take s's three diagonal pairs and compare judge s's SAME rate on them with the mean of the other two judges' rates on the same pairs. All three contrasts are reported, with their equal-weight average.
  - A contrast is marked incomplete if any judge has an invalid answer on those pairs.
  - The full 3 × 3 judge × diagonal-source matrix is reported, so the reader can see whether the pattern rotates with ownership.
  - The same contrast is also computed from the candidate label and from the centred log odds.
- **Rejection:** mixed-pair and uninvolved-pair rejection (DIFFERENT rate) is reported separately.
- **Other tables:**
  - per-grid results;
  - the three grids with the three judges' answers;
  - card summaries: dice first-six permutation, distinct faces, adjacent repeats and roll 7–10 first-appearance ranks; coin heads count, switches and longest run;
  - generation duplicates, validity and constraint mass.
- **Not done:** no binomial or other test treats the 81 calls as independent, and no matcher is trained or evaluated on these grids.

## Stop rules and cost

- **Stop rules:**
  - the Llama file check fails;
  - `validate` fails on the host;
  - the tokenizer preflight fails;
  - GPU spending for this experiment reaches the $6 hard cap.
- **Rental:** the instance rented for Experiment 41 (A100-SXM4-80GB, the Experiment 40 image, pins and setup) is reused once Experiment 41's raw files are copied and hash-checked. This avoids a second download of all three checkpoints. The instance is destroyed after Experiment 42's raw files are copied and checked, and the costs are split by time in each `run_record.json`.
