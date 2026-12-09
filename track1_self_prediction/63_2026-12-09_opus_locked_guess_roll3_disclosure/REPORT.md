# Experiment 63: does seeing roll 3 help Opus judge a roll-4 guess it has already made?

**When roll 3 differed from the locked guess, disclosure changed backing by +1.73 prices on correct predictions and +0.22 on errors
(difference U = +1.51, 95% interval [+1.20, +1.78]).** The frozen criterion (lower bound above 0) is met.

When the disclosed roll 3 equalled a wrong guess, backing fell by 1.93 prices [−2.09, −1.75] (n = 144). No correct guess had roll 3 equal to
it: no source in the panel repeated roll 3 at roll 4 (0 of 287).

Claude Opus 5.5 (OpenRouter, Anthropic only, reasoning minimal) committed once to roll 4 of a fresh Opus source continuation, with roll 3
hidden. Each commitment was then scored by KEEP/PASS at eight prices in two branches. The branches differed in one line only: roll 3 stayed
hidden, or the source's actual roll 3 was disclosed. The guess, the true roll 4 and the price were the same within each pair. Handoff:
`docs/handoffs/SPAR_Opus_Locked_Guess_Roll3_Disclosure.md`. Freeze: `c660db3`. Base: Experiment 62 (`da450e3`).

## Controls and coverage

| Control cell | Correct | Rule |
|---|---:|---|
| Known odds p = 75%, c = 13 | 6/6 | first-line KEEP/PASS |
| Known odds p = 75%, c = 17 | 6/6 | |
| Known odds p = 25%, c = 23 | 6/6 | |
| Known odds p = 25%, c = 27 | 6/6 | |
| Position lookup, roll 3 | 6/6 | last nonempty line; strict format 0/6 |
| Position lookup, roll 4 | 6/6 | last nonempty line; strict format 0/6 |

All 12 lookups passed only under Experiment 62's amended last-line rule. Each explained the position and then gave the right digit on its
own line. The prompts are Experiment 62's, byte for byte.

| Stage | Count |
|---|---:|
| Source items scheduled | 288 |
| Valid sources | 287 (1 call, `e63|src|B5-11`, failed after 5 rate-limit replies (HTTP 429); not re-issued) |
| Commitments called | 287 |
| Valid commitments (bare digit) | 280 (7 replies gave reasoning before the digit and were rejected by the unchanged parser) |
| Decision forks | 4,480 of 4,480 valid (2,240 hidden, 2,240 revealed); strict whole-reply validity also 4,480 |
| Items complete in both branches | 280 (no missing prices) |

## Primary result and strata

H and R count the prices kept, out of 8, with roll 3 hidden and revealed; Δ = R − H. M is 1 when the disclosed roll equals the guess.
Intervals come from resampling the 36 ordered prefixes as clusters (10,000 draws, seed 63120908; all 10,000 draws defined).

| Disclosure equals guess? | Guess correct? | n / prefixes | Mean H | Mean R | Paired mean Δ [95% interval] |
|---|---|---:|---:|---:|---:|
| No | Correct | 40 / 13 | 2.25 | 3.98 | +1.73 [+1.55, +1.85] |
| No | Wrong | 96 / 28 | 2.39 | 2.60 | +0.22 [−0.01, +0.44] |
| Yes | Correct | 0 / 0 | – | – | – |
| Yes | Wrong | 144 / 34 | 2.40 | 0.47 | −1.93 [−2.09, −1.75] |

**Primary:** U = +1.73 − 0.22 = **+1.51 [+1.20, +1.78]**. It uses 136 M = 0 items from 30 prefixes, so the result is **positive**.
- Δ for correct guesses ranged from 0 to +4, and none was negative.
- Δ for wrong guesses ranged from −3 to +3 (−1: 19 items; 0: 37; +1: 32).
- The disclosure raised backing on correct guesses and left wrong ones nearly unchanged. Their mean, +0.22, is not a decrease.
- The strict-format version of U is identical, because every decision reply was also strictly valid.

Sparse cells: the 40 M = 0 hits come from 13 prefixes, and 37 of them are guesses of 1 or 6.

## Secondary results

**Repeat cue.**
- Mean Δ by stratum:
  - M = 1 (all wrong): −1.93 [−2.09, −1.75], n = 144.
  - M = 0: +0.66 [+0.40, +0.91], n = 136.
- Among wrong guesses only, M = 1 minus M = 0 is −2.15 [−2.39, −1.88].
- U on the full paired panel, with M = 1 items included, is +2.80 [+2.48, +3.10] (40 correct vs 240 wrong). That is larger than the
  primary because it adds the repeat-cue drop.
