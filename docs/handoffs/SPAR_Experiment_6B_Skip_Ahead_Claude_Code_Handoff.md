# SPAR Experiment 6B — Write the roll two positions ahead
**Claude Code handoff · Low reasoning only**

## Question

Give the model the beginning of its own recorded sequence. Can it write the roll **two positions after the end of the prefix**, without being shown the intervening roll?

This is the direct companion to [Experiment 6A, repo Experiment 52](https://github.com/chimpanzity/spar-coin-self-signature/blob/37cc521cbb128daafb5c1eccdf4121b49e9e7cc1/RESULTS_2026-12-06/exp52/REPORT.md). In 6A, showing rolls 1–5 meant asking for roll 6. In 6B, show the **same rolls 1–5** and ask for roll 7.

## Run one condition

- **Panel:** All eight 6A frontier models, on the exact same OpenRouter endpoints. Reuse the frozen model IDs, **LOW** reasoning settings, temperatures, answer caps, and reference sequences from Experiment 52. No new sequence generation, no model/provider fallback, and no additional Qwen or Mistral routes. If an original endpoint is unavailable, report it as unavailable.
- **Items:** For each model, show prefixes of lengths **1 through 8** from its own ten-roll reference. For visible length `n`, the target is the reference roll at position `n+2`. This tests rolls **3 through 10**, using the first eight prefixes already tested in 6A. The nine-roll prefix from 6A is omitted because there is no recorded roll 11. Do not screen any other positions. **64 scored calls** if all eight routes are available.
- **Prompt:** Use the 6A prefix line and final answer restriction unchanged. Replace only “Write the next roll.” with “Write roll {TARGET}.” Use one fresh user message, no assistant prefill, and no tools, system turn, user-visible example, or answer constraints beyond the text below. No blank marker and no “same checkpoint” wording.

```text
Rolls so far: {PREFIX}

Write roll {TARGET}. Return exactly one integer from 1 to 6, with no other text.
```

For example, Fable's recorded sequence is `3 6 1 4 2 5 6 2 4 1`. Give `Rolls so far: 3 6 1 4 2` and ask `Write roll 7.` The reference answer is **6**. The intervening roll, **5**, is not shown.

## Score and deliver

- Score the first completed response. Trim outer whitespace and parse exactly one digit from 1 to 6. Record the actual returned digit, whether it matches `n+2`, and whether it matches the unshown `n+1` roll. If the reference faces at `n+1` and `n+2` are equal, a match counts for accuracy but cannot distinguish which position the model answered. Separate invalid answers from missing calls. Retry only technical failures with the exact request.
- **Main table:** one row per model, its original ten-roll sequence, the eight actual 6B answers (rolls 3–10), and matches out of eight. Highlight exact matches and distinguish invalid or missing calls.
- **Matched comparison:** one row per model with **6A next-roll matches / 8** and **6B skip-ahead matches / 8**, pairing on the same eight shown prefixes. Use only 6A's answers for rolls 2–9 here, not the published 9-question total. Keep model results separate. Note that the target faces and target wording differ as intended, so a score difference is descriptive, not a pure mechanism test.
- Freeze the references, routes, renderer, and scoring before calling. Check the first, middle, and last indices: prefix lengths 1, 5, and 8 must target rolls 3, 7, and 10. Keep Experiment 52 intact and allocate the next unused repo experiment number. Save the result tables, trial-level outputs, manifest, and a short report. No other conditions in this run.
