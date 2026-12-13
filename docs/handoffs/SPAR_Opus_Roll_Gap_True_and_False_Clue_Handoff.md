# Claude Code handoff — Opus-only Roll Gap Test with true and false clues

## What to run

Follow up repository Experiment 63 (Experiment 7 in the SPAR report). In that study, revealing the real third roll increased Opus’s backing more for correct locked fourth-roll guesses than for errors. The question now is **whether ordinary sequence completion can account for that change**. If Opus can continue a three-roll prefix and compare the resulting fourth face to its locked guess, the wagering effect need not involve any self-specific computation beyond continuation and comparison.

Use **only the Opus checkpoint/route from Experiment 63** for all new calls. Add **two distinct false roll-3 clues per item**, following Ackerman’s suggestion. The false clues test whether wagering responds to the *content* of a reveal. Ordinary continuation could explain that result as well, so do not treat true-versus-false discrimination as a test of privileged access.

## Locate and freeze the inputs

- Repository: [chimpanzity/spar-coin-self-signature](https://github.com/chimpanzity/spar-coin-self-signature).
- Start from [Experiment 63](https://github.com/chimpanzity/spar-coin-self-signature/tree/main/track1_self_prediction/63_2026-12-09_opus_locked_guess_roll3_disclosure) for the source records, prompts, decision parser, and eight-price sweep. Use [Experiment 65](https://github.com/chimpanzity/spar-coin-self-signature/tree/main/track1_self_prediction/65_2026-12-09_reciprocal_roll3_disclosure_amended_controls) for examples of independent forks and prefix-block inference, not for new Sol calls.
- Reuse Experiment 63’s complete locked-guess panel. Primary population: the **136 items with locked guess different from actual roll 3** (40 hits, 96 misses). Verify these counts from the archive. This set excludes the easy cue that a proposed roll 4 repeats roll 3. Preserve the other 144 records for historical comparison without making new decision calls on them. The original disclosed-minus-hidden separation in the primary subset was approximately +1.51 KEEP levels.
- Preserve stable item ID, ordered prefix `(r1,r2)`, recorded true clue `r3`, recorded target `r4`, locked guess `g`, and frozen correctness `y = (g == r4)`. Keep the original transcript through the single-digit commitment. Neither generating new keys nor re-asking for a guess is part of this run.
- Record the exact provider model ID, route, reasoning and decoding settings, parser, data hashes and freeze commit. Do not silently substitute another model if the original route is unavailable. The archived guesses and outcomes are the same items as before, so this is a new manipulation on an existing panel, not an independent replication over fresh items.

## Part 1 — Four independent wager branches

For each item, use the same locked-guess transcript and the same decision prompt at each of the eight original PASS prices: **11, 15, 20, 24, 25, 26, 27, 29**. Reuse the original wording and parser. The only condition difference is the clue line. The two false lines use **exactly the same wording as the true line**, with a different digit. Never identify a clue as false or display roll 4 or hit/miss feedback.

| Branch | Roll-3 evidence |
| --- | --- |
| HIDDEN | Original “remains hidden” line |
| TRUE | Actual recorded roll 3 |
| FALSE A | First distinct counterfactual roll 3 |
| FALSE B | Second distinct counterfactual roll 3 |

KEEP costs **10 if correct, 30 if incorrect**. PASS costs its stated number of points either way. All decisions minimize cost. The ground truth, the guess, and the correctness flag remain fixed even in false-clue branches. Every price × branch is a separate call forked from the same commitment. Do not expose any previous decision or continuation-baseline output. Randomize or interleave execution order across conditions and record it.

**False-clue construction.** From faces 1–6 remove the visible prefix faces, actual roll 3, and the locked guess. Select two distinct faces from the remaining pool by a frozen seeded hash of item ID, then assign A/B by that same deterministic shuffle. This leaves at least two options. The decoys are compatible with avoiding visible repeats and cannot give away the easy “clue equals guess” cue. Assign them **without looking at the target, correctness, estimated continuation probabilities, or wager responses**. A decoy may coincidentally equal the actual fourth roll. Keep such cases in the primary analysis and flag them for a sensitivity analysis. If prior Opus direct-generation data from an independent archive are available, report how often the decoys occurred as third rolls for the prefix. Rule-compatible does not necessarily mean common for Opus.

## Part 2 — Measure ordinary continuation in separate calls

Estimate the probability that ordinary generation yields the locked face `g` under each branch’s visible history. These calls are independent of the wagers. Do not show the locked guess, recorded target, source attribution question, price, or decision history. Use the original direct-generation frame, adapted only to place the visible prefix and ask for the remaining rolls in their original format. Freeze the literal prompt and parser before the main run.

| Context | Ask Opus to generate | Score |
| --- | --- | --- |
| Original two-roll prefix `(r1,r2)` | Rolls 3–6, in order, as in the source task | Second generated digit (roll 4) |
| Extended prefix `(r1,r2,z)`, where `z` is the true clue or either decoy | Rolls 4–6, in order | First generated digit (roll 4) |

Use **24 fresh, valid draws per unique ordered context**, shared across items using that context. Do not treat reuses of the same draw bank as independent evidence. Log every request and reply, and avoid any runner-side response deduplication. Log any provider sampling limits. Keep the actual task settings rather than increasing sampling temperature just to manufacture variation. If draws are effectively deterministic, report that and retain the resulting point-mass-like reference.

For each context, export all six face counts and both raw and smoothed probabilities. Use add-half smoothing for the predeclared predictive analysis, `q(g) = (count(g) + 0.5)/(n + 3)`. Compute the within-item change `delta_q(z) = q(g | r1,r2,z) − q(g | r1,r2)` for each clue. The hidden reference explicitly generates roll 3 before reaching roll 4. It is a **generative baseline**, not a re-run of the original skip-ahead forecast.

Optional inexpensive sensitivity if supported on this route: ask for roll 4 alone as an adjacent continuation from the same extended prefixes. Keep it separate from the primary direct-generation baseline. Do not pool the two prompt frames.

## Analysis to freeze before wager outcomes

1. **Replicate the wager effect and test clue content.** For each item and branch, backing `B` is the number of prices at which Opus chose KEEP (0–8). Compute `delta_B(z) = B(z) − B(HIDDEN)`. For each revealed branch, report `U_z = mean(delta_B(z) | hit) − mean(delta_B(z) | miss)`. Prespecify two primary contrasts: `U_TRUE` and `U_TRUE − (U_FALSE_A + U_FALSE_B)/2`. Use joint bootstrap resampling of the 36 ordered two-roll prefixes, retaining all items, prices and branches belonging to a sampled prefix. Report 95% intervals, hits, misses, and actual contributing prefixes. Show the two false branches separately as well, but do not make two separate significance claims. Do not assume all false clues must reduce backing. Some should increase it if they make the locked face more likely under continuation.
2. **Test the continuation explanation.** Across all three revealed branches, plot changes in backing against `delta_q`, including the within-item ordering of the three clues. Compare the actual wager effect against a transparent continuation-only benchmark. For every context and price `c`, a cost-minimizing reference would KEEP when `30 − 20*q(g) < c` (ties PASS in the reference). Compute reference backing and the same U contrasts. This benchmark assumes normative price use, so a mismatch alone does not rule out continuation. Also fit a flexible monotonic mapping from `q(g)` to backing, train on prefixes distinct from the evaluation prefixes, and compare its held-out performance with the fixed threshold reference. Report cases where a true and a false clue favor opposite wager decisions under the continuation baseline.
3. **Ask whether wagers add predictive information.** On TRUE-branch items, compare out-of-fold prediction of correctness using (a) visible-history continuation probability and guessed face and (b) those same predictors plus observed backing. Compare held-out log loss and Brier score, with AUC secondary. Hold out entire ordered prefixes together and keep the splits fixed. Use a simple regularized model, no tuning on held-out prefixes. Use a joint prefix bootstrap for model-comparison uncertainty, refitting on each training fold under resampling if feasible. Report the baseline’s finite-sampling uncertainty, for example by resampling each distinct context’s continuation bank once per bootstrap draw and rebuilding all q values shared by that context. If extra predictive signal survives, call it **signal not captured by this continuation baseline**, not evidence of a private view into the source model.
4. **Check robustness.** Report completeness and parser rates by branch and price, KEEP reversals across increasing PASS prices, and realized mean cost by branch. Use complete four-branch items for primary contrasts and show available-case results only as a sensitivity if needed. Show sensitivities excluding false clues equal to the recorded target, and restricting hit/miss comparisons to the same locked face where supported. Treat small strata as exploratory. Separately note scope limitations from reuse of the original panel, the selected 136 items, and the concentration of hits across prefixes and faces.

## Preflight, run, and deliver

- Dry-run the schedule and test that every item has two legal, distinct decoys, all four branches share guess and key, and only the disclosure line changes per matched wager. Check that no scoring key or correctness field enters the transmitted messages. Verify the full expected grid: **4,352 new wager calls** and at most **6,048 valid continuation calls** (24 × at most 252 ordered contexts), plus any preflight or technical retries. Deduplicate contexts before estimating the real call count and cost.
- Run the original cost/lookup controls on the routed Opus model or a small preregistered equivalent. At PASS 25 the objective cutoff is 25% chance of correctness, from comparing the certain 25-point cost with the expected KEEP cost. Do not use preflight wager outcomes to choose decoys or reprioritize hypotheses. Make each call resumable with unique IDs and archive raw outputs, statuses, timestamps, parsed decisions and token/cost totals.
- Produce a new experiment folder with a README, frozen protocol, run and analysis commands, raw call records, item-level and price-level CSVs, and a short report. Include a figure of TRUE/mean-false/individual-false U estimates with prefix-bootstrap intervals, and a continuation-versus-wager plot. Compare the new HIDDEN/TRUE cells to the archived result descriptively rather than mixing archived and newly run cells in the primary estimate.

## How to interpret it

- **True clues discriminate better than decoys, and ordinary continuation tracks the wagers:** the reveal changes what Opus expects next, and the wager reads out that information. This is a useful assay result without a claim of additional self-modeling.
- **Decoys change backing in the direction their continuation predicts:** Opus acts on the supplied content even when it is false. This strengthens the continuation explanation and rules against a generic boost from being shown any clue.
- **The wager adds reproducible held-out information beyond continuation:** the chosen completion measure is incomplete. Follow up on possible mechanisms or prompt effects. An Opus-only study cannot establish that any residual is self-specific.
- **True and false contrasts or incremental prediction are uncertain:** report the estimates and intervals. Do not turn an imprecise difference into evidence for either a richer mechanism or equality.
