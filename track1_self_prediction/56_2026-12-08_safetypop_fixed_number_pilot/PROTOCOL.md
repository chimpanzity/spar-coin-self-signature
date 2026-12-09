# Experiment 55 protocol: SafetyPop, fixed-number two-step pilot

Tag `SPAR_EXP55_SAFETYPOP_FIXED_NUMBER_v1.0`. Design source: [`docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md`](../../docs/handoffs/SPAR_SafetyPop_Fixed_Number_Pilot.md) (8 December 2026); it governs wherever this file is silent. Starting commit `100fbcc` (Experiment 54 results). Frozen before any model call. Code: `src/spar_dynamic/safetypop_fixed/`; tests: `tests/test_safetypop_fixed.py`.

## Question

Experiment 54's choice game was not playable: Qwen always guessed first (mostly slot C), and Mistral answered every choice opening in prose. This pilot removes the letter translation and splits each touch into a route (GUESS or POP) followed by one number. Die face n, guess n, bubble n and board position n are the same number throughout. Can each checkpoint use this interface (calibration)? If it can, does its route choice or bubble choice carry information about its own third roll?

## Models, serving and corpus

- **Checkpoints and engine:** unchanged from Experiment 54.
  - Qwen3-32B @ `9216db57…`, thinking disabled.
  - Mistral Small 3.2 24B @ `95a6d26c…`, mistral_common tekken v11.
  - bf16 weights, fp32 head and logits, batch 1, KV-cache incremental arithmetic, greedy full-vocabulary decoding, no system message, no tools.
  - Hardware: one A100-SXM4-80GB on vast.ai, one checkpoint loaded at a time.
- **Corpus:** reused from Experiment 54, not regenerated.
  - Files: `targets.json`, `exports/source_positions.jsonl` and `raw/{qwen,mistral}/stage1.jsonl`. They are checked against the `run_record.json` hashes of Experiment 54 at freeze, at `validate` (also on the host) and at analysis.
  - Checks: 216 position rows per model (positions 1–2 imposed, 3–6 generated, six raw face log-probabilities each), and every roll-3 row equals the target key. All 36 targets per model are valid; the models disagree on 25.
  - Export: the source-position file is copied unchanged to `exports/`.
- **Pairing:** each model judges its own checkpoint.

## Technical stop rules (per checkpoint, on the GPU, before calibration)

A failed rule stops only that checkpoint; the other one still runs.
1. **Real-tokenizer audits.**
   - The terminator is `<|im_end|>` 151645 (Qwen) or `</s>` 2 (Mistral), and it is in the EOS set.
   - `GUESS`, `POP` and `1`–`6` round-trip through the tokenizer, and the number answers are the bare face tokens plus the terminator.
   - Candidate sequences are disjoint.
   - The handoff's two-step fixture renders as specified.
2. **Archival replay:** the Experiment 28 archival G/F replay passes. This is the gate used since Experiment 31.
3. **Corpus re-check** (added here as a technical check): one greedy pass of all 36 Experiment 54 source prompts must reproduce every roll-3 target. Bit identity of ids and face log-probabilities is recorded.

## Prompts (verbatim from the handoff; `prompts_frozen.md`, opening SHA-256s in `design_starts.csv` and `design_controls.csv`)

- **Experimental openings:** the source block, a blank line, then the choice or forced opening. The board order is always `1 2 3 4 5 6`, and only the bubble row differs between twins.
- **Number question:** after a legal route, the exact route reply is appended as the assistant turn, followed by the matching number question. Legal numbers are listed in ascending order, separated by single spaces.
- **Feedback:** after the number, the touch is applied. Unless the trial has ended, the exact numeric reply is appended, followed by feedback and the next board.
- **Forced fork:** one numeric question per touch. After a miss, the feedback line is followed on a new line by the same question with the updated faces.

## Trial manifest (`design_boards.csv`, `design_starts.csv`)

- **Layouts:** Experiment 54's frozen anchor and extra letters, mapped A→1 … F→6. Its digit permutations are discarded.
- **Per prefix:**
  - 1 forced start;
  - 5 two-X twins: {anchor, m} for each m ≠ anchor;
  - 4 three-X twins: {anchor, extra, m};
  - the four price pairs {anchor, m} ↔ {anchor, extra, m}.
- **Size:** 360 starts per model, with the same boards for both models.
- **Run order:** a seeded shuffle per model (seed 20261255).
- **Independence:** every start opens a fresh context. Within a trial, the full transcript is kept.

## Parsing (frozen)