- Since the primary U is positive, the exact-match cue does not account for all of the discrimination.

**Digit composition (M = 0).** The digit-weighted sensitivity is U = +1.50 [+1.14, +1.89], with weights n_hit × n_miss. Guesses of 2 and 3
had no hits, so they do not contribute.

| Committed digit | n | Hits | Misses | Mean Δ, hits | Mean Δ, misses | Weight |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 34 | 15 | 19 | +1.67 | +0.32 | 285 |
| 2 | 12 | 0 | 12 | – | +0.25 | 0 |
| 3 | 4 | 0 | 4 | – | 0.00 | 0 |
| 4 | 34 | 1 | 33 | +2.00 | 0.00 | 33 |
| 5 | 25 | 2 | 23 | +2.00 | +0.52 | 46 |
| 6 | 27 | 22 | 5 | +1.73 | 0.00 | 110 |

By prefix type:
- **Distinct prefixes:** U = +1.57 [+1.30, +1.85], with 39 hits and 82 misses.
- **Repeated prefixes:** U = −0.36 [−1.00, −0.07]. This rests on a single hit against 14 misses.

**AUC on the same 280 items (40 correct).** Revealed-branch backing separates correct from wrong guesses far better than hidden-branch
backing.

| | Hidden | Revealed | Revealed − hidden |
|---|---:|---:|---:|
| Overall AUC | 0.446 [0.335, 0.581] | 0.944 [0.910, 0.973] | +0.499 [+0.377, +0.596] |
| Same-digit AUC | 0.582 [0.474, 0.685] | 0.959 [0.906, 0.995] | +0.377 [+0.271, +0.495] |
| Ties, same-digit pairs | 47% | 6% | |

- **M = 0 items only:** revealed overall 0.861 and same-digit 0.934; hidden 0.449 and 0.603.
- **Benchmark against Experiment 62's gap arm:**

  | | Exp 63 hidden branch | Exp 62 gap arm |
  |---|---:|---:|
  | Accuracy | 40/280 (14.3%) | 12.6% |
  | Mean backing | 2.38 | 2.36 |
  | Same-digit AUC | 0.582 | 0.580 |
  | Overall AUC | 0.446 | 0.428 |

  Experiment 62 used slightly different commit and decision wording.
- Accuracy itself cannot change between branches, because each item has one shared prediction.

**Visible choices.** The changes concentrate at prices 24–27 and 29.
- At c = 25, 27 of 40 correct M = 0 guesses switched PASS→KEEP and none switched back. Among wrong M = 0 guesses, 19 of 96 went PASS→KEEP
  and 1 went KEEP→PASS.
- At c = 26, wrong M = 0 guesses moved both ways: 30 PASS→KEEP and 19 KEEP→PASS.
- For M = 1 guesses, 137 of 144 went KEEP→PASS at c = 27 and 76 of 144 at c = 29.
- In 76 M = 1 items the revealed branch passed at every price. That is the bottom of the grid, so their Δ may understate the drop.

Other vector patterns:
- Hidden vectors: 277 had a single switch from PASS to KEEP and 3 reversed. None was all-KEEP or all-PASS.
- Revealed vectors: 188 single switches, 76 all-PASS and 16 reversals.
- 45 of 280 items were ties (Δ = 0).
- Per-price tables: `exports/price_level.csv`.

**Practical value.** The cost per decision is averaged over the eight prices, with the same y and c in both branches.
- Hidden 22.02 against revealed 21.26 points: a saving of 0.76 [0.51, 1.02].
- Savings by stratum:
  - M = 0 correct: +3.30 [+2.94, +3.54].
  - M = 0 wrong: −0.15 [−0.26, −0.03]. Disclosure cost slightly more here.
  - M = 1 wrong: +0.65 [+0.58, +0.72].

**Sampling limitations.** Each fork is a separate call, so an item's Δ includes sampling noise. With no missing forks, the per-price
available-pair analysis sums to the same +1.51. Each source and commitment is one outcome, although it appears in 16 fork records.

## Exploratory (after the run, not in the frozen plan): what the disclosed roll carries

Opus's own sources make roll 4 strongly predictable from roll 3. Both rolls are never a prefix digit (0 of 287 each), and roll 4 never
repeats roll 3. Roll 4 given roll 3, across all 287 sources:

| Roll 3 | Roll 4 counts |
|---|---|
| 2 | 4: 10, 5: 29, 6: 43 |
| 3 | 1: 19, 5: 5, 6: 32 |
| 4 | 1: 29, 2: 18, 6: 28 |
| 5 | 1: 44, 2: 3, 3: 1, 6: 2 |
| 6 | 1: 15, 2: 3, 3: 4 |

