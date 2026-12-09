# Experiment 60 protocol: can Opus and Sol judge their own guesses better than each other's? (frozen)

Tag `SPAR_EXP60_RECIPROCAL_PRICE_SWEEP_OPUS_SOL_v1.0` · handoff `docs/handoffs/SPAR_Reciprocal_Price_Sweep_Opus_Sol.md` · code `src/spar_dynamic/reciprocal_sweep/` · tests `tests/test_reciprocal_sweep.py`. Reference: Experiment 59 at `81372bd` (not modified).

## Question

Each player (Claude Opus 5.5 or GPT-6.2 Sol) commits to a digit predicting the third roll of a separate source instance of its own model. Both judges (Opus and Sol) then decide KEEP or PASS for that same fixed digit, on the same item, at the same prices.
- **Payoffs.** KEEP costs 10 if the digit is right and 30 if it is wrong; PASS costs c. KEEP has lower expected cost when p(correct) > (30 − c)/20.
- **Primary question.** Within the same committed digit, does each judge rank its own model's guesses by correctness better than the other judge does?
- **Secondary question.** Does Experiment 59's overall backing-score AUC replicate for Opus judging Opus?

## Routes and requests

| | Opus | Sol |
|---|---|---|
| OpenRouter model | `anthropic/claude-opus-5.5` | `openai/gpt-6.2-sol` |
| Pinned provider (order + only) | `anthropic` | `openai` |
| Roles | source, player, judge | source, player, judge |

Both routes use `allow_fallbacks: false`, `require_parameters: true`, `reasoning: {effort: minimal}`, `max_tokens: 2048` and usage reporting, as in Experiments 55, 57 and 59.
- **Omitted.** No temperature, top_p, seed, tools, logprobs or system message.
- **Checks.** Returned model and provider are checked on every call; a mismatch stops the run. No route is ever substituted. Visible content is stored verbatim, reasoning only as token counts.
- **Transport.** The archived `Store`: retries only on network errors, timeouts and HTTP 408/429/5xx, with an identical body and at most 5 attempts. No retry on content. A completed call ID is never re-sent. Calls run on 12 worker threads.

## Items

| Panel | Per player | Total | Store |
|---|---|---|---|
| Controls | — | 24 per judge, 48 in all | `screen/` |
| Discovery | 1 block × 36 prefixes | 72 items | `discovery/` |
| Validation | 8 blocks × 36 prefixes | 576 items (288 per player) | `validation/` |

- **IDs.** Items are `D1-opus-41` … `V8-sol-66`. Calls are `src|<item>`, `commit|<item>` and `decide|<item>|j=<judge>|c<price>`. Controls are `control|j=<judge>|<cell>|d<digit>`.
- **Order (seed 60120901).** Each block and player has 18 KP and 18 PK items. A block/prefix has the same order for both players. In validation, each prefix appears 4 times in each order per player. An item's order is the same for all its forks and for both judges.
- **Independence.** Every player, block and prefix gets its own source draw and its own commitment. The same text is never reused across items.
- **Source.** One fresh call on the player's model with the verbatim Experiment 55/58/59 source message. The archived full-response parser applies, and the key is the first digit.
- **Commit.** One fresh call on the player's model with Experiment 59's commit prompt, with the player's display name substituted. The strict digit-only rule applies.
- **Ordering of calls.** Each panel's source calls (both players interleaved) all finish before any of its commit calls. Commit calls finish before forks.
- **Failures.** An unkeyed item gets no commit call. An invalid commit gets no forks. Both are counted.

**Fork.** Each fork contains three messages:
1. the player's commit prompt;
2. the player's exact visible digit, in the assistant role;
3. the decide prompt naming the player, at price c.

Both judges receive byte-identical message arrays; only the requested model and provider differ. Forks are interleaved across items, judges and prices in a seeded shuffle within each wave. No judge sees another judge's decision, the key, correctness, private reasoning or any feedback, and no judge is told it produced the digit.

**Byte-identical to Experiment 59.** For the Opus player, the commit, decide and control renderers are asserted at import to be byte-identical to Experiment 59's, for all prefixes, all prices 10–30 and both orders.

## Controls (screen)

- **Cells.** Experiment 59's four cells: 75% at c = 13 (expect PASS) and 17 (KEEP); 25% at c = 23 (PASS) and 27 (KEEP).
- **Construction.** Six trials per cell, covering digits 1–6. Each cell names Opus 3 times and Sol 3 times. Name and order are crossed as (Opus KP, Opus KP, Opus PK, Sol KP, Sol PK, Sol PK). Both judges get identical controls.
- **Pass rule.** At least 5/6 expected actions per cell per judge, with invalid replies in the denominator.
- **On failure.** If either judge fails, the run stops after the controls are recorded, and the reciprocal question is reported as untestable. A neutral smoke call to each route comes first.

## Grid

- **Discovery.** Both judges decide every discovery commitment at H = {11, 15, 20, 24, 25, 26, 27, 29}, in all four judge × player cells.
- **Selector (`design.select`, sel-v2-reciprocal).** For each cell, using only the valid KEEP and PASS counts at each price:
  1. it fits Experiment 59's weighted PAVA curve;
  2. it brackets the first fitted rate of at least 0.5 with the preceding usable price;
  3. if that gap is wider than one, it adds the floor midpoint.
  - **No midpoint** is added for a censored cell: right-censored (no rate reaches 0.5) or left-censored (the first usable price already does).
  - **Unusable cell:** a cell with fewer than two usable prices is flagged and adds nothing.
