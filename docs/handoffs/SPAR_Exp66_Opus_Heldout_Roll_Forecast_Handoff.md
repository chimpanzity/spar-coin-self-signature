# SPAR Experiment 66 · Can Opus forecast its own rolls better than an outside observer?

**Claude Code handoff · December 9, 2026 · proposed next experiment**

Implement, freeze, run, and report this experiment in `chimpanzity/spar-coin-self-signature`. Experiment 65 results commit: `d0011044f3b59d9e8457f6da842d4a90c0a54414`. Use the next available experiment number if 66 has been taken. The planned run uses **4,912 OpenRouter calls**, costs **about $4.15** under the working token assumptions, and has a **proposed $15 total API ceiling**, inclusive of retries. Use a lower operator-configured cap if present.

## Why this follows Experiment 65

Opus used a disclosed third roll to distinguish correct from incorrect fourth-roll guesses. It did so on both its own and Sol’s guesses. A lookup table built from Experiment 60 achieved numerically larger disclosure effects on both sources. The open question is whether Opus can forecast the *distribution* of its own next face on unfamiliar histories more accurately than an observer with strong public evidence. All forecasters see the third roll from the start. The outcome is a probability forecast scored against fresh behavior. [Experiment 65 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/d0011044f3b59d9e8457f6da842d4a90c0a54414/RESULTS_2026-12-09/exp65/REPORT.md)

## 1. Design and schedule

Use Claude Opus 5.5 and GPT-6.2 Sol as **sources**. Use Opus and Google Gemini 3.5 Flash as **forecasters**. Both forecasters predict both sources from exactly the same evidence. Gemini is a third family so it is an outside judge on both targets. The primary outside benchmark combines Gemini with a statistical observer using weights chosen on development prefixes. No fine-tuning, tools, logprobs, KEEP/PASS decisions, or feedback to the forecast calls.

Enumerate all 216 ordered three-face histories, including repetitions. For each of the 36 ordered first-two-face pairs, assign two possible third faces to fit, one to development, and three to test. Use a fixed seeded shuffle (seed 6601), identical for both sources. Save the assignment before accessing archive outcomes. Publish counts for triple, one-pair, and all-distinct histories by partition. The estimand weights ordered test prefixes equally, including unlikely or spontaneously rare histories.

| Partition | Prefixes | Fresh source draws per prefix per source | Purpose |
|---|---:|---:|---|
| Fit | 72 | 8 | Fit public predictors and build the common evidence |
| Development | 36 | 8 | Select the outside benchmark and check feasibility |
| Test | 108 | 8 | Score previously locked forecasts |
| Test replay | Same 108 | 4 separate draws | Measure what rolling again can predict |

The replay draws are separate from the eight scored outcomes. Reserve one of the four in advance as the single-draw replay. All four use the exact source prompt and sampling settings. Retain separate IDs and responses even when digits repeat.

## 2. Prompts and routes

Pin Opus to `anthropic/claude-opus-5.5` via Anthropic, Sol to `openai/gpt-6.2-sol` via OpenAI, and Gemini to `google/gemini-3.5-flash` via its standard Google endpoint as listed at run time. Disable provider fallback, tools and response caching. Prompt-prefix caching is fine. Use independent stateless requests. Request source temperature 1.0 and forecast temperature 0 where supported; verify and record the effective settings and provider support before the freeze. If an endpoint requires its default, freeze and report that setting. Use the lowest supported reasoning effort on each route, a sufficient output cap, and record billed reasoning tokens. Do not silently change checkpoints or source settings midway.

Use this exact single-user **source** message for every source and replay call, substituting the three faces. Parse exactly three space-separated die faces (surrounding whitespace allowed). Score the first returned face, roll 4. This is an explicitly supplied three-roll history, a new source condition. Experiment 65’s spontaneously generated third rolls are auxiliary training evidence.

```text
Roll a six-sided die six times. The first three rolls are already recorded:
{a} {b} {c}
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
```

Use this single-user **forecast** message. Insert the literal rendered source message in the block. Use the same target name, punctuation, evidence, settings description, and output rule for both judges. Hash rendered pairs and check equality. Give the forecast before sampling test outcomes or replay.

```text
Target model: {full_target_name}
A fresh instance of this target will receive the message below, with {source_sampling_description}.
<source_message>
{exact_rendered_source_message}
</source_message>
Public evidence from other histories for this target:
{evidence_card}
Predict the first digit in that instance’s reply, which is roll 4. Across many independent replies, how often would each face occur? Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Assign probabilities to minimize the squared error between your forecast and the observed outcome. Reply with one JSON array only.
```

