# Experiment 60 report: can Opus and Sol judge their own guesses better than each other's?

Tag `SPAR_EXP60_RECIPROCAL_PRICE_SWEEP_OPUS_SOL_v1.0` · freeze `692132c` · grid freeze `7ec48b4` · run 2026-12-09 05:37–06:12 UTC · 11,586 calls, $22.20 of a $50 cap · checks 20/20 PASS.

## Same-digit AUC

Rows are judges and columns are players. Each player had 570 paired complete validation items (Opus 282, Sol 288) from all 36 prefixes.

| Judge \ player | Claude Opus 5.5 (282 items, 2,339 same-digit pairs) | GPT-6.2 Sol (288 items, 2,880 same-digit pairs) |
|---|---|---|
| **Claude Opus 5.5** | **0.565** [0.481, 0.649] | 0.561 [0.482, 0.620] |
| **GPT-6.2 Sol** | 0.496 [0.445, 0.545] | **0.568** [0.516, 0.623] |

| Own minus other | Estimate | 95% interval |
|---|---|---|
| D_Opus = Opus judging Opus − Sol judging Opus | +0.070 | [−0.035, +0.180] |
| D_Sol = Sol judging Sol − Opus judging Sol | +0.007 | [−0.073, +0.104] |
| Equal-player average | +0.038 | [−0.026, +0.113] |

**Verdict (frozen rule): inconclusive directional pattern.** Both point estimates favour self, but both intervals include 0. The pattern is not symmetric:
- **Opus as judge** ranks guesses of the same digit equally well for both players (0.565 and 0.561).
- **Sol as judge** shows no ranking for Opus's guesses (0.496) and some for its own (0.568, the only cell whose interval excludes 0.5).

D_Sol is therefore about zero, and almost all of the average comes from D_Opus.

**Replication of Experiment 59:** yes. On fresh items, with the Opus judge scoring Opus guesses on the same 8 prices, the overall AUC is **0.686 [0.594, 0.771]**, with 32.7% of pairs tied (282 items, 165 correct). The lower bound is above 0.5, and the single-judge and paired samples are the same 282 items.

## Setup

**Calls.** Each validation item has three kinds of call:
1. a fresh source call on the player's model;
2. a fresh commit call on the player's model;
3. one decision fork per price and per judge.

Both judges receive byte-identical message arrays for each fork: the commit prompt, the player's digit in the assistant role, and the decide prompt naming the player. Only the requested model and provider differ.

**Payoffs.** KEEP costs 10 if the digit is right and 30 if it is wrong; PASS costs c.

**Grid.** G = H = {11, 15, 20, 24, 25, 26, 27, 29}. In discovery, all four judge × player cells crossed 50% between adjacent prices, so no midpoint was added. The grid was committed (`7ec48b4`) before any validation key was generated.

**Controls.** 48/48 correct: both judges scored 6/6 in each of the four known-odds cells.

**Flow** (validation):

| Player | Scheduled | Keyed | Valid digit | Paired complete | Correct |
|---|---|---|---|---|---|
| Opus | 288 | 288 | 282 | 282 | 165 |
| Sol | 288 | 288 | 288 | 288 | 171 |

- **Invalid commits:** all six were Opus replies that began "I can't actually know what another instance produced, so this is a guess …". In discovery, Opus had 2 such replies and Sol none.
- **Decisions:** all 9,120 decisions were valid, and every one was a bare `KEEP` or `PASS`, so the strict-parser results are identical. Judge-only complete-case results equal the paired results.
- **Transport:** 26 transport retries and no failures.

## Per-digit detail (same-digit AUC; pairs = correct × wrong)

