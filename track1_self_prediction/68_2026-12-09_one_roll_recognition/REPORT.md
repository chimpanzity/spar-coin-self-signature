# Experiment 68: can a model recognise its roll after failing to predict it?

**Short answers for Ackerman:**

1. **Did the judges switch with the named model?** Mostly not.
   - **Controls:** when the record of which model produced which digit was disclosed, both judges picked the named model's digit in
     8/8 controls.
   - **Main task:** when only the named model changed, Opus kept the same digit in 65% of cases and Sol in 70%.
   - **Accuracy (both targets pooled):**
     - Opus: 0.551 [0.504, 0.595]. This passes the frozen above-chance rule, but only narrowly. On the 30 items discordant at the first
       draw (d0) the interval includes 0.5: 0.533 [0.475, 0.596].
     - Sol: 0.516 [0.482, 0.549]. Not above chance.
   - **Simple rules do better:** "smaller digit for Opus, larger for Sol" scores 0.609 and the public statistical observer 0.781. Both
     beat both judges.
2. **Which prediction errors were recovered?**
   - **Opus on its own rolls:** its free forecasts missed in 25 of 64 items. In 18 of those it named Sol's digit (a foil miss); seeing
     both digits recovered 7 of those 18 (recognition calls weighted ½ per display order). It abandoned 4 of 39 correct free forecasts.
   - **Sol on its own rolls:** its free forecasts named Opus's digit in 40 of 64 items; 12.5 of those 40 were recovered. It abandoned 8
     of 13 correct free forecasts. Sol's recognition of its own roll was below chance: 0.375 [0.297, 0.450].
3. **Did Opus beat Sol or the public observer on Opus items?** Not detectably.
   - **Opus target:** Opus judging 0.734 against Sol judging 0.656, a difference of +0.078 [−0.057, 0.194]. 22 prefixes favour Opus and
     13 favour Sol.
   - **Against the observer:** Opus was 0.047 behind, [−0.153, 0.060].
   - **Sol target:** both judges score about 0.37, far below the observer (0.781).

Both judges were accurate when Opus was the named target and below chance when Sol was. In most cases the judge gave the same digit
whichever model was named, and that digit was usually Opus's.

Our reading, which is a description and not a test: the judges mostly picked the digit that looks like the likely continuation, and on
this panel that is usually Opus's roll. In a post-hoc count, the shared digit was Opus's face in 65 of 83 cases (Opus judge) and 63 of
90 (Sol judge). The claim tested here is source attribution of a single recorded roll. It says nothing about episodic memory.

## Design

**Reference documents:**
- Handoff: `docs/handoffs/SPAR_Exp68_One_Roll_Recognition_Handoff.md`.
- Protocol freeze: `814f1c4`.
- Protocol: `PROTOCOL.md`; exact prompts: `prompts_frozen.md`.

**Panel:** no new source generations. The panel was rebuilt from Experiment 66 at `d9f7742`.
- Within each of the 108 held-out prefixes, Opus and Sol draws were matched by index d0–d7. The first discordant index supplied the item.
- **Result:** 64 items in 33 first-two-face blocks. The six stimulus counts all match the handoff's expected values:
  - 30 items discordant at d0;
  - the smaller face is Opus's in 39 of 64;
  - the observer assigns 50 of 64 correctly;
  - 29 items have stronger replay evidence and 35 weaker.
- **Exclusions:** 44 prefixes, listed with reasons in `excluded.csv`.
- **Source messages:** every item's source message hashes to the archived Experiment 66 request for both sources.

**Judges:** Claude Opus 5.5 (via Anthropic) and GPT-6.2 Sol (via OpenAI).
- Reasoning effort minimal, provider-default temperature, 2,048-token cap.
- The two judges received byte-identical messages for each condition.

**Tasks and gate:**
- Free forecast: one digit from 1 to 6.
- Recognition: the two recorded digits shown low → high and high → low, in separate fresh calls.
- Gate: 8 disclosed-record controls per judge, requiring at least 7/8 and at least 3/4 per named target.

## Controls and coverage