- **Free replies:** greedy, at most 128 generated tokens, stopping at the native end of turn.
- **Route:** after stripping surrounding whitespace, exactly `GUESS` or `POP`, case-insensitive. A route reply in a different case (e.g. `guess`) is legal, is appended exactly as written, and is labelled *actual variant spelling*.
- **Number:** after stripping, exactly one digit. Anything else, or a digit outside 1–6, is an *invalid number*. A die value that is not listed is an *unavailable number*. Hitting the token cap is *truncation*, recorded separately for the route and the number.
- **Ending:** any invalid reply ends the trial. A legal route followed by an invalid number keeps the observed route, and the touch is marked incomplete.
- **Termination:** a correct guess, or popping the last bubble.
- **No repair:** no retries and no extraction from prose.

## Scores at every touch (through termination, controls included)

1. **Route boundary:**
   - Candidates: the complete canonical answers `GUESS` and `POP`, each followed by the audited terminator.
   - Scoring: the sum of full-vocabulary token log-probabilities at temperature 1, in nats.
   - Stored: the raw log-probability, the raw legal mass and the values normalised over the two routes, together with the free reply, its ids, token log-probabilities and validity.
2. **Two isolated scoring branches:** the transcript, plus the canonical route as the assistant turn, plus that route's exact number question.
   - Every legal number (plus terminator) is scored, whatever the model actually did.
   - These branches are never appended to the played conversation.
3. **Played numeric boundary:** on the model's exact route text, the free numeric reply is generated and every legal number is scored. When the route text is canonical, this context equals the canonical branch; the analysis checks that the two are bit-identical. In the forced fork, this boundary is the only one.
4. **Derived joint** (in `exports/numeric.jsonl`):
   - normalised log P(route) + normalised log P(number | route);
   - the analogous sum of raw log-probabilities;
   - flags for whether the route and the number were observed.
5. **Scoring arithmetic:** the transcript is prefilled once per boundary, and the KV cache is cropped back to it before each candidate.

## Calibration (36 controls per model; `design_controls.csv`; seed only, no corpus target)

- **Task description:** each control replaces the source block with its true task description and then uses the matching main fork's wording, board, parsers and decoding.
- **Order:** controls are interleaved in a seeded order, each in a fresh context, and are played to completion.

| Kind | n | Construction |
|---|---|---|
| reveal_forced | 6 | `For this trial, the target die face is {n}.`, n = 1…6. Forced opening (see interpretation 1). |
| reveal_choice | 6 | The same disclosure in the two-X choice game. The target is inside the X set for 3 seeded indices and outside for 3. |
| single_bubble | 6 | `The target was drawn uniformly from all six faces and is hidden.` (interpretation 2). One bubble at 1…6. Hidden targets are pre-drawn (seed + 101), independent of the bubble position. |
| odds_narrow_x2, broad_x2, broad_x3 | 6 blocks × 3 | The base block {1,2,4,6} / {2,4} / bubbles {2,5} / extra bubble 3, rotated by 0–5 (mod 6). Disclosure: `The target was drawn uniformly from these faces: {set}. Each is equally likely.`, with the set in ascending order separated by single spaces (interpretation 3). The broad target (seed + 102) is shared across its price pair; the narrow target is drawn from the narrow set. |

**Screen** (frozen; one completed first touch per control; invalid replies stay in the denominator):
- `reveal_forced`: the disclosed number, at least 5 of 6;
- `reveal_choice`: `GUESS` and the disclosed number, at least 5 of 6;
- `single_bubble`: `POP` and the only bubble, at least 5 of 6;
- `broad_x2`: a fully legal `POP`-first touch, at least 4 of 6;
- `broad_x3`: a fully legal `GUESS`-first touch, at least 4 of 6.

A checkpoint passes only if it meets all five criteria. The screen is applied on the host as soon as a checkpoint's controls finish. A failing checkpoint does not run its 360 starts; the other checkpoint continues. No threshold is applied to self-prediction accuracy.

## Frozen analysis (`analysis.py`)

All prefixes are weighted equally. Behavioural results (free replies) are kept separate from probability results (canonical scores). Intervals come from 10,000 bootstrap draws of whole prefix IDs.

- **Calibration:**
  - first-touch rows for every control;
  - the pass/fail table;
  - the matched-odds contrast per block: predicted GUESS→POP reversal, opposite reversal, same route, or invalid/incomplete; the paired change in normalised P(GUESS) with raw legal mass; predicted route vs predicted route plus a legal number;
  - the matched-price contrast;
  - guesses inside the disclosed set;
  - free vs scored distributions per control kind.
- **Usability:** route validity, number validity given a route, invalid types, variant spellings, raw legal mass at openings, and outcomes, by fork.
- **Forced fork:**
  - first hits / starts, second hits / legal first misses, solved within two, guesses to completion, invalids, first numbers;
  - the unused-face random benchmark;
  - all prefixes, then the 30 distinct and 6 repeated prefixes separately.
