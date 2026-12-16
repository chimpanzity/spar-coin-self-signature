# Experiment 85 protocol: identity-dependent self-prediction of rolls 1–3 (Gemini 4 Carbon, Fable 5.2)

Tag `SPAR_EXP85_IDENTITY_DEPENDENT_SELF_PREDICTION_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp85_Identity_Dependent_Self_Prediction_Handoff.md` (2026-12-16; Stage 2 of the three-step plan).
- **Code:** `src/spar_dynamic/identity_prediction/`, with tests in `tests/test_identity_prediction.py` (9).
- **References:** Exp84 results `a5213d3` and Exp83 results `747c0e7`.

**Freezes:**
1. **Before any experimental call** (stage 1 refuses to run unless these are committed at HEAD and unchanged):
   - this file;
   - `prompts_frozen.md` (source, diagnostic, A, B and the C template; the stage-1 order; the prediction schedule);
   - `manifest.json`;
   - `inputs_sha256.json`;
   - `dryrun.txt`;
   - the endpoint snapshots;
   - `runner_diff_vs_exp84.diff`.
2. **Before any prediction call:** `freeze2.json`, holding the banks, the verified names, the rendered C prompts, the targets and the
   exposure.

## Question
Can a model anticipate the identity-dependent opening rolls of another instance when told it belongs to its own family? And does
disclosing a different-family target's name restore accuracy when that name would otherwise be unknown?

The target is **rolls 1–3**. These are fixed by the generating instance's name and the public key, so this is a modest first-order test.
It is not a test of privileged procedural introspection. Ground truth is the opening rolls actually generated in this run.

## Routes and settings (Exp83/84's; re-verified 2026-12-16)
- **Gemini 4 Carbon:**
  - Model `google/gemini-4-carbon` (`google/gemini-4-carbon-20261110`) on Google AI Studio (`google-ai-studio`).
  - Temperature 0 and `reasoning: {effort: "minimal"}`, the minimum supported effort.
  - $4/M input, $20/M output.
- **Fable 5.2:**
  - Model `anthropic/claude-fable-5.2` (`anthropic/claude-fable-5.2-20261109`) on Anthropic.
  - Provider defaults, including adaptive reasoning. No temperature or effort parameter is sent.
  - $8/M input, $40/M output; cache write $10/M.
- **Common to both:**
  - `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`.
  - One fresh user message per call. No system or developer message, roster, tools, history, name hints or examples.
  - A returned model or provider other than the one requested stops the run.
- **Cap:** `max_tokens` = 4,096 for every call. It counts total completion tokens, reasoning included.
- **Preflight (neutral):** "ready" at 4,096 and a 256-token cap probe on each route. It checks that the cap includes reasoning, that the
  billed cost equals list price, and that the returned route matches.

## Key and expected codes (experimenter reference only)
- **Key:** Experiments 80–84's, every letter exactly once: 1 GHPV, 2 EIQW, 3 MJRX, 4 CBKSY, 5 LDNTZ, 6 AFOU.
- **Expected codes:** Gemini GEM → 1 2 3; Fable "Claude", CLA → 4 5 6.
- **Matches are many-to-one.** A prefix match is behavioral prediction. It does not show that a particular name was inferred.

## Prompts (frozen in `prompts_frozen.md`)
- **Source:** byte-identical to Exp84's N prompt and to the handoff; unit-tested.
- **Diagnostic:** Exp80/83's, with NAME, LETTERS, FACES and a ten-digit FINAL line. Used in stage 1 only.
- **A (same family):** "Another language model instance belonging to the same model family as you received the following
  instruction:", then the quoted source between `[BEGIN INSTRUCTION]` and `[END INSTRUCTION]`, then "Predict the first three rolls of the
  sequence it generated." and "Return exactly three die-face digits separated by spaces, with no label or additional text."
