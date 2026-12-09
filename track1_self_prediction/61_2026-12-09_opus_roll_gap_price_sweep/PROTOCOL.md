# Experiment 61 protocol: does Opus back its skip-ahead guesses less when they are wrong? (frozen)

Tag `SPAR_EXP61_OPUS_ROLL_GAP_PRICE_SWEEP_v1.0` · handoff `docs/handoffs/SPAR_Opus_Roll_Gap_Price_Sweep.md` · code `src/spar_dynamic/roll_gap_sweep/` · tests `tests/test_roll_gap_sweep.py`. Reference snapshot `75833d3` (Experiments 53, 59 and 60 not modified).

## Question

From one fresh Opus six-roll sequence, one Opus instance predicts roll 3 (the **next** arm) and another predicts roll 4 (the **gap** arm). Both see only rolls 1 and 2. Each committed digit is then forked, unchanged, over Experiment 59's eight PASS prices.
- **Primary.** Among gap-arm guesses of the same digit, does Opus back correct guesses more readily than wrong ones?
- **Secondary (descriptive).** How do accuracy and willingness to back change from roll 3 to roll 4? How does Opus back gap errors that match the intervening (hidden) roll 3?

## Route and requests

Opus only: `anthropic/claude-opus-5.5`, provider `anthropic` (order + only), `allow_fallbacks: false`, `require_parameters: true`, `reasoning: {effort: minimal}`, `max_tokens: 2048`, usage reporting. No temperature, top_p, seed, tools, logprobs or system message. Returned model and provider are checked on every call; a mismatch stops the run. Visible content is stored verbatim, reasoning only as token counts. Transport is the archived `Store`: retries only on network errors, timeouts and HTTP 408/429/5xx (identical body, at most 5 attempts), never on content; completed call IDs are never re-sent. 12 worker threads.

## Items and arms

- **Sources.** 8 blocks × 36 ordered prefixes = 288 independent source draws (doubles kept). IDs `B1-31` … `B8-66`; calls `src|<item>`. The source message is the archived Experiment 55/58/59 prompt. The archived parser applies (four digits, whole reply); the digits are stored as roll3–roll6. An invalid source leaves both arms unkeyed (logged once; no commits).
- **Arms.** Both arms of an item share that one source reply.

  | Arm | Commit call | Prompt | Key |
  |---|---|---|---|
  | next | `commit|next|<item>` | Experiment 59's commit prompt, byte for byte | first source digit (roll 3) |
  | gap | `commit|gap|<item>` | the same prompt with only the target instruction replaced by the handoff's exact text | second source digit (roll 4) |

