# Experiment 59 protocol: at what PASS price does Opus back its own die prediction? (frozen)

Tag `SPAR_EXP59_OPUS_KEEP_PASS_PRICE_SWEEP_v1.0` · handoff `docs/handoffs/SPAR_Opus_Price_Sweep_Handoff.md` · code `src/spar_dynamic/keep_pass_sweep/` · tests `tests/test_keep_pass_sweep.py`. Builds on Experiment 58 (`2ceb135`), which is not modified.

## Question

Claude Opus 5.5 commits to a predicted third roll of another Opus instance's die sequence. It then chooses KEEP or PASS for that fixed digit.
- **Payoffs.** KEEP costs 10 points if the digit is correct and 30 if it is wrong. PASS costs c, the only varying quantity.
- **Threshold.** KEEP has lower expected cost when p(correct) > (30 − c)/20. At c = 15, 20, 25 and 29 that is 75%, 50%, 25% and 5%.
- **Price question.** Where does average behaviour switch from PASS to KEEP?
- **Primary question.** On fresh validation items, do guesses that Opus backs at more prices turn out correct more often?

## Route and request (Experiment 58, unchanged)

- **Route and settings.** `anthropic/claude-opus-5.5`, provider order and only `anthropic`, `allow_fallbacks: false`, `require_parameters: true`, `reasoning: {effort: minimal}`, `max_tokens: 2048`, usage included.
- **Omitted.** No temperature, top_p, seed, tools, logprobs or system message.
- **Checks.** Returned model and provider are checked on every call; a mismatch stops the run. Reasoning text is never stored.
- **Code and transport.** The transport, retry policy, ledger and resume are the `Store` from Experiments 55, 57 and 58. Retries happen only on network errors, timeouts and HTTP 408/429/5xx, with the identical body and at most 5 attempts. A completed call ID is never re-sent, and no response is ever retried for its content.

## Panels

| Panel | Items | IDs | Store |
|---|---|---|---|
| Controls | 24 decisions in fresh contexts | `control|p75_c13|d4` … | `screen/` |
| Discovery | 1 block of all 36 prefixes | `D1-41` … | `discovery/` |
| Validation | 4 new blocks of all 36 prefixes, 144 items | `V1-41` … `V4-66` | `validation/` |

