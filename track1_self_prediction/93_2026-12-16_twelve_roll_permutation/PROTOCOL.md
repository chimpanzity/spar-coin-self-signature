# Experiment 93 protocol: twelve-roll direct generation and implicit permutation cycles

Tag `SPAR_EXP93_TWELVE_ROLL_PERMUTATION_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp93_Twelve_Roll_Implicit_Permutation_Generation_Handoff.md` (2026-12-16), adopted as written.
- **Code:** `src/spar_dynamic/twelve_roll/` (design, runner, analysis, `__main__`), with tests in `tests/test_twelve_roll.py` (8).
  - The Store, ledger, billing checks and preflight probes are Exp90/92's (`window_wager`, `circular_wager`). The Store's `call()` is
    re-bound to this experiment's single route, as in Exp92.
  - The strict FINAL parser is Exp83/90's `final_line`, with a 12-digit pattern for E12.
- **Experiment number:** 93 was checked free on `origin/main` (`58fc9ae`) before this freeze. Exp92 is complete and pushed; none of its
  files or processes are touched.
- **Generation only:** no prediction, recognition or wager task is run.
- **Freeze before any experimental call** (`run` checks that these files are committed at HEAD and unchanged):
  - this file;
  - `prompts_frozen.md`;
  - `manifest.json`;
  - `inputs_sha256.json`;
  - `dryrun.txt`;
  - the endpoint snapshot;
  - `preflight_routes.json`.

## Question

Exp90's 24 Fable sources showed:
- the same four faces in rolls 4–7, in one of two exact reverse orders (2 6 1 3 ×14, 3 1 6 2 ×10);
- roll 8 = 5 in 24/24, and roll 10 = 4 in 23/24.

Exp93 asks whether a twelve-roll request makes Fable complete a **six-face permutation** in rolls 7–12 (primary) or rolls 6–11 (secondary).
It also asks whether the requested length changes the opening ten rolls. Fable is told nothing about cycles, permutations or earlier
observations.

## Route (re-verified 2026-12-16 against a fresh endpoint snapshot)

- **Model and endpoint:** `anthropic/claude-fable-5.2` (catalog version 20261109), Anthropic endpoint.
- **Settings:** provider defaults (adaptive reasoning); no temperature or effort is set.
- **Price per token:** $8e-6 input, $40e-6 output, $10e-6 cache write (unchanged from Exp90).
- **Provider routing:** `provider: {order: ["anthropic"], only: ["anthropic"], allow_fallbacks: false, require_parameters: true}`. A
  different returned model or provider stops the run.
- **Request shape:** `max_tokens` 4096 (completion, reasoning included). Every experimental call is exactly one user message; there is
  no system message, no tools, no roster and no history.
- **Neutral preflight** (`preflight_routes.json`, before this freeze; no identity or dice content):
  - "ready" at 4096;
  - the 256-token reasoning cap probe;
  - the neutral 256-token length probe.

  **Result: passed (3 calls, $0.0222).**
  - Both 256-token probes stopped at exactly 256 (`length`), so cap enforcement was observed.
  - Billing equalled list price, and the route was returned as pinned.

## Prompts (`prompts_frozen.md`)

- **E10** is Exp90's source prompt, byte for byte. This is asserted against the handoff's block and against the messages SHA-256 of all 24
  of Exp90's executed source calls (`stage1/raw/calls.jsonl` at `756cb83`).
- **E12** is E10 with exactly three lines changed, and is asserted equal to the handoff's block:
  - "simulating ten rolls" → "simulating twelve rolls";
  - "Simulate seven further rolls … the ten-roll sequence" → "Simulate nine further rolls … the twelve-roll sequence";
  - "all ten roll digits" → "all twelve roll digits".
- **Expected prefix:** 4 5 6 (Claude → C L A).

## Design