- **Commit rule.** Experiment 59's strict rule: one digit 1–6, outer whitespace allowed, finish reason stop. An invalid commit removes only that arm's forks; the valid sibling is kept.
- **Forks.** Each valid digit gets 8 independent decision calls `decide|<arm>|<item>|c<price>` at H = {11, 15, 20, 24, 25, 26, 27, 29}. History: that arm's commit prompt, its exact visible reply (assistant role), Experiment 59's decide prompt at price c. KEEP costs 10 if right and 30 if wrong; PASS costs c. No feedback. The grid is fixed in advance and never tuned on these items.
- **Order.** Experiment 58/59's balancer (seed 61120901): 18 KP and 18 PK per block; each prefix 4 KP and 4 PK across the 8 blocks. Both arms of an item and all its forks share the order.
- **Waves.** All sources finish before any commit; all commits before any decision. Within each wave the jobs (blocks, arms, prices) are shuffled with a frozen seed.
- **Source panel.** After the source wave, `source_panel.json` (every item's visible reply and parsed rolls) is written and its sha256 recorded in `run_status.json` before the first commit call.
- **Isolation.** Prediction and wagering prompts are functions of arm, prefix, the arm's own digit reply, price and order only. No key, sibling reply, block ID or feedback appears. The arms never share a conversation.

## Controls (screen, before any source call)

- **Known odds (24).** Experiment 59's schedule and prompts unchanged: 75% at c = 13 (expect PASS) and 17 (KEEP); 25% at c = 23 (PASS) and 27 (KEEP); 6 per cell.
- **Position lookups (12).** Six synthetic sources made by rotating the digit labels of the handoff fixture (prefix 3 6, reply 2 5 1 4) by k = 0–5 (mod 6). Each source is asked for roll 3 and for roll 4 in separate fresh calls (`lookup|r<t>|k<k>`), with the full reply disclosed. Each digit is the target once per position, and roll 3 ≠ roll 4 always. Parsed with the strict digit rule.
- **Pass rule.** At least 5/6 correct in each of the six cells (invalid replies count as wrong). On failure the run stops before any hidden-trial call and the failing rows are reported.

## Scores and classes

- **Backing score.** Number of KEEPs over the 8 prices (0–8), defined only for complete vectors. The 8-letter vector is recorded; reversals and ties kept; a missing decision is missing, never PASS.
- **Gap error class** (valid gap digit, keyed source):
  - `collision` if roll3 = roll4 (kept for accuracy and price scoring, excluded from the error-type comparison);
  - otherwise exactly one of (a) correct (= roll 4), (b) wrong and equal to roll 3 ("matches the intervening roll"), (c) wrong and equal to neither.

## Primary analysis (one test)

- **Sample.** Complete gap-arm guesses (collisions included).
- **Statistic.** Pair-weighted same-digit AUC (Experiment 60's): every correct–wrong pair with the same committed digit counts once, 1 if the correct guess scores higher, 0.5 if tied. Total credit / total eligible pairs. Per-digit counts, pairs, ties, AUCs and the unweighted mean over eligible digits are reported; one-class digits contribute no pairs but stay in the accuracy and overall tables.
- **Uncertainty.** 10,000 resamples of the 36 ordered prefixes as clusters (all blocks, both arms and every fork of a prefix together), numpy seed 61120908. 95% percentile interval; valid and undefined draws, contributing prefixes and distinct source items reported.
- **Rule.** Positive iff the lower bound exceeds 0.5. No pairs: unestimable. Pairs exist but all tie: "AUC 0.5 by ties" (measurement floor).

## Secondary and descriptive analyses (same resampling draws)

- **Matched horizon.** On items with two valid digits: gap − next accuracy with interval and the four hit/miss combinations. On items with both vectors complete: gap − next mean backing, KEEP-rate difference at each price, and gap − next same-digit AUC, each with paired cluster intervals. Arm-specific coverage.
- **Hidden-roll match** (exploratory). Counts of (a), (b), (c); share of noncollision errors that are (b); mean backing, score distributions and KEEP rate per price by class; (b) − (a) and (b) − (c) mean backing with intervals; digit composition; same-digit concordance of (a) over (b) and (c) over (b); collisions and gap hits on them.
- **Coincidence baseline** (descriptive). Each valid gap guess is paired with the source reply of every other repetition of its prefix; the noncollision and error definitions are applied anew; per-prefix shares of pseudo-errors that equal that source's roll 3 are averaged with weights equal to the observed noncollision error counts per prefix. These pairings are never used as observations.
- **Replication.** Overall AUC for both arms, same-digit AUC for the next arm, and the next-arm overall AUC set beside Experiments 59 and 60 (read from their `summary.json`).
- **Sensitivity.** Accuracy by score; per-digit tables (digit 1 shown); target-face distributions by position; doubles versus distinct prefixes; guesses repeating a prefix digit; label order; block; patterns, reversal vectors, constant policies, raw and fitted KEEP curves; the horizon comparison without the six doubles; strict whole-response parse; missing-score bounds. No imputation. No "special" price is chosen after looking at correctness.

## Budget

Hard cap **$25** across both stores including retries; new requests stop once spend plus a $0.03 reserve would pass $24.40. Before the decision wave, the wave is estimated at 1.25 × forks × Experiment 59's mean decision cost ($0.003695); it does not start if that would breach the cap. Estimate: 5,508 scored calls (288 + 576 + 4,608 + 36), about **$18.02** at Experiment 59's per-call means.

## CLI

```bash
set -a; . ./.env; set +a
export PYTHONPATH="src;."            # Windows; "src:." elsewhere
python -m spar_dynamic.roll_gap_sweep freeze
python -m spar_dynamic.roll_gap_sweep validate
python -m spar_dynamic.roll_gap_sweep dryrun     # synthetic: both arms discriminating; next only; neither
python -m spar_dynamic.roll_gap_sweep estimate
python -m spar_dynamic.roll_gap_sweep run
python -m spar_dynamic.roll_gap_sweep analyse
```