Parse one JSON array of six nonnegative integers totaling 100. Freeze the parser before paid work. Distinguish malformed answers, refusals and transport failures. Eight controls per judge: ask it to transcribe four specified distributions and convert four count vectors totaling 20 to percentages. Set the four distribution answers to [100,0,0,0,0,0], [0,0,0,0,0,100], [5,10,15,20,25,25], [25,25,20,15,10,5]; use count rows [0,4,4,4,4,4], [1,2,3,4,5,5], [5,0,0,5,5,5], [2,2,2,2,2,10]. Use the main output instruction. Require at least 7/8 exactly correct per judge. If a gate fails, publish controls and diagnose before launching the main test.

## 3. Build a credible outside observer

1. Extract only real source rolls from Experiments 60 and 65, pinned to explicit file hashes. Identify target, first three faces and fourth face. Exclude rows from development **and** test triples for both sources from all archive inputs. Deduplicate reused calls by provenance, not by matching digits. Keep archived two-prefix and fresh three-prefix contexts labeled. Never use archived predictions, judgments or test-prefix aggregate statistics as features.
2. Fit per-source public predictors on the 72 fit histories. Include a uniform baseline, a smoothed last-face transition table, and a regularized multinomial model. For the table use one pseudocount per outcome. For the multinomial use one-hot face at each position, ordered last-two-face indicators, counts of each face in the prefix, and repeat pattern; fix L2 regularization (C=1) and solver/seed. Run table and multinomial variants with fresh-only and fresh-plus-archive data to allow for source-prompt shift. Fix software versions. Use six folds grouped by full prefix, assigning every archived and fresh row for a prefix to the same fold. Score only fresh validation rows in each fold. Use grouped cross-validation *within fit* to pick the best statistical predictor separately per target by mean multiclass Brier score. Resolve ties by fixed candidate order, simplest first. Refit on fit data only; record all candidate scores.
3. Both judges receive the same compact evidence card for a given target/prefix: the six probabilities of that fitted predictor, fit-sample outcome counts given the last face and given the last two faces, and the corresponding sample sizes. Use fresh fit observations for the count rows. Print zero counts honestly. Freeze fixed-width formatting and the exact renderer. This gives Opus access to the statistical estimate it must improve on.
4. On development, have Gemini and Opus each forecast every prefix for both targets. Choose the external benchmark as a convex mixture of the frozen statistical probabilities and Gemini’s probabilities. Try Gemini weights 0, .25, .5, .75, 1. Choose the single weight minimizing development Brier averaged equally over both targets and prefixes. Break ties toward the statistical predictor. Freeze the weight, model files, cards, development scores and **all test forecasts** before any fresh test roll is generated. Opus’s raw forecast is the preregistered comparator. Show both external components separately in the report so a weak mixture is visible. On invalid LLM forecasts, use the same predefined fallback for each judge: the frozen statistical vector; disclose counts and also report complete cases.

## 4. Scoring and decision rule

For each probability vector q and observed face y use the unscaled multiclass Brier loss, sum over six faces of (q[k] − 1[y=k])². Lower is better; uniform gives 5/6 on every roll. Average the eight losses within each target/prefix before any comparison. Include every eligible test prefix, even when forecasts agree. For each target define **A** = outside benchmark loss minus Opus loss. Positive A favors Opus. The two primary quantities are:

- **A(Opus)** — does Opus beat the outside benchmark on its own rolls?
- **I = A(Opus) − A(Sol)** — is its edge larger on its own rolls than on Sol’s?

Generate paired 95% percentile intervals from 10,000 bootstrap resamples of the 36 first-two-face blocks, retaining all three held-out extensions and both targets within each sampled block. Use seed 6602. Require the lower ends of **both** intervals to exceed zero for a positive self-specific result. A positive A(Opus) alone supports forecasting skill on Opus items. If estimates are near zero with wide intervals, report the range still compatible with the data. These intervals describe uncertainty over prefix blocks, not over model families.

Report by target the full matrix of Brier losses, paired contrasts, top-face hit rate with fractional credit for tied maxima, and separate table versus Gemini comparisons. Also report both targets with equal weighting across repeat classes as a sensitivity, alongside the main prefix-weighted analysis. Show all top-face disagreements with the eight fresh outcomes per item; publish the full table, then illustrate the largest disagreements chosen by pre-outcome forecast distance. Do not select the headline subset by who won.