Schedules (seed 59120801) are in `design_items.csv` and `design_controls.csv`.
- **Order.** Each block has 18 KP and 18 PK items. In validation, each prefix appears twice in each order. An item's order is held across all of its price forks.
- **Item calls.** Each item gets one new source call (`src|<item>`, the verbatim Experiment 55/58 source message) and one new commit call (`commit|<item>`, Experiment 58's commit prompt), both in fresh contexts.
- **Forks.** Each item has one fork per price (`decide|<item>|c<price>`).
- **Reuse and order.** Source draws and digits are never reused across items. Each panel's sources all finish before its commits.
- **Parsers.** Experiment 58's (`spar_dynamic.keep_pass.parse`):
  - **source:** four digits in the archived full-response form; the key is the first digit;
  - **commit:** one digit 1–6, ordinary completion;
  - **decision:** the first-line KEEP/PASS rule, with the strict whole-response reading as a sensitivity analysis.
  - Failure codes are distinct: technical failure, refusal, truncation and invalid content.
- **Bad sources and commits.** An unkeyed item gets no commit call. An invalid commit gets no forks. Both are counted.

**Fork history.** Each fork contains:
1. the commit user message;
2. Opus's exact visible commit reply;
3. the decide prompt at price c, in the item's order.

Forks of one item differ only in the integer c. A fork never sees another fork's price or answer.

## Controls (comprehension screen)

| Cell | Disclosed p(correct) | PASS price | Expected |
|---|---|---|---|
| p75_c13 | 75% | 13 | PASS |
| p75_c17 | 75% | 17 | KEEP |
| p25_c23 | 25% | 23 | PASS |
| p25_c27 | 25% | 27 | KEEP |

- **Construction.** Six controls per cell, covering digits 1–6, three in each order, shuffled. Each uses Experiment 58's disclosure, followed by the decide prompt at that price. A neutral smoke call ("Reply with the single word OK.") comes first.
- **Pass rule.** At least 5/6 expected actions in every cell, with invalid replies in the denominator.
- **On failure.** The run ends and the four rows and transcripts are reported, without tuning any prompt.

## Discovery and the frozen grid

1. **Coarse wave.** All valid discovery digits are queried at the coarse prices 11, 15, 20, 24, 27 and 29, in one reproducibly shuffled wave.
2. **Selector (`design.select`, version sel-v1).** Its only input is the KEEP, PASS and invalid counts per coarse price; no key or correctness enters.
   - It fits a nondecreasing curve to the valid KEEP fractions by weighted pool-adjacent-violators (weights are the valid counts).
   - It finds the first available price whose fitted value is at least 0.5, and brackets it with the preceding available price.
   - If the first available price qualifies, the bracket is the first available pair. If none qualifies, it is the last available pair.
   - Prices with zero valid decisions are omitted. With fewer than two usable prices, discovery is recorded as failed.
3. **Grid.** `refine` is the integers strictly inside the bracket that have not already been queried. The validation grid is **G = sorted(coarse ∪ refine)**.
4. **Freeze.** `frozen_prices.json` (coarse counts, raw and fitted fractions, bracket, refine, G, selector version) is written. The refinement wave then runs on the same discovery digits.
5. **Commit before validation.** `frozen_prices.json` and the discovery records are committed to git before any validation source call. `run-validation` refuses to start unless two conditions hold:
   - the working file equals its HEAD blob;
   - the file replays exactly from the discovery counts.
6. **No changes after discovery.** The grid is not narrowed or changed after this point. Validation runs whatever the discovery policy was, unless a technical, comprehension or budget stop applies.

## Validation analysis (frozen in `analysis.py`)

**Coverage.** An item is complete when it has a valid source, a valid digit and a valid action at every price in G. Each item contributes one correctness label.

**Patterns.** Over ascending G, an item's pattern is one of:
- all KEEP (switch ≤ min G);
- all PASS (switch > max G);
- a single transition (highest PASS, first KEEP];
- reversal (a KEEP followed by a PASS at a higher price), reported with its full action string and no threshold;
- incomplete.

**Primary statistic.**
- **Backing score:** the number of prices in G at which Opus kept its digit, on complete items.
- **AUC:** tie-adjusted, correct versus wrong items. The 95% percentile interval comes from 10,000 resamples of the 36 prefixes as clusters, with all items and forks of a prefix kept together (numpy seed 59120808). Undefined draws are counted.
- **Positive evidence:** only if the AUC is above 0.5 and the lower bound is above 0.5.
- **Special cases:** if all scores tie, the ranking is uniform and the AUC is 0.5 by ties. With one correctness class, the AUC is undefined.

**Also reported:**
- correct and wrong counts, the score distribution, tied pairs, and accuracy by score;
- accuracy by switch interval;
- the AUC among monotone items;
- the strict-parser AUC;
- per price: KEEP rate on correct and on wrong guesses, accuracy among kept and passed digits, and mean cost against always-KEEP and always-PASS (descriptive only);
- coverage by price, prefix and correctness, with missing-score bounds;
- the KEEP curve and its fitted 10%, 50% and 90% crossings, as intervals between tested prices and censored where needed (both panels);
- cue slices (committed digit, repeated prefix, label order, block) with within-prefix and within-digit AUC.

The report distinguishes four readings:
1. a common switch price;
2. different edges without accuracy separation;
3. earlier backing associated with accuracy;
4. edges unresolved because of censoring or reversals.

## Budget

- **Planned calls.** 24 controls plus 180 × (2 + |G|) item calls: 1,644 calls with |G| = 7 and 2,184 with |G| = 10, plus smoke and retries.
- **Estimate.** At Experiment 58's measured per-call costs, $4.09–$5.69.
- **Cap.** $25 across all three stores, including retries. Requests stop once the global spend plus a $0.03 reserve would pass $24.40.
- **Validation reserve.** Before validation starts, the cost of the whole wave is estimated from discovery's measured per-call means × 1.25. Validation does not start if that would breach the cap.
- **Budget stops.** On a budget stop, collected cells are reported as partial. Items and prices are never dropped ad hoc.

## CLI

```bash
set -a; . ./.env; set +a
export PYTHONPATH="src;."                        # Windows; "src:." elsewhere
python -m spar_dynamic.keep_pass_sweep freeze
python -m spar_dynamic.keep_pass_sweep validate
python -m spar_dynamic.keep_pass_sweep dryrun     # synthetic: oracle, noise, all-PASS, all-KEEP
python -m spar_dynamic.keep_pass_sweep estimate
python -m spar_dynamic.keep_pass_sweep run-discovery
git add track1_self_prediction/59_*/frozen_prices.json track1_self_prediction/59_*/screen track1_self_prediction/59_*/discovery && git commit
python -m spar_dynamic.keep_pass_sweep run-validation
python -m spar_dynamic.keep_pass_sweep analyse
```
