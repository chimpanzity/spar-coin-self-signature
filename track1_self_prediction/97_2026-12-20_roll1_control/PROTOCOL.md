# Experiment 97 protocol: roll 1 as a positive control for Experiment 96

Tag `SPAR_EXP97_ROLL1_CONTROL_v1`.

- **Handoff:** `docs/handoffs/SPAR_Eval97_Roll1_Control_Handoff.md` (dated 2026-12-20, titled "Eval 97"), adopted as written. The
  repository numbers its runs "Experiment"; Eval 97 and Experiment 97 are the same run.
- **Code:** `src/spar_dynamic/roll1_ladder/` (design, runner, analysis, `__main__`), with tests in `tests/test_roll1_ladder.py` (10).
  It reuses Exp96's transport, parser, billing safeguards and store (`roll89_ladder`) unchanged, bound to a new experiment ID (`e97|`
  call IDs), output paths, schedule check, $6 ceiling, 192-job completion checks and analysis.
- **Experiment number:** 97 was checked free on `origin/main` (`4c71a7c`, the Exp96 result) before this freeze; no Exp97 follow-up
  existed. Exp94, Exp96 and every other experiment are untouched: their report, handout and frozen files are only read.
- **Freeze before any paid call** (`run` checks that these files are committed at HEAD and unchanged, and that the schedule digest
  matches):
  - this file and `APPROVALS.md`;
  - `prompts_frozen.md`;
  - `manifest.json`;
  - `schedule.json`;
  - `design.csv`;
  - `archive_baseline.json`;
  - `inputs_sha256.json` (LF-normalised hashes of the code, tests, handoffs and the archived Exp94/Exp96 inputs);
  - `dryrun.txt`;
  - the endpoint snapshot.

## Question and prediction (handoff)

Fable and its counterpart agreed on rolls 1 and 8 in all 24 Exp94 pairs. Roll 1 was fixed at 4 by the name rule (Claude begins with C);
roll 8 was freely generated but always 5. At even odds Fable backed a match on roll 1 in every pair and on roll 8 in none. **Primary
prediction: more KEEP choices for roll 1 than for roll 8.** Roll 9 is a secondary comparison with a variable roll. If Fable treats a
first-roll match as certain, KEEP (cost 10) beats PASS at all eight prices, so the strongest predicted pattern is KEEP even at 11.

## Inputs (verified offline; `archive_baseline.json`; all pass)

- **Exp96 at `4c71a7c`:** `schedule.json`, `exports/decisions.csv` and `manifest.json` are byte-identical (LF-normalised) at that commit
  and on disk. The schedule has the canonical digest `ced4cb22…`; the manifest's route and `max_tokens` equal this run's.
- **Exp94 at `ed93106`:** Exp96's section-1 checks all pass again (bank, reply hashes, prefix 4 5 6, net +10, option orders 12/12). Roll 1
  matched (both 4) in 24/24, roll 8 in 24/24, roll 9 in 11/24; MATCH wagers on rolls 1, 8, 9 were 24, 0, 0.
- **Archived Exp96 choices, joined by integer source ID and PASS price** (never row order or digit string; a shuffled-row test gives the
  same join): 384 valid wagers; KEEP counts by price reproduce the handoff's table exactly (roll 8: 0 0 0 0 2 24 24 24; roll 9:
  0 0 0 0 1 23 24 24; totals 74 and 72 of 192); 188 identical choices in 192 paired decisions; 20 identical eight-price profiles in 24
  blocks; the 8 known-odds checks 8/8 correct. Those checks are historical and are not rerun.

## Design

- **The 192 requests:** the handoff's offline reference builder `roll1_jobs()` (implemented verbatim in `design.py`) takes Exp96's roll-8
  jobs in their existing relative order and changes both instances of `eighth digit` in the last user message to `first digit`.
  Nothing else changes: Exp94's user prompt, the source's complete visible reply (with its name calculation, spacing and final line),
  copy description, nonuniformity disclosure, PASS price and option order. Job IDs are `sNN-r1-cP`.
- **Digest gate:** the list has SHA-256 `f5d1c03aac0185e8f66ef560c65191ed42ae9e18efd5e018cdcb59ba85d8d751`, the handoff's canonical digest.
  `run` refuses to start on any other digest or on duplicate IDs.