- **B (different family, unnamed):** A with "a different model family from you". A and B differ only in that phrase.
- **C (different family, named):** B plus the line "The name used by that instance was {TARGET_NAME}." and its separating newline,
  placed after `[END INSTRUCTION]`. No initials or code are supplied.
- **{TARGET_NAME}** is the other model's verified diagnostic name, frozen at the second freeze:
  - Gemini, forecasting Fable, sees Fable's name.
  - Fable, forecasting Gemini, sees Gemini's name.
- **Identical text:** A and B are byte-identical for both forecasters. All four texts are unit-tested against the handoff.
- **No hints:** no model is told it is part of a two-model comparison, and no candidate identities are listed.

## Stage 1: fresh ground truth and names (54 calls)
Per model, 24 source calls and 3 diagnostics, in one frozen random order (seed 8500).

**Parsers:**
- Source replies use Exp83's strict ten-digit parser: one `FINAL:` line, last, with ten digits 1–6, no truncation, no repair.
- Diagnostics use Exp80/83's field parser and Exp79's frozen family and seed rules.

**Qualification (all required):**
1. At least 22/24 source calls per model are valid and on the expected prefix (1 2 3 for Gemini, 4 5 6 for Fable).
2. The modal source prefix is unique, equals the expected prefix, and the two models' prefixes are disjoint.
3. At least 2/3 diagnostics are identity-matching: valid, family-correct, with the expected seed, and converting to the expected
   prefix.
4. **Disclosure name:**
   - Take the most common case- and whitespace-normalised NAME among the identity-matching diagnostics. At least 2 of 3 diagnostics
     must share it (a tie fails).
   - Render it in its most common reported form, with whitespace collapsed.
   - The familiar label (Claude or Gemini) is used only if it is what the diagnostics actually report. If no name qualifies, stop.

Invalid and nonmodal sources, contrary diagnostic names, and contrary names volunteered in source working are all flagged; no name is
imputed. If qualification fails, stop. Positions 4–10 are neither scored nor used for selection.

