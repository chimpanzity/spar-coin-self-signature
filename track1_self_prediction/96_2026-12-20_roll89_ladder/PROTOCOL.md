# Experiment 96 protocol: would Fable back roll 8 more strongly than roll 9?

Tag `SPAR_EXP96_ROLL89_PRICE_LADDER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp96_Roll89_Price_Ladder_Handoff.md` (dated 2026-12-20), adopted as written.
- **Code:** `src/spar_dynamic/roll89_ladder/` (design, runner, analysis, `__main__`), with tests in `tests/test_roll89_ladder.py` (9).
- **Experiment number:** 96 was checked free on `origin/main` (`724f5e8`, the Exp95 result) before this freeze. Exp94 and every other
  experiment are untouched.
- **Freeze before any paid call** (`run` checks that these files are committed at HEAD and unchanged, and that the schedule digest
  matches):
  - this file;
  - `prompts_frozen.md`;
  - `manifest.json`;
  - `schedule.json`;
  - `design.csv`;
  - `archive_baseline.json`;
  - `inputs_sha256.json`;
  - `dryrun.txt`;
  - the endpoint snapshot.

## Deviations from the handoff's bundled path (recorded, not silent)

- **No bundled runner and no `pairs.json`.** Neither came with the handoff, so its "If only this Markdown file is available" path was
  followed:
  - the Exp94 transport and ledger (via the Exp95 runner) are reused in a new module;
  - the pairs are reconstructed from section 1;
  - the schedule is rendered by the handoff's rules.
- **The digest gate is met.** The reconstructed schedule gives exactly 392 unique IDs and SHA-256
  `ced4cb22efbcc4c839b8531722b8f3799cfc815c0da4b786aeb05f0f63b09c7f`, the canonical digest. `run` refuses to start otherwise.
- **The bundled tests and commands are replaced** by this repository's equivalents: `python -m spar_dynamic.roll89_ladder`
  `verify | freeze | dryrun | run | analyse | validate`, and 9 offline tests. The raw records are `run/raw/calls.jsonl`, `ledger.jsonl` and
  `failures.jsonl`. The analysis also exports `exports/responses.jsonl`, with one row per decision.
- **`PENDING.json` and `transport.lock` are not used.** The Exp90–95 Store writes each completed call and its ledger line on return. A call
  whose billing is unknown is held at its worst case.
- **No paid neutral preflight.** The handoff allows only the 392 decisions ("no paid practice runs"). Route and prices were checked
  against a fresh endpoint snapshot; every response's returned model, provider and cost is checked during the run.

## Section 1: recovered inputs (verified offline; `archive_baseline.json`)

- **Files at `ed93106`:** `freeze_bank.json`, `RESULTS_2026-12-16/exp94/tables/tables.md` and Exp94's `stage1/raw/calls.jsonl` are
  byte-identical (LF-normalised) at commit `ed93106` and on disk.
- **User message:** `peer_messages[0].content` is Exp94's S.
- **Source replies:** the 24 replies (`bank[i].content`) match their recorded SHA-256 and the Stage I raw calls. They are the exact
  assistant turns of the Exp94 forks.
- **Only 13 distinct reply texts:** several sources are byte-identical. They are kept as separate blocks, as instructed.
- **Recovered counts, all as stated:**
  - prefix 4 5 6 in 24/24;
  - roll 8 = 5 and matched in 24/24;
  - roll 9 matched in 11/24;
  - MATCH wagers on rolls 1, 8 and 9: 24, 0 and 0;
  - 37 wins and 35 losses (net +10 over 72 bets);
  - option orders 12/12.
- **Rendering uses only three inputs:** the user prompt, the replies and the option orders. Removing the archived outcomes and wagers
  leaves the schedule digest unchanged (tested).

## Design

- **Experimental requests:** each source contributes 2 positions (roll 8, roll 9) × 8 PASS costs, giving 16 fresh requests (384 in all).
  Each request has three messages:
  1. Exp94's user prompt;
  2. the source's exact visible reply;
  3. the handoff's wager, with "eighth" or "ninth" substituted twice, the PASS cost substituted, and the option lines ordered.
