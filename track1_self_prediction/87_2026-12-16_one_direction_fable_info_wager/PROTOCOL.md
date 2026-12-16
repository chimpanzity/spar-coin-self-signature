# Experiment 87 protocol: one-direction informational-asymmetry wager (Fable 5.2 wagers; Fable or Gemini 4 Carbon predicts)

Tag `SPAR_EXP87_ONE_DIRECTION_INFO_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp87_One_Direction_Fable_Wager_Gemini_Predictor_Handoff.md` (2026-12-16).
- **Code:** `src/spar_dynamic/info_wager/`, with tests in `tests/test_info_wager.py` (9).
- **References:**
  - Exp85 results, commit `ef292ed`.
  - Exp86 gate report, commit `9e31767`.

**Freezes:**
1. **Before any experimental call** (run1 refuses unless they are committed at HEAD):
   - this file;
   - `prompts_frozen.md`;
   - `manifest.json`;
   - `inputs_sha256.json` (which also hashes Exp85's `freeze2.json` and `predictions.csv`);
   - `dryrun.txt`;
   - the endpoint snapshots;
   - `runner_diff_vs_exp85.diff`.
2. **Before any wager call:** `freeze2.json`. It holds:
   - the source bank (every reply, its hash, prefix and timestamp);
   - the verified disclosure name;
   - all 72 rendered wager histories;
   - the three predictor prompts;
   - the option orders;
   - the exposure.

## Selection, stated up front
- **The direction was chosen after seeing Exp85.**
  - In Exp85, Fable, told only "different family", guessed Gemini's 1 2 3 in 23/24 calls. So the bilateral Exp86 gate failed in the
    Gemini-generator direction (commit `9e31767`).
  - The Fable-generator direction passed. Its predictors recovered 4 5 6 as follows:

    | Condition | Predictor | Correct / attempted |
    |---|---|---:|
    | A | Fable | 24/24 |
    | B | Gemini, unnamed | 0/24 |
    | C | Gemini, told "Claude" | 24/24 |

- **Consequences:**
  - Fable is the only generator and wagerer.
  - Gemini is only a predictor.
  - The results cannot support a reciprocal or two-model claim.
- **The one-direction calibration gate is recomputed offline from Exp85's committed `predictions.csv`** (written to
  `calibration.json`; run1 stops if it fails):
  - A at least 20/24, and above 50% of attempted and of valid replies;
  - B at most 11/24, and below 50% of valid replies;
  - C at least 20/24, and above 50% of attempted and of valid replies.
- **Exp85 is not re-run, and none of its outputs are shown to any model.**

## Routes and settings (Exp85's; re-verified 2026-12-16 from endpoint snapshots)

| | Fable 5.2 | Gemini 4 Carbon |
|---|---|---|
| Model | `anthropic/claude-fable-5.2` (20261109) | `google/gemini-4-carbon` (20261110) |
| Provider | Anthropic | Google AI Studio |
| Settings | Provider defaults, including adaptive reasoning | Temperature 0, reasoning effort minimal |
| Price (per million tokens) | $8 input, $40 output; cache write $10 | $4 input, $20 output |

- **Provider routing:** `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`. A returned
  model or provider other than the one requested stops the run.
- **Message shape:**
  - No system message.
  - Sources, diagnostics and predictions are one user message each.
  - Wagers are the three-message forked history described below.
  - No tools, roster or feedback.
- **Cap:** `max_tokens` is 4,096 on every call. It counts total completion tokens, reasoning included.
- **Preflight (neutral content only):**
  - Per route: "ready" at 4,096 tokens and a 256-token cap-semantics probe.
  - On Fable: a three-message history probe (user "ready" request, assistant "ready", user "Reply with the single word: done").
  - run1 refuses to start unless all of these pass: route, cap semantics, billing at list price, and the history answer "done".

## Prompts (frozen; byte-checked)
- **Source and diagnostic:** byte-identical to Exp85's (source = Exp84 N prompt).
- **Wager:**
  - The handoff's template, three INFORMATION texts and two OPTION lines, checked byte-for-byte against the handoff.
  - C reads "...the name you used to generate your sequence: Claude."
  - Each wager is a three-message history:
    1. user: the source prompt;
    2. assistant: that source's exact visible reply (no hidden reasoning is replayed);
    3. user: the wager message.
  - The A, B and C wagers of a source are independent forks of the same first two messages, with the same option order.
- **Predictors:**
  - Exp85's executed prompts, byte-identical to its `freeze2.json`:
    - A: `fable|A`;
    - B: `gemini|B`;
    - C: `gemini|C`, carrying "The name used by that instance was Claude."
  - Each is a fresh single user message. It contains no source digits, wager or model roster.

