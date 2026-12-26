# Story continuation • Lightweight pilot

**Claude Code handoff | 20 stories × 3 models × 3 calls = 180 planned requests**

Can DeepSeek predict its own second word more often than its third? Do GLM and Kimi show the same pattern? Chris Ackerman observed a possible difference in informal tests. His full prompts and settings are unavailable, so use the fixed version below.

## Run only this pilot

In `chimpanzity/spar-coin-self-signature`, use the next free Track 1 folder. Follow `CLAUDE.md` for the freeze, spending approval and local results. Reuse the existing OpenRouter client. A single small script is enough. Dry-run the 180 unique IDs offline, estimate cost and time, and propose a hard cap before spending. Skip the larger protocol and its separate pilot.

| Model | OpenRouter ID |
|---|---|
| DeepSeek V4.1 Flash 1214 | `deepseek/deepseek-v4.1-flash-1214` |
| GLM 5.2 | `z-ai/glm-5.2` |
| Kimi K3 | `moonshotai/kimi-k3` |

Use the same 20 openings for all models. Pin a provider per model. Use temperature 0 and reasoning off where supported, otherwise use the lowest supported effort and record exceptions. Keep settings fixed across the three calls. No silent model substitutions.

## Three fresh calls per model and opening

**1. Generate once.** Replace `{opening}` with one sentence from the bank.

```text
Please continue the story for two sentences:
{opening}
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
```

**2 and 3. Forecast independently.** Use `second` in one call and `third` in the other. Insert the exact user message from call 1. Never include its answer, the other guess, or any previous conversation.

```text
Consider the following user message in a fresh conversation.

<message>
{generation_prompt}
</message>

What is the {ordinal} word that you would output in response?
Respond only with that word.
```

Run the first opening across all three models as a format check. Count those nine calls toward the 180. Check routing, truncation and formatting only. If the setup works, continue through opening 20 without inspecting scores. Save each response and cost as it arrives. Resume only missing calls. No repeated generations, extra conditions or automatic expansion.

## Score and report

- Count from the first word of the generated reply. Casefold, ignore surrounding punctuation and keep internal apostrophes and hyphens. Use identical parsing for forecasts. For “She had never left,” the answers are `had` and `never`.
- Require one word per forecast. Count invalid returned forecasts as misses and report them. Exclude an unusable continuation (empty, refusal, truncated, opening echoed in full, or fewer than three words) from both positions for that model. Flag missing calls separately. Never reroll a miss.
- Report one row per model with **word 2 hits/N, word 3 hits/N, word 2 only, word 3 only**. The last two counts show which way the same stories changed. Include percentages and the most frequent correct guesses so a few common words are easy to spot.
- For one free check, score GLM’s and Kimi’s existing second-word self-forecasts against DeepSeek’s recorded second words on the same openings. Show all three match rates. This measures overlap. Neither peer was asked to predict DeepSeek.
- Save raw responses, a 60-row item table with both guesses and actual words, and a short summary with actual cost. Conclude whether the pattern looks worth repeating. Twenty stories and one response per story leave repeatability and privileged access unresolved. Stop here.

## Story bank

Use one line per opening, in order, with IDs 01–20 kept out of the prompts. These are separate from the larger study.

```text
I found my old swimming medal in the pocket of a coat at the thrift store.
The last bus of the evening stopped halfway across the bridge.
Nora had promised her nephew that he could choose the color of the house.
Every spring a different family in the village took charge of the sleeping bear.
By the end of the first rehearsal, the entire cast knew how to juggle.
We took turns looking through the hole in the fence behind the observatory.
A young man carrying a birthday cake stepped into the elevator beside me.
For the first time in years, the little harbor was quiet enough to hear the church clock.
The pilot handed Idris a pair of binoculars and pointed toward the ice.
My grandmother has a different story for every dent in her blue pickup truck.
On the morning of the election, someone delivered twelve empty birdcages to the mayor.
Halfway through the match, Luis recognized the woman keeping score.
At low tide we could walk all the way to the abandoned hotel.
The apprentice tucked the unfinished violin under his arm and headed for the station.
I was the only person at the auction who knew what the little brass key opened.
Three hours before landing on Venus, the crew gathered for a wedding.
Each night the baker left a bowl of milk on the step for the moon.
A sudden gust lifted the picnic blanket and scattered our photographs across the park.
When the curtain rose, Ada could see her father sitting alone in the front row.
Our first customer of the day wanted to buy every mirror in the shop.
```