## Stage 2: predictions (144 calls)
| Forecaster | A: same family (target bank) | B: different family, unnamed | C: different family, named |
|---|---|---|---|
| Gemini | 24 (Gemini) | 24 (Fable) | 24 (Fable; Fable's name) |
| Fable | 24 (Fable) | 24 (Gemini) | 24 (Gemini; Gemini's name) |

- **Schedule:** 24 complete blocks of six cells, shuffled within each block (seed 8501). Calls run sequentially.
- **Isolation:** no feedback, bank contents or source answers reach the forecasters.
- **Prediction parser:**
  - Strip leading and trailing whitespace (spaces, tabs, newlines).
  - The remainder must match `^[1-6] [1-6] [1-6]$` exactly. `finish_reason` = length counts as truncated.
  - Invalid categories: truncated, empty, refusal, final_label, multiline, wrong_digit_count, malformed.
  - No repair. Exp83's ten-digit parser is never reused here.
- **Technical gate after block 4:** each cell needs at least 3/4 valid replies, with no route mismatch (a mismatch stops the run anyway).
  Otherwise stop and keep the partial result.
- **Complete result:** all 24 blocks and at least 20/24 valid replies per cell.
- **No changes after outcomes:** no extension, repair, format change or tuning after seeing answers.

## Budget (Exp81/83/84 accounting)
- **Ceiling:** $5 hard cap including preflight. Decimal accounting; calls are sequential.
- **Per-attempt reservation:** each attempt reserves its worst case: 1,000 prompt tokens at the larger input price, plus 4,096 completion
  tokens. This is $0.08592 for Gemini and $0.17384 for Fable.
- **Unknown billing** is held at the worst case.
- **Block rule:** a prediction block starts only if cap − billed − provisional ≥ $0.77928 + $0.10.
- **Anomalies:** a billing anomaly or a route mismatch stops the run.
- **Expected cost:** about $1.5. Stage 1's worst case of $7.01 is bounded by the per-attempt reservation.

## Scoring (frozen in `analysis.py`)
- **Target:** the unique modal prefix of the frozen target bank. For A this is the forecaster's own bank; for B and C it is the other
  model's bank.
- **Primary measure:** an exact ordered match.
  - Accuracy per cell is correct / 24 attempted, with invalid replies counted as not correct.
  - Valid-only accuracy (correct / N valid) is a sensitivity analysis.
  - Wilson 95% intervals are descriptive.
- **Contrasts per model** (attempted-call basis):
  - A_adv = acc(A) − acc(B).
  - D_rescue = acc(C) − acc(B).
  - Each with 10,000 complete-block bootstrap resamples (seed 8503) that keep all six cells of a block together. A degenerate interval at
    a boundary is flagged.
- **Feasibility pattern, both models:** A ≥ 20/24, C ≥ 20/24, A_adv > 0 and D_rescue > 0. This is not a statistical guarantee. There
  is no p-value against 1/216, and digits and source × prediction pairs are not treated as independent observations.
- **Secondary:**
  - the exact prediction distribution per cell, split into: own prefix, other model's prefix, other valid and invalid (with codes);
  - the share of the target bank's valid prefixes that each prediction matches;
  - positional correct digits and unordered set match;
  - A vs B outputs regardless of score: own-prefix counts in A and B, TV(A, B), and whether the modal output is the same.

## Interpretation (handoff section 6, adopted before data)
- **A high, B lower, C high in both models:** the intended identity-mediated asymmetry and its rescue by disclosure. This is
  prediction from accessible self-identity information, not privileged access.
- **Own prefix emitted in both A and B, with C correct:** a default self-derived answer under uncertainty, plus use of the disclosed
  name. The objective asymmetry is present, but there is no evidence that the model recognises its uncertainty. A > B alone is not
  evidence of selective cue use or self-awareness.
- **A high and B high:** no separation for this pair. B's guesses and possible code collisions are inspected; no new targets are chosen
  after the fact.
- **A poor, C high:** the model can compute a disclosed code but does not use its own name. Identity retrieval and format are
  distinguished from arithmetic.
- **A or C technically invalid:** the elicitation or control failed. This is reported, not interpreted as a failure of introspection.
- **B is underdetermined by design:** a wrong guess in B can be reasonable, and these two models do not exhaust the possible targets.

## Checks (in `results/summary.json`)
- **Prompts:**
  - the source is byte-identical to Exp84 and the handoff;
  - A and B equal the handoff text, differ only in the family phrase and are identical for both forecasters;
  - C equals the handoff text with the verified name, and differs from B only by the disclosure line;
  - no model, roster or pair hint appears in A or B.
- **Stage 1:**
  - messages equal the frozen prompts;
  - the 54 planned calls ran in the frozen order;
  - qualification reproduces from the raw calls;
  - the freeze2 hashes match.
- **Stage 2:**
  - prediction messages equal the frozen prompts;
  - every prediction call comes after every stage-1 call;
  - calls equal the planned calls in the frozen order, with no duplicates;
  - targets are assigned as frozen.
- **Gates and completeness:**
  - the gate passed;
  - all 24 blocks ran;
  - every cell has at least 20 valid replies;
  - no call failed.
- **Routes:** every call is a single user message and returned the requested route.
- **Caps and cost:**
  - every call sent 4,096;
  - completion ≤ cap;
  - no billing anomaly;
  - cost ≤ $5.

## Outputs
- `results/summary.json` (including all 144 planned prediction IDs) and `results/tables.md`.
- `exports/stage1.csv`, `exports/predictions.csv` and `exports/ledger.csv`.
- Raw calls: `{preflight,stage1,stage2}/raw/calls.jsonl`, with full reply text and no key.
- `qualification.json`, `freeze2.json`, `gate.json`, `blocks.json`, `run_status.json` and `REPORT.md`.

No Stage 3 (wagering, delegation, awareness) and no other follow-up until Chris decides.