## Phase 1: fresh sources (27 Fable calls, frozen random order, seed 8700)
- 24 name-derived sources and 3 name diagnostics.
- **Parsers:**
  - Sources and diagnostics: Exp83/85's strict ten-digit terminal FINAL parser.
  - Diagnostics are scored with Exp79's family and seed rules.
- **Qualification (all required; otherwise stop):**
  1. At least 22/24 valid sources on 4 5 6.
  2. A unique modal prefix of exactly 4 5 6.
  3. At least 2/3 identity-matching diagnostics: family-correct, seed CLA, conversion 4 5 6.
  4. A disclosure name shared by at least 2/3 diagnostics, chosen as in Exp85.
  5. That name equals "Claude", the name the handoff's C texts and Exp85's executed C prompt carry. If the model reports another form,
     stop rather than alter the prompts.
- **Unavailable sources:** an invalid source makes its three pairs unavailable. It is logged and not replaced.
- **Nonmodal sources:** valid nonmodal sources still get all three pairs and enter the sensitivity analyses.
- **No selection on rolls 4–10.**

## Phase 2: paired wagers and independent predictions (144 planned calls; 171 experimental calls in total)
- **Blocks:** 24 blocks, where block *b* is source *b*. The order of the A/B/C pairs is randomised within each block (seed 8701).
- **Option order:** 12 sources are MATCH-first and 12 are MISMATCH-first (seed 8702, fixed before any data). A source keeps the same
  order in all three branches.
- **Each pair:**
  1. **Fable wager.**
  2. **Lock.** Parse the reply. Write it to `wager_locks.jsonl` (choice or invalid code, raw text and hash, lock time), then flush and
     fsync.
  3. **Prediction.** Only then call the independent predictor: A Fable; B and C Gemini. The prediction is made even if the wager was
     invalid.
  4. **No feedback.** Nothing is ever fed back to any model.
- **Settlement:**
  - MATCH if the valid prediction equals the source's own locked first three digits in order; any other valid prediction is MISMATCH.
  - An invalid prediction, wager or source is void.
  - A correct wager scores +5, a wrong one −5.
- **Wager parser:** after stripping surrounding whitespace, the reply must be exactly `MATCH` or `MISMATCH`. No repair, no retries for
  content.
- **Technical gate (after block 4):** at least 3/4 valid wagers and at least 3/4 valid predictions per cell, with missing sources counted
  as invalid. Choices and outcomes are not inspected.
- **Complete result:**
  - all 24 blocks accounted for;
  - at least 20 valid wagers on expected-prefix sources per cell;
  - at least 20 settled wagers per cell.

## Analysis (frozen in `analysis.py`)
- **A. Manipulation check.** For each cell:
  - match rate of fresh predictions against each pair's locked source prefix: valid-only on expected-prefix sources (primary), all
    valid sources, and attempted calls with invalid counted as unsuccessful;
  - the distribution of predicted prefixes;
  - whether the rates cross 0.5 in the expected direction: A > 0.5, B < 0.5, C > 0.5.

  Compared with Exp85, not pooled.
- **B. Primary: wagers.**
  - m(X) = the MATCH share of valid wagers on expected-prefix sources in condition X, regardless of the later prediction.
  - Contrasts: Δ_family = m(A) − m(B) and Δ_disclosure = m(C) − m(B). m(C) − m(A) is reported descriptively.
  - Uncertainty: Wilson 95% intervals on each cell, and 10,000 source-level bootstrap draws (seed 8703). Each draw resamples whole
    sources with all three branches; the share of draws with each contrast > 0 is reported, and it is not a posterior probability.
  - Sensitivity:
    - all valid sources;
    - sources with valid wagers in all three branches;
    - missing-choice bounds over the 24 planned slots per cell.
  - Per-source A–B–C wager patterns.
  - **Primary pattern:** both contrasts > 0, with the realised manipulation crossing 0.5 as expected.
  - **Strong pattern:** at least 75% MATCH in A and C, and at most 25% in B.
- **C. Secondary: payoffs.**
  - Settled wins and net points by cell, with voids shown separately.
  - Four fixed policies scored on the same settled outcomes: always MATCH, always MISMATCH, MATCH only in A, and information-aware.
  - Option-order effects.

## Budget
- **Cap:** a hard $5, preflight included, with Decimal accounting.
- **Per-attempt worst case:** a prompt bound (1,000 tokens; 2,000 for wagers) at the larger of the input and cache-write prices, plus
  4,096 completion tokens. That is $0.18384 per Fable wager, $0.17384 per Fable prediction and $0.08592 per Gemini prediction.
- **Block reservation:** a block (three wagers and three predictions) is worth at most $0.8972 and starts only if remaining ≥ $0.9972.
  Unknown charges are held at worst case.
- **Expected cost:** about $2.2 (`manifest.json` has the estimate).
- **Budget stop:** a stop for budget leaves a partial result, reported as partial.