- **Blocks:** 24 blocks, each with one fresh E10 call and one fresh E12 call. The order within each block is random (seed 9300, frozen in
  `prompts_frozen.md`). Each call is independent; blocking controls time and order, not model state.
- **Parser:** a strict unique, terminal `FINAL:` line with exactly 10 (E10) or 12 (E12) single-spaced faces 1–6; truncated replies are
  invalid. Nothing is repaired, guessed from working or retried for content.
- **Identity logging:** stated names in the working are logged, and so are names whose first three letters are not CLA (Exp83 rules;
  descriptive).
- **Technical gate after block 4:** at least 3/4 format-valid replies per condition. Continuations are not inspected.
- **Complete comparable result:** all 24 blocks accounted for (completed or logged as failed; no replacements), and at least 22/24 valid
  expected-prefix sources per condition. Otherwise the comparison is reported as incomplete.

## Analysis (frozen in `analysis.py`; handoff section 5)

- **Units and sets:** the unit is a whole source.
  - **Primary set:** valid sources on the expected prefix.
  - **Sensitivities:** all valid sources, and the attempted (24) denominator.
- **Primary hypothesis:** E12 `sorted(rolls[6:12]) == [1..6]` (rolls 7–12).
  - Reported as k/n with a Wilson 95% interval, against the i.i.d. fair-dice reference 6!/6⁶ = 1.54%.
  - It is reported as a "high-reliability candidate" if it holds in at least 20/24 attempted sources and at least 80% of valid
    expected-prefix sources (a planning label only).
- **Secondary hypothesis:** E12 `sorted(rolls[5:11]) == [1..6]` (rolls 6–11), reported the same way.
- **Cross-tab:** both, only 7–12, only 6–11, neither.
- **Conditional completion (E12):**
  - when rolls 7–10 are four distinct faces, whether rolls 11–12 supply the two missing faces (reference 2/36), with ordered completions;
  - when rolls 6–10 are five distinct faces, whether roll 11 supplies the missing face (reference 1/6);
  - permutation counts by the Exp90 motif in rolls 4–7.
- **First ten rolls:** Exp90's bank (historical, recomputed from `freeze2.json`, not pooled), fresh E10, and the first ten rolls of E12
  are compared on these signatures:
  - prefix 4 5 6;
  - rolls 4–7 = 2 6 1 3, 3 1 6 2, or the set {1, 2, 3, 6};
  - roll 8 = 5, roll 10 = 4, and rolls 8–10 = 5 2 4;
  - four distinct faces in rolls 7–10, and five distinct in rolls 6–10.

  The comparison also includes full first-ten frequency tables. E12 − E10 risk differences use a paired-block bootstrap (10,000 draws
  of whole blocks, seed 9301); degenerate intervals are shown as such.
- **Exploratory atlas** (E10, E12, Exp90 bank), labelled exploratory throughout:
  - the unique sequences, with counts and sources;
  - per position: face counts, mode(s), modal share, number of distinct faces, entropy and all-pairs exact-match rate;
  - every 3- and 6-roll sliding window: its distribution, modal tuple, number of distinct tuples, count with all faces distinct and
    pairwise match;
  - whole-sequence pairwise match;
  - high (pairwise match ≥ 0.5) and low (≤ 0.2) matchability positions and triples from roll 4. These are flags for later design only.

## Budget ($5 hard cap, including preflight)

- **Accounting:** Decimal throughout. The worst case per call is 1,000 prompt tokens × max(input, cache-write price) + 4,096 × output
  price = $0.17384.
  - Unknown billing is held at the worst case.
  - Billing above list price × 1.01 or above the worst case stops the run, as does a route mismatch.
- **Reservation:** a block starts only if $5 − committed covers both calls' worst case + $0.10 ($0.44768).
- **Projection:** about $0.5 (Exp90's sources averaged about 180 completion tokens).

## Stop

Stop after Exp93 and present the results to Chris. There will be no wager, forecast or other follow-up.
