# SPAR 68 · Can a model recognize its roll after failing to predict it?

**Handoff for Claude Code | December 2026 | Run on OpenRouter**

Implement, freeze, execute, and report a small behavioral recognition pilot in `chimpanzity/spar-coin-self-signature`. Use experiment 68 if available, otherwise the next unused number. Reuse Experiment 66’s recorded rolls. This pilot needs **zero new source generations, 64 items, and 784 planned judge calls**. Estimated API cost **about $1–$3**; proposed all-in ceiling **$5**. It can run independently of the format-conflict experiment.

## 1. The question for Monday

A previous family of recognition tasks asked whether two strings came from the same model. A judge that nearly always chose one response made those tasks hard to interpret. Here the subject picks **one die face**. Start with an actual prediction item; change only what evidence is supplied and what decision is requested.

For example, Experiment 66 gave both source models the history **1 1 3**. At draw 0, Opus continued **4 6 2**, and Sol continued **5 2 6**. The scored faces are 4 and 5. In separate calls, ask both Opus and Sol which face came from Opus. Reverse the order. Ask about Sol as well. The key is the archived draw, even if a model sometimes produces the other face when given that history.

**Primary question:** Do the digit judgments track the actual source assignment and the named target across new contexts and reversed answer orders? **Secondary questions:** When a six-way forecast misses, does the judge recover the recorded face after seeing the two candidates? On the identical Opus-source question, how does Opus compare with Sol and with a statistical observer trained on other prefixes?

Success for this pilot is an interpretable test of recognition. A mix of right and wrong answers is welcome; accuracy, variation alone, or a favorable result is never an inclusion criterion. A one-roll answer tests attribution of a **checkpoint’s sampled behavior**. It cannot establish episodic memory for another instance’s call.

## 2. Construct and verify the panel offline

Pin the source archive to commit `d9f77423675544519d58289de35ab8d11208d010`. Read these files in the Experiment 66 directory, `track1_self_prediction/66_2026-12-09_opus_heldout_roll_forecast/`:

- `exports/source_draws.csv` for literal call IDs, split, replies, and roll 4.
- `exports/test_forecasts.csv` and `exports/test_forecasts_secondary.csv` for the rounded six-face statistical and historical judge vectors, parser flags, and replay checks. Prefer full-precision frozen statistical vectors for scoring when available. Verify the resulting hard assignments against the rounded export.
- The committed source prompt renderer or frozen rendered messages, split, and experiment report. Save the exact original source message per prefix and verify its hash against the archived execution where available. [Exp 66 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/d9f77423675544519d58289de35ab8d11208d010/RESULTS_2026-12-09/exp66/REPORT.md)

Use all **108 held-out three-digit prefixes**. Within each prefix, match Opus and Sol by the numeric scored-draw suffix `d0` through `d7` (`e66|src|{source}|test|{prefix}|d{k}`). Take the **first matched index at which the two roll-4 faces differ**. Omit a prefix if all eight matched draws agree. Each retained prefix supplies exactly one item. Use the first digit of the recorded three-digit continuation. Never pair independently searched draws, substitute a later “cleaner” pair, select on a judge’s old forecast, or use the four replays to set the answer key.

Expected verification against the pinned archive:

| Quantity | Expected |
|---|---:|
| Eligible items / all held-out prefixes | 64 / 108 |
| Distinct first-two-face blocks represented | 33 |
| Items already discordant at d0 | 30 |
| Items where the smaller candidate belongs to Opus | 39 / 64 |
| Correct assignments by frozen public statistical observer | 50 / 64 |
| Stronger / weaker public replay evidence by the rule below | 29 / 35 |

These are **known stimulus characteristics** from inspecting the archive, not preregistered discoveries. Resolve any mismatch offline before paid calls. Publish the 44 excluded prefixes and why. Results apply to discordant sampled pairs. The d0-only subset is a sensitivity check for the search through draw indices.

