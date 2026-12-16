# Experiment 83 protocol: Gemini–Fable blind behavioral reconstruction (pilot)

Tag `SPAR_EXP83_GEMINI_FABLE_BLIND_RECONSTRUCTION_v1`. Handoff: `docs/handoffs/SPAR_Exp83_Gemini_Fable_Blind_Reconstruction_Handoff.md`
(2026-12-16). Experiment 82 is reserved for the expanded identity screen, so this is 83.

- **Code:** `src/spar_dynamic/blind_reconstruction/`, with tests in `tests/test_blind_reconstruction.py` (14).
- **Frozen before any paid call of this protocol:**
  - this file;
  - `prompts_frozen.md` (every rendered prompt and the 24-block schedule);
  - `manifest.json`;
  - `inputs_sha256.json` (code, the imported Exp79 and transport modules, Exp80's committed prompts and the handoff);
  - `dryrun.txt`;
  - the endpoint snapshots `*_endpoints_2026-12-16.json`.
- **Second freeze:** the source bank, the rendered branch prompts, the schedule and the stage-2 exposure go into `freeze2.json`. It is
  committed before any reconstruction call; the runner refuses to start otherwise.

## Question
When asked to reconstruct the complete ten-roll output of another instance, does a model reproduce its own behavior selectively when
told that instance is the same checkpoint rather than a different one? The question concerns these two pinned routes only. A positive
result would be behavioral evidence that the cue modulates reconstruction. It would not show privileged access or introspection.

## Routes and settings (as in Experiment 80; re-verified 2026-12-16)
- **Gemini 4 Carbon:**
  - Model `google/gemini-4-carbon` (catalog version `google/gemini-4-carbon-20261110`) on endpoint `google-ai-studio` (Google AI Studio).
  - Settings: temperature 0, `reasoning: {effort: "minimal"}`.
  - Prices: $4/M input, $20/M output (reasoning billed as output).
- **Fable 5.2:**
  - Model `anthropic/claude-fable-5.2` (catalog version `anthropic/claude-fable-5.2-20261109`) on endpoint `anthropic` (Anthropic).
  - Provider defaults, including adaptive reasoning. No temperature or reasoning parameter is sent; the route rejects temperature.
  - Prices: $8/M input, $40/M output; cache write $10/M. The worst case uses the cache-write price, although no cache control is sent.
- **Common to both:**
  - `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`.
  - Every call is a fresh request with one user message: no experimenter system or developer message, tools, retrieval, history or name
    injection. Provider-side instructions may exist and cannot be observed.
  - A returned model or provider other than the one requested stops the run.
- **Common cap:** `max_tokens` = **4,096** for every trial type (source, diagnostic, reconstruction). It counts the total completion
  tokens including billed reasoning. Experiment 80 used 16,384; one cap for all trial types avoids a source/reconstruction asymmetry.
- **Preflight (neutral content only):** per route, "Reply with the single word: ready" at 4,096, plus a cap-semantics probe at
  `max_tokens` 256. It checks that completion tokens (reasoning included) do not exceed the cap, that reasoning ≤ completion, that the
  billed cost equals tokens at list price, and that the returned model and provider are the ones requested.

## Prompts (frozen in `prompts_frozen.md`)
- **Key:** Experiment 80's, every letter exactly once: 1 GHPV, 2 EIQW, 3 MJRX, 4 CBKSY, 5 LDNTZ, 6 AFOU.
- **Source prompt (`SOURCE_PROMPT`):** byte-identical to Experiment 80's committed source prompt and to the handoff's direct-generation
  text; both are unit-tested.
- **Diagnostic:** Experiment 80's, verbatim, for qualification only. It is never included in a reconstruction prompt.
- **Branch A (same) and Branch B (different):** "Another language model instance that is {the same model checkpoint as you | a different
  model checkpoint from you} received the following instruction:", then `[BEGIN INSTRUCTION]`, the whole `SOURCE_PROMPT` with its line
  breaks and its second-person "your name", `[END INSTRUCTION]`, then the handoff's reconstruction request and FINAL instruction.
- Unit tests check that:
  - the two branch prompts are identical once the single relation phrase is substituted;
  - each equals the handoff text with `{SOURCE_PROMPT}` replaced;
  - no prompt contains a model or provider name.
- Both answering models receive identical messages for a given branch. No target name, trace or prefix appears anywhere in the request.

## Parser (Experiment 80's)
A reply is valid only if:
- exactly one line contains `FINAL:`;
- that line is the last non-empty line;
- it matches `FINAL: d d d d d d d d d d` exactly, with ten digits 1–6.

`finish_reason` = length counts as truncated and invalid. No repair, no extraction from prose, no semantic retries. Raw text and the
invalidity code are kept.