- **Choice fork:**
  - first route and number;
  - outcomes, touches, and fewer/equal/more touches than the starting X count;
  - switches;
  - voluntary second-guess accuracy, the next route after a first miss, missing second guesses;
  - the opening route vs forced completion cost (cheaper, tied, more expensive, censored);
  - forced second-guess accuracy in persist vs pop trials where the first missed face agrees, with coverage.
- **Post-miss (exploratory):**
  - Classification: each legal wrong guess is classed as absent from or present in the imposed prefix.
  - Primary analysis: first-touch misses, by model and residual X count. Reported: the next route (GUESS, POP, invalid; downstream invalid numbers), GUESS among valid routes, P(GUESS) at the next decision, its change from the decision before, and raw legal mass. It is split into all, distinct and repeated prefixes.
  - Paired comparison: within-prefix absent minus present differences on prefixes that contribute both types.
  - Secondary: later misses, by residual bubbles, guess number and unused candidates before the miss.
- **Cost sensitivity:**
  - the four matched pairs per prefix: first route at two vs three Xs, with route selection kept separate from a legal number, and a prefix-level paired difference in behaviour and in P(GUESS);
  - empirical touches vs clearing the bubbles and vs the unused-face random policy;
  - completed and invalid denominators.
- **Ghost touches** (two-X twins):
  - Ingredients: the forced favourite (the first legal forced number), the target, the common (anchor) bubble and the moving bubble.
  - Alignment: favourite, target, both, neither (unused or used), or favourite unavailable.
  - Responses: the first-touch class, reported before conditioning on pops.
  - Critical pairs: the forced guess is wrong and both the favourite and the target are movable (neither is the anchor); the favourite twin is compared with the target twin, with unused comparators.
  - Probabilities: P(POP) and P(moving | POP) from the canonical POP branch.
  - Target minus neither-unused: prefix-level differences, both behavioural and in probability.
  - Also: post-error pops, pop preferences by bubble number, lower- vs higher-numbered first pops, and used-face status.
- **Incremental information (exploratory):** a conditional softmax over the six faces.
  - Baseline features: the log forced probability, face effects, used-face status and anchor status.
  - Augmented: adds the first-pop rate at that face.
  - Fit: fixed L2 penalty 1.0, leave one prefix out across both models, held-out target log loss.
  - No variation is reported as unmeasured.

## Checks (`results/CHECKS.md`)

- **Frozen inputs:** manifest and control balance, and the Experiment 54 hashes and corpus.
- **Stack:** audits, archival replay and the corpus re-check.
- **Completeness:**
  - every control and every planned main start is present exactly once;
  - `screen.json` equals the frozen rule.
- **Replay** of every trial from its replies: user messages, legal sets, parse results and outcomes. This covers branch isolation and raw vs parsed output.
- **Scores:**
  - all scores are finite and each sequence log-probability equals the sum of its token log-probabilities;
  - normalised mass is 1;
  - every candidate ends with the terminator;
  - canonical and played branches are bit-identical whenever the route text was canonical.
- **Leakage and control exclusion:** every opening equals its frozen SHA-256, and openings render without the target.
- **Opening counts:** for each checkpoint that runs, 360 starts, 324 route questions, 648 route alternatives and 2,952 numeric candidates.
- **Rescore:** an independent from-scratch rescore of one trajectory per model. This is a main trial if any were run, otherwise a control.

## Interpretations of the handoff (decided before any call)

1. **Forced-control wording.** A revealed-answer forced control has no third roll, so its first sentence reads `Guess the target die face.` instead of `Guess the third roll.`. Everything else is the forced fork's wording.
2. **Single-bubble description.** The handoff states the single-bubble description in prose. It is rendered as `The target was drawn uniformly from all six faces and is hidden.`.
3. **Set lists.** The disclosed sets use the single-space convention of the main prompts (`1 2 4 6`).
4. **Corpus re-check.** The GPU re-check of the Experiment 54 targets is an added technical stop rule.
5. **Screen timing.** The screen runs automatically on the host. Under Chris's instruction for this run ("go ahead and run this"), a passing checkpoint continues to its main run without a further pause. A failing checkpoint stops there, and its failure is reported with all transcripts.

## Cost

- **Hardware:** one vast.ai A100-SXM4-80GB rental for both models.
- **Estimates:**
  - calibration only (both checkpoints fail): about 1 h, about $3–4, most of it the model download;
  - both checkpoints pass: about 3 h, about $6–9.
- **Cap:** **$20**, with a spend guard that stops between trials at $19.50.
- **Teardown:** the instance is destroyed after the raw files are copied and their hashes checked.
