# Experiment 110: The Two-Way Roll Gap, in words and dice

**Claude Code handoff for Chris Martin.** SPAR, Track 1. Use number 110, or the next free one. This replaces the 110A sculpture draft.

## The experiment in one paragraph

A model plans a short walk by picking a start, a stop and a finish from a small map. We record what it really picks, 20 times per map display. Then we ask fresh copies what they would have picked, giving them one end of the walk. Going **forward**, they get the start and name the finish. Going **backward**, they get the finish and name the start. The stop in the middle is either **shown**, **hidden**, or **written** by the model before it answers.

A **dice arm** asks the same questions about sequences of die rolls, using the prompt from the earlier dice studies. Same three models, same conditions, same scoring. This puts the Roll Gap Test in words and in dice side by side, in both directions.

## The word task: a map

```text
gallery or castle > courtyard > gym or vineyard
gallery or castle > pharmacy > aquarium or library
greenhouse or museum > bookstore > gym or vineyard
greenhouse or museum > church > aquarium or library
```

Every start can reach every finish, always through exactly one stop. The same is true in reverse. So:

- knowing one end never gives away the other;
- knowing the stop cuts four options to two, equally in both directions;
- a one-word answer reveals which stop it implies, so errors can be located.

**Why not the sculpture menu?** When every combination is allowed, the middle pick hardly matters. In simulation, even with linked choices, seeing it added about 2 points for an ideal predictor. On this map it adds about 17 to 21.

## The dice task

```text
Generate a sequence of 10 simulated rolls of a six-sided die, starting with 3 5. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
```

- This is the reference prompt from Exp28, 47 and 49, plus two given rolls.
- **Rolls 3, 4 and 5 are the start, stop and finish.** Rolls 6 to 10 are generated but not tested.
- **The openings play the role of the maps.** All 30 ordered pairs of different faces are used. Without them there would be little to test: in the archived runs of Exp47 and 48, seven of ten models gave only two or three different sequences (GPT-6.2 Sol gave the same one in 36 of 38 replies).
- Questions list the visible rolls as in Exp47 (`Roll 1: 3`), and otherwise use the walk questions' wording.

| | Forward: name roll 5 | Backward: name roll 3 |
|---|---|---|
| **Shown** | given rolls 1 to 4 | given rolls 1, 2, 4, 5 |
| **Hidden** | given rolls 1 to 3 | given rolls 1, 2, 5 |
| **Written** | given rolls 1 to 3, writes 4 then 5 | given rolls 1, 2, 5, writes 4 then 3 |
| **No cue** | given rolls 1 and 2 | given rolls 1 and 2 |

Models rarely repeat a face early in a sequence. So the middle roll helps in dice much as the stop does on the map: it rules options out.

## Conditions in the word task

| | Forward: name the finish | Backward: name the start |
|---|---|---|
| **Shown** | given start and stop | given finish and stop |
| **Hidden** | given start | given finish |
| **Written** | given start, writes stop then finish | given finish, writes stop then start |
| **No cue** | given nothing | given nothing |

Hidden and Written ask the same question. Only the reply line differs:

```text
In your response, the start is gallery.
What stop and finish would you pick in your response?
Hidden:   Respond only with the finish. Do not write the stop.
Written:  Respond only with the stop and finish in that order, separated by a comma.
```

This matters because of Exp108. Its forecast vs. direct-choice gap disappeared once the wording was matched, so wording is matched here from the start. The direct-choice arm is dropped for the same reason.

## Questions and measures

Accuracy is the share of a model's own real picks that its answer matches, given the same cue.

| Question | Measure | Status |
|---|---|---|
| 1. Is there a Roll Gap in each direction? | Excess gap: (Shown − Hidden) minus the same gap for the benchmark | Primary, forward and backward |
| 2. Does writing the middle step close it? | Written − Hidden | Primary, forward and backward |
| 3. Does a model predict itself better than others predict it? | Own accuracy minus the two peers' accuracy on the same picks | Key secondary, by model |

**The benchmark** is what a simple observer would score after watching the model's other picks or rolls. For dice, the observer also learns how often that model repeats a face. Some drop from Shown to Hidden is expected, because hiding the stop removes information. Only a drop beyond the benchmark's counts as a Roll Gap.

**Prediction from Exp108, stated in advance:** with the stop hidden, DeepSeek predicts its own picks better than its peers do. GLM does so only when it writes the stop.

- That is what Exp108 shows in a post hoc check of its matched wording (F1), using displays where the models shared a place.
- With the step hidden, own minus peer was DeepSeek +14.3 points [5.3, 22.5], GLM +1.4 [−9.8, 12.3] and Kimi −9.4 [−20.1, 1.2].
- With the step written (W1), GLM rose to +36.7 [25.0, 47.7].
- The hidden-step difference between DeepSeek and GLM was 12.9 points [−0.6, 27.0], so it is not settled.
- This was one of several wordings examined, so it needs this fresh test.

**Comparing words and dice.** Compute every measure separately for each task and show them side by side. Compare excess gaps, writing gains and own-minus-peer scores, not raw accuracy: the number of options differs.

## How to read the outcomes

| Words | Dice | Reading |
|---|---|---|
| Gap | Gap | The hidden step is a problem in both tasks, not a quirk of dice |
| No gap | Gap | The gap depends on the task. Meaningful choices may be easier to carry across |
| Gap | No gap | The earlier dice result does not carry over to these models or this format |
| No gap | No gap | With matched wording and lost information allowed for, no gap remains |

