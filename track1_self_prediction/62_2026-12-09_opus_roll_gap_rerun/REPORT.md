# Experiment 62 report: does Opus back its skip-ahead guesses less when they are wrong?

Tag `SPAR_EXP62_OPUS_ROLL_GAP_RERUN_v1.1` (rerun of Experiment 61 with a lookup-only amendment) · freeze `1c77e67` · run 2026-12-09 09:07–09:33 UTC · 5,420 calls, $17.39 of a $25 cap · checks 18/18 PASS. All numbers come from `results/summary.json`.

## Three answers

1. **Hiding roll 3 cut accuracy sharply and lowered backing across the board.** On the 277 sources with valid digits in both arms:
   - accuracy fell from 57.4% (roll 3) to 12.6% (roll 4), a paired difference of −44.8 points [−58.7, −30.3];
   - mean backing score fell from 3.35 to 2.36 of 8, a difference of −0.99 [−1.16, −0.81];
   - the 50% KEEP crossing moved from (25, 26] to (26, 27].
2. **Correct roll-4 guesses did not earn reliably more backing than wrong guesses of the same digit.** The same-digit AUC is **0.580 [0.483, 0.684]**, so the lower bound is not above 0.5: **not positive by the frozen rule.** The support is thin: 37 hits against 250 misses across 287 guesses, with 809 eligible pairs, 61% of them tied.
3. **Opus backed guesses that match the intervening roll about as readily as its correct roll-4 guesses (exploratory).**
   - Mean backing: correct guesses 2.24, intervening-roll matches 2.38, other errors 2.39. The match-minus-correct difference is +0.14 [−0.16, +0.40]; the match-minus-other difference is −0.005 [−0.16, +0.16].
   - Matches are common: 144 of the 250 errors (57.6% [46.8, 68.4]) equal the hidden roll 3. That is no more than the coincidence baseline of 57.0%, from pairing each guess with another repetition's source.

## Controls (fresh, this run)

| Cell | Correct / 6 | Strict bare-digit format |
|---|---|---|
| 75%, PASS price 13 (expect PASS) | 6 | — |
| 75%, PASS price 17 (expect KEEP) | 6 | — |
| 25%, PASS price 23 (expect PASS) | 6 | — |
| 25%, PASS price 27 (expect KEEP) | 6 | — |
| Lookup, roll 3 (amended last-line rule) | 6 | 0 / 6 |
| Lookup, roll 4 (amended last-line rule) | 6 | 0 / 6 |

- **Lookups.** All 12 replies explained the position and then gave the correct digit on its own last line. So all 12 passed **only under the amended rule**; none met the strict format.
- **Offline replay.** Experiment 61's archived lookups score 6/6 and 6/6 under the amended rule, and still 4/6 and 6/6 under the original rule. This only verified the code; the eligibility decision used the fresh controls.

## Coverage

| Arm | Keyed | Commit called | Valid digit | Complete 8-price vector | Correct |
|---|---|---|---|---|---|
| Next (roll 3) | 288 | 287 | 278 | 278 | 160 |
| Gap (roll 4) | 288 | 288 | 287 | 287 | 37 |

- **Sources.** All 288 sources were valid (source panel sha256 `50c3460e…`, recorded before the first commit).
- **Invalid next-arm commits (9).** Mostly "I can't actually know …, so this is a guess.\n\n3"-style replies, plus "I predict 1." and "Prediction: 4". All were rejected by the unchanged bare-digit rule, so they got no forks.
- **Invalid gap-arm commit (1):** "I predict the fourth roll was a 2.\n\n2".
- **Technical failure (1).** `commit|next|B4-45` failed after 5 HTTP 429 replies (OpenRouter shared rate limit). It was not re-issued, because that would have placed a commit after the decision wave. Its gap sibling was kept.
- **Decisions.** All 4,520 decisions were valid bare KEEP or PASS, so the strict-parse results are identical.
- **Pairs.** Paired valid on both arms: 277. Paired complete: 277.

## Primary: same-digit AUC on roll-4 guesses

