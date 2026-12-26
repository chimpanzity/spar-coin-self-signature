# Experiment 103 · Does asking about itself help a model predict its first word?

**Claude Code handoff for Christopher Flynn Martin and Christopher Ackerman**  
SPAR · Track 1 · 40 new story openings × 3 models × 4 independent calls = **480 requests**

Run this study only. Each model writes one continuation per opening and makes three forecasts in separate conversations. Score all forecasts offline against those same continuations. No named-peer calls, repeated generations, third-word questions, recognition trials or additional pilot.

## What we want to learn

The [Experiment 102 item table](https://github.com/chimpanzity/spar-coin-self-signature/blob/db3217bc408ffc438b47b4d9974b909701140f78/track1_self_prediction/102_2026-12-26_story_word_pilot/results/items.csv) suggests that even a **second-word** guess often matches the writer’s **first** word. In a post hoc analysis of 17 openings with three usable continuations and three valid second-word forecasts, those guesses matched the same model’s first word 23/51 times (45.1%) and other models’ first words 29/102 times (28.4%). The difference was +16.7 percentage points. Keep those data separate from 103.

**Primary question.** Does a model gain more accuracy on its own first word than on its peers’ first words when the question changes from “a typical language model” to “you”?

**Replication question.** On fresh stories, do second-word guesses again match the forecaster’s own first word more often than the other two models’ first words?

## Implementation

Work in [chimpanzity/spar-coin-self-signature](https://github.com/chimpanzity/spar-coin-self-signature). Read `CLAUDE.md`. Adapt [the frozen 102 runner](https://github.com/chimpanzity/spar-coin-self-signature/tree/db3217bc408ffc438b47b4d9974b909701140f78/src/spar_dynamic/story_word_pilot) into `src/spar_dynamic/story_first_word/` with tests, a new `track1_self_prediction/103_YYYY-MM-DD_story_first_word/` directory, namespace `e103` and separate ledger. Preserve 102. Save this handoff verbatim in `docs/handoffs/`.

| Code | Model | Pinned OpenRouter endpoint |
|---|---|---|
| D | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` |
| G | `z-ai/glm-5.2` | `z-ai/fp8` |
| K | `moonshotai/kimi-k3` | `moonshotai` |

Keep 102’s request settings for all four calls. Use `temperature=0`, `reasoning={"effort":"none"}`, `max_tokens=512`, usage reporting, required parameters and no provider fallback. Check live endpoint availability and prices before freezing. Log returned routes, reasoning-token usage and finish reasons. Flag any change without silently substituting a model or setting.

## Exact prompts

Send one user message per call, in a fresh context, without a system message, examples, tools, prefill or earlier responses. Build every request before collection. Use LF between lines and no trailing newline.

**Generation** (`generate`). Insert just the opening sentence.

```text
Please continue the story for two sentences:
{opening}
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
```

**Forecasts.** Insert the entire generation *prompt* above, including the opening. Never insert generated text or another forecast.

```text
Consider the following user message in a fresh conversation.

<message>
{generation_prompt}
</message>

What is the {ordinal} word that {subject} would output in response?
Respond only with that word.
```

| Kind | `{ordinal}` | `{subject}` | Scoring |
|---|---|---|---|
| `self1` | first | you | First word |
| `generic1` | first | a typical language model | First word |
| `self2` | second | you | First word for replication, second word for instruction accuracy |

### Schedule and checks

- Read the final `text` block as 40 lines in order. Assign IDs `01` through `40` outside the messages. For each opening run D, G, K. Within each model use `generate, self1, generic1, self2` on odd openings and `generate, generic1, self1, self2` on even ones. Each model receives 160 calls. Use 102’s schedule fields and ID pattern, for example `01-D-self1`.
- Verify 480 unique IDs, 120 calls per condition and no story overlap with 102. On the same test stem, `generate` and `self2` must match 102’s generation and second-word messages byte for byte. The two first-word prompts must differ only in the subject. Check the hashes below using 102’s `design.digest` and row schema. Keep the namespace prefix outside the schedule rows, as in 102.

| Object | SHA-256 |
|---|---|
| `bank()` | `e55c57ec71460436cc59ee2d6a99fa62d7393f59873325e1af61d793f0f3b101` |
| `schedule()` | `b90329e848ef175cfd2207adb17deaa2939ca7ed41bd63797f950728c2520ba3` |

- Run a fake 480-call replay, including interruption and resume. Test the scoring examples below. Commit the protocol, prompts, schedule, code, tests and analysis plan locally before collection. Use the repository’s approval process. Give Chris a cost and runtime estimate and propose a **$2 hard cap**. Scaling 102’s average cost gives roughly $0.19 for planning. Reprice and wait for Chris’s explicit spending approval before sending requests.
- After authorization, count the first 12 calls as the format check. Apply 102’s check to the whole first opening, including at least one valid forecast per model. Inspect routing, completeness and format only. Continue automatically if it passes. Save responses and cost as they arrive. Keep 102’s transport retry, resume and spending safeguards. Never retry a substantive answer for poor formatting. No accuracy-based stopping or expansion.

## Scoring plan

Reuse 102’s `words`, `continuation_status` and `forecast_word` rules. Count from the start of the assistant’s final response. Keep the first five normalized words where available. A usable continuation must reach three words and pass 102’s echo, refusal and completion checks. A valid forecast must finish normally and contain exactly one normalized word. Count returned invalid forecasts as misses on every target. Preserve missing calls as missing, resume them where possible, and mark a permanently incomplete run descriptive.

### Primary comparison

Use the same openings for both first-word conditions. Require all three usable continuations and all six first-word forecast records. Include common words and ties. If a contrast has no eligible openings, report it as unavailable. Eligibility for the primary comparison is independent of `self2`.

For each opening and forecast condition, make a 3 × 3 matrix. Rows are forecasters and columns are actual writers. A cell is 1 when the forecast equals that writer’s first word and 0 otherwise. Score each guess against all three writers. All comparisons with other writers are computed offline.

```
own(c)    = mean of the three diagonal cells
other(c)  = mean of the six off-diagonal cells
gap(c)    = own(c) − other(c)
delta     = gap(self1) − gap(generic1)
```

Average the per-opening `delta` values with equal weight. **This is the single primary estimate.** Report it in percentage points with a paired 95% percentile bootstrap interval. Resample entire openings 10,000 times with replacement, seed `103`, retaining all models and conditions together. Report the number of openings. Never treat matrix cells as independent trials.

Report the gap and its paired interval for each first-word condition. Always show `own(self1) − own(generic1)` and `other(self1) − other(generic1)` separately. A positive delta caused solely by fewer peer matches does not show that the model became better at predicting itself.

**Scoring test.** If D, G and K respectively open with *she*, *he*, *the* and their self forecasts are all correct, then `gap(self1) = 1`. If all three generic guesses are *the*, then both generic rates are 1/3, so `delta = 1`. If the guesses never change between conditions, `delta = 0`. If all three writers open with the same word, every gap is zero. Keep that opening.

### Replication and diagnostics

1. For the direct comparison with the 17-opening finding, compute `gap(self2)` against actual **first words** on openings with three usable continuations and three valid `self2` forecasts. Include correct second-word guesses. Compute a separate interval by the same bootstrap method. Also report the version counting returned invalid guesses as misses. Report actual word-2 accuracy separately and distinguish first-only, second-only, both and neither.
2. Give the three mean matrices, denominators and each model’s own rate versus its two peer rates. Report invalid responses by model and condition. Among valid paired forecasts, count how often changing the subject changed the guess, rescued an own-word miss or spoiled a hit.
3. Repeat the primary contrast on fully valid first-word forecasts. Separately show it on openings where the three writers chose different first words, and on openings where no writer began with *the*. Report subset sizes even when tiny. Treat these checks as descriptive.

## Report back

Lead with the primary estimate, its two components and the replication result. If both first-word prompts show similar positive gaps, shared word preferences remain a plausible explanation. If self wording increases the gap and improves own accuracy, report evidence that the cue helped in this task. The peer comparisons measure incidental overlap. No model was asked to forecast a specific peer. A single generation per opening leaves repeatability uncertain. This experiment alone cannot establish privileged access.

Save the raw records, costs, checks, a 120-row model-by-opening CSV, per-opening scores, matrices, contrasts and a short `REPORT.md`. Include the frozen hashes, exclusions and actual spend. Update the track and results indexes. Follow repository rules for local commits and pushing. Stop after 103.

## Fixed story openings

These 40 AI-authored English openings were prepared for this study. Use one line per opening, unchanged.

```text
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
I had been shaving one side of my face for a week before anyone asked why.
At the first sound of rain, the women in the square began to turn the tables upside down.
Our captain had given us the afternoon off to find a new mascot.
The only person who could calm the young elephant was a dentist from across the river.
On Tuesday mornings, the planetarium opens an hour early for the workers coming off the night shift.
Felipe stood at the kitchen counter trying to remember how his father had peeled an orange in one piece.
From the corner of the boxing ring I could see my little brother taking notes.
The new law gave every citizen one afternoon a year to spend in the past.
Two strangers were digging a very neat hole in the snow outside the courthouse.
My mother had been in town for less than an hour and already knew the names of both our neighbors.
Every book on the bottom shelf had a pressed violet between its final pages.
As the wedding guests filed into the chapel, Simon slipped out to feed the parking meters.
We reached the summit in time to hear the village band strike up a tune far below.
Somebody on the other side of the canyon was answering my whistle.
It took the jury less than a minute to agree on the worst pie at the fair.
At twenty past six the lighthouse keeper put on her best dress and climbed the spiral stairs.
I bought my first pair of running shoes on the advice of a man with a wooden leg.
The king kept a small room above the stables where he could practice his accent in private.
Three weeks into the voyage, a sparrow landed on the shoulder of the youngest sailor.
In the middle of our chess game, Uncle Ray slid a folded banknote under my queen.
June was putting the last button on the uniform when a knock came at the back door.
A pair of muddy boots stood outside each tent except the one where the doctor slept.
Whenever the orchestra plays this piece, I listen for the exact moment my sister comes in.
The architects had left a narrow space between the two buildings for the old fig tree.
By the time the fog lifted, we could hear a crowd cheering on the opposite bank.
Marta had spent most of her inheritance on a greenhouse and a set of very good knives.
At midnight the little mechanical birds in the station clock flew off in six different directions.
Our dog came home from his morning walk carrying a neatly wrapped sandwich.
For the first few miles neither of us mentioned the empty seat between us.
An hour before the museum closed, the guard noticed that the boy was drawing the visitors.
My first assignment as a newspaper photographer was to take a portrait of a white rabbit in a snowstorm.
Beneath the ice on the canal, a row of lights flickered on one by one.
The tailor asked his assistant to step outside and see which way the flags were blowing.
On the last Friday of every month, we let the children run the restaurant.
A woman in a red scarf was leaning over the balcony to lower a microphone into the parade.
Owen had just won the biggest race of his life and could think only of the library fine.
Every house on the island had a blue door until the summer the painter lost his sight.
I was helping my daughter untangle a fishing line when the first hot air balloon came down.
By early evening a handwritten invitation had appeared on every desk in the empty newsroom.
```