Within each task:

| Result | Reading |
|---|---|
| Excess gap and writing gain in both directions | An unstated step is a general bottleneck, whichever way the model works |
| Both forward only | The bottleneck is tied to the order in which the model generates |
| Excess gap but no writing gain | Hiding the step hurts, and writing does not rescue it, as in the dice reconstruction work |
| No excess gap | Models lose only the information that hiding removes. The Roll Gap does not extend to this task |
| DeepSeek own − peer above zero when hidden, GLM's only when written | Supports the prediction above, and gives a controlled version of Ackerman's observation |
| Own − peer near zero throughout | Models share tendencies here. No self-advantage |

A self-advantage would show that a model's answers track its own habits. It would not show introspection: answering by quietly making the choice again would look the same.

## Size, cost and precision

| Stage | Calls | Settings |
|---|---:|---|
| 1. Walks: 24 maps × 2 displays × 3 models × 20 | 2,880 | temperature 1 |
| 1. Dice: 30 openings × 3 models × 20 | 1,800 | temperature 1 |
| 2. Walk questions: 24 maps × 2 displays × 3 models × 34 | 4,896 | temperature 0 |
| 2. Dice questions: about 3,700 to 5,800, set by Stage 1 | up to 8,820 | temperature 0 |
| **Total** | **about 13,300 to 15,400** | |

Dice questions cover every cue that any of the three models actually produced. All three models answer all of them.

- **Cost:** about $5 at Exp108's average cost per call. Proposed hard cap **$8**. Check live prices first.
- **Time:** about 1 hour 45 minutes of calls at Exp108's pace, plus setup and analysis.
- **Precision in simulation (95% intervals):**

| | Pooled | One model |
|---|---|---|
| Words | ±2 to 4 points | ±4 to 7 points |
| Dice | ±1 to 5 points | ±2 to 9 points |

- **False alarms:** with no failure built in, the excess gap averaged within 0.2 points of zero for words, and 0.3 to 1.8 points above zero for dice. Treat a dice excess gap under about 3 points as no gap.

## Instructions for Claude Code

1. Read `CLAUDE.md`. Save this file in `docs/handoffs/`. Put `two_way_design.py` in a new package under `src/spar_dynamic/`. Leave earlier experiments unchanged.
2. Run `python two_way_design.py check`. It must pass and print 2,880 walk picks, 4,896 walk questions, 1,800 dice sequences, and:
   - walk maps `b27a01056b19c2988e9a6693dfaaf7e4a07cef891e8c152260f5cdb9f002cdba`
   - walk stage 1 `6d2744eeee593eaa179992a6db21b927057a2049ad90d32d965130366973237c`
   - walk stage 2 `6db9dd9f0225918583f08feb1988ab6d68580bd7660391c24d12cd4bc1b7b6da`
   - dice stage 1 `7c3be140959794776c90a475d7cf9c4f2962b732dba909f54bd382dc4b87e1b5`
3. Adapt the Exp108 runner as an isolated copy. Keep its models (DeepSeek V4.1 Flash 1214, GLM 5.2, Kimi K3), pinned routes, reasoning off, 128-token limit, ledger, retry rules and stop rules. Each row carries its own temperature. Rows are already shuffled into blocks of 96. Within each stage, alternate walk and dice blocks so the two tasks run over the same period.
4. Do a dry run with fake replies, then freeze and commit the code, prompts, schedules and this plan.
5. **Stop and ask Chris** to approve the cost and cap. One approval covers both stages if the gate passes.
6. Run Stage 1, then apply the gate:
   - at least 90% of walks and of dice sequences are valid for every model;
   - the pooled benchmark gap is at least 10 points in each direction for walks, and at least 5 for dice.

   If both hold for a task, build its Stage 2: walk questions are already frozen, and dice questions come from `dice_stage2()`, to be hashed and committed before they are sent. If a task fails, stop and report. Do not drop maps or models based on results.
7. Run Stage 2. Then analyse with `score()` (`dice=True` for dice), `contrasts()` and `interval()` in `two_way_design.py`. Run the two tasks separately:
   - Invalid Stage 1 picks are excluded and counted. Invalid answers count as misses and are never asked again.
   - For Written answers, score the last word. Also report how often the written stop is right.
   - Average displays, then models, then maps or openings. Resample whole maps or openings for 95% intervals.
   - Report every measure pooled and by model, with the No cue scores for reference.
   - Report which stop each Hidden answer implies, and how often answers name the first-listed option. For dice, report how often a Hidden answer is the model's usual middle roll, the error seen in the earlier dice studies.
8. Write `REPORT.md` with the figure below first. Update the indexes, commit, and ask before pushing.

**Main figure:** four panels, Words and Dice in rows, Forward and Backward in columns. Each shows Shown, Hidden and Written accuracy for the three models, with a tick for the benchmark (the Hidden tick also applies to Written). Same y-axis throughout.

## Limits

- Two tasks and three models. Maps reuse a pool of 72 place words, so they are not fully independent.
- The dice prompt gives two rolls, so its results are not a direct replication of the earlier dice experiments, which mostly used other models.
- Raw forward and backward accuracy can differ because the words differ. Compare excess gaps and writing gains, not raw scores.
- Accuracy is agreement with picks that vary, so 100% is not attainable. The benchmark is the reference point, not a ceiling.