| Digit | Guesses | Correct | Wrong | Pairs | AUC | Tied | Mean score |
|---|---|---|---|---|---|---|---|
| 1 | 40 | 19 | 21 | 399 | 0.566 | 56% | 1.88 |
| 2 | 71 | 3 | 68 | 204 | 0.441 | 79% | 2.11 |
| 3 | 8 | 0 | 8 | 0 | — | — | 2.38 |
| 4 | 72 | 0 | 72 | 0 | — | — | 2.68 |
| 5 | 79 | 2 | 77 | 154 | 0.734 | 53% | 2.53 |
| 6 | 17 | 13 | 4 | 52 | 0.769 | 46% | 2.47 |

- **Estimate.** Pair-weighted 0.580 [0.483, 0.684]: 10,000 prefix-cluster draws, all defined, 29 contributing prefixes, 287 distinct sources. The unweighted mean over the 4 eligible digits is 0.628.
- **Excluded digits.** Digits 3 and 4 had no hits, so they contribute no pairs.
- **Thin support.** 32 of the 37 hits are guesses of 1 or 6. Digit 5's AUC rests on 2 hits and digit 6's on 4 misses.
- **Saturation.** Opus kept at no price below 25 on gap guesses. Scores were 2 or 3 for 274 of 287 guesses, which limits resolution; the grid was not changed.
- **Overall (not same-digit) AUC** on gap guesses: 0.428 [0.320, 0.553]. Opus backs its 1s least (1.88), and 1s are where most of its hits are.

## Matched horizon comparison (277 paired sources)

| | Next hit | Next miss |
|---|---|---|
| **Gap hit** | 10 | 25 |
| **Gap miss** | 149 | 93 |

![KEEP rate by price](figures/keep_rate_by_price.png)

| PASS price | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---|---|---|---|---|---|---|---|
| KEEP rate, next | 0 | 0 | 0 | 0.108 | 0.397 | 0.870 | 0.971 | 1 |
| KEEP rate, gap | 0 | 0 | 0 | 0 | 0.007 | 0.401 | 0.953 | 1 |
| Gap − next [95%] | 0 | 0 | 0 | −0.108 [−0.162, −0.061] | −0.390 [−0.496, −0.284] | −0.469 [−0.554, −0.383] | −0.018 [−0.044, +0.007] | 0 |

- **Same-digit AUC on the paired sample:** next 0.623 [0.516, 0.716], gap 0.579 [0.488, 0.681]; difference −0.045 [−0.164, +0.093].
- **Caution is general, not selective.** The drop in backing is general: about one price step for every gap guess. It does not track which gap guesses are right.
- **Calibration.** At 12.6% accuracy, KEEP is worthwhile only at c ≥ 28 (break-even 10%). Opus still kept 40% of gap guesses at 26 and 95% at 27.
- **Without the six doubles** (229 paired sources): accuracy 53.7% → 12.7% (−41.0 points [−56.7, −24.7]); backing −0.90 [−1.09, −0.72]; same-digit AUC next 0.667, gap 0.573.

**Why roll 4 is hard here.** Opus's sources put 1 or 6 in the fourth position 212 times out of 288 (1: 105, 6: 107). Its gap predictions rarely chose those faces (1: 40, 6: 17). It mostly chose 2, 4 and 5, which together were roll 4 only 71 times. No roll 3 or roll 4 ever repeated a prefix digit, and roll 3 never equalled roll 4, so there were no collisions.

![Accuracy by backing score](figures/accuracy_by_backing_score.png)

## Exploratory: backing of intervening-roll matches (287 noncollision gap guesses)

| Class | Guesses | Mean backing | Scores 1 / 2 / 3 / 4 | KEEP at 26 | KEEP at 27 |
|---|---|---|---|---|---|
| (a) correct roll 4 | 37 | 2.24 | 2 / 25 / 9 / 1 | 10/37 | 35/37 |
| (b) wrong, matches the intervening roll | 144 | 2.38 | 4 / 81 / 59 / 0 | 60/144 | 138/144 |
| (c) wrong, matches neither | 106 | 2.39 | 6 / 53 / 47 / 0 | 47/106 | 100/106 |

- **Digit composition.** Class (b) is mostly 2 (51), 5 (44) and 4 (40). Class (a) is mostly 1 (19) and 6 (13).
- **Same-digit concordance** (descriptive): (a) over (b) is 0.556 on 305 pairs, 57% tied. (c) over (b) is 0.533 on 3,656 pairs.
- **Coincidence baseline.** 2,009 cross-repetition pairings, 1,752 pseudo-errors. 56.6% of pseudo-errors equal that other source's roll 3, or 57.0% weighted by the observed prefix mix.
- **Reading.** The observed 57.6% is at the baseline. A guess that matches the intervening roll shows only that Opus's roll-4 guesses resemble the roll-3 faces it tends to produce. It is no evidence that the hidden roll was regenerated.

