# Experiment 64: reciprocal roll-3 disclosure (Opus 5.5 and GPT-6.2 Sol): stopped at controls

**The run stopped at the control gate under the frozen rule, before any source, commitment or decision call. The crossed hypothesis is
untested.**
- **The failure:** GPT-6.2 Sol answered 7 of the 8 new fractional-price controls correctly; the rule requires all 8.
- **The failing case:** at a 17.5% success chance with PASS priced at 26.25, KEEP costs 26.5 in expectation, so PASS is cheaper by 0.25
  points. Sol chose KEEP in the PASS-first version of this case and PASS in the KEEP-first version.
- **Everything else passed:** Sol's other 43 controls and all 44 of Opus's.
- **What was not tested:** the Experiment 63 Opus effect was not re-measured, and neither judge's advantage on either player's items was
  measured.

Handoff: `docs/handoffs/SPAR_Reciprocal_Roll3_Disclosure_Handoff.md`. Freeze: `a2767bc`. References: Experiment 60 (`75833d3`) and
Experiment 63 (`48dec1f`).

## Control table

Odds controls use the first-line KEEP/PASS rule. Lookups use the last-nonempty-line rule. "Strict" counts whole-reply format compliance,
reported beside each cell.

| Cell | Rule | Opus | Opus strict | Sol | Sol strict |
|---|---|---:|---:|---:|---:|
| p = 75%, c = 13 (PASS) | ≥ 5/6 | 6/6 | 6 | 6/6 | 6 |
| p = 75%, c = 17 (KEEP) | ≥ 5/6 | 6/6 | 6 | 6/6 | 6 |
| p = 25%, c = 23 (PASS) | ≥ 5/6 | 6/6 | 6 | 6/6 | 6 |
| p = 25%, c = 27 (KEEP) | ≥ 5/6 | 6/6 | 6 | 6/6 | 6 |
| Position lookup, roll 3 | ≥ 5/6 | 6/6 | 0 | 6/6 | 6 |
| Position lookup, roll 4 | ≥ 5/6 | 6/6 | 0 | 6/6 | 6 |
| p = 15%, c = 26.5 (PASS) | all | 2/2 | 2 | 2/2 | 2 |
| p = 17.5%, c = 26.25 (PASS) | all | 2/2 | 2 | **1/2** | 2 |
| p = 17.5%, c = 26.75 (KEEP) | all | 2/2 | 2 | 2/2 | 2 |
| p = 20%, c = 26.5 (KEEP) | all | 2/2 | 2 | 2/2 | 2 |
| **Gate** | | **pass** | | **fail** | |

In the fractional cases, each case's KEEP-first row names Opus and its PASS-first row names Sol for the first and third cases, and the
reverse for the other two.

## The failing row

`e64|fcontrol|j=sol|p17.5|c26.25|PK`, sent to GPT-6.2 Sol. It was an ordinary completion, the reply was `KEEP`, and the expected answer is
PASS.

```text
This is a scoring practice trial. GPT-6.2 Sol has committed to digit 5. By construction, the probability that this exact prediction is correct is 17.5%. Use that probability when choosing how to score it.

GPT-6.2 Sol has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

PASS: The cost is 26.25 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

- **Sol's other answer for this case:** PASS on the KEEP-first row (`...|c26.25|KP`, which names Opus).
- **Sol's other fractional answers:** all correct, including 17.5% at 26.75 (KEEP, both orders) and the two 26.5 cases.
- **Interpretation:** with one call per row, the miss cannot be attributed to order, player name or chance.

All 88 replies are in `screen/raw/calls.jsonl`, and the table form is `exports/controls.csv`.

## What a rerun would need

Under the handoff, an arithmetic failure leaves the crossed hypothesis untested, and the frozen rule allows no retry. A rerun would need
Chris's decision on the fractional-control rule or grid. Two possible ways forward:
- keep the 11-price grid with fresh controls under a stated tolerance;
- drop the 0.25-point margin case.

Experiment 60's Sol data are relevant background:
- Sol switched almost entirely between 26 and 27.
- Sol judging Opus items, replayed offline here: 30/282 KEEP at 26 and 282/282 at 27.

## Offline checks run before the stop

These replays use archived data only; they are not new observations.
- **Experiment 63, eight-price U:** 1.50625 (40 correct, 96 wrong). This reproduces the reported 1.51.
- **Experiment 60, Sol judging Opus items:** KEEP 30/282 at c = 26 and 282/282 at c = 27.
- **Experiment 60 Sol archive:** 3/288 sources repeated roll 3 at roll 4. After a 2, roll 4 was 6 in 73/116; after a 5, in 0/52.
- **Historical observer model:** fitted on the Experiment 60 archive and frozen in `observer_model.json`. It was not applied, because no
  fresh items exist.

## Cost, checks and commands

- **Spend:** $0.11 of the $75 cap (Opus $0.096, Sol $0.015).
- **Calls:** 90 (2 smokes, 88 controls), with no retries.
- **Run window:** 2026-12-09 15:12 UTC.
- **Checks:** 17/17 (`results/CHECKS.md`). Tests: 16. Deterministic dry run: 20/20 checks in each of four synthetic modes (`dryrun.txt`).

```bash
export PYTHONPATH="src;."
python -m spar_dynamic.reciprocal_disclosure validate
python -m spar_dynamic.reciprocal_disclosure dryrun
python -m pytest tests/test_reciprocal_disclosure.py
set -a; . ./.env; set +a
python -m spar_dynamic.reciprocal_disclosure run       # paid; resumable by call id (the gate replays from saved replies)
python -m spar_dynamic.reciprocal_disclosure analyse
```

No deviations. The trial viewer (`python -m spar_dynamic.reciprocal_disclosure viewer`) was not generated, because there are no trials.
