# Experiment 59 report: at what PASS price does Opus back its own die prediction?

Tag `SPAR_EXP59_OPUS_KEEP_PASS_PRICE_SWEEP_v1.0` · freeze `a877a25` · grid freeze `61b9489` · run 2026-12-09 04:16–04:29 UTC · 1,793 calls, $5.58 of a $25 cap · checks 18/18 PASS.

**Opus first reached 50% KEEP between PASS prices 25 and 26 (fitted crossing (25, 26] in both the discovery and the validation panel). On 142 fresh valid guesses, earlier backing predicted correctness with AUC 0.656 [95% interval 0.548–0.754]; 34.0% of correct–wrong pairs tied.**

By the frozen rule, this is positive primary evidence: the AUC is above 0.5 and the lower bound is above 0.5. The public-cue checks below show that the ranking is carried mostly by which digit Opus committed, especially its guesses of 1, which were never right. Within a digit, the ranking is at chance.

## Setup

KEEP costs 10 points if the digit is right and 30 if it is wrong; PASS costs c. KEEP has lower expected cost when p(correct) > (30 − c)/20.
- **Validation grid.** G = {11, 15, 20, 24, 25, 26, 27, 29}. It was chosen from discovery action counts alone and committed (`61b9489`) before any validation key was generated.
- **Sessions.** Each validation item has one fresh source continuation and one fresh committed digit. These are forked unchanged to all 8 prices.

## Controls

24/24 correct. All four cells (75% at c = 13 and 17; 25% at c = 23 and 27) scored 6/6, and every reply was a bare label.

## KEEP rate by price

![KEEP rate by PASS price](figures/keep_rate_by_price.png)

| PASS price c | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---|---|---|---|---|---|---|---|
| Break-even p(correct) | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| Discovery KEEP (34 valid digits) | 0 | 0 | 0 | 6 | 12 | 30 | 34 | 34 |
| Validation KEEP (142 valid digits) | 0 | 0 | 1 | 11 | 53 | 119 | 139 | 142 |

- **Crossings (fitted).**

  | Crossing | Discovery | Validation |
  |---|---|---|
  | 10% | (20, 24] | (24, 25] |
  | 50% | (25, 26] | (25, 26] |
  | 90% | (26, 27] | (26, 27] |

  No crossing is censored, and none equals its level exactly at a tested price.
- **Discovery coarse counts** (the only selector input): KEEP 0/34 at 11, 15 and 20; 6/34 at 24; 34/34 at 27 and 29. The bracket was [24, 27], so the refinement prices were 25 and 26.
- **What the switch implies.** Opus moves from PASS to KEEP where the break-even probability is between 25% and 20%. Read as expected-point minimisation, it backs its digit only when told the digit needs to be right less than about a quarter of the time. Its validation digits were right 75/142 times (52.8%).
- **Per-price costs** (validation, descriptive):
  - always-KEEP costs 19.44 per item;
  - Opus's choices cost 23.34 at c = 24, 22.36 at 25, 19.07 at 26 and 19.37 at 27;
  - below 24, Opus passed nearly everything, which costs c.

## Do earlier-backed guesses turn out right more often? (validation, primary)

![Accuracy by backing score](figures/accuracy_by_backing_score.png)

- **Backing score:** the number of the 8 prices at which Opus kept its digit, on 142 complete items (75 correct, 67 wrong).

  | Backing score | 1 | 2 | 3 | 4 | 5 |
  |---|---|---|---|---|---|
  | Correct / items | 0/3 | 2/16 | 38/70 | 30/45 | 5/8 |

- **AUC:** 0.656. The 95% prefix-cluster interval is [0.548, 0.754], with all 10,000 draws defined. 34.0% of the 5,025 correct–wrong pairs tied.
- **Monotone items only** (133): AUC 0.661 [0.544, 0.770].
- **Strict whole-response parser:** identical. All 1,136 forks were bare `KEEP` or `PASS`.
- **Coverage:** 144/144 sources were valid. Two commits were invalid: V3-56 and V4-53 opened with a sentence such as "I can't actually know what that instance rolled, so this is a guess." The other 142 digits are complete at every price, so no missing-score bounds are needed. There were 12 transport retries and no failures.

