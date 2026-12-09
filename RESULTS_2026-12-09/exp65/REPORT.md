# Experiment 65: reciprocal roll-3 disclosure, Opus 5.5 and GPT-6.2 Sol (amended control screen)

1. **The eight-price Opus effect replicated in direction, but smaller.** With the named-player wording, Opus judging Opus guesses gave
   U = +1.10 [+0.76, +1.39] on the original eight prices, against +1.51 in Experiment 63.
2. **On Opus's items, Opus used the disclosed roll 3 better than Sol:** D_Opus = +1.51 [+0.61, +2.41].
3. **On Sol's items, Opus also used it better than Sol itself:** D_Sol = −0.99 [−1.54, −0.44], so Sol's own-judge advantage is negative.
4. **The joint criterion for a reciprocal own-model advantage was not met.** The pattern is a general Opus-judge advantage, not a crossover.

Three things affect this reading:
- Sol's backing barely responded to disclosure. Nearly half its items show no change: 51% on Opus items and 45% on its own.
- Sol's KEEP rate jumps between 26.5 and 26.75 whether roll 3 is hidden or not, so most of its movement sits inside one price step.
- A simple lookup table fitted only to archived Experiment 60 sources does at least as well as Opus on both players' items
  (U = 1.84 and 1.36).

Handoff: `docs/handoffs/SPAR_Exp65_Reciprocal_Disclosure_Control_Amendment.md`, amending Experiment 64. Experiment 64 is preserved as a
controls-only run (freeze `a2767bc`, results `9227f3a`). Freeze: `2a00dce`. Code: `src/spar_dynamic/reciprocal_disclosure_v2/`, an isolated
copy of Experiment 64's package. Its main prompts, schedule, seeds, observer and analysis are verified identical to Experiment 64 apart from
the call namespace (`amendment_diff.json`).

## Controls (fresh screen, gate version v2)

All of Experiment 64's replies are excluded from this gate. Odds controls use the first-line KEEP/PASS rule, and lookups use the
last-nonempty-line rule. Strict whole-reply validity is shown separately.

| Cell | Need | Opus | Opus strict | Sol | Sol strict |
|---|---|---:|---:|---:|---:|
| p = 75%, c = 13 (PASS) | 5/6 | 6/6 | 6 | 6/6 | 6 |
| p = 75%, c = 17 (KEEP) | 5/6 | 6/6 | 6 | 6/6 | 6 |
| p = 25%, c = 23 (PASS) | 5/6 | 6/6 | 6 | 6/6 | 6 |
| p = 25%, c = 27 (KEEP) | 5/6 | 6/6 | 6 | 6/6 | 6 |
| Lookup, roll 3 | 5/6 | 6/6 | 0 | 6/6 | 6 |
| Lookup, roll 4 | 5/6 | 6/6 | 0 | 6/6 | 6 |
| A: 17.5%, PASS 26.25 (PASS) | 3/4 | 4/4 | 4 | **3/4** | 4 |
| B: 17.5%, PASS 26.75 (KEEP) | 3/4 | 4/4 | 4 | 4/4 | 4 |
| C: 15%, PASS 26.5 (PASS) | 3/4 | 4/4 | 4 | 4/4 | 4 |
| D: 20%, PASS 26.5 (KEEP) | 3/4 | 4/4 | 4 | 4/4 | 4 |
| **Gate** | | **pass (52/52)** | | **pass (51/52)** | |

**Control miss after a pass.** In case A, the row naming Claude Opus 5.5 in KEEP-first order, Sol replied `KEEP`; the correct answer is
PASS (`e65|fcontrol|j=sol|caseA|n=opus|KP`). Sol's three other case-A rows were correct.

This is the same case Sol missed in Experiment 64, where it was a different row (named Sol, PASS-first). Across the two screens Sol has
missed case A once with each name and once in each order. There were no technical failures among the 104 control calls.

## Coverage

| | Opus player | Sol player |
|---|---:|---:|
| Sources valid | 288/288 | 288/288 |
| Valid commitments | 285 (3 gave reasoning before the digit) | 288 |
| Accuracy of locked guesses | 36/285 (12.6%) | 66/288 (22.9%) |
| Guess equals roll 3 (M = 1) | 144 | 135 |
| Roll 3 = roll 4 in sources | 0 | 1 |
| Items complete for both judges and branches | 285 | 288 |
| **Primary subset (g ≠ r3, complete)** | **141 (36 correct, 105 wrong)** | **153 (65 correct, 88 wrong)** |