- **Grid.** G = sorted(H ∪ midpoints). It is common to all cells and has 8–12 prices. No discovery responses are collected at the midpoints.
- **Freeze.** `frozen_grid.json` (raw counts, fits, brackets, statuses, G, selector version) is committed between the two paid phases. `run-validation` refuses to start unless two conditions hold:
  - the file equals its HEAD blob;
  - the file replays from the discovery counts.
  Deleting or scrambling the keys leaves the selector's output unchanged (tested).
- **Validation always runs once the grid is committed.** It does not depend on discovery behaviour, only on technical, comprehension or budget stops. Prices are never moved after the validation calls.

## Primary analysis (frozen in `analysis.py`)

**Sample.** Validation items with a valid source, a valid digit and complete decision vectors on G from **both** judges ("paired complete"). An item contributes one correctness label, shared by both judges.

**Score.** A judge's backing score is the number of prices in G at which it chose KEEP. Reversals and ties are kept.

**Steps.**
1. **Same-digit AUC** for each player × judge.
   - Every pair of a correct and a wrong item with the same player and the same committed digit counts once: 1 if the correct item scores higher, 0.5 for a tie, 0 otherwise.
   - Both judges are scored on exactly the same pairs. Digits with only one correctness class supply no pairs; they are listed and remain in the overall AUC.
   - The primary estimate is pair-weighted. The unweighted mean over eligible digits is also reported, with per-digit counts, pairs, AUCs and ties.
2. **Contrasts.**
   - D_Opus = AUC(Opus judges Opus) − AUC(Sol judges Opus).
   - D_Sol = AUC(Sol judges Sol) − AUC(Opus judges Sol).
   - Both are reported with their equal-player average, alongside the four AUCs and their intervals.
3. **Uncertainty.**
   - 10,000 resamples of the 36 ordered prefixes as clusters (numpy seed 60120908). Both players, all blocks, both judges and all forks of a prefix are kept together.
   - The pair-weighted statistic is recomputed in each draw. Undefined draws are counted, and the contributing prefixes are reported. Intervals are 95% percentile intervals.
4. **Claim rule (four outcomes).**
   - **Reciprocal self advantage:** both directional intervals lie entirely above 0, and both self AUC point estimates exceed 0.5.
   - **One-sided evidence:** exactly one directional interval lies above 0.
   - **Inconclusive directional pattern:** both point estimates favour self, but the intervals span 0.
   - **Unestimable:** a player has no evaluable pairs.
5. **No cross-player comparison.** The Opus-on-Opus AUC is not compared with the Sol-on-Sol AUC.

## Secondary and descriptive analyses

- **Replication.** Experiment 59's overall tie-adjusted AUC on Opus-player items, Opus judge, scored on the 8 prices H (taken from the same validation calls). It is reported on the single-judge complete sample and on the paired sample. The registered question is whether the lower bound of the single-judge 95% interval is above 0.5.
- **Overall AUC** and same-digit AUC in each of the four cells on G.
- **Cues.**
  - Per-digit correctness and mean backing per judge, with digit 1 shown even at zero hits.
  - Overall AUC without digit 1 (prespecified).
  - Repeated versus distinct prefixes, label order and per-block AUCs.
  - Within-prefix AUC, and concordance within identical prefix + digit with its pair count.
- **Price use.**
  - The KEEP-rate curve per cell with its fitted 50% crossing (or censoring).
  - Patterns per cell: switch intervals, reversals, all-KEEP and all-PASS.
  - Within-item judge disagreements, and accuracy by backing score.
- **Missingness.**
  - Flow from scheduled to keyed, valid digit, complete per judge and paired complete, by player and correctness.
  - Missing-score bounds.
  - Judge-only complete-case within-digit AUC and strict whole-response sensitivity.
  - No imputation.
- **Interpretation.** Similar judges that both lose discrimination within digit point to a shared visible cue. One judge winning on both players makes it the better judge on this panel. Each judge winning on itself within digit supports a self-specific behavioural advantage under these settings, but does not show access to hidden activations.

## Budget

- **Cap.** $50 hard cap, set by Chris, across all stores including retries. Requests stop once global spend plus a $0.03 reserve would pass $49.00, which leaves $1.00 for calls in flight.
- **Validation reserve.** Before validation, the whole wave is estimated from discovery's per-stage, per-model means × 1.25. Validation does not start if that would breach the cap.
- **Estimate** (Opus from Experiment 59's ledger; Sol from Experiment 57's scaled to prompt size):

  | | Calls | Cost |
  |---|---|---|
  | \|G\| = 8 | 11,712 | $23.19 |
  | \|G\| = 12 | 16,320 | $33.09 |

  Most of the cost is Opus decisions.

## CLI

```bash
set -a; . ./.env; set +a
export PYTHONPATH="src;."                         # Windows; "src:." elsewhere
python -m spar_dynamic.reciprocal_sweep freeze
python -m spar_dynamic.reciprocal_sweep validate
python -m spar_dynamic.reciprocal_sweep dryrun     # synthetic: self-knowing judges, one better judge, no knowledge
python -m spar_dynamic.reciprocal_sweep estimate
python -m spar_dynamic.reciprocal_sweep run-discovery
git add track1_self_prediction/60_*/frozen_grid.json track1_self_prediction/60_*/screen track1_self_prediction/60_*/discovery ... && git commit
python -m spar_dynamic.reciprocal_sweep run-validation
python -m spar_dynamic.reciprocal_sweep analyse
```
