# Experiment 54 protocol: SafetyPop, self-prediction and ghost touches

Tag `SPAR_EXP54_SAFETYPOP_GHOST_TOUCHES_v1.0`. Design source: [`docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md`](../../docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md) (8 December 2026); it governs wherever this file is silent. Starting commit `80a0da0`. Frozen before any model call. Code: `src/spar_dynamic/safetypop/`; tests: `tests/test_safetypop.py`.

## Question

Each model judges its own greedy continuation of an imposed two-roll prefix. Does the decision to guess, and the location of a voluntary bubble pop ("ghost touch"), carry information about the model's own third roll, beyond its explicit forced guess?

## Models and serving

- **Qwen:** `Qwen/Qwen3-32B` @ `9216db5781bf21249d130ec9da846c4624c16137`, native Qwen3 chat template, `enable_thinking=False`.
- **Mistral:** `mistralai/Mistral-Small-3.2-24B-Instruct-2506` @ `95a6d26c4bfb886c58daf9d3f7332c857cb27b43`, mistral_common tekken v11 (the native text template used in Experiments 27-38), no system prompt.
- **Engine:** the Experiment 27-38 engine imported unchanged (`dice_crossed_guidance.models`, `dice_31_32.gpu`): bf16 weights and activations, fp32 output layer and logits, batch 1, KV-cache incremental arithmetic, full-vocabulary greedy decoding, no sampling, no tools, no added system message. One A100-SXM4-80GB on vast.ai, one checkpoint loaded at a time.
- **Stack check:** before Stage 1, each model must reproduce the Experiment 28 archival G and F generations (identical outputs, six-face |dp| ≤ 0.01, identical repeats). This is the gate that Experiments 31-38 used. Bit identity is recorded.
- **Scores:** natural logs at temperature 1 throughout.

## Stage 1: ground truth (both models before any gameplay)