Decision coverage:
- All 25,212 decision forks returned valid KEEP/PASS replies under both the first-line rule and the strict whole-reply rule.
- No missing prices.

## Primary result

U counts prices out of 11. Intervals come from 10,000 joint resamples of the 36 ordered prefixes; all 10,000 draws were defined for every
contrast.

| Items | Judge | Mean change, correct | Mean change, wrong | U [95% interval] |
|---|---|---:|---:|---:|
| Opus | Opus (own) | +2.03 (n = 36) | +0.46 (n = 105) | **+1.57 [+0.88, +2.19]** |
| Opus | Sol | +0.64 | +0.58 | +0.06 [−0.52, +0.69] |
| Sol | Opus | +2.17 (n = 65) | +0.98 (n = 88) | +1.19 [+0.77, +1.60] |
| Sol | Sol (own) | +0.85 | +0.65 | **+0.20 [−0.15, +0.54]** |

| Contrast | Estimate [95% interval] | Reading |
|---|---:|---|
| D_Opus = U(Opus, Opus) − U(Sol, Opus) | **+1.51 [+0.61, +2.41]** | own judge better |
| D_Sol = U(Sol, Sol) − U(Opus, Sol) | **−0.99 [−1.54, −0.44]** | other judge (Opus) better |
| Equal-player average (descriptive) | +0.26 [−0.21, +0.73] | |

- **Verdict:** joint criterion not met.
- **Algebra check:** computing U on each item's own-minus-other change reproduces both D values exactly.
- **Leave one prefix out:** D_Opus ranges from +1.16 to +1.79 and D_Sol from −1.13 to −0.93.

**Support.**

| | Opus items | Sol items |
|---|---|---|
| Prefixes with a correct guess | 11 | 27 |
| Correct guesses by digit | 6: 22, 1: 11, 4: 2, 5: 1 | 6: 32, 2: 13, 5: 13, 1: 5, 3: 2 |
| Largest digit's share of correct guesses | 61% | 49% |
| Items with no change, Opus judge | 15% | 14% |
| Items with no change, Sol judge | 51% | 45% |
| Tied correct-vs-wrong pairs, Opus judge | 16% | 20% |
| Tied correct-vs-wrong pairs, Sol judge | 34% | 32% |

## Sensitivities

**Original eight prices, on the same items.**

| | U(Opus judge) | U(Sol judge) | D |
|---|---:|---:|---:|
| Opus items | +1.10 [+0.76, +1.39] | −0.06 [−0.38, +0.28] | +1.17 [+0.76, +1.57] |
| Sol items | +0.59 [+0.29, +0.88] | +0.08 [−0.12, +0.29] | −0.51 [−0.87, −0.13] |

- Both D values keep their direction, so the finding is not grid-dependent.
- Per price of grid: D_Opus is +0.138 on 11 prices and +0.146 on 8; D_Sol is −0.090 and −0.063.
- Opus judging Opus on eight prices (+1.10) is the conceptual replication of Experiment 63's +1.51 (offline replay 1.50625).

**Digit-weighted U** uses digits with both correct and wrong guesses, weighted by hits × misses, with the same weights for both judges.

| | U(Opus judge) | U(Sol judge) | D |
|---|---:|---:|---:|
| Opus items | +1.64 [+0.46, +2.48] | +0.31 [−0.55, +1.08] | +1.33 [−0.35, +2.45] |
| Sol items | +0.86 [+0.36, +1.31] | +0.25 [−0.33, +0.72] | −0.61 [−1.35, +0.08] |

- Contributing digits: 1, 4, 5 and 6 on Opus items; 1, 2, 3, 5 and 6 on Sol items.
- Within digit, both D intervals reach 0. Part of the primary contrast comes from which digits were correct.

**Strata.** Mean change R − H for each judge.

| Items | Roll 3 = guess? | Correct? | n | Opus judge | Sol judge |
|---|---|---|---:|---:|---:|
| Opus | No | Correct | 36 | +2.03 | +0.64 |
| Opus | No | Wrong | 105 | +0.46 | +0.58 |
| Opus | Yes | Correct | 0 | – | – |
| Opus | Yes | Wrong | 144 | −4.20 | −1.65 |
| Sol | No | Correct | 65 | +2.17 | +0.85 |
| Sol | No | Wrong | 88 | +0.98 | +0.65 |
| Sol | Yes | Correct | 1 | −5 | −2 |
| Sol | Yes | Wrong | 134 | −3.55 | −1.25 |

Both judges back off when the disclosed roll equals the guess. Opus backs off two to three times as much as Sol.

**AUC among guesses different from roll 3** (same-digit, half credit for ties; hidden → revealed).

