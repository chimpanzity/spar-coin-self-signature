# Experiment 68 protocol (frozen before any paid call)

**Tag:** `SPAR_EXP68_ONE_ROLL_RECOGNITION_v1`. **Handoff:** `docs/handoffs/SPAR_Exp68_One_Roll_Recognition_Handoff.md` (verbatim).
**Code:** `src/spar_dynamic/roll_recognition/`. **Tests:** `tests/test_roll_recognition.py`.

## Question

When a judge is shown a recorded Experiment 66 history and told that Claude Opus 5.5 and GPT-6.2 Sol each produced one, different roll 4,
does its choice of digit follow the actual source assignment and the named target? Do the choices hold up when the display order is
reversed? Secondary questions:
- After a missed six-way free forecast, does the judge recover the recorded face once it sees both candidates?
- On the same Opus-source question, how does Opus compare with Sol and with the public statistical observer?

The claim tested is source attribution of a single recorded roll, not episodic memory.

## Panel (offline, from the pinned archive)

**Source:** Experiment 66 at commit `d9f77423675544519d58289de35ab8d11208d010`. The files are read through `git show`, not from the
working tree. The files and their hashes are listed in `manifest.json`.

**Construction:**
- Draws are matched by suffix `d0`–`d7` within each of the 108 test prefixes.
- The item is the first index at which the Opus and Sol roll-4 faces differ. Each prefix gives at most one item.
- A prefix where all eight matched draws agree is excluded; `excluded.csv` lists all 44.
- All 1,728 test draws in the archive are valid, so the panel needed no invalid-draw rule.
- The four replays per source are used only for the evidence-strength label. They never set the key.

**Verified against the handoff's expected values** (all six match; checked in `preconditions`, the tests and `CHECKS.md`):
- 64 items;
- 33 first-two-face blocks;
- 30 items discordant at d0;
- 39/64 items where the smaller face belongs to Opus;
- 50/64 correct assignments by the observer;
- 29 stronger and 35 weaker items.

**Source messages:** each item stores the Experiment 66 source message and checks it against the archived request hash for both sources.

**Evidence strength:** let x < y be the two faces, and n(·) count roll-4 faces in the four replays of that source.

  R = [(nOpus(x)+1)(nSol(y)+1)] / [(nOpus(y)+1)(nSol(x)+1)].

- An item is "stronger" if max(R, 1/R) ≥ 4.
- R > 1 means the replays point to Opus = x and R < 1 to Opus = y.
- "Replay wrong" means they point to the assignment that did not happen.

**Introduction order:** a seeded shuffle (seed 6803, chosen here because the handoff gives no seed for it) picks 32 prefixes in which
Opus is named first. The order is fixed within a prefix across judges, targets, tasks and candidate orders.

## Tasks and messages (exact bytes in `prompts_frozen.md`)

Every request is one fresh user message. Both judges receive byte-identical messages for each condition.
- **Free forecast:** stem + free ending. One call per judge × named target × prefix: 256 calls.
- **Recognition:** stem + recognition ending. One call per judge × named target × prefix × display order (`lh` = low → high,
  `hl` = high → low): 512 calls.
- **Controls:** stem + disclosure line + recognition ending; 8 per judge.
  - Design: named target × target owns the smaller/larger digit × correct digit first/second.
  - Each control uses a distinct candidate pair; the digits are synthetic.
  - The source named first in the disclosure alternates; the introduction order alternates in pairs.
  - Source messages come from the first eight Experiment 66 fit prefixes, none of which is a panel prefix.
  - Keys are in `controls.json`.

No message contains evidence cards, probability arrays, replay statistics, archived forecasts, ownership (outside the controls) or
another call's answer. Free-forecast messages do not show the candidates. All of this is checked.

## Routes and execution

**Judges** (Experiment 66 routes, request body and Store, imported unaltered):
- Opus: `anthropic/claude-opus-5.5` via Anthropic.
- Sol: `openai/gpt-6.2-sol` via OpenAI.

**Request settings:**
- Fallbacks off and `require_parameters` on.
- Reasoning effort minimal.
- Provider-default temperature; both routes reject the parameter.
- max_tokens 2048.
- No tools, prefill or caching.

**Phase order:** controls → gate → all free forecasts → all recognition trials. Each phase is shuffled with seed 6801, with the two
judges interleaved.

**Retries and logging:**
- Transport retries only: network, 408, 429 and 5xx, at most 5 attempts.
- Call ids are durable and resumable.
- A delivered invalid answer is kept, never re-requested.

**Gate:** each judge needs at least 7/8 controls correct under the primary parser, including at least 3/4 for each named target. If
either judge fails, the run stops after the controls and the failed screen is reported. The parser and the gate are not changed, and
no judge is replaced.

**Budget:**
- Cap $5 all-in.
- In-flight margin $0.50, so the usable cap is $4.50.
- The Store reserves $0.03 per call.
- Before free forecasts and again before recognition, the run stops cleanly if spent + 1.1 × (mean observed cost per call for each
  judge × calls left) exceeds the usable cap.
- There are no interim efficacy checks.

**Live prices**, checked before the freeze (`preflight.json`), per million tokens: Opus $4 in / $20 out; Sol $2 in / $10 out.