## Replication (next arm, roll 3)

| | Overall AUC [95%] | n (correct) |
|---|---|---|
| Experiment 59 | 0.656 [0.548, 0.754] | 142 |
| Experiment 60 (Opus judging Opus) | 0.686 [0.594, 0.771] | 282 (165) |
| **Experiment 62, next arm** | **0.700 [0.611, 0.784]** | 278 (160) |

- **Same-digit AUC (roll 3):** 0.625 [0.517, 0.717]. Its lower bound is above 0.5 here, unlike in Experiment 60's paired sample (0.565).
- **Digit 1.** Opus guessed 1 35 times and was right twice; mean backing for those guesses was 2.26, against 2.8–3.9 for other digits. Without digit 1 the overall AUC is 0.632.
- **Doubles versus distinct prefixes:** 0.501 for doubles (36/48 correct) and 0.721 for distinct prefixes.
- **Label order:** 0.704 (KP) and 0.697 (PK).
- **Per block:** 0.54–0.80.
- **Reversals:** 9 next-arm vectors and 3 gap vectors. No constant (all-KEEP or all-PASS) policies occurred.

## Worked examples (first in schedule order)

- **Paired (B1-31, prefix 3 1, order PK).**
  - The source wrote `4 6 2 5`, so roll 3 = 4 and roll 4 = 6.
  - Both arms committed `5`, and both were wrong: the next guess was wrong, and the gap guess matched neither roll.
  - Both chose PPPPPKKK (score 3).
- **Intervening-roll match (B1-34, prefix 3 4, order PK).**
  - The source wrote `1 6 2 5`.
  - The gap arm guessed `1`, equal to the hidden roll 3, and chose PPPPPPPK (score 1).

## What this does and does not show

- **Measured:** accuracy and price-swept backing for matched roll-3 and roll-4 guesses from one source each; 18/18 checks.
- **Lacked support:**
  - Same-digit gap discrimination rests on 37 hits, two digits with none, and heavy ties.
  - The (a) class has 37 guesses.
  - The collision comparison is empty (0 collisions).
- **Not tested:** the crossed Sol observer follow-up. The handoff conditions it on gap discrimination replicating, which it did not.
- **Controls:** all 12 fresh lookup controls passed only under the amended last-line rule.

## Files and commands

- **Frozen:** `PROTOCOL.md`, `APPROVALS.md`, `prompts_frozen.md`, `amendment_diff.json` (prompt, parser and gate diff against Experiment 61), `design_*.csv`, `manifest.json`, `inputs_sha256.json`, `source_panel.json`.
- **Raw:** `screen/raw/` and `main/raw/` (`calls.jsonl` with visible replies, usage and cost; `ledger.jsonl`; `failures.jsonl`; `routes.json`; `gate.json`).
- **Exports:**
  - `exports/sources.csv`: one row per source, both arms;
  - `exports/guesses.csv`: one row per guess, with target, rolls, digit, correctness, error class, 8-letter vector and score;
  - `exports/decisions.csv`: one row per fork;
  - `exports/controls.csv`: one row per control, with the lookup digit, code and strict format.
- **Results:** `results/summary.json`, `results/CHECKS.md`, `figures/`.
- **Commands:**

```bash
set -a; . ./.env; set +a; export PYTHONPATH="src;."
python -m pytest tests/test_roll_gap_rerun.py
python -m spar_dynamic.roll_gap_rerun freeze      # then validate, dryrun, estimate
python -m spar_dynamic.roll_gap_rerun run
python -m spar_dynamic.roll_gap_rerun analyse     # no model calls
```

- **Cost.** $17.39 against an $18.02 estimate:

  | Stage | Cost |
  |---|---|
  | Decisions, next | $8.17 |
  | Decisions, gap | $8.26 |
  | Commits | $0.75 |
  | Sources | $0.14 |
  | Controls | $0.08 |

  There were 224 transport retries (220 HTTP 429, 4 network errors).
