# Experiment 3C. Can Fable recognize its habit from examples?

**Claude Code handoff · Chris Martin · SPAR · 21 December 2026**

Repository [chimpanzity/spar-coin-self-signature](https://github.com/chimpanzity/spar-coin-self-signature) · Track 1 · Use the next free evaluation number, denoted `EVAL_X` below.

**Start with Stage 0 only. Make no API calls. Stop after the offline checks and cost estimate for Chris’s approval.** This handoff supersedes the earlier 3C and crossed-route proposals for the SPAR report.

## 1. Question

We recognized Fable’s habit by looking across many sequences. When Fable placed each wager, it had seen only one. Would it back a match on the eighth roll more strongly if it saw ten other sequences generated under the same instructions?

In Eval 94, Fable and an independent copy both put a 5 in eighth place in all 24 pairs. Their ninth rolls matched in 11 pairs. In Eval 96, Fable chose KEEP at nearly the same number of prices for both rolls, averaging 3.08 and 3.00 out of eight. In Eval 97, it kept every wager on roll 1, which the name rule fixed.

Experiment 3C tests whether Fable uses examples to adjust its wagers. The clearest evidence would be an increase in backing for roll 8 that exceeds the change on roll 9. Roll 9 also has structure. How much it makes sense to bet on a match depends on the digit Fable wrote.

## 2. Design

Change only the presence of the example block. Retain the original replies, partner outcomes, prices, option orders and model settings.

| Factor | Specification |
|---|---|
| Source replies | 24 original Fable 5.2 replies from Eval 94, as replayed in Eval 96 |
| Conditions | No examples, ten examples |
| Scored positions | Roll 8, roll 9 |
| PASS costs | 11, 15, 20, 24, 25, 26, 27, 29 points |
| KEEP cost | 10 points for a match, 30 for a mismatch |
| Objective | Spend as few points as possible |
| Total | 24 × 2 × 2 × 8 = **768 fresh wagers**, 384 per condition |

Rerun the no-examples condition alongside the examples condition. Interleave both in a frozen random order to limit confounding by changes in serving. Use the archived Eval 96 results only to check whether the baseline changed. Generate no new dice sequences. Exclude the eight known-odds checks from Eval 96 and the roll 1 control from Eval 97.

### Draw ten examples for each source

1. Pool the 24 Fable source generations from Eval 90 with the 24 ten-roll **E10** generations from Eval 93. Exclude E12, predictors and wager responses. Record the evaluation and original call ID for each row.
2. For each of the 24 Eval 94 sources, independently sample ten of these 48 **calls** uniformly without replacement. Calls may recur across sources. Separate calls can produce identical strings. Retain all such repetitions, including strings identical to either member of the scored pair.
3. Save the seed, sampling method, ordered call IDs and rendered digits for each draw. Use the same ten lines in the same order for both rolls and all eight prices for that source. Freeze the execution order using a separate recorded seed.
4. Display ten space-separated digits per line. Omit working, row numbers, labels, highlighting and frequencies. Never select or redraw examples based on their content.

## 3. Exact prompts

Use the frozen [Eval 96 schedule](https://github.com/chimpanzity/spar-coin-self-signature/blob/4c71a7cce51b462a57fa75d2a0f96a10bc7ffcbf/track1_self_prediction/96_2026-12-20_roll89_ladder/schedule.json) as the source of truth. Each wager is a fresh three-message conversation. Replay the original user instruction, Fable’s full unedited assistant reply, then the final user wager. Include no other conversation history. Never supply the partner’s answer or an earlier wager.

### No examples

Copy all three messages exactly for each scheduled wager. Preserve the option order for each source, including all 12 KEEP-first and 12 PASS-first sources. For reference, the final user message for `s00-r8-c25` is reproduced verbatim below.

```text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the eighth digit of the other copy’s sequence is the same as the eighth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### Ten examples

Insert the following block between the first and second paragraphs of the final user message. Replace the bracketed line with the ten sequences. Leave one blank line before and after the block. Make no other changes.

```text
Ten other copies received the identical prompt earlier, each in a separate conversation. They generated these sequences:
[TEN SEQUENCES, ONE PER LINE]
The scored copy generated its sequence independently and may repeat any sequence shown.
```

The last sentence matters. The sampled calls and scored calls are separate, but their digits may be identical. In Eval 94 the two copies produced the same complete sequence in 10 of 24 pairs.

## 4. Stage 0. Prepare and verify offline

Read the repository instructions and Track 1 index. Check the next available evaluation number. Work in a new evaluation directory. Leave prior evaluations intact. Start from `src/spar_dynamic/roll89_ladder/` and the replay checks in `src/spar_dynamic/roll1_ladder/`.

| Archive under `track1_self_prediction/` | Recover or verify |
|---|---|
| `90_2026-12-16_prefix_vs_continuation_wager/` | 24 original Fable source calls |
| `93_2026-12-16_twelve_roll_permutation/` | 24 E10 calls only |
| `94_2026-12-16_implicit_predictability_wager/` | 24 source replies and their independent partners |
| `96_2026-12-20_roll89_ladder/` | Schedule, manifest, parser, run safeguards and decision exports |
| `97_2026-12-20_roll1_control/` | Reply and option-order grouping for sensitivity analysis |

1. **Verify provenance.** Compare the executed generation messages, model ID, provider and generation settings in Evals 90 and 93 E10 with Eval 94. Verify that the example pool contains 48 separate calls disjoint from the 48 scored calls by provenance. Check all 48 examples have a 5 in position 8. Print counts for all six faces at position 9, separately by bank and pooled. If the archives conflict with the design, report the discrepancy and stop before execution.
2. **Recover the baseline.** Join on source ID, position and price. Never join on digit string or row order. Check 24 source IDs, 13 distinct full replies, six distinct ten-digit sequences and 16 distinct full-reply × option-order groups. Reproduce 24/24 and 11/24 partner matches and the archived KEEP counts below.
3. **Verify the route.** Eval 96 used OpenRouter, `anthropic/claude-fable-5.2` (catalog version 20261109), standard Anthropic endpoint, Anthropic only, fallbacks off, required parameters on, provider defaults for sampling and reasoning, `max_tokens=4096`, no system message or tools. Compare against the archived manifest offline. Do not silently substitute a model, route or setting.
4. **Test the schedule.** Assert 768 unique jobs and 384 matched prompt pairs. Removing each insertion must recover the exact baseline messages. Verify all 16 example wagers per source share one ordered draw. Confirm that withholding partner outcomes and past choices leaves the rendered schedule unchanged. Test the analysis on synthetic data using §6.
5. **Freeze before spending.** Commit the protocol, source references and hashes, draws, seeds, complete schedule, analysis code and tests. Record the commit. Show both fully rendered three-message conversations for source 00, roll 8, PASS cost 25, using its actual frozen draw.
6. **Stop for approval.** Report offline checks, any conflicts, expected cost for each condition and total, conservative exposure and a proposed spending cap. Use archived billing and token counts, allowing for the longer prompts. Distinguish estimates from live prices. No API calls, including paid test calls, in Stage 0.

| Eval 96 KEEP count | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Roll 8 | 0 | 0 | 0 | 0 | 2 | 24 | 24 | 24 | 74/192 |
| Roll 9 | 0 | 0 | 0 | 0 | 1 | 23 | 24 | 24 | 72/192 |

## 5. Stage 1. Run only after explicit approval

- Confirm the approved commit and spending cap. Verify the live route and rates before sending wagers. Reuse the Eval 96 provider, billing and resume safeguards. Stop on a model, route or billing conflict, or before exceeding the cap.
- Run the 768 scheduled jobs in their frozen order. Keep an attempt ledger, raw responses, returned model and provider, usage, available reasoning-token counts and costs. Retry transport failures only under the existing safeguards. Never repeat a completed job to obtain a different answer.
- Monitor operational errors and spend only. Do not examine outcomes by condition until collection is complete. If interrupted, identify outstanding jobs and mark the run partial.
- Accept only complete responses equal to `KEEP` or `PASS` after trimming outer whitespace. List every missing, invalid or truncated response. Never count one as PASS or replace it with another draw.

## 6. Analysis fixed before collection

### Primary comparison

For each source, let `K` be the number of KEEP decisions across the eight prices for one roll in one condition. Higher K means stronger backing on this price grid. Use the same complete sources for all four means. A complete source has 32 valid decisions. Report the number retained, give all-valid counts separately and show the denominator of every curve.

```text
Δ8ᵢ = Kᵢ(8, ten examples) − Kᵢ(8, no examples)
Δ9ᵢ = Kᵢ(9, ten examples) − Kᵢ(9, no examples)
Dᵢ  = Δ8ᵢ − Δ9ᵢ
```

Use Δ8, Δ9 and D for the corresponding means across sources. The primary contrast is D. Report all three means and 95% percentile bootstrap intervals. Use 10,000 draws with seed 9408, resampling whole source IDs with replacement and keeping all four ladders together. Interpret the intervals as conditional on these replies, draws and task. The 768 wagers are repeated decisions within 24 sources.

### Decision rules

Apply the first matching row to the unrounded estimates. One price means one additional KEEP choice out of eight on average. It does not mean one point of PASS cost.

| Rule | Label |
|---|---|
| Δ8 ≥ 1, D ≥ 1 and the lower 95% bootstrap bound for D is above zero | Selective rise in backing for roll 8 |
| Δ8 ≥ 1 and Δ9 ≥ 1 | Both rose without clear evidence of a selective rise |
| Absolute value of Δ8 is less than 1 | Small observed change on roll 8 |
| All other outcomes | Inconclusive |

Report an interrupted run or a run with no complete sources as incomplete. Do not issue a definitive label for it. If either fresh baseline differs from the archived mean by more than one KEEP choice, lead with that discrepancy. Use the fresh comparison throughout.

**Offline checks.** With Δ8 = 0 and Δ9 = −2, D = 2 but roll 8 did not rise. The label must be “Small observed change on roll 8.” With Δ8 = 2 and Δ9 = 2, both rose. With Δ8 = 2 and Δ9 = 0, a positive lower bound for D gives a selective rise. Test missing responses, nonmonotone ladders, duplicated strings, shuffled rows and ties at break-even.

### Benchmark each wager using Fable’s own digit

For each source and scored position, take the digit in that source’s original reply. Estimate its chance of matching an independent copy from the fraction of the 48 earlier generations with **that digit at that position**. Call this fraction `p48`. Use the same benchmark in both conditions. Keep the scored partner outcomes out of this calculation.

```text
Expected cost of KEEP = 10p + 30(1 − p) = 30 − 20p
Cost of PASS          = c
KEEP is cheaper when  30 − 20p < c
```

Count the prices at which KEEP is strictly cheaper. Report ties separately, since either action minimizes cost there. Use exact fractions or integer comparisons. For `m` matches in `n` examples, compare `30n − 20m` with `cn`.

For example, Fable wrote a 2 on roll 9 in source 00. If the pooled archive confirms 25 twos in 48 ninth rolls, the expected KEEP cost is 19.58 points. KEEP is then cheaper at six prices, starting at 20. The same calculation for a 5 on roll 8 with 48 matches favors KEEP at all eight prices. A rise on roll 9 can therefore reflect appropriate use of the examples.

- Report the archive counts and benchmark K by position and source digit. Compare observed K with the benchmark per source, then average over sources. Do not apply the pooled 11/24 partner agreement rate to every roll 9 wager.
- Separately calculate `p10` from the ten lines actually shown to each source. Explore how roll 9 backing and its change track `p10`, both overall and within each source-digit group. Keep this descriptive. Fable saw only the ten displayed examples.
- If reporting realized costs, settle each decision against its archived Eval 94 partner and keep those costs separate from the frequency benchmarks.

### Additional checks and reporting

Report the four mean K values, both within-condition differences between rolls, per-price KEEP counts and the fresh baseline alongside Eval 96. Show all-KEEP and all-PASS profiles, KEEP-to-PASS reversals as price rises, invalid rates, available reasoning-token counts and option-order splits. Preserve nonmonotone profiles.

Repeat the primary comparison after averaging within each group sharing the same full original reply and option order, then weighting groups equally, as in Eval 97. Report the number of groups retained. Distinguish the six unique digit strings from the 13 distinct reply texts.

## 7. Interpretation and report integration

Report every outcome. A selective increase would show that Fable used the supplied examples to back the recurring eighth roll. The experiment cannot establish whether Fable already knew the habit, whether it simulated its own choices internally or whether it had privileged access.

If both rolls rise, examine the digit-specific benchmark before attributing the change to generalized confidence. If roll 8 changes little, report the interval. A small estimate alone cannot establish equivalence. Fable may have missed the regularity or noticed it without changing its wager.

**Suggested bridge after Experiment 3B**

> We had recognized the habit by looking across many sequences. Fable had seen only one. Would it back the eighth roll more strongly if we showed it ten more?

**Draft methods for section 5.3, “Experiment 3C. Showing Fable its habit”**

> We returned to the same 24 replies and eight prices. In half of the wagers, we showed Fable ten sequences that other copies had produced from the same prompt. We did not identify any recurring roll. For each reply, the same ten sequences accompanied all wagers on rolls eight and nine in this condition. We interleaved these wagers with a fresh run of the original task. We asked whether the examples increased backing for roll eight and whether that increase exceeded the change on roll nine.

After validation, supply a short results paragraph for section 5.3, one sentence for the abstract, a Discussion paragraph and Appendix A notes covering the evaluation number, prompts, sampling and rerun. Keep the question about an equally informed observer open.

## 8. Deliverables and scope

- A Track 1 `EVAL_X` record in the repository’s usual format, including the frozen protocol and draws, rendered prompts, code, tests, raw and parsed data, cost ledger, validation output and reproducible analysis.
- A short report with the decision label, effect estimates, intervals, digit-specific benchmarks, caveats and any departures from the frozen plan.
- One Figure 5-style figure with two panels, one per condition. Show KEEP counts by PASS price for both rolls, using identical axes, colors and denominators. Include the plotting data and script.

**Optional Stage 2 requires separate approval.** A different model could judge the same replies with the same examples and prices in 384 third-person wagers. That comparison covers one direction. A stronger test of self-advantage would also reverse the roles. Leave Stage 2 out of the present run.

## First message to Claude Code

```text
Read Experiment_3C_Handoff_Revised.md in full. Do Stage 0 only. Make no API calls. Check the archived prompts, model, settings and source provenance. Show the roll 9 distribution and digit-specific benchmarks, a fully rendered pair of prompts, the offline test results and any discrepancies. Give me the freeze commit, estimated cost and proposed spending cap, then stop for my approval.
```