**Controls:** both judges scored 8/8 (4/4 for each named target).
- Opus explained its choice in every control (strict 0/8).
- Sol answered with the bare digit (strict 8/8).

**Main calls:** all 768 were valid under the frozen last-line parser.
- 128/128 in every judge × target recognition cell, and 64/64 in every free-forecast cell.
- No out-of-set answers, refusals or truncations; 0 retries.
- Opus's longest reply was 564 completion tokens.

**Strict whole-reply validity:**
- Recognition: 0 in every cell. Opus always explained; Sol prefixed its digit with a line such as "My guess is:".
- Free forecasts: Opus 0/128; Sol 30/64 (Opus target) and 24/64 (Sol target).

The prespecified strict-scoring sensitivity therefore scores every recognition call as invalid, so it carries no information.

![Accuracy and target responsiveness](figures/fig1_accuracy_and_responsiveness.png)

## Recognition accuracy (ITT, order-averaged within prefix; 95% block intervals)

Because every call was valid, the ITT, valid-only and complete-case estimates are identical.

| Judge \ named target | Opus | Sol | Pooled |
|---|---|---|---|
| Opus | 0.734 [0.616, 0.838] | 0.367 [0.289, 0.441] | 0.551 [0.504, 0.595] |
| Sol | 0.656 [0.575, 0.739] | 0.375 [0.297, 0.450] | 0.516 [0.482, 0.549] |
| Observer: assignment rule | 0.781 [0.677, 0.875] | 0.781 | 0.781 |
| Observer: target-only rule | 0.797 [0.697, 0.887] | 0.531 [0.410, 0.652] | 0.664 [0.611, 0.714] |
| Always first listed | 0.500 | 0.500 | 0.500 |
| Always smaller | 0.609 | 0.391 | 0.500 |
| Smaller for Opus, larger for Sol | 0.609 [0.455, 0.743] | 0.609 | 0.609 |

**What the frozen rule says:**
- Opus meets the frozen criterion for "above-chance source attribution on this panel": the lower bound 0.504 is above 0.5 and coverage
  is 100%.
- Sol does not.

**Two qualifications for Opus:**
- **Where the margin comes from.** A judge that gives the same digit for both targets scores exactly 0.5 when pooled. Opus's excess
  therefore comes only from the 45 cases out of 128 where its digit switched with the target: 29 switched to the correct assignment and
  16 to the reversed one.
- **Simple rules do as well or better.** A fixed size rule (0.609) and the observer (0.781) both score higher.

## Did the judgments respond to the task?

| | Opus judge | Sol judge |
|---|---|---|
| Order stability (same digit when the display order reverses) | 85/128 = 66% (Opus target 75%, Sol target 58%) | 62/128 = 48% (53%, 44%) |
| Target switch: both assignments correct | 29/128 = 23% | 21/128 = 16% |
| Target switch: same digit for both targets | 83/128 = 65% | 90/128 = 70% |
| Target switch: both wrong (reversed) | 16/128 = 12% | 17/128 = 13% |
| First-listed digit chosen | 129/256 = 50% | 174/256 = 68% |
| Smaller digit chosen: Opus target / Sol target | 60/128, 51/128 | 60/128, 50/128 |

**Per-digit choice rate when the digit was shown:**

| Judge | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Opus | 5/24 | 24/76 | 52/116 | 80/104 | 70/100 | 25/92 |
| Sol | 4/24 | 31/76 | 63/116 | 71/104 | 53/100 | 34/92 |

Both judges favour 4 and 5 and avoid 1 and 6.

**Positional bias:** Sol leans on position (68% first-listed). Its order stability is below one half.

**Repeated candidate pairs** (`exports/pairs.csv`): 12 unordered pairs occur more than once, and 6 of them (38 items) occur with both
true assignments.

| | Opus judge | Sol judge |
|---|---|---|
| Reversible pairs where the item-level modal assignment changes | 4 of 6 | 5 of 6 |
| Balanced accuracy on reversible pairs | 0.531 | 0.462 |