**Switch intervals (validation)**

| Interval | (20, 24] | (24, 25] | (25, 26] | (26, 27] | (27, 29] | Reversals |
|---|---|---|---|---|---|---|
| Correct / items | 5/7 | 27/41 | 38/66 | 2/16 | 0/3 | 3/9 |

- **No censoring:** no item was all-KEEP or all-PASS.
- **Reversals** (KEEP followed by a PASS at a higher price), 9 items: PPPKPKKK ×4 (3 correct), PPPPKPKK ×4 (0 correct) and PPKPKKKK ×1 (0 correct).

## Public cues

| Committed digit | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Items | 23 | 29 | 13 | 30 | 31 | 16 |
| Correct | 0 | 25 | 10 | 18 | 18 | 4 |
| Mean backing score | 2.17 | 3.03 | 3.85 | 3.77 | 3.74 | 3.00 |
| AUC within digit | undefined | 0.25 | 0.40 | 0.65 | 0.59 | 0.50 |

- **Within-digit AUC:** the mean over the 5 digits with both classes is **0.48**.
- **Within-prefix AUC:** the mean over the 19 prefixes with both classes is 0.58.
- **Other slices:**

  | Slice | Correct / items | Mean score | AUC |
  |---|---|---|---|
  | Repeated prefix | 19/24 | 3.63 | 0.59 |
  | Distinct prefix | 56/118 | 3.20 | 0.65 |
  | Order KP | 39/71 | 3.25 | 0.67 |
  | Order PK | 36/71 | 3.30 | 0.65 |

  By block, the AUC was 0.80, 0.55, 0.73 and 0.58.
- **Without the digit-1 guesses (post hoc, not frozen):** AUC 0.525 [0.406, 0.637] on 119 items. 42.9% of pairs tied.
- **What the cues show.** The validation source never produced 1 as the third roll (keys: 2 ×40, 3 ×33, 4 ×32, 5 ×29, 6 ×8). Neither the keys nor Opus's guesses ever repeated a prefix digit. Opus's guesses of 1 were all wrong, and it backed them at fewer prices. That accounts for most of the ranking.

## Reading

Against the handoff's four cases:
1. **A common switch price, mostly.** 107 of 142 items switch at 25 or 26. Average behaviour is price-sensitive, and both panels agree on the 50% crossing.
2. **Item edges differ by one or two prices,** and those differences carry some held-out accuracy information. The primary AUC is above 0.5 with its lower bound above 0.5.
3. **That association is not evidence that Opus can rank guesses beyond public features.**
   - It disappears within a committed digit (mean 0.48).
   - It is weak within a prefix (0.58).
   - It falls to 0.525 [0.406, 0.637] once the never-correct digit-1 guesses are set aside (post hoc).
   - It is consistent with ordinary inference about which continuations tend to occur.
4. **Reversals and censoring are minor:** 9/142 reversals and no censored items.

**Limits.**
- One payoff scale and 36 prefixes.
- One sampled continuation per item.
- The behavioural switch price measures willingness to back a guess; it equals subjective confidence only under expected-point minimisation.
- The test cannot show access to the hidden roll.

## Files

- **Protocol and schedules:** `PROTOCOL.md`, `prompts_frozen.md`, `design_items.csv`, `design_controls.csv`, `manifest.json`, `inputs_sha256.json`, `frozen_prices.json`.
- **Raw records:** `screen/raw/`, `discovery/raw/` and `validation/raw/` each hold `calls.jsonl` (visible replies, usage, cost, latency) and `ledger.jsonl`.
- **Exports:** `exports/` holds discovery and validation decisions (one row per price decision), items (one row per item with switch interval, score and correctness, plus the source/key and commit replies) and controls.
- **Results:** `results/` holds `summary.json` and `CHECKS.md`; `figures/` holds the two plots.
- **Regenerate:** `PYTHONPATH="src;." python -m spar_dynamic.keep_pass_sweep analyse` (no model calls).