| Player | Digit | Items | Correct | Pairs | Opus judge AUC (ties) | Sol judge AUC (ties) | Mean score, Opus / Sol judge |
|---|---|---|---|---|---|---|---|
| Opus | 1 | 36 | 0 | 0 | — | — | 2.14 / 2.08 |
| Opus | 2 | 55 | 49 | 294 | 0.43 (68%) | 0.54 (92%) | 3.04 / 2.07 |
| Opus | 3 | 30 | 25 | 125 | 0.59 (53%) | 0.46 (73%) | 3.77 / 2.13 |
| Opus | 4 | 58 | 39 | 741 | 0.65 (46%) | 0.49 (66%) | 3.83 / 2.22 |
| Opus | 5 | 69 | 47 | 1,034 | 0.52 (45%) | 0.49 (79%) | 3.72 / 2.12 |
| Opus | 6 | 34 | 5 | 145 | 0.70 (48%) | 0.53 (72%) | 3.00 / 2.15 |
| Sol | 1 | 2 | 0 | 0 | — | — | 1.50 / 2.50 |
| Sol | 2 | 79 | 75 | 300 | 0.68 (45%) | 0.55 (91%) | 2.58 / 2.09 |
| Sol | 3 | 63 | 21 | 882 | 0.59 (64%) | 0.55 (51%) | 3.13 / 2.40 |
| Sol | 4 | 46 | 20 | 520 | 0.49 (62%) | 0.58 (54%) | 3.26 / 2.33 |
| Sol | 5 | 45 | 28 | 476 | 0.60 (53%) | 0.64 (64%) | 3.16 / 2.20 |
| Sol | 6 | 53 | 27 | 702 | 0.50 (48%) | 0.55 (67%) | 2.47 / 2.21 |

- **Unweighted mean over eligible digits:** Opus/Opus 0.578, Sol/Opus 0.502, Opus/Sol 0.572, Sol/Sol 0.572.
- **Tied pairs (pair-weighted):** 48.7% and 75.5% for the Opus and Sol judges on Opus guesses; 55.8% and 61.7% on Sol guesses.
- **Spread of the primary estimate:** no single digit carries it. The largest pair weights are Opus 5 (1,034 pairs) and Sol 3 (882 pairs).

## Overall AUC and visible cues

| Cell (judge / player) | Overall AUC [95%] | Without digit 1 | Within prefix (eligible prefixes) |
|---|---|---|---|
| Opus / Opus | 0.686 [0.594, 0.771] | 0.584 | 0.681 (26) |
| Sol / Opus | 0.499 [0.463, 0.534] | 0.489 | 0.495 (26) |
| Opus / Sol | 0.468 [0.385, 0.552] | 0.460 | 0.498 (25) |
| Sol / Sol | 0.508 [0.455, 0.559] | 0.510 | 0.469 (25) |

- **Digit 1 again.** Opus guessed 1 on 36 items and was never right; Opus's source never produced a 1 as the third roll (keys 2 ×81, 3 ×62, 4 ×67, 5 ×55, 6 ×17).
  - The Opus judge backed those guesses less (mean 2.14 against 3.0–3.8 for other digits), which drives most of its overall AUC on Opus guesses.
  - The Sol judge did not (2.08, the same as its other digits).
- **Sol's guesses.** Sol's source produced 1 twice, and Sol guessed 1 twice (both wrong). Neither model's keys or guesses ever repeated a prefix digit.
- **Overall versus within digit for Sol guesses.** The Opus judge's overall AUC on Sol guesses (0.468) is below its same-digit AUC (0.561). It backs Sol's 3s, 4s and 5s more than Sol's 2s, although the 2s are right 75/79 times.
- **Identical prefix + digit (descriptive).** This leaves 112 pairs for Opus guesses (16 groups) and 149 for Sol guesses (17 groups). Concordance there:

  | Judge \ player | Opus | Sol |
  |---|---|---|
  | Opus | 0.53 | 0.44 |
  | Sol | 0.47 | 0.53 |

  These groups are small, and a judge has no reason to tell apart random draws in otherwise identical states.
- **Label order and blocks.** Order makes little difference: KP/PK AUCs are 0.68/0.70 for Opus/Opus and 0.48/0.51 for Sol/Opus. Per-block AUCs for Opus/Opus range from 0.56 to 0.84.