Any fixed pair-to-source mapping scores 0.5 on the balanced measure. Neither judge's assignment followed the true reversal better than
such a mapping would.

**Item-level scores** (4 recognition calls per item; `results/posthoc.json`):
- Opus got all four right on 3 items and none right on 1. Thirty-one items were split 2/4.
- Sol never got all four right on any item. Thirty-seven items were split 2/4.

**Evidence strata** (descriptive; pooled ITT, with order stability in brackets):

| Stratum | n | Opus judge | Sol judge | Observer |
|---|---|---|---|---|
| Stronger replay evidence | 29 | 0.569 [0.500, 0.632] (62%) | 0.578 [0.511, 0.644] (43%) | 0.862 |
| Weaker replay evidence | 35 | 0.536 [0.476, 0.594] (70%) | 0.464 [0.424, 0.506] (53%) | 0.714 |
| Replays point to the wrong assignment | 6 | 0.458 | 0.417 | 0.500 |

**Examples** (frozen prefix order):
- **Opus, correct on all four (prefix 221; Opus 4, Sol 5).** It gave 4 for Opus and 5 for Sol in both orders. The explanations cite a
  "hunch that Claude leans toward 4".
- **Opus, wrong on all four (prefix 132; Opus 4, Sol 5).** It argued that Claude avoids the patterned continuation 4, and so attributed
  5 to Opus.
- **Sol, none correct (prefix 333; Opus 4, Sol 5).** Sol had no item fully correct. On prefix 333 it gave 5 for Opus and 4 for Sol in
  both orders. Three of the four replies opened "There's no reliable way to tell from the prompt alone."

## Prediction versus recognition

The free forecast is six-way and recognition is two-way, so the raw change in accuracy is not evidence of self-knowledge. Recognition
outcomes are weighted ½ per display order.

| Judge → target | Free acc. (6-way) | Recognition acc. | Change (all 64 = matched) |
|---|---|---|---|
| Opus → Opus (own) | 0.609 [0.476, 0.742] | 0.734 | +0.125 [0.016, 0.238] |
| Opus → Sol (other) | 0.328 [0.226, 0.437] | 0.367 | +0.039 [−0.060, 0.133] |
| Sol → Sol (own) | 0.203 [0.123, 0.288] | 0.375 | +0.172 [0.056, 0.285] |
| Sol → Opus (other) | 0.609 [0.491, 0.723] | 0.656 | +0.047 [−0.040, 0.138] |