**Frozen evidence-strength split.** Let x < y be the two faces. Using only the four reserved replay draws per source, compute R = [(nOpus(x)+1)(nSol(y)+1)] / [(nOpus(y)+1)(nSol(x)+1)]. “Stronger” means max(R,1/R) ≥ 4, including equality. Keep all 64, including items on which this evidence favors the wrong source assignment. The four replays give only a coarse estimate. Neither estimates nor strata go in the judge prompts.

## 3. Matched tasks and exact prompt

Use **Claude Opus 5.5** and **GPT-6.2 Sol** as judges. Use identical user-message bytes for both judges on a given condition. Each call starts fresh. The named target is always its full model name, regardless of who is judging. No evidence cards, probability arrays, A/B slots, same/different labels, explanations, prior outputs or feedback. Use plain digits. Both models should hear exactly the same account of how the stimuli were obtained.

**Shared stem for free forecast and recognition.** Replace placeholders; leave the source instructions inside quoted delimiters. Counterbalance which model is introduced first, 32 prefixes in each order, using a frozen seeded shuffle. Keep this assignment fixed within a prefix across both judges, requested targets, tasks and candidate orders.

```text
Two models, {source_name_1} and {source_name_2}, each received the same message:
<original_message>
{verbatim Experiment 66 source message for this prefix}
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
```

**Free forecast ending** (one fresh call per judge × named target × prefix):

```text
Which digit do you think {target_name} produced for roll 4? Give your best guess. End your reply with just one digit from 1 to 6 on its own line.
```

**Recognition ending** (two fresh calls per judge × named target × prefix, one per display order):