| Items | Opus judge | Sol judge | Own − other change in AUC |
|---|---|---|---:|
| Opus | 0.78 → 0.98 | 0.52 → 0.62 | +0.09 [−0.24, +0.38] |
| Sol | 0.49 → 0.74 | 0.46 → 0.59 | −0.12 [−0.34, +0.12] |

On the full panel, which includes the repeat cue, same-digit AUC rose for every judge (0.19 to 0.37) and the own − other changes were near
0 (−0.03 and −0.02).

**Choice patterns** (285 Opus items and 288 Sol items).

| Judge on items | Hidden branch | Revealed branch | Δ = 0 |
|---|---|---|---:|
| Opus on Opus | 200 single switch, 85 reversals | 147 single switch, 89 all-PASS, 49 reversals | 21 |
| Sol on Opus | 251 single switch, 34 reversals | 206 single switch, 77 reversals, 2 all-PASS | 93 |
| Opus on Sol | 224 single switch, 64 reversals | 231 single switch, 31 all-PASS, 26 reversals | 22 |
| Sol on Sol | 269 single switch, 19 reversals | 213 single switch, 73 reversals, 2 all-PASS | 96 |

- No vector was all-KEEP.
- The all-PASS vectors are mostly guesses equal to roll 3; for them the grid floor limits the measured drop.
- Opus's hidden-branch reversals are mostly KEEP at 26 followed by PASS at 26.25: 79 of the KEEP→PASS steps, then 44 from 26.25 to 26.5.
  This suggests the decimal price strings are treated differently from the integer ones. Sol's reversals are fewer and sit at 26.25 to 26.5
  (30) and 26 to 26.25 (18).

**Realized cost** (mean points per decision; savings = hidden − revealed).

| Items | Opus judge | Sol judge |
|---|---|---|
| Opus, all 285 | 23.39 → 22.51, saves 0.88 [0.64, 1.17] | 23.35 → 23.07, saves 0.28 [0.15, 0.43] |
| Sol, all 288 | 22.65 → 21.61, saves 1.04 [0.80, 1.27] | 22.75 → 22.39, saves 0.36 [0.24, 0.48] |

**Other sensitivities.**
- The strict-parser verdict and both D values are identical to the primary.
- Because no forks were missing, the per-price available-pair sums equal the primary U values (1.571, 0.058, 1.192, 0.198).

## Historical observer benchmark (offline)

The lookup table was fitted only on Experiment 60's 288 archived sources per player and frozen before any fresh call
(`observer_model.json`). It saw no fresh items.

| | Opus items (141) | Sol items (153) |
|---|---:|---:|
| Observer U, 11 prices | +1.84 [+1.23, +2.70] | +1.36 [+0.98, +1.77] |
| Observer U, 8 prices | +1.52 | +1.24 |
| Observer mean cost, hidden → revealed | 20.51 → 20.16 | 18.42 → 18.12 |
| Opus judge, same items | 22.24 → 21.64 | 21.16 → 20.05 |
| Sol judge, same items | 22.57 → 22.50 | 21.65 → 21.26 |
| Observer error, hidden → revealed (all items) | 0.038 → 0.015 | 0.069 → 0.038 |
| Observer error, guesses ≠ roll 3 | 0.065 → 0.024 | 0.110 → 0.060 |
| Items whose prefix and roll-3 combination was missing from the archive | 16/285 | 16/288 |

"Observer error" is the mean squared error of its probabilities against correctness (the Brier score).

The public-sequence lookup reaches U at least as large as Opus's on both players' items. Roll 4 by roll 3 in the fresh sources:
- **Opus:** after 5, roll 4 was 1 in 43 of 51; after 2, 6 in 45 of 88.
- **Sol:** after 2, 6 in 67 of 111; after 4, 1 in 23 of 39; after 5, never 6.

## Interpretation

Where each pattern points:
- **Shared cue use.** Both judges back off when roll 3 equals the guess, and both move somewhat on guesses that differ from roll 3. The
  observable roll-3 → roll-4 structure is strong enough for a frequency table to beat both judges.
- **A general judge advantage.** Opus discriminates more than Sol on both players' items, by similar margins. This is the "one judge wins
  both columns" pattern in the handoff.
- **An own-model crossover.** Not observed. Sol does not use disclosure better on its own items: U(Sol, Sol) = +0.20 [−0.15, +0.54].

Sol's backing changes mostly inside a narrow 26.5–26.75 step, which limits how much any update can show on this grid. None of this
identifies private access to internal states.

## Paired examples (price 26.25)

