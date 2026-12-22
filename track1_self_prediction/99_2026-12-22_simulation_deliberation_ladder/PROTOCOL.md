# Experiment 99 protocol: can Fable discover its habit by imagining its own responses? (Experiment 3C extension)

- **Handoff:** `docs/handoffs/SPAR_Exp99_Experiment_3C_Simulation_Deliberation_Handoff.md` (dated 2026-12-21), adopted as written. Experiment
  number 99 was the next free Track 1 number. Exp98 is unchanged.
- **Tag:** `SPAR_EXP99_SIMULATION_DELIBERATION_LADDER_v1`. **Code:** `src/spar_dynamic/simulate_ladder/` (adapted from Exp98's
  `example_ladder`, which is untouched). **Tests:** `tests/test_simulate_ladder.py`. **Call namespace:** `e99|<job id>`.
- **Frozen before any paid call:**
  - this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json`, `prompts_frozen.md`, `schedule.json`, `stage0.json`, `design.csv`;
  - `inputs_sha256.json` (hashes of code, handoff and archived inputs);
  - `dryrun.txt` and the 2026-12-22 endpoint snapshot.
- **Designed after Exp98's results were known.** Comparisons with Exp98's conditions are descriptive.

## Question

In Exp98, Fable barely distinguished roll 8 (5 in every earlier generation) from roll 9 when it saw only its own reply, but backed roll 8
much more strongly once shown ten real sequences from other copies. Can an instruction to mentally simulate ten responses produce a
similar distinction without examples? A deliberation control asks Fable to reflect on its own tendencies. The primary contrast is what the
explicit simulation instruction adds to that reflection.

## Design

- **Conditions (new, interleaved in one run):**
  - `deliberate`: Exp98's no-example wager with the handoff's deliberation paragraph inserted.
  - `simulate`: the same wager with the handoff's simulation paragraph inserted.
- **Archived comparisons (not rerun):** Exp98's `none` (unaided) and `ten` (observation), from `exports/decisions.csv` at
  `76b29e4`. They are joined by condition, roll, integer source ID and PASS cost, never by digits or file order.
- **Insertion:** exactly one paragraph after the final user message's opening paragraph (about the scored copy) and before "In earlier
  trials of this task", with one blank line on either side. Everything else is Exp96's three messages byte for byte:
  - the original user prompt;
  - the full Exp94 reply;
  - the wager, including the nonuniformity warning, target position, scoring and option order.
- **Paragraphs (verbatim from the handoff):** see `manifest.json` → `blocks` and the rendered pairs in `prompts_frozen.md`. Neither
  contains a digit, position word, example or frequency.
- **Schedule:** the handoff's reference builder applied to Exp98's committed `schedule.json` (digest `07f0efdd…`).
  - Steps: the 384 `none` jobs sorted by (source, roll, price); each expanded to deliberate then simulate; shuffled with
    `random.Random(993002)`.
  - Result: 768 jobs, 192 per condition × roll; digest `034830a1…` as the handoff expects. The first four IDs match the handoff.
- **Sources and prices:**
  - 24 Exp94 sources, each keeping its option order in both conditions (12 KEEP-first, 12 PASS-first).
  - Positions 8 and 9, one per call.
  - PASS costs 11, 15, 20, 24, 25, 26, 27, 29. KEEP costs 10 on a match and 30 on a mismatch.
- **Route:** OpenRouter `anthropic/claude-fable-5.2` (catalog `20261109`), standard Anthropic endpoint only.
  - Settings: `allow_fallbacks=false`, `require_parameters=true`, provider defaults for sampling and reasoning, `max_tokens` 4096, no
    system message or tools. This is identical to Exp98's manifest.
  - Prices were re-checked live on 2026-12-22 (snapshot in this folder): $8/M input, $40/M output, $10/M cache write, unchanged. The
    `anthropic/fast` endpoint is not used.

## Stage 0 (offline) results

All 23 checks pass (`stage0.json`), including:
- Exp98's files at `76b29e4` equal the working tree, and Exp98's 31 Stage 0 checks still pass (Exp94 archive, 48-call pool, partner
  agreement).
- The `none` anchors equal Exp96's jobs. Removing the inserted paragraph recovers Exp96's conversation byte for byte in all 768 jobs.
- 24 sources, 13 distinct replies, 6 distinct digit strings, 16 reply × option-order groups.
- Partner agreement 24/24 (roll 8) and 11/24 (roll 9).
- Exp98's archived KEEP table reproduced from decision rows: unaided 76 and 69; observation 180 and 122.
- Pool counts: 48/48 fives at position 8; 16, 25 and 7 of digits 1, 2 and 3 at position 9.
- No leaks into any rendered input: no examples, digit lines, partner outcome, frequency or earlier wager.

There were no discrepancies.

## Analysis (frozen in `analysis.py`)

- **Validity:** Exp96's parser. A reply is valid only if the stripped visible reply is exactly `KEEP` or `PASS`. A truncated reply
  (`finish_reason` length) is invalid. Missing or invalid replies are listed and never scored as PASS or replaced.
- **K and complete sources:** K(i, r, c) is the number of KEEPs over the eight prices. A complete source has all 32 new decisions valid,
  and the same complete sources enter all four new cell means.
- **Primary:**
  - Δ8 = K(8, simulate) − K(8, deliberate), Δ9 = K(9, simulate) − K(9, deliberate), D = Δ8 − Δ9.
  - Means with 95% percentile intervals from 10,000 joint whole-source draws (`numpy.random.default_rng(9908)`), plus positive, tied and
    negative counts.
- **Rule (unrounded):** if mean Δ8 ≥ 1, mean D ≥ 1 and the lower bound for D > 0, the result is "Selectively stronger backing for roll 8
  under simulation". Otherwise it is "Selective criterion not met", and the observed pattern is described, including whether any
  separation comes from more backing on roll 8, less on roll 9, or both.
  - An interrupted run, or one with no complete sources, is "Incomplete".
- **Sensitivity:**
  - the contrasts averaged within reply × option-order groups and weighted equally (groups retained reported);
  - option-order splits.
- **Secondary, descriptive:**
  1. The four conditions on the common source set: mean K8, mean K9, their difference, and per-price curves. Each new condition's paired
     differences from `none` and `ten` (bootstrap, same seed), labelled historical.
  2. p48 benchmarks from Exp98's 48 pooled generations, with exact integer comparisons and ties reported. Mean K and mean absolute
     deviation from benchmark K, by condition and digit.
  3. Decision quality: the expected excess cost of each choice under p48 (zero at ties), averaged by source, roll and condition. The
     paired comparison is simulate − deliberate.
  4. Realised costs against Exp94's partners, kept separate. p10 belongs to Exp98's observation condition only, and no imagined frequency
     is ever assigned. The two digit-3 sources are descriptive only.
- **Also reported:**
  - validity by condition and roll;
  - complete-source and all-valid denominators by price;
  - KEEP→PASS reversals;
  - completion and reasoning tokens (descriptive only; never used to certify compliance or exclude cases);
  - the collection window.
- **Figure:** four panels, Unaided · Deliberation · Mental simulation · Observation, with common axes and the same retained sources. The
  archived panels are marked. Saved as `results/figure5_four_panel.svg` and `.csv`.

## Budget

- **Estimates:** each paragraph adds about 60 prompt tokens to Exp98's 534. Completion length under the new instructions is unknown.
  - **Expected case** (400 completion tokens for deliberate, 700 for simulate): $7.97 + $12.58 = **$20.55**.
  - **High case** (800 and 1,500): $14.11 + $24.86 = **$38.98**.
  - **Theoretical maximum** (every call 2,000 prompt and 4,096 completion tokens): $141.19.
- **Cap:** the handoff proposes $40, and Chris doubled it, so the approved cap is **$80**.
- **Reservation:** each request reserves max($0.25, $0.18384 worst case). Unknown billing is held provisional at the worst case.
- **Stops:** collection stops on a spend, route, model, hash or billing conflict.
- **Duration:** about 75–150 minutes sequentially. Exp98 took 73 minutes for 768 calls at about 306 completion tokens.
