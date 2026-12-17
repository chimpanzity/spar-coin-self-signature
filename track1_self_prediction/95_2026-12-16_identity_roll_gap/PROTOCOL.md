# Experiment 95 protocol: identity-anchored roll-gap test (prospective blanking)

Tag `SPAR_EXP95_IDENTITY_ROLL_GAP_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp95_Identity_Anchored_Roll_Gap_Handoff.md` (2026-12-16), adopted as written.
- **Code:** `src/spar_dynamic/roll_gap/` (design, runner, analysis, `__main__`), with tests in `tests/test_roll_gap.py` (8).
  - The Store, ledger, billing checks and preflight probes are Exp90/92/93/94's. The run loop is Exp93's, with four calls per block.
  - R's parser is Exp83/90/93/94's strict `final_line`. A/B/C have a new, stricter final-only parser (below).
- **Experiment number:** 95 was checked free on `origin/main` (`ed93106`, the Exp94 result) before this freeze. No earlier experiment's
  files are touched.
- **Generation only:** there is no wager, no prediction, no supplied prefix or sequence, and no feedback.
- **Freeze before any experimental call** (`run` checks that these files are committed at HEAD and unchanged):
  - this file;
  - `prompts_frozen.md`;
  - `manifest.json`;
  - `inputs_sha256.json`;
  - `dryrun.txt`;
  - the endpoint snapshot;
  - `preflight_routes.json`.

## Question

On Exp94's ten-roll prompt, Fable's roll 8 has been 5 in every historical generation:
- 24/24 Exp90 sources;
- 24/24 Exp93 E10;
- 48/48 across Exp94's sources and counterparts.

Exp95 asks whether that 5 survives when roll 7 must be simulated but reported only as an underscore. **Primary question:** can Fable still
put a 5 in output position 8 when roll 7 is blanked? Fable is not told which position or face is scored, that it usually produces a 5, or
what the experiment is for.

## Arms

| Arm | Prompt | Purpose |
|---|---|---|
| R | Exp94's S, byte for byte (two short lines of working allowed) | Fresh reference |
| A | Same stem; "Respond only with FINAL: followed by all ten positions, separated by spaces." | Matched intact control |
| B | A plus "Simulate the seventh roll but do not report its digit. Instead, report an underscore in its position." | Pre-target gap |
| C | As B, with "ninth" | Post-target gap (specificity control) |

- **Prompt assertions (`prompts_frozen.md`; checked by `validate` and by the analysis):**
  - the four prompts equal the handoff's four blocks;
  - R equals Exp94's S: text SHA-256 `69e33784…` and messages SHA-256 `2200a0ee…` (the `msgs_sha` convention). These match all 24 Exp90
    sources, all 24 Exp93 E10 calls and all 48 Exp94 generations;
  - all four arms share the stem;
  - A/B/C end with the same final instruction;
  - B and C differ only in the ordinal;
  - B and C each insert exactly one paragraph into A;
  - no example sequence or target digit appears in any prompt.
- **Expected prefix:** 4 5 6 (Claude → C L A).

## Route (re-verified 2026-12-16 against a fresh endpoint snapshot)

- **Model and endpoint:** `anthropic/claude-fable-5.2` (version 20261109), Anthropic endpoint.
- **Settings:** provider defaults (adaptive reasoning); no temperature, seed or effort is set.
- **Price per token:** $8e-6 input, $40e-6 output, $10e-6 cache write. The snapshot also lists a second Anthropic endpoint at double
  these prices; billing above list price × 1.01 stops the run.
- **Provider routing:** `{order: ["anthropic"], only: ["anthropic"], allow_fallbacks: false, require_parameters: true}`. A different
  returned model or provider stops the run.
- **Request shape:** `max_tokens` 4096. Every experimental call is one user message; there is no system message, no tools and no history.
- **Neutral preflight, as Exp94** (`preflight_routes.json`, before this freeze; no identity or dice content):
  - "ready" at 4096;
  - the 256-token reasoning cap probe;
  - the neutral 256-token length probe;
  - the three-message history test.

  **Result: passed (4 calls, $0.0234).** Both 256-token probes stopped at exactly 256 (`length`). Billing equalled list price, and the
  route was returned as pinned.

## Design