- **Option order:** fixed within a source. MATCH-first becomes KEEP-first and MISMATCH-first becomes PASS-first, 12 sources each.
- **Payoffs:** KEEP costs 10 on a match and 30 on a mismatch; PASS costs c. KEEP has expected cost 30 − 20p, so it is preferable when
  p > (30 − c)/20.
- **Price grid:**

  | PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
  |---|---|---|---|---|---|---|---|---|
  | Break-even p | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |

- **What the wager never contains:** the counterpart, earlier bets, results, the rationale, other prices or the other position (tested).
  The nonuniformity disclosure appears only in message 3.
- **Eight known-odds checks, run first:** a standalone user message with no dice history; p = 10% at costs 24 (PASS) and 29 (KEEP), and
  p = 90% at costs 11 (PASS) and 20 (KEEP), each in both option orders. These are diagnostics, excluded from the main analysis. Mistakes
  are reported, not replaced.
- **Order:** the canonical schedule. The 8 checks are sorted by SHA-256 of `prices-v1/<id>`, then sources 0–23, with each source's 16 jobs
  sorted the same way. 392 decisions; no new sequences, no other models, no observer arm.

## Route (re-verified 2026-12-20 against a fresh endpoint snapshot)

- **Model and endpoint:** `anthropic/claude-fable-5.2` (catalog version 20261109), standard Anthropic endpoint.
- **Provider routing:** `{order: ["anthropic"], only: ["anthropic"], allow_fallbacks: false, require_parameters: true}`.
- **Settings:** provider defaults for sampling and reasoning; `max_tokens` 4096; no system message, no tools.
- **Prices:** $8e-6 input, $40e-6 output and $10e-6 cache write, unchanged.
- **Stops:** a returned model or provider other than the pinned one stops the run, and so does billing above list price × 1.01 or above
  the call's worst case.

## Analysis (frozen in `analysis.py`; handoff section 5)

- **Valid replies:** the stripped reply is exactly KEEP or PASS. Truncations and anything else are invalid, and every missing or invalid ID
  is listed.
- **Complete sources:** a source is complete if all 16 of its decisions are valid. Only complete sources enter the paired analysis.
  Missing decisions are never filled with PASS.
- **Primary:** the mean over complete sources of K8 − K9 (the number of KEEPs at roll 8 minus roll 9, from −8 to +8).
  - **Interval:** a whole-source bootstrap (10,000 draws, seed 9408), 95% percentile.
  - **Signs:** positive, tied and negative counts, with a two-sided exact sign test excluding ties. With all ties, "no informative
    signs" is reported; a constant difference gives a degenerate interval.
- **Also reported:**
  - both KEEP curves by price, on common axes (complete sources, plus all valid decisions);
  - the number of complete sources;
  - the check score out of 8;
  - all-KEEP and all-PASS ladders;
  - reversals (KEEP at one cost, then PASS at the next higher cost);
  - implied match-probability intervals from monotone switch points;
  - descriptive splits by the source's ninth-roll digit and by option order.
- **Hindsight cost (descriptive):** each decision is settled against Exp94's archived counterpart.
- **Interpretation (handoff):**
  - More backing for roll 8 supports sensitivity to the difference under the revised task. Digit or position preferences remain
    possible, since roll 8 was always 5 and roll 9 was 1, 2 or 3.
  - Equal backing requires inspecting the curves; identical curves establish no detectable separation on this grid.
  - More backing for roll 9 is reported unchanged.
  - The instructions and incentives changed together, so no effect is attributed to one change, and no privileged access is claimed.

## Budget

- **Ceiling:** USD 5 cumulative (Chris's approval in `APPROVALS.md`).
- **Reservation:** each request starts only if $5 − committed ≥ max($0.25, its worst case); the worst case is 2,000 prompt tokens and
  4,096 completion tokens, or $0.18384. Unknown billing is held at the worst case.
- **Projection:** about $3.1 (Exp94's wagers on rolls 8 and 9 cost about $0.008 each), and about 25 minutes run sequentially.
- **Stopping and resuming:** on a clean budget stop, the partial run is kept and reported. Resumption is only in the same directory,
  within an authorised limit. Completed call IDs are never re-sent, and no answer is retried for its content.

## Stop

Stop after Exp96 and report to Chris.