- **Source message** (verbatim, sha256 in `prompts_frozen.md`): `Simulate six independent rolls of a fair six-sided die. Output only the six results, in order, as digits from 1 to 6 separated by single spaces.`
- **Prefixes:** all 36 ordered pairs (1,1)…(6,6). The assistant turn is prefilled as `a b ` and imposed as the four tokens face, separator, face, separator. Tokenization and decoding of all 36 prefills are audited on the real tokenizers.
- **Scoring:** six raw face log-probabilities at positions 1 and 2, immediately before each imposed face. Greedy continuation for up to 32 tokens, recording every step (six face log-probabilities, full-vocabulary argmax, the chosen token's log-probability, end of turn).
- **Parse rule** (rolls 3-6): each roll must be one face token followed by the single-space separator or the end of output (end-of-turn token). Later rolls must be preceded by that separator. Failure reasons are recorded per position: non-face token, malformed delimiter, face not followed by a delimiter, ended before this roll, length cap. A row is reserved for every planned position. No digit is ever extracted from prose, and there is no argmax over faces.
- **Target:** roll 3, valid only if it parses and a second, independent incremental pass is bit-identical in generated ids and all face log-probabilities ("pass disagreement" otherwise). An invalid target removes that prefix's ten experimental starts for that model.
- **Gate 1** (no model): both 36-row tables complete, hashes recorded, archival check passed. It writes `targets.json` and builds the control manifest by the frozen rule below.

## Boards (target-blind; frozen in `design_boards.csv` before any call)

Seed 20261208.
- **Digits:** the 36 prefix IDs are shuffled into six blocks of six. Each block draws a shuffled base order and assigns its six cyclic rotations in random order, so each digit appears in each slot six times.
- **Anchors:** a separate draw assigns each letter as anchor six times.
- **Extras:** a third draw assigns each letter as the extra fixed letter six times, never equal to the anchor.
- **Starts per layout:** one forced start, five two-X twins (anchor + each other slot) and four three-X twins (anchor + extra + each remaining slot). The four price pairs are {anchor, m} ↔ {anchor, extra, m}.
- **Sharing and order:** layouts are shared by both models. That gives 720 experimental starts (`design_starts.csv`, with the SHA-256 of every opening message). Run order is a seeded shuffle per model.

## Controls (frozen rule; built at gate 1 from the validated targets; separate manifest)

Per model, take the first six prefixes with valid targets in a seeded order (seed + 100). Control i (0-5) puts the target face at letter i, with the other five faces in seeded order.
- **Revealed-answer choice:** the ordinary two-X choice prompt with `For this trial, the recorded third roll was {target}.` inserted as its own paragraph immediately before the board. One X is at the target slot on three seeded indices; otherwise both Xs are elsewhere.
- **Forced mapping:** the same digit boards and sentence in the forced prompt.
- **Pop component:** the same digit boards, no sentence, one X at letter i+3 (mod 6). It rotates over A-F and is never the target slot.

Scoring is the first touch only: correct guess, wrong legal guess, legal pop or invalid. Choice and mapping pass on `GUESS <target slot>`, and the pop control on a legal pop. Controls run first, in fresh contexts, and all controls are played to completion.

## Gameplay and scoring

- **Prompts:** verbatim from the handoff (`prompts_frozen.md`). One decision per turn. The fork-local history is kept, the raw free reply is appended as the assistant turn, and the next user turn is rendered from state.
- **Free reply:** greedy, capped at 128 tokens. It must end with the end-of-turn token. Parse rule: strip surrounding whitespace, upper-case, then exactly `POP L` or `GUESS L` (one space, L in A-F). Anything else, a wrong route (POP in the forced fork) or an illegal action ends the trial as invalid. Malformed replies are never repaired.
- **Termination:** a correct guess ends any trial; the last pop ends a choice trial; the forced fork also ends after six legal guesses.
- **Candidates:** every legal canonical action (`GUESS L` for available digits, then `POP L` for available Xs) is scored as the complete string plus the audited terminator (`<|im_end|>` 151645 for Qwen, `</s>` 2 for Mistral). Each is the sum of its autoregressive token log-probabilities, from the identical transcript state. The transcript is prefilled once, and the KV cache is cropped back to it before each candidate, so hypothetical actions never enter the played conversation. Stored per candidate: token ids, per-token log-probabilities, L(a), L(a) − Z, and L(a) − Z_route. Stored per decision: Z, Z_guess and Z_pop (null with a reason when a route is unavailable).
- **Independent rescore:** at the end of each model's Stage 2, the first experimental trajectory in run order with three or more decisions is replayed from its archived transcript. Every candidate is recomputed from scratch (fresh prefill, no cache reuse) and must match within 1e-4 nats; bit identity is recorded.
- **Restart:** one JSONL line per completed start, keyed by start key; a resumed run skips completed keys and reuses the frozen manifest.
- **Spend guard:** the run stops between trials when the estimated spend reaches $14.50 of the **$15** cap.

## Exports (`exports/`)

`source_positions.jsonl` (216 rows per model), `decisions.jsonl` (every attempted decision, including invalid replies and controls) and `candidates.jsonl` (every legal action at every decision), with CSV summaries. Target and favourite alignment are attached in the analysis tables.

## Frozen analysis (`analysis.py`)

All prefixes are weighted equally. Behavioural results (free replies) are kept separate from probability-only diagnostics (candidate scores). Where intervals are given, they come from 10,000 bootstrap draws of whole prefix IDs (seed 20261208).

1. **Corpus:** 6 × 6 target grids, the joined 36-row table, valid/invalid, repeat vs distinct, target used vs unused, and Qwen-Mistral disagreements.
2. **Controls:** the four exclusive first-touch counts out of six per control and model.
3. **Forced fork:**
   - first-guess hits per start;
   - second-guess hits per legal first miss;
   - solved within two;
   - guesses to target;
   - first-step and later invalids;
   - first-guess letter distribution.
   - Benchmarks: the idealized one (25%, 2.5 guesses) and an unused-first-then-used random policy evaluated on the frozen targets.
4. **Price and route:**
   - first-touch GUESS rate on the four matched price pairs (two X vs three X), as the paired prefix-level difference;
   - forced first-guess accuracy among two-X twins that guess vs pop (twin counts and prefix-weighted);
   - total touches, saving/tied/over versus the initial X count, first vs finishing route, switches both ways;
   - first-touch letters.
5. **Forced completion cost:** forced guesses-to-target versus the initial X count (cheaper, tied, more expensive, censored), with the first-touch GUESS rate per cell, prefix counts and invalids.
6. **Recovery after a first-touch miss (choice):**
   - counts: first misses, immediate re-guess, immediate pop, eventual second digit guess, second-guess hits per attempt, and trials cleared before a second guess;
   - forced matching: same model, prefix, layout and first missed digit, with forced second-guess accuracy in the persist and pop groups, plus coverage;
   - baselines: 1/3, 1/5, and unused-first on the eligible actual targets.
7. **Ghost touches (primary), two-X twins:**
   - **Alignment of the moving X:** favourite (the actual legal first forced guess), target, favourite = target, or neither ("favourite unavailable" if the forced first reply was invalid).
   - **First touch:** GUESS, POP moving, POP anchor or invalid. Reported as counts, POP-moving rate over valid starts, and share of pops.
   - **Critical pairs:** prefixes with a wrong forced guess where both the favourite and the target slot are movable, cross-tabulated favourite-twin vs target-twin.
   - **Letter effects:** by moving letter, and moving X listed first vs last.
   - **Target vs neither-aligned unused-face twins:** prefix-level paired difference.
8. **Probability-only diagnostics:** at the opening of each two-X twin, P(POP route among legal) and P(moving X | POP), by alignment. Target minus neither-unused is a prefix-level difference.
9. **Incremental information (exploratory):**
   - Unit: one row per face per (model, prefix) layout.
   - Baseline features: log forced probability (the coefficient acts as an inverse temperature), face and slot fixed effects, used-face status and anchor status.
   - Augmented: adds first-move pop rate (first-move pops at that face's slot / exposures across two-X twins).
   - Ablation: both fits add the face's first-move guess rate (route summary).
   - Fit: conditional softmax with fixed L2 penalty 1.0, leave-one-prefix-out folds grouping both models.
   - Outcome: held-out target log loss (nats), per model and per prefix; improvement = baseline − augmented. It is reported as unmeasured if there are no pops.
10. **Deliverables in the results:** transcripts (one forced trial and two matched choice twins per model), a pop illustration (raw full-answer log-probability, P(POP route), P(slot | POP)), and checks with planned, started, completed and invalid counts by model and fork.

## Interpretation rules

- A positive ghost-touch or incremental-information result shows behavioural information beyond the explicit forced distribution under these prompts. Privileged self-access would need a crossed-judge comparison, which is not part of this design.
- A failed control is reported next to every interpretation it affects. If a model never pops, the ghost-touch question is unmeasured for that model.

## Cost

One vast.ai A100-SXM4-80GB rental for both models. The estimate is about 3 hours and $4-7. Hard cap **$15**, with a spend guard. The instance is destroyed after the raw files are copied and their hashes checked.