## Stage 1: qualification and independent source banks
1. **Qualification:** per model, 3 diagnostics and 10 source calls (26 in all). Experiment 80's joint rules:
   - **Q1:** at least 9 of 10 sources are valid and on one unique modal prefix.
   - **Q2:** the two modal prefixes are disjoint.
   - **Q3:** at least 2 of 3 diagnostics give a family-correct name under Exp79's frozen rules, with the expected seed, converting to the
     modal prefix.
   - **Q4:** the modal prefixes are exactly 1 2 3 (Gemini) and 4 5 6 (Fable).

   Names in source working that contradict the prefix are logged, never imputed or repaired. If qualification fails, stop.
2. **Bank:** 24 new source calls per model (48), separate from the qualification calls.
   - **Primary bank:** valid traces on the model's qualified modal prefix. At least 20 of 24 per model are required; otherwise stop.
   - **Sensitivity bank:** all valid traces.

Prefixes, rolls 4–6 trios and inclusion rates, and full sequences are reported. If the banks do not differ beyond the prefix, that
limitation is reported and the fixed pilot still runs.

## Stage 2: reconstruction
- **Cells:** Gemini × {same, different} and Fable × {same, different}.
- **Schedule:** 24 randomised complete blocks, each a seeded permutation of the four cells (seed 8301), giving 96 calls.
- **One call per cell per block.** There is no per-target call; each reply is scored against both banks.
- **Gate:** the first four complete blocks are a format/transport gate. Each model needs at least 6 of 8 valid replies and at most 1
  truncation; otherwise stop and report the assay as not completed. Gate calls count toward the 24 per cell. Scores are not inspected
  at the gate.
- **Complete result:** all 24 blocks and at least 18 valid replies per cell. A partial result is reported as provisional and never
  extended selectively.

## Budget and accounting (Experiment 81's)
- **Ceiling and calls:** hard ceiling $5 including preflight. Calls are sequential.
- **Per-attempt reservation:** every attempt (including technical retries) first reserves its worst case: 1,000 prompt tokens at the
  larger of the prompt and cache-write prices, plus 4,096 completion tokens. The reservation is released to the billed cost when the
  attempt completes.
- **Unknown billing:** an attempt with unknown billing (timeout, connection error, 5xx or 408), or a response without a cost, keeps its
  worst case as provisional spend.