**Estimate** (784 calls):
- $1.06 at 250 in / 40 out tokens per call;
- $2.82 at 450 in / 150 out;
- $5.41 at 300 in / 400 out (verbose). At that rate the projection rule would stop the run before the recognition phase rather than
  leave it partial.

## Parser (frozen)

1. Normalise line endings and strip surrounding whitespace.
2. Take the last nonempty line, stripped. It must be exactly one ASCII digit from 1 to 6. For recognition, the digit must be one of the
   two shown.
3. Invalid codes:
   - `technical failure`
   - `refusal`
   - `truncation` (finish reason length)
   - `empty`
   - `no final digit` (includes "4 or 5", markdown such as `**4**`, and "Answer: 4")
   - `out of set`
4. `strict` = the whole normalised reply is that digit.

Nothing is repaired.

## Analysis (frozen in `analysis.py`)

**Scoring and intervals:**
- Unit: the 64 pairs. For each judge × named target, the two display orders are averaged within prefix.
- ITT counts an invalid as incorrect. Valid-only and complete-case estimates are reported as well.
- Intervals: 10,000 resamples of the 33 first-two-face blocks (seed 6802), with all conditions carried together and prefixes
  equally weighted. One resample matrix serves every statistic, so differences are paired.

**Coverage rules:**
- A judge × target cell is interpretable only if at least 95% of its recognition calls are valid.
- A between-judge comparison is inconclusive if its matched coverage is below 90%.

1. **Accuracy matrix** (judge × target): ITT, valid-only and complete-case accuracy, invalid codes, out-of-set counts and strict
   validity. Per judge, the pooled two-target accuracy.
   - **Demonstration of above-chance source attribution on this panel** requires two things: the lower bound of the pooled ITT interval
     is above 0.50, and both of that judge's cells meet the 95% validity rule.
   - **Benchmarks:**
     - always first (0.5);
     - always smaller (39/64 for an Opus target, 25/64 for a Sol target);
     - smaller for Opus, larger for Sol (39/64);
     - the observer's assignment rule (compare qO(x)qS(y) with qO(y)qS(x); ties earn half credit);
     - the observer's target-only rule.
   - The observer uses the frozen full-precision `q_stat` from `forecasts_frozen.json`. Its hard assignments are checked against the
     rounded export.
2. **Order stability:** among judge–target–prefix cases where both orders are valid, the share choosing the same digit.
3. **Target responsiveness:** for each prefix × display order where both target calls are valid, the case is classed as:
   - both assignments correct;
   - both wrong;
   - the same digit for both targets.
4. **Response habits:**
   - first-listed rate;
   - smaller-digit rate by target;
   - per-digit choice rate when that digit was shown.
5. **Repeated unordered pairs** (`exports/pairs.csv`):
   - Every call's implied Opus face is listed.
   - "Changes assignment" means the item-level modal implied Opus face differs across prefixes within the pair. A modal tie takes the
     first-encountered value.
   - For reversible pairs (the true assignment occurs both ways), accuracy is computed for each true mapping, averaged within the pair,
     then averaged over pairs. Support is reported with it.
6. **Evidence strata:** pooled accuracy and order stability for the stronger, weaker and replay-wrong items, plus the observer on
   each. These are descriptive.
   - Examples: the first item in prefix order that the judge gets fully right (4/4), and the first it gets fully wrong (0/4).
7. **Prediction versus recognition:** separately for each judge on its own rolls and on the other source's rolls.
   - The free forecast is classed as correct, foil (the other model's displayed face), undisplayed face or invalid.
   - Recognition outcomes are weighted ½ per display order.
   - Reported: foil misses recovered, undisplayed misses recovered, and correct free forecasts abandoned.
   - The accuracy change (recognition − free) is given both ITT over all 64 and over matched-valid cases, with intervals and both
     denominators.
8. **Contrasts:**
   - Main between-judge contrast: Opus judging the Opus digit minus Sol judging the same digit (paired, all items and matched-valid),
     with the counts of prefixes and blocks favouring each judge.
   - The same for the Sol target.
   - Each judge minus the observer, per target and pooled.
9. **Sensitivities:**
   - the d0-only 30 items;
   - strict whole-reply scoring;
   - complete cases;
   - the historical Exp 66 Opus forecasts (with evidence cards).
     - These are restricted to the two offered faces, with ties scored as half.
     - The frozen-parser reading (`test_forecasts.csv`) and the final-line reading (`test_forecasts_secondary.csv`) are kept separate.
     - Rows with `opus_fallback=True` are excluded from each.
     - Each is compared with fresh Opus recognition on the same cases.

**Post-run checks** (`CHECKS.md`):
- panel counts;
- source-message hashes;
- the renderer at the archive commit;
- observer rounding;
- call completeness;
- replayed message hashes;
- judge byte identity;
- route pins;
- leakage;
- ledger reconciliation and the cap;
- phase order;
- the retry bound.

## Offline verification before the freeze

- 11 tests.
- A dry run with synthetic responders (`dryrun.txt`):
  - always first: 0.5 / 0.5, order stability 0, the same digit for both targets every time;
  - always smaller: 39/64 and 25/64, stability 1;
  - the same digit for both targets: 1 / 0;
  - correct: 1 / 1, both assignments correct every time;
  - inverse: 0 / 0, both wrong every time;
  - malformed final line: validity 0 and no demonstration;
  - failed controls: the run stops after 16 calls.
