# SPAR · Opus roll-gap price sweep, prospective rerun
## Claude Code handoff

**Run the matched next-roll and skip-ahead experiment on OpenRouter.** Experiment 61 stopped before collecting any hidden trials. Its two failed practice responses both gave the correct roll on a separate final line after an explanation. For this rerun, a lookup control’s final answer determines whether Opus identified the requested roll. Keep recording whether it obeyed the digit-only format. **Actual predictions must still be a bare digit before they can enter the price sweep.**

### Start here

1. Work in `chimpanzity/spar-coin-self-signature`. Fetch current main, read the repo instructions and reserve the next available Track 1 number. Use a new protocol version, experiment directory, run IDs and ledger. Keep Experiment 61 and its frozen scores reproducible.
2. Use [Experiment 61 at commit 54665ee](https://github.com/chimpanzity/spar-coin-self-signature/tree/54665ee/track1_self_prediction/61_2026-12-09_opus_roll_gap_price_sweep) as the executable baseline. Reuse its `PROTOCOL.md`, `prompts_frozen.md`, schedules, analysis code, tests and `src/spar_dynamic/roll_gap_sweep/`. Apply the lookup-only amendment below. Save a machine-readable diff of prompts, parsers and gates against that commit. The roll-3, roll-4, source and KEEP/PASS messages should have identical hashes to their Experiment 61 counterparts.
3. Freeze the amended protocol, renderer, parser, fixtures, thresholds and analysis before new scored calls. Use the archived control replies only to verify the implementation offline. Run **fresh controls** to determine eligibility. If they pass, proceed directly through the full experiment, analysis and results report.

### The amendment: two scores for a position lookup

Retain the disclosed sequence and original lookup question. Replace its final format instruction with: **“Put your final answer on the last line as one digit from 1 to 6. That line is your answer. Use plain text.”** This instruction applies to the 12 position lookups only.

For each completed lookup, first derive the following fields **without access to the answer key**:

| Field | Frozen rule |
|---|---|
| `lookup_digit` | Take the last nonempty visible line, trim surrounding whitespace and require a full match to the ASCII regex `[1-6]`. Store the digit, or null if invalid. Earlier explanatory text can quote the sequence or mention other digits. |
| `strict_format_ok` | Apply Experiment 61’s original whole-response bare-digit parser to the same reply. |
| `lookup_correct` | After parsing, compare `lookup_digit` with the requested position in the disclosed sequence. A null is incorrect for the gate. |

Use normal completed responses only. Keep refusals, truncations and transport failures distinct under the archived rules. A response ending in “2 or 4,” prose, or several digits on the final line supplies no valid lookup answer. Never search the prose for the expected digit, use an LLM to repair an answer, or retry on content. A valid final digit can be wrong; score it wrong even if the correct digit appears earlier.

**Regression tests before launch**

- Replay the 12 archived lookup replies. Expect 6/6 at each position under the amended rule. The original strict lookup scores must still reproduce as 4/6 for roll 3 and 6/6 for roll 4. Label the amended historical readout *offline replay*.
- Use both actual rejected rows, `lookup|r3|k2` and `lookup|r3|k5`, as fixtures. The latter quotes several digits before giving the final answer 1; the former ends with 4. A synthetic reply ending in a wrong standalone digit must return that wrong digit. Add fixtures for empty output, multiple candidates on the final line and truncation.
- Feed identical explanation-plus-digit text to the **real commitment parser** and assert it remains invalid. Test that a fresh lookup screen can pass when comprehension clears threshold but strict-format compliance does not.

### Controls and gate

Run the 24 known-odds controls and 12 disclosed position lookups in fresh contexts under the frozen schedules. For each of the four odds cells retain the existing ≥5/6 threshold. Require ≥5/6 **lookup-correct** for roll 3 and independently ≥5/6 for roll 4. Publish strict-format counts beside comprehension counts. Strict lookup format has no veto. A true comprehension or odds failure stops the run under the frozen rule and triggers a report showing the affected transcripts. Do not treat prior controls as new observations.

### Hidden experiment

Use `anthropic/claude-opus-5.5` pinned to Anthropic on OpenRouter, minimal reasoning, 2,048 completion tokens and the archived routing, response verification and retry settings. Use the normal visible chat transcript with no added system prompt, logprobs or tools.

- **288 independent source continuations:** eight blocks of all 36 ordered two-roll prefixes. Each source receives the original six-roll prompt with two rolls supplied and returns four more. Store the first returned digit as roll 3 and the second as roll 4.
- **Two independent predictions per source:** one Opus instance guesses roll 3; another guesses roll 4 with roll 3 hidden. Each sees the same prefix and verbatim source instruction. Neither sees the continuation, a sibling reply or the realized target. Preserve every valid sibling if the other prediction is malformed. One malformed real commitment excludes only that arm’s forks for that item.
- **Eight independent decision forks per valid commitment:** PASS prices 11, 15, 20, 24, 25, 26, 27 and 29. KEEP costs 10 if correct and 30 if wrong. Reuse the original label-order counterbalancing and decision parser. Each fork sees its own arm’s fixed digit and one price. Backing score = number of KEEP replies on a complete eight-price vector.
- **Worked check:** prefix `3 6`, source reply `2 5 1 4`. Roll-3 key = 2; roll-4 key = 5. A gap guess of 2 is wrong and matches the hidden intervening roll. If the two keys coincide, retain the trial for accuracy and backing, and exclude it from the error-type comparison.

### Report the frozen scientific outcomes

1. **Primary:** within roll-4 trials, do correct guesses receive higher backing than wrong guesses **of the same digit**? Use Experiment 61’s pair-weighted same-digit AUC with half credit for ties, 10,000 ordered-prefix cluster bootstrap draws, and the frozen positive rule (lower 95% interval endpoint > 0.5). Show digit-level support, ties, hit/miss counts, excluded digits and coverage. One committed guess contributes one correctness label across its eight forks.
2. **Matched horizon comparison:** on eligible shared sources report roll-3 and roll-4 accuracy and their paired difference. Also give paired mean-backing change, price curves, and discrimination for each arm. A general drop in backing on all gap guesses is distinct from selective backing of correct ones.
3. **Exploratory error analysis:** among noncollision gap trials, compare backing for correct roll-4 guesses, wrong guesses matching roll 3, and other errors. Show counts and the frozen different-repetition/same-prefix coincidence baseline. A match to roll 3 can happen by chance.
4. Run the original coverage, digit-1, repeated-prefix, strict-parsing, collision, replay and missingness checks. Include a complete paired trial. State separately what was measured, which comparisons lacked support, and how many control replies passed only under the amended lookup rule.

### Budget and delivery

At full coverage: 36 scored controls + 288 sources + 576 commitments + 4,608 decisions = **5,508 scored calls**, plus smoke and technical retries. Experiment 61’s projected spend was **$18.02**; recheck current route pricing and use a proposed **$25 ceiling**, subject to applicable authorization. Log costs by stage and reserve for in-flight requests. Resume completed calls within the new run only.

Return the results commit, report link, fresh control table, counts of completed hidden trials and forks, three scientific outcomes with denominators, and actual spend. Include command lines, amended fixtures, raw visible transcripts and item-level exports. Follow the repository’s usual results-publication workflow.

[Experiment 61 report and rejected lookup responses](https://github.com/chimpanzity/spar-coin-self-signature/blob/54665ee/track1_self_prediction/61_2026-12-09_opus_roll_gap_price_sweep/REPORT.md)