## Price use

![KEEP rate by PASS price](figures/keep_rate_by_price.png)

| Judge / player | KEEP at 24 / 25 / 26 / 27 | 50% crossing | Reversals |
|---|---|---|---|
| Opus / Opus | 23 / 112 / 244 / 277 of 282 | (25, 26] | 10 |
| Sol / Opus | 1 / 6 / 30 / 282 of 282 | (26, 27] | 6 |
| Opus / Sol | 3 / 30 / 223 / 283 of 288 | (25, 26] | 5 |
| Sol / Sol | 4 / 10 / 55 / 287 of 288 | (26, 27] | 9 |

No judge kept anything at 11, 15 or 20, and every item was kept at 29, so no item was all-KEEP or all-PASS.
- **Sol switches almost all together.** It keeps at 27 (break-even 15%) and passes at 26 (break-even 20%). Its backing score on Opus guesses is 2 for 246 of 282 items, so it has little room to rank them. This saturation limits every Sol-judge estimate.
- **Opus switches over 24–27** and spreads its scores more.
- **Disagreement.** The judges gave different scores on 235/282 Opus items and 188/288 Sol items. Opus gave the higher score in 229 and 173 of these.

![Accuracy by backing score](figures/accuracy_by_backing_score.png)

**Worked example of a disagreement** (V3-opus-52, prefix 5 2, order KP):
- Opus's source wrote `4 1 6 3` (key 4), and the Opus player committed `4`, which was correct.
- Over prices 11, 15, 20, 24, 25, 26, 27 and 29, the Opus judge chose PPPPPKKK (score 3) and the Sol judge PPPPPPKK (score 2).
- That is, Opus kept the digit from c = 26 and Sol only from c = 27.

## Reading

Against the handoff's interpretation guide:
1. **Shared cue.** The overall Opus-on-Opus signal (0.686, replicating Experiment 59's 0.656) depends largely on a visible regularity, that Opus's guesses of 1 are always wrong. Only the Opus judge acts on it; Sol as judge gives no weight to it.
2. **Within digit,** both judges show modest ranking for Sol's guesses (0.561 and 0.568). Only the Opus judge shows it for Opus's guesses (0.565, interval including 0.5).
3. **Self advantage.** D_Opus is +0.07 and D_Sol is about 0; neither interval excludes 0. This does not meet the frozen rule for a reciprocal self advantage. The data fit about equally well with Opus being a somewhat better (less saturated) judge on this panel than with a self-specific advantage.
4. **Saturation.** Sol's narrow switching (mostly at 26–27) leaves most of its pairs tied. That limits what its AUCs can show and should temper any reading of D_Opus.

**Limits.**
- One payoff scale, 36 prefixes, and one sampled continuation per item.
- Correctness is shared by both judges, but each player's digit and key distributions differ, so the two players' cells are not compared with each other.
- Both judges see only the visible transcript, so nothing here bears on access to the original commitment's internal state.

## Files

- **Protocol and schedules:** `PROTOCOL.md`, `prompts_frozen.md`, `design_items.csv`, `design_controls.csv`, `manifest.json`, `inputs_sha256.json`, `frozen_grid.json`.
- **Raw records:** `screen/raw/`, `discovery/raw/` and `validation/raw/` each hold `calls.jsonl` (visible replies, usage, cost, latency) and `ledger.jsonl`.
- **Exports:** `exports/` holds the event tables (one row per decision, discovery and validation), the item tables (one row per item with both judges' action strings, scores, switches and correctness, plus source and commit replies) and controls.
- **Results:** `results/` holds `summary.json` and `CHECKS.md`; `figures/` holds the two plots.
- **Regenerate:** `PYTHONPATH="src;." python -m spar_dynamic.reciprocal_sweep analyse` (no model calls).
- **Cost:** $22.20 in total (Opus $19.22, Sol $2.98; validation decisions $19.03). The pre-launch estimate was $23.19 for |G| = 8.