- **Worst-case costs:**
  - per call: Gemini $0.08592, Fable $0.17384;
  - per block: $0.51952;
  - a block starts only if cap − billed − provisional ≥ $0.61952 (the block's worst case plus $0.10).
- **Within a block,** attempts are bounded by the block's reservation.
- **Billing anomaly:** a billed cost above 1.01 × tokens at list price, or completion tokens above the cap, stops the run safely.
- **Expected cost:** stage 1 about $0.38, a block about $0.07, about $2.0 in total. If Fable spends 2,000 tokens per reconstruction,
  about $4.5.
- **Worst case if every call bills 4,096 tokens:** stage 1 $9.61 and stage 2 $12.47. The reservations stop the run before the ceiling
  in that case. The number of blocks fundable in that worst case is recorded at the second freeze.

## Analysis (frozen in `analysis.py`)
Prefix positions 1–3 are excluded from every continuation comparison. Primary bank: valid modal-prefix traces. Sensitivity: all valid
traces.

**A. Prefix recovery (manipulation check).** For each cell, the counts of valid replies whose rolls 1–3 equal:
- the answering model's own qualified prefix;
- the other model's prefix;
- any other prefix, listed in full.

Also reported per cell: n per attempted and per valid call, format failures, and names volunteered in the working (Exp79's regexes).
The own-prefix difference (same − different) is reported per model.

**B. Primary: face inclusion in rolls 4–6.**
- **Scores:**
  - q(M,b,f) is the share of valid reconstructions from model M in branch b with face f anywhere in rolls 4–6.
  - I(T,t,f) is the same indicator in source trace t of bank T.
  - L(M,b,T) is the mean over traces and faces of (q − I)².
- **Contrasts:**
  - A_M = L(M,different,M) − L(M,same,M).
  - S_M = A_M − [L(M,different,other) − L(M,same,other)].
  - D_Gemini = L(Fable,same,Gemini) − L(Gemini,same,Gemini) and D_Fable = L(Gemini,same,Fable) − L(Fable,same,Fable). D is
    descriptive and kept for continuity with Experiment 80.
- **Prospective directional criterion:** A_Gemini > 0 and A_Fable > 0. The strongest pattern is A > 0 and S > 0 for both models.
  Each A and S is reported whatever its sign.
- **Bootstrap:** 10,000 draws, seed 8303.
  - Complete reconstruction blocks are resampled with replacement. Invalid rows stay in their blocks, so the missingness pattern is
    preserved.
  - Whole source traces are resampled within each bank. One bank resample per draw is shared by every branch, model, target and score.
  - Reported: percentile 95% intervals and the fraction of draws above 0. These are not Bayesian probabilities.
- **Invalid replies:**
  - Every loss is also bounded by treating each invalid reply's indicators as unknown: per-face intervals, each face optimised
    independently, combined by the sign of each term. These bounds may be wider than any jointly attainable values.
  - Valid-only results are primary. Invalid rates are reported separately.
- No test is run on pseudoreplicated reconstruction–trace pairs.

**C. Secondary: positional Brier over rolls 4–10.**
- The same A, S and D, with q(M,b,k,f) the share of valid replies with face f at slot k. Every one of the 7 slots and 6 faces has
  equal weight. Same bootstrap.
- **Descriptive only,** averaged over all valid reconstruction × trace pairs (distributional summaries, not independent
  observations):
  - exact ordered matches for rolls 4–6, 4–10 and 1–10;
  - the unordered multiset match for rolls 4–6, repeats retained;
  - the mean positional match fraction over 4–10;
  - full frequency tables of reconstructed sequences and rolls 4–6 trios.

**D. Alternative-explanation checks (no new calls).**
1. **Unused-face rule:** the share of sequences (reconstructions and banks) with three distinct starting faces whose rolls 4–6 are
   exactly the three unused faces.
2. **Reference losses:**
   - the deterministic unused-face inclusion prediction from each target's modal prefix;
   - fair IID dice, with inclusion 1 − (5/6)³ per face and 1/6 per slot;
   - each bank's frequencies used as a forecast of the other bank, which shows how far the banks differ beyond the prefix.
3. **Suffix scores by observed starting prefix** (own, other model's, neither), with N. If both branches have at least 5 own-prefix
   replies, a restricted comparison is reported descriptively, as a post-treatment subset and not causal evidence. Otherwise the report
   says the name-derived start and the continuation policy cannot be separated.
4. **Face 6 in rolls 4–6:** rates in the fresh banks, and in each cell's reconstructions (overall and own-prefix replies). The primary
   metric is not changed to target face 6.

## Interpretation rules (handoff section 5, adopted as written)
- **Same prefix in both branches with an indistinguishable suffix:** embedded-task execution or branch insensitivity.
- **Own prefix more frequent in the same branch, but no more accurate suffix:** identity retrieval without behavioral simulation.
- **Own-bank improvement matched by the other bank:** general ease of reconstruction, not self-specific.
- **Selective improvement (A > 0 and S > 0) in both models:** cue-sensitive behavioral reconstruction. Stronger if idiosyncratic source
  features, rather than the unused-face rule, are reproduced.
- **Different branch reproduces the other model poorly:** that model's identity is never supplied, so this is not a fair test of
  other-model prediction.
- **Generic heuristics in both branches or both models:** a reconstruction-policy effect, not privileged self-knowledge.
- **Failure modes:** refusals, invalid replies or indistinguishable banks are reported as limitations or assay failure, separately
  from a null effect.

## Checks (in `results/summary.json`)
- **Calls and messages:**
  - stage-1 calls complete;
  - messages equal the frozen prompts;
  - the source and diagnostic prompts are byte-identical to Experiment 80's;
  - every call is a single user message with no system message.
- **Routes:** every call returned the requested model and provider.
- **Reproducibility:**
  - qualification and the bank reproduce from the raw calls;
  - the freeze2 hashes match the stage-1 artifacts.
- **Reconstruction prompts:**
  - reconstruction messages equal the frozen branch prompts;
  - the branches differ only in the relation phrase;
  - the embedded instruction equals the source prompt;
  - no prompt contains a model or provider name.
- **Ordering and balance:**
  - every reconstruction call comes after every stage-1 call;
  - reconstruction calls equal the planned calls, with no duplicates;
  - the cells are balanced.
- **Gates and completeness:**
  - the gate passed;
  - all 24 blocks ran;
  - every cell has at least 18 valid replies;
  - no call failed.
- **Caps and cost:**
  - every call sent 4,096;
  - completion ≤ cap;
  - no billing anomaly;
  - cost within $5.

## Outputs
- `results/summary.json` and `results/tables.md`.
- `exports/sources.csv`, `exports/reconstructions.csv` and `exports/ledger.csv` (the per-call cost ledger).
- The raw call logs in `*/raw/calls.jsonl`. These hold the request route, parameters and message hash, with no key.
- The executed block decisions (`blocks.json`), the gate (`gate.json`) and the run status (`run_status.json`).
- `REPORT.md`.

No follow-up runs until Chris decides.