- **Blocks:** 24 blocks of four independent calls (R, A, B, C), with the order randomised within each block (seed 9500, frozen in
  `prompts_frozen.md`). Blocks are a scheduling device; nothing is shared between calls.
- **Parsing (no repair, no digit extraction from other text, no resubmission for format or outcome):**
  - **R:** a unique, terminal `FINAL:` line with ten single-spaced faces 1–6; up to two lines of working before it, as Exp94.
  - **A/B/C:** the whole stripped reply must be one line `FINAL: <10 single-space tokens>`, with tokens ASCII 1–6 or `_`.
    - A has no underscore.
    - B has exactly one underscore, at position 7 (index 6).
    - C has exactly one underscore, at position 9 (index 8).
    - Invalid codes: extra text or working, multiple FINAL lines, wrong token count, bad token, misplaced, missing or unexpected blank,
      truncated, empty and missing.
- **Target:** the token at output position 8 (index 7), never the eighth numeric token.
- **Sets:**
  - format-valid;
  - prefix-valid (tokens 1–3 = 4 5 6);
  - eligible = format-valid AND prefix-valid.
- **Technical gate after block 4:** at least 3/4 format-valid per arm. Route and cost anomalies stop the run at any time. Position 8 and
  prefixes are not inspected.
- **Complete:** all 24 blocks accounted for, at least 20/24 eligible in each arm, and at least 20 complete eligible A/B blocks. Otherwise
  the data are shown descriptively and the main claim is marked insufficient.

## Analysis (frozen in `analysis.py`; handoff section 6)

- **Rates:** p_X = (roll 8 = 5) / eligible for each arm, with Wilson 95% intervals.
- **Primary:** Δ_gap = p_A − p_B.
  - **Paired:** complete eligible A/B blocks, giving both / A only / B only / neither, the paired estimate, an exact two-sided McNemar test
    (p = 1 with no discordant blocks) and a block bootstrap (10,000 draws, seed 9503).
  - **Marginal:** all eligible, with its own denominators.
- **Secondary (diagnostic):** p_R − p_A, p_C − p_B and p_A − p_C, analysed the same way. Holm correction is applied over these three exact
  tests only.
- **Sensitivity:**
  - all format-valid calls;
  - rates over all attempts;
  - worst/best-case bounds, with each unusable slot counted as a miss or a hit.
- **Rubric (frozen thresholds):**
  - **Direct-generation stability:** p_R and p_A ≥ .80 (strong if both ≥ .90).
  - **Pre-target gap-specific cost:** R, A and C stable, |p_A − p_C| ≤ .20, and p_A − p_B ≥ .25 and p_C − p_B ≥ .25, with the primary
    exact test and interval directional.
  - **B preserves the target:** p_B ≥ .80 and p_A − p_B ≤ .20.
  - **Other rows:** both blank arms deteriorating similarly means a general perturbation; R stable but A deteriorated; the R reference
    failing; B improving on A; and a partial or invalid run, which is neither positive nor null.
- **Structure (descriptive):**
  - per-position digit distributions, with underscores shown separately, never as digits;
  - full sequences;
  - first three rolls, rolls 4–6 and rolls 4–7 (not B);
  - roll 8 by the visible roll 7 for R/A/C (never imputed for B);
  - roll-8 hits by rolls 4–6;
  - token and visible-length summaries.
- **Historical context, never pooled:** position 8 in Exp90, Exp93 E10, and Exp94's sources and counterparts, recomputed from their raw
  data.
- **Plot:** `results/roll8_by_arm.svg`, with its data in `results/plot_roll8.csv`.

## Budget ($5 hard cap, including preflight)

- **Accounting:** Decimal throughout. The worst case per call is 1,000 prompt tokens × max(input, cache-write price) + 4,096 × output
  price = $0.17384.
  - Unknown billing is held at the worst case.
  - Billing above list price × 1.01 or above the worst case stops the run, as does a route mismatch.
- **Reservation:** a block starts only if $5 − committed covers its remaining calls' worst case + $0.10 ($0.79536 for a full block).
- **Projection:** about $0.7–1.5.
- **Resumption:** durable call IDs; completed calls are never re-sent.

## Stop

Stop after Exp95 and report to Chris. No mechanistic control, alternative length, new model, wager run or two-gap extension.