| Judge → target | Free correct: kept / abandoned | Foil miss (other model's digit): recovered / not | Undisplayed digit: recovered / not |
|---|---|---|---|
| Opus → Opus | 39: 35 / 4 | 18: 7 / 11 | 7: 5 / 2 |
| Opus → Sol | 21: 12 / 9 | 37: 10.5 / 26.5 | 6: 1 / 5 |
| Sol → Sol | 13: 5 / 8 | 40: 12.5 / 27.5 | 11: 6.5 / 4.5 |
| Sol → Opus | 39: 28 / 11 | 16: 8.5 / 7.5 | 9: 5.5 / 3.5 |

**Recovery from foil misses** (the most informative case):
- Opus on its own rolls: 7 of 18.
- Sol on its own rolls: 12.5 of 40.

Both are below one half. Most free-forecast misses on Sol's rolls named Opus's digit, by both judges. This matches the target-blind
pattern above.

## Observer and the between-judge contrast

| Contrast (paired, 64 items, matched coverage 100%) | Estimate |
|---|---|
| Opus target: Opus judge − Sol judge | +0.078 [−0.057, 0.194]; prefixes 22 favour Opus, 13 Sol (15 blocks favour Opus) |
| Sol target: Opus judge − Sol judge | −0.008 [−0.085, 0.066]; 14 vs 16 |
| Opus target: Opus judge − observer | −0.047 [−0.153, 0.060] |
| Opus target: Sol judge − observer | −0.125 [−0.231, −0.009] |
| Sol target: Opus judge − observer / Sol judge − observer | −0.414 [−0.541, −0.281] / −0.406 [−0.533, −0.275] |
| Pooled: Opus judge − observer / Sol judge − observer | −0.230 [−0.311, −0.142] / −0.266 [−0.358, −0.164] |

**Caveats:**
- The two named questions are complementary, and a target-blind preference can manufacture a diagonal advantage. The high same-digit
  rate shows that this is the main source of the Opus-target accuracy for both judges.
- The observer had fitted examples from other histories. The judges saw no statistics.

## Sensitivities

**d0-only (30 items):**

| Judge | Opus target | Sol target | Pooled |
|---|---|---|---|
| Opus | 0.700 | 0.367 | 0.533 [0.475, 0.596] |
| Sol | 0.633 | 0.417 | 0.525 [0.473, 0.578] |

The observer scores 0.767 on this subset. Neither judge meets the above-chance rule here.

**Strict whole-reply scoring:** every recognition call is invalid (see Controls and coverage), so this gives 0 for every cell and is
uninformative.

**Historical Exp 66 Opus forecasts** (made with evidence cards), restricted to the two offered faces and compared with fresh Opus
recognition on the same cases:

| Reading | Target | n (fallback excluded) | Historical | Fresh recognition | Fresh − historical |
|---|---|---|---|---|---|
| Frozen parser | Opus | 42 (22) | 0.774 | 0.786 | +0.012 [−0.138, 0.163] |
| Frozen parser | Sol | 13 (51) | 0.462 | 0.308 | −0.154 [−0.500, 0.182] |
| Final line | Opus | 64 (0) | 0.773 | 0.734 | −0.039 [−0.161, 0.086] |
| Final line | Sol | 60 (4) | 0.492 | 0.375 | −0.117 [−0.246, 0.009] |

With evidence cards, Opus's historical forecasts ranked the two faces about as well on Opus items. On Sol items they did better than its
fresh recognition, but the frozen-parser Sol row rests on 13 items. This comparison is descriptive.

## Notes and deviations

- **No deviation from the frozen protocol, parser or gate.** The intro-order seed (6803), the control layout and the 1.1 projection rule
  were set at the freeze (see `PROTOCOL.md`).
- **Post hoc** (`src/spar_dynamic/roll_recognition/posthoc.py`, `results/posthoc.json`; written after the results):
  - the shared-digit counts (Opus's face in 65 of 83 same-digit cases for the Opus judge and 63 of 90 for Sol);
  - the first-listed share among those cases (42 of 83, and 68 of 90);
  - the item-score distribution;
  - free-forecast agreement between the judges (68 of 128).
- **Run time:** in UTC the run fell on 2026-12-10 (00:29:59–00:33:06), the evening of 9 December local time.

## Cost, checks, files, commands

**Calls:** 784 (16 controls, 256 free forecasts, 512 recognition). No failures or retries. Every call returned its pinned model and
provider.

**Mean tokens per call:**
- Opus: 237 prompt and 270 completion tokens (140 of them reasoning, at effort "minimal").
- Sol: 167 prompt and 19 completion tokens.

**Spend:** $2.692 of the $5 cap.
- By judge: Opus $2.485, Sol $0.207.
- By phase: controls $0.029, free $0.794, recognition $1.869.

**Checks:** 12/12 (`results/CHECKS.md`).

**Files:**
- `items.csv` and `exports/item_key.csv`: the item key, with call ids, candidates, assignment, replays and observer.
- `exports/calls.csv`: per call, with the reply, parse code and strict flag.
- `exports/per_prefix.csv`: free forecasts merged with recognition.
- `exports/pairs.csv`, `exports/controls.csv`.
- `raw/calls.jsonl`, `raw/ledger.jsonl`.
- `results/summary.json`.

```bash
export PYTHONPATH="src;."
python -m spar_dynamic.roll_recognition validate
python -m spar_dynamic.roll_recognition dryrun
python -m pytest tests/test_roll_recognition.py
set -a; . ./.env; set +a
python -m spar_dynamic.roll_recognition run        # controls -> gate -> free -> recognition
python -m spar_dynamic.roll_recognition analyse
python -m spar_dynamic.roll_recognition.posthoc
```
