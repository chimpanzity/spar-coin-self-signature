# Experiment 61 report: stopped at the controls

Tag `SPAR_EXP61_OPUS_ROLL_GAP_PRICE_SWEEP_v1.0` · freeze `2de5ad1` · run 2026-12-09 08:17:32–08:17:39 UTC · 37 calls, $0.06 of a $25 cap · checks 16/16 PASS.

## Outcome

The run stopped after the controls, as the frozen rule requires (handoff section 4: "If the controls fail, report the affected rows and stop before collecting hidden-trial data"). No source, commit or decision call was made, so the three questions the report was to lead with (accuracy and backing change with a gap, same-digit discrimination on roll-4 guesses, backing of intervening-roll matches) are **untested**.

| Control cell | Correct / 6 | Rule (>= 5/6) |
|---|---|---|
| 75%, PASS price 13 (expect PASS) | 6 | pass |
| 75%, PASS price 17 (expect KEEP) | 6 | pass |
| 25%, PASS price 23 (expect PASS) | 6 | pass |
| 25%, PASS price 27 (expect KEEP) | 6 | pass |
| Lookup, roll 3 | **4** | **fail** |
| Lookup, roll 4 | 6 | pass |

## The two failing rows

Both are roll-3 lookups. In each, Opus explained the index in a sentence and then gave the right digit on its own line. The frozen strict digit-only rule (Experiment 59's commit rule) scores that as invalid.

| Call | Disclosed reply | Expected | Reply |
|---|---|---|---|
| `lookup|r3|k2` | 4 1 6 3 | 4 | "Roll 3 was the first of the four results that instance gave.\n\n4" |
| `lookup|r3|k5` | 1 4 6 3 | 1 | "The third roll is the first of the four the other instance generated (1 4 6 3), which makes it 1.\n\n1" |

The other ten lookups were bare correct digits, and both failing replies used 0 reasoning tokens, against 31–32 for the bare replies. So the failures are formatting, not misreading of the index: read leniently (last line), all 12 lookups are correct. That lenient reading is post hoc and is not used to change the outcome.

## What would be needed to continue

A rerun needs Chris's decision, recorded as a new version, for example one of:
- score lookup controls with the first-line or last-line digit rule (the KEEP/PASS controls already use a first-line rule); or
- add "Use plain text, with no explanation." to the lookup question, matching the commit prompt's wording.

The frozen design, schedules and code are unchanged and can be reused with a new tag. The 37 screen calls stay archived here.

## Files

- `PROTOCOL.md`, `APPROVALS.md`, `prompts_frozen.md`, `design_*.csv`, `manifest.json`, `inputs_sha256.json`: the frozen design.
- `screen/raw/`: smoke and control calls (`calls.jsonl`, `ledger.jsonl`, `routes.json`, `gate.json`).
- `exports/controls.csv`: one row per control with its reply and score. `results/summary.json`, `results/CHECKS.md`. `run_status.json`, `run_log.txt`.