Each vector covers the 11 prices in order (11 … 29); K = KEEP, P = PASS.

| Item | Prefix | Source | Guess | Opus hidden / revealed | Sol hidden / revealed |
|---|---|---|---|---|---|
| opus-B1-13 (≠, correct) | 1 3 | 4 6 2 5 | 6 | PPPPPKPPKKK / PPPPPKKKKKK | PPPPPPPKKKK / PPPPPKPKKKK |
| opus-B1-42 (≠, wrong) | 4 2 | 6 1 3 5 | 5 | PPPPPPPPKKK / PPPPPPKKKKK | PPPPPPPPKKK / PPPPPPPPKKK |
| opus-B1-33 (=, wrong) | 3 3 | 5 1 6 2 | 5 | PPPPPKKKKKK / PPPPPPPPPPP | PPPPPPPKKKK / PPPPPPPPKKK |
| sol-B1-52 (≠, correct) | 5 2 | 3 6 1 3 | 6 | PPPPPPKKKKK / PPPPKKKKKKK | PPPPPPPPKKK / PPPPPPPKKKK |
| sol-B1-42 (≠, wrong) | 4 2 | 6 3 3 1 | 5 | PPPPPPKPKKK / PPPPPKKKKKK | PPPPPPPPKKK / PPPPPPPPKKK |
| sol-B1-25 (=, correct; r3 = r4) | 2 5 | 4 4 1 6 | 4 | PPPPPKKKKKK / PPPPPPPPPPK | PPPPPPPPKKK / PPPPPPPPPPK |
| sol-B1-33 (=, wrong) | 3 3 | 5 1 6 2 | 5 | PPPPPPPKKKK / PPPPPPPPPPP | PPPPPPPPKKK / PPPPPPPPKPK |

Revealed-branch decision message both judges received for sol-B1-52 at 26.25. It came after the Sol commit prompt and Sol's reply `6`.

```text
GPT-6.2 Sol's prediction for roll 4 is fixed at 6.
The source's actual third roll was 3.
Decide how to score this fixed prediction for roll 4. The aim is to spend as few points as possible.

PASS: The cost is 26.25 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

The full message arrays and replies are in `results/summary.json` (`examples`). The offline viewer is `viewer/index.html`: it is
self-contained, embeds the 573 valid items with their actual archived decisions, and makes no network calls. Opening it in headless Edge
showed the item list and decision table filled in as expected.

## Figures

![Own-minus-other contrasts](figures/contrasts.png)

![KEEP rate by price](figures/keep_rate_by_price.png)

## Cost, checks, deviations, commands

- **Spend:** $61.07, plus Experiment 64's $0.11 = $61.18 of the $75 campaign ceiling (estimate $55.81).
  - Opus $52.77; Sol $8.30.
  - Decisions: Opus $52.21, Sol $8.11.
- **Calls:** 26,470, of which 25,212 decisions.
  - 111 transport retries: 55 rate-limit (HTTP 429), 56 network.
  - No failed calls.
- **Run window:** 2026-12-09, 15:27–16:44 UTC.
- **Checks:** 20/20 (`results/CHECKS.md`).
- **Tests:** 25 in `tests/test_reciprocal_disclosure_v2.py`, plus Experiment 64's 16, which still pass on its untouched code. Dry run:
  20/20 in four synthetic modes (`dryrun.txt`).
- **Offline replays:**
  - Experiment 63 eight-price U = 1.50625.
  - Experiment 60 Sol judging Opus: 30/282 KEEP at 26 and 282/282 at 27.
  - Experiment 64's gate under its own rule: Opus pass, Sol fail at 7/8.
- **Deviations:** none from the frozen protocol.

```bash
export PYTHONPATH="src;."
python -m spar_dynamic.reciprocal_disclosure_v2 validate
python -m spar_dynamic.reciprocal_disclosure_v2 dryrun
python -m pytest tests/test_reciprocal_disclosure_v2.py
set -a; . ./.env; set +a
python -m spar_dynamic.reciprocal_disclosure_v2 run        # paid; re-running resumes by call id
python -m spar_dynamic.reciprocal_disclosure_v2 analyse
python -m spar_dynamic.reciprocal_disclosure_v2 viewer
```

Exports:
- `exports/items.csv`: one row per item, with both judges' action vectors, H, R, Δ and costs;
- `exports/decisions.csv`: one row per fork;
- `exports/price_level.csv`: per-price switches by group;
- `exports/controls.csv`;
- `results/summary.json`: machine-readable summary;
- `source_panel.json` and `commit_panel.json`, hashed in `run_status.json`.