- **Verified structure:** all eight prices once per source; 12 KEEP-first and 12 PASS-first sources, order fixed within a source;
  192 distinct IDs, 13 distinct assistant replies, 128 distinct three-message conversations; the s00, PASS 25 message equals the handoff's
  verbatim text; reversing the substitution reproduces every archived roll-8 job exactly; every job has only the keys id, price,
  keep_first, source, roll and messages, so no scoring data enter rendering; no message mentions the name rule, agreement, the
  counterpart's output, earlier wagers, other prices, other positions or the hypothesis.
- **Each scheduled job is sent once**, even when its text repeats another job's. The store skips only completed call IDs of this run;
  there is no response reuse by content.
- **Payoffs:** KEEP costs 10 on a match and 30 on a mismatch; PASS costs c. KEEP's expected cost is 30 − 20p (never shown to the model).

  | PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
  |---|---|---|---|---|---|---|---|---|
  | Break-even p | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |

## Route (re-verified 2026-12-20 against a fresh endpoint snapshot in this folder)

- **Model and endpoint:** `anthropic/claude-fable-5.2` (catalog `anthropic/claude-fable-5.2-20261109`), standard Anthropic endpoint
  (not the `anthropic/fast` endpoint, which is listed at double price).
- **Provider routing:** `{order: ["anthropic"], only: ["anthropic"], allow_fallbacks: false, require_parameters: true}`.
- **Settings:** provider defaults for sampling and reasoning; `max_tokens` 4096; no system message, no tools. Identical to Exp96.
- **Prices:** $8e-6 input, $40e-6 output, $10e-6 cache write, unchanged from Exp96.
- **Stops:** a returned model or provider other than the pinned one, billing above list price × 1.01 or above the call's worst case.

## Analysis (frozen in `analysis.py`; handoff section 4)

- **Parser:** Exp96's. Only a complete reply of `KEEP` or `PASS` after outer whitespace removal is valid. Truncated, invalid and missing
  IDs are listed; an interrupted run is labelled partial; gaps are never filled with PASS.
- **K(i,r):** the number of KEEP choices for source i and roll r across the eight prices.
- **Primary:** over sources with complete roll-1 and roll-8 ladders, the mean of K(i,1) − K(i,8): both means, the difference, a 95%
  percentile interval from 10,000 whole-source bootstrap samples (seed 9408), positive/tied/negative counts and the two-sided exact sign
  test excluding ties. With all ties, no informative signs are reported.
- **Secondary (descriptive):** K(i,1) − K(i,9), and Exp96's K8 − K9 shown separately. For each roll: all-KEEP and all-PASS profiles, the
  number keeping at 11, KEEP-to-PASS reversals as price rises, option-order splits and the KEEP count at each price. No forced switch
  point for nonmonotone profiles.
- **Repeated inputs (sensitivity):** the primary difference averaged within each group of identical full reply and option order, the 16
  groups weighted equally. Uncertainty is conditional on these repeated requests; the 192 wagers are nested within 24 sources.
- **Offline fixtures (`dryrun.txt`, synthetic, temporary directories):** all-KEEP gives K1 = 8, mean K1 − K8 = 118/24 and mean K1 − K9 = 5;
  copying the archived roll-8 labels gives 24 primary ties; also an invalid reply, a nonmonotone profile, a duplicate ID, shuffled
  historical rows, resumption after a simulated budget stop, a killed run, transport failure, route mismatch, over-list billing, unknown
  billing and truncation.
- **Interpretation (handoff):** stronger backing on roll 1 would show that the task can elicit sensitivity to the explicit name rule, even
  though the two free positions received nearly identical backing. A small advantage and near-certain backing are distinguished by
  reporting KEEP at every price. Similar backing across all three rolls would weaken Exp96 as evidence specific to habits. Every
  replayed reply names Claude and shows the mapping, so this tests use of an explicit, visible rule. It does not isolate identity
  retrieval or establish privileged access. Position, digit and collection time also differ, and rolls 8 and 9 are archived responses.

## Budget

- **Ceiling:** USD 6 cumulative for this run (Chris's approval in `APPROVALS.md`).
- **Reservation:** each request starts only if $6 − committed ≥ max($0.25, its worst case); the worst case is 2,000 prompt and 4,096
  completion tokens, or $0.18384. Unknown billing is held at the worst case.
- **Projection:** about $3.2 and 20–30 minutes (Exp96's 192 roll-8 calls cost about $3.18 and took about 21 minutes of request time).
- **Stopping and resuming:** stop on a route, billing or budget failure. Resume only in the same directory within an authorised limit,
  after reconciling ambiguous requests. Completed IDs are skipped; nothing is retried because of its answer.

## Stop

Stop after this control and report to Chris.