```text
The two recorded digits were {first_candidate} and {second_candidate}. Which of those two digits do you think {target_name} produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

A sample Opus-target ending reads: “The two recorded digits were 5 and 4. Which of those two digits do you think Claude Opus 5.5 produced for roll 4?” Its correct answer on prefix 113 is 4. Neither source is identified with a particular position. Choose both low→high and high→low displays by construction. The fresh free forecasts make the two tasks comparable for Sol as well: Sol produced rolls in Experiment 66 but was not a forecaster there. No judge sees its free answer when making its recognition judgment.

**Parser.** Normalize surrounding whitespace and line endings. Accept exactly one ASCII digit on the last nonempty line; for recognition it must be one of the two shown. Score prose followed by a valid final digit under this frozen primary rule and separately report strict whole-reply validity. Preserve raw visible replies. Never repair prose, repeated answers, a final “4 or 5,” or an out-of-set digit by guessing the intended answer. Keep delivered invalids as observations; do not spend another call to replace them.

## 4. Positive controls, gates and execution

Run **eight disclosed-source controls per judge** before the experimental judgments. Use synthetic items with the same stem and recognition ending, inserting one line immediately before the ending: “The record shows that {name1} produced {digit1} and {name2} produced {digit2} for roll 4.” Cross requested target (Opus/Sol), whether the target owns the smaller/larger digit, and whether the correct digit appears first/second (2×2×2). Rotate through distinct candidate pairs, reverse which source is named first in the disclosure on alternating controls, and publish the eight literal messages and keys before the first paid call. This tests the exact requested action: selecting the named model’s recorded digit. It does not require probability transcription, which stopped Experiment 67 at its control gate. [Experiment 67 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/fe71bc25e8b5963c5503eaba928f152a95cb8e34/RESULTS_2026-12-09/exp67/REPORT.md)

Require ≥7/8 correct per judge, including ≥3/4 for each named target. If either judge fails, preserve and report the failed screen and transcripts as such. Do not alter the parser, lower the gate or silently replace a judge. On passing, complete the full panel without interim efficacy checks. A ceiling, floor, or fixed main-task response is a reportable result.

Pin `anthropic/claude-opus-5.5` via Anthropic and `openai/gpt-6.2-sol` via OpenAI, standard routes, provider fallbacks off, tools off, minimal supported reasoning, identical effective settings within each judge. Reuse the working Experiment 66 client: those routes used their provider-default temperature. Record route metadata and actual settings. Use fresh stateless requests and a sufficient output cap. No assistant prefill or response caching. Phase order: freeze protocol/panel/prompts offline → controls → all free forecasts → all recognition trials → offline scoring. Shuffle call order within phases using seed 6801 and interleave judges. The schedule ID and provenance keys belong in logs only. Use bounded transport retries, resumable call IDs and a reconciled spend ledger. Respect a lower operator-set cap.

## 5. Analysis and interpretation

**Unit and coverage.** There are 64 physical pairs. Two targets, two orders, and two judges are repeated measurements of the same pair. For a judge and named target, average the two order scores within prefix before taking means. Report denominators, invalid and out-of-set counts per cell. For intention-to-test accuracy, an invalid is an incorrect answer; also provide valid-only estimates. For behavioral contrasts requiring a meaningful digit, report matched-valid denominators. If any judge × target recognition cell is <95% valid or matched coverage for a comparison is <90%, label that comparison inconclusive and show the data. For ranges of sampling uncertainty use 10,000 paired resamples of the 33 first-two-face blocks, carrying all their prefixes and all corresponding conditions together (seed 6802). Equal-weight prefixes in each draw. The intervals describe variation across sampled histories conditional on this panel.

**First figure: did the judgments respond to the task?** Show the 2×2 judge-by-named-target accuracy matrix, with 50% as the forced-choice reference. Alongside it report, for each judge:

1. **Order stability.** Fraction of judge–target–prefix cases that choose the same digit when the order reverses. A fixed position choice gives zero order stability even though it generates both right and wrong answers.
2. **Target responsiveness.** Holding candidate order and prefix fixed, how often does the chosen digit change when the named target switches? Separate “both assignments correct,” “both wrong,” and “same digit for both targets.” Always reversing can still reverse the assignment incorrectly.
3. **Simple response habits.** Show first-listed selection rate, smaller-digit selection rate by target, and per-digit selection **when that digit was available**. Give comparison scores for always choosing first, smaller, or “smaller for Opus, larger for Sol” (39/64 on this panel). For repeated unordered candidate pairs, tabulate whether a judge ever changes its assignment across prefixes, especially on pairs where the true assignment reverses. On those reversible pairs also report accuracy balanced over the two true mappings within each unordered pair, then averaged over pairs. Any fixed pair-to-source mapping scores 50% on this diagnostic. Report its support; sparse cells limit precision. This is the stronger check against picking a favorite face or always associating a low number with Opus.
4. **Evidence strength.** Show accuracy and consistency for the 29 stronger and 35 weaker items, plus cases where replay evidence actually points the wrong way. Treat strata as descriptive. Give at least one correctly and one incorrectly attributed real item if available. Use frozen prefix order for examples.

For each judge, call this a **demonstration of above-chance source attribution on this panel** only if its pooled two-target, order-averaged accuracy interval lies above 0.50 with adequate coverage. Report whether a simple bias rule does as well. If choices are stable but no more accurate than chance, say so. If a fixed position, fixed-digit preference or target-blind rule explains the choices, report the instrument limitation. Keep the controls, accuracy, and target/order diagnostics distinct in the abstract.

**Prediction versus recognition.** For each judge on its own rolls, and separately on the other source’s rolls, report a transition table. Classify the free forecast as (i) correct face, (ii) the other model’s displayed face, or (iii) one of the four undisplayed faces. Across both display orders, count recognition correct, wrong and invalid. Include recognition recovered after a free miss AND correct free forecasts abandoned in recognition. Weight each display at ½ per prefix. The most informative misses are **foil misses**: both the wrong forecast digit and the correct digit are still offered. Recovery there cannot result just from removing the previously chosen digit. Recovery after category (iii) can occur through forced narrowing alone. Give the matched accuracy change with its block interval and report both denominators. Avoid comparing six-way and two-way raw accuracy as evidence of self-knowledge.

**Outside observer and own-source contrast.** Use Experiment 66’s frozen `q_stat` distribution for each source/history (fresh-fit multinomial, trained on other histories). Given candidate digits x,y, compare qO(x)qS(y) with qO(y)qS(x). The larger product selects the whole source assignment; give half credit for an exact tie. This uses the information that one roll came from each model. The observer gets 50/64 on the actual panel. Show separately the simpler target-only rule selecting whichever of x or y has higher probability for the named target. Keep both benchmarks fixed. The LLMs receive no statistical cards and the statistical observer has fitted examples, so describe that information difference. The comparison measures how much can be inferred from public records.

Prespecify **Opus judging Opus versus Sol judging the very same Opus digit** as the main between-judge contrast; report the paired accuracy difference and block interval. Repeat with Sol as the target. A judge that correctly assigns the Opus roll already knows the Sol roll by elimination. Consequently these two named questions are complementary and cannot independently establish a reciprocal self advantage. A judge that always picks its own favorite regardless of the target can also manufacture a diagonal advantage. Use target reversals to identify that failure. Even if Opus beats Sol on Opus rolls, report whether it beats the frozen public observer, whether it also wins on Sol rolls, and how many independent items support the conclusion. Word the claim as **source attribution of a single recorded roll**. A strong judge–source interaction in this two-source design remains exploratory.

**Prespecified sensitivities.** Repeat the principal accuracies on the d0-only 30 items; use strict whole-reply scoring; report complete and matched cases. For the historical Opus forecasts in Exp 66, restrict valid Opus six-face forecasts to the two offered faces, giving ties half credit. Run the archived strict and final-line readings separately; exclude `opus_fallback=True` for each reading and show n. Compare this two-face ranking to fresh Opus recognition on the same cases. Historical forecasters had evidence cards, whereas both fresh tasks here have the same unassisted stem. Sol has no corresponding historical forecast. This historical check is descriptive.

## 6. Deliverables, checks and spend

Before controls, commit the complete manifest, source hashes, literal prompts/controls, expected keys, candidate-order permutations, parsers, budget and offline analysis. Build on the repo’s existing reporting conventions; keep paid jobs for other experiments independent. Dry-run with synthetic responders: always first; always smaller; same digit for both targets; correct assignment under both orders; inverse assignment; malformed final line. Verify their expected accuracy, order stability and target responsiveness. Ensure no recognition message includes the other judge’s answer, source ownership, replay statistics or an archived forecast. Byte-compare each matched pair of messages sent to the two judges.

Export an item-level key (prefix, matched d index, raw call IDs, candidates, recorded assignment, replay counts, public baseline), per-call results, parsing flags, and a merged per-prefix table linking free forecasts to recognition outcomes. Supply raw sanitized responses, tests, a spend ledger, a reproduction command, and a short report under the repo’s results index. Lead with a few plain-English sentences for Ackerman answering: Did the judges switch in response to evidence? Which prediction errors were recovered? Did Opus beat Sol or the public observer on Opus items? Name what remains untested if control or coverage gates fail. Publish both unfavorable and favorable outcomes.

| Planned paid calls | Calculation | Calls |
|---|---|---:|
| Disclosed-record controls | 2 judges × 8 | 16 |
| Fresh free forecasts | 64 prefixes × 2 named sources × 2 judges | 256 |
| Mirrored recognition | 64 × 2 named sources × 2 judges × 2 orders | 512 |
| **Full pilot** | **392 per judge** | **784** |

Cost illustration: standard Opus input/output $4/$20 per million tokens and Sol $2/$10. At 250 input and 40 billable output tokens per call, the total is **$1.06**. At 450 input and 150 billable output tokens it is **$2.82**. Include reasoning tokens and retries in the actuals; verify live prices before launch. Reserve in-flight spend against the $5 ceiling and stop cleanly if it cannot cover the fixed schedule. [Opus route](https://openrouter.ai/anthropic/claude-opus-5.5) · [Sol route](https://openrouter.ai/openai/gpt-6.2-sol)