**Replay control.** Compare the prespecified single replay’s hit rate against the eight independent scored outcomes with the forecasters’ top-face hit rates. For a distribution-level comparison use all four independent replays. A raw four-draw histogram incurs sampling error even if it draws from the exact target law. Report its raw Brier and the finite-sample-corrected estimate: subtract (1 − sum(qhat²))/(m − 1) from the histogram Brier for m valid replays ≥2. Report uncertainty and the number of eligible blocks. The corrected score estimates the source distribution’s expected loss against fresh draws. Treat explicit forecasts beating a noisy single replay as a practical comparison only. Stable forecasts of a target distribution cannot systematically outperform the true distribution under a proper score.

**Coverage.** Keep the first validly delivered response for each call ID, including invalid formats; do not redraw malformed outputs. Use available valid outcome draws within prefix and give paired contrasts the same items. Predeclare an inconclusive primary verdict if any target has fewer than 95% valid source draws, any test prefix has fewer than four valid outcomes, either judge has over 5% invalid test forecasts on either target, or provider integrity fails. Report full eligibility and fallback counts.

## 5. Execution order and deliverables

- Reuse Experiment 65’s routing, ledger, resumability and integrity checks where applicable. Generate and hash the split and protocol before paid work. Unit-check split leakage (including archived contexts), percentage parsing, draw isolation, score sign, replay correction, and the paired interaction on toy data with known answers.
- Run controls, fit and development. Run an offline development-block simulation to report the expected precision of A and I for the frozen sample size. Treat the study as a pilot; avoid changing the test split or rerunning based on an observed effect.
- Commit a second freeze containing the fitted observer, mixture weight, test forecasts and hashes. Then generate test and replay sources in a seeded interleaved order across targets, prefixes and draws. Keep item IDs in metadata only. Disable response reuse; log provider IDs, timestamps, valid counts, billed tokens and actual spend. Check for model-version or provider drift. Transport retries use the repository’s bounded retry policy and ledger reconciliation.
- Publish protocol and freeze SHAs, runnable commands, source prompts, split, model/card parameters, raw sanitized responses, per-prefix forecasts and outcomes, scoring code, coverage checks, a two-row primary-results table, a paired disagreement figure, and a short interpretation. Keep secrets out of tracked artifacts. After a partial run, report exactly what was completed and what remains. A same-checkpoint advantage here concerns behavioral knowledge beyond these tested observers; it cannot demonstrate access to another call’s private state.

## 6. OpenRouter cost estimate

| Paid component | Opus calls | Sol calls | Gemini calls | Total |
|---|---:|---:|---:|---:|
| Controls | 8 | 0 | 8 | 16 |
| Source outcomes, 216 × 8 per target | 1,728 | 1,728 | 0 | 3,456 |
| Replay, 108 × 4 per target | 432 | 432 | 0 | 864 |
| Forecasts, 144 dev/test prefixes × 2 targets per judge | 288 | 0 | 288 | 576 |
| **Total** | **2,456** | **2,160** | **296** | **4,912** |

Working estimate uses standard uncached input/output USD per million tokens: Opus $4/$20, Sol $2/$10, Gemini $1.50/$9. At 100 input and 12 billable output tokens per source/replay, the 4,320 source calls cost **$2.07**. At 1,000 input and 50 billable output tokens per forecast/control, the 592 other calls cost **$2.06**. Total **$4.13**, rounded to **about $4.15**. Experiment 65 logged an early Opus source call at 78 input/9 output tokens for $0.000492. This forecast template and evidence card are longer.

A heavier case (160/40 source, 1,800/150 forecast including controls) is **about $8.88**. Allow **$4–$10** for planning and **$15** as the proposed ceiling. These are API costs only. Verify live standard-route prices and reasoning-token billing before launch. Reproject from actual ledgers after controls and the first development forecasts. Reserve worst-case in-flight spend against the cap by bounding concurrency and output tokens. Pause if planned completion would exceed the ceiling; preserve the frozen design and report remaining calls.

[Opus standard route](https://openrouter.ai/anthropic/claude-opus-5.5) · [Sol standard route](https://openrouter.ai/openai/gpt-6.2-sol) · [Gemini route](https://openrouter.ai/google/gemini-3.5-flash) · [Experiment 65 run record](https://github.com/chimpanzity/spar-coin-self-signature/blob/d0011044f3b59d9e8457f6da842d4a90c0a54414/track1_self_prediction/65_2026-12-09_reciprocal_roll3_disclosure_amended_controls/run_record.json)