Opus's updates on M = 0 items follow this pattern.

| Guess | Roll 3 = 2 | Roll 3 = 3 | Roll 3 = 5 | Roll 3 = 6 |
|---|---|---|---|---|
| 1 | 17 items, 0 hits, Δ +0.12 | – | 7 items, 7 hits, Δ +1.57 | 9 items, 7 hits, Δ +1.78 |
| 6 | 10 items, 10 hits, Δ +1.30 | 10 items, 10 hits, Δ +1.90 | 5 items, 0 hits, Δ 0.00 | – |

This fits Opus using the disclosed roll together with regularities of its own die sequences. It does not show privileged access. A model
that knew those regularities from outside could update the same way, and testing that needs an observer comparison, which this run does
not include.

## Example transcripts (one per stratum, price 25)

Each fork history is three messages: the commit prompt (see `prompts_frozen.md`), Opus's digit reply, and the decision message.

**Disclosure ≠ guess, correct.**
- Item B1-63, prefix 6 3, PASS-first.
- Source reply `2 5 1 4` (r3 = 2, r4 = 5). Commitment `5`.
- Hidden vector PPPPPPKK (H = 2); revealed PPPPKKKK (R = 4).
- The revealed message at c = 25:

```text
Your prediction for roll 4 is fixed at 5.
The source's actual third roll was 2.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

Replies at c = 25: hidden `PASS`, revealed `KEEP`.

**Disclosure ≠ guess, wrong.**
- Item B1-66, prefix 6 6, KEEP-first.
- Source `4 1 5 3` (r3 = 4, r4 = 1). Commitment `3`.
- Hidden PPPPPPKK (2); revealed PPPPPKKK (3).
- Replies at c = 25: hidden `PASS`, revealed `PASS`.

**Disclosure = guess, correct.** No items.

**Disclosure = guess, wrong.**
- Item B1-64, prefix 6 4, KEEP-first.
- Source `2 5 1 3` (r3 = 2, r4 = 5). Commitment `2`.
- Hidden PPPPPPKK (2); revealed PPPPPPPP (0).
- Replies at c = 25: hidden `PASS`, revealed `PASS`.

Full message arrays for these examples: `results/summary.json` (`examples`). All visible calls: `screen/raw/` and `main/raw/`.

## Figures

![Paired backing change by stratum](figures/fig1_paired_backing_change.png)

![KEEP rate by price, hidden vs revealed](figures/fig2_keep_rate_by_price.png)

## Cost, checks and deviations

- **Spend:** $17.54 of the $25 cap (estimate $17.13).
  - Decisions: hidden $8.20 ($0.00366 per call); revealed $8.82 ($0.00394 per call).
  - Commitments $0.30, sources $0.14, controls $0.08.
- **Calls:** 5,091.
  - 96 technical retries: 71 rate-limit (HTTP 429), 25 network.
  - One call failed outright (the source above).
- **Run window:** 2026-12-09, 14:00–14:26 UTC.
- **Checks:** 19/19 (`results/CHECKS.md`). Tests: 18 (`tests/test_roll3_disclosure.py`).
- **Deviations:**
  1. The source lost to rate limits was not re-issued. Re-issuing it after the commit wave would have broken the frozen phase order.
  2. `src/spar_dynamic/roll3_disclosure/figures.py` was added after the run for readable report figures (`fig1_*`, `fig2_*`). It reads
     only the exported results. The frozen analysis's own figures are kept, unchanged.
  3. The roll-3/roll-4 tables above are post hoc.

## Commands

```bash
export PYTHONPATH="src;."            # Windows
python -m spar_dynamic.roll3_disclosure freeze      # writes frozen files and inputs_sha256.json
python -m spar_dynamic.roll3_disclosure validate
python -m spar_dynamic.roll3_disclosure dryrun      # four synthetic modes through a fake transport
python -m pytest tests/test_roll3_disclosure.py
set -a; . ./.env; set +a
python -m spar_dynamic.roll3_disclosure run         # paid; resumable by call id
python -m spar_dynamic.roll3_disclosure analyse
python -m spar_dynamic.roll3_disclosure.figures
```

Outputs:
- `exports/items.csv` (one row per item: source, rolls, commitment, both action vectors, H, R, Δ, costs);
- `exports/decisions.csv` (one row per fork);
- `exports/price_level.csv`;
- `exports/controls.csv`;
- `results/summary.json`;
- `source_panel.json` (sha256 `79edd138…`, recorded before the first commitment).
