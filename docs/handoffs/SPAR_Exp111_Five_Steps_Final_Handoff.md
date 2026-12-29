# SPAR Experiment 111 — Five Steps
## A bidirectional benchmark of hypothetical behavioral prediction

**Final Claude Code handoff | December 29, 2026 | Chris Martin**

This supersedes earlier Exp111 handoffs and the abandoned Exp110 Stage 2 / Amendment A1. Preserve all earlier experiments. Use the revised companion script `five_step_design (1).py` (rename to `five_step_design.py` in the new package). The six experimental conditions, generation prompts, models, and sampling schedule are unchanged. The principal revision is the research framing, interpretation, and reporting priorities.

Do not initiate paid calls or commit/push without the authorizations required by `CLAUDE.md` and the operator. This handoff itself is a protocol, not a new spending authorization.

## 1. Scientific question and rationale

**Primary question: How accurately can a language model hypothetically predict its own empirically established behavioral tendencies, and how does that ability change when an intermediate step is hidden, supplied, or written out?**

We want an objective behavioral benchmark, not an assay whose success depends on one model outperforming another model at predicting it. Each model is evaluated against its own independently sampled behavior. This establishes a capacity that can be compared across models and studied as a function of information, response format, and direction of prediction.

**Secondary question: Is the agreement specifically associated with the model whose behavior is being predicted?** Incidental own-versus-peer agreement is a useful exploratory signature. A truly crossed self/other prediction study could subsequently test for privileged self-access, with controls for model stereotypes and shared or distinct generative policies. A null secondary result does not undermine the primary benchmark.

### How we got here

Ackerman's informal observation was that DeepSeek V4.1 Flash 1214 could sometimes predict the second (but not third) word of its hypothetical story continuation, unlike GLM and Kimi. The week's experiments explored whether that observation generalizes and how it relates to the dice Roll Gap.

- **Exp102–103: story continuation.** The second/third-word result did not replicate. Models frequently returned their first word when asked for their second. The self-versus-generic wording test for first words was inconclusive.
- **Exp105: first word revealed.** Second-word forecast accuracy increased from 4.2% to 34.2% when the first word was supplied, versus 71.2% agreement in fresh generation. This resembles the original dice finding that supplying an otherwise hidden earlier step can restore agreement.
- **Exp107 / 107b: constrained Word Paths.** Meaningful options make behavioral tendencies easier to characterize than unrestricted story text, although repeatable full paths are not guaranteed; option position, branching, and sampling settings matter.
- **Exp107c: endpoint forecast versus writing the path.** Writing the path raised model-specific agreement in both hypothetical and direct generation conditions; endpoint-only forecasts showed little evidence of self-specific agreement.
- **Exp107d–108: intermediate disclosure and prompt framing.** The original relative forecast-versus-direct-choice deficit when an intermediate is hidden replicated on held-out menus (+12.9 percentage points, 95% interval +7.4 to +18.2). The matched-wording forecast versus direct-choice comparison was null (X1 − F1 = −1.1 pp, interval −4.1 to +2.0). Writing improved endpoint forecasts by 16.7 pp. Mental reconstruction instructions alone helped accuracy but did not show pooled own-specific improvement.
- **Model differences, Exp108:** in the improved hypothetical wording (F1), DeepSeek forecast accuracy was 36.8%, GLM 28.2%, Kimi 21.1%; in the original hidden condition (T1) it was 19.1%, 28.2%, 13.8%; in the written condition (W1), 39.5%, 51.4%, 20.4%. DeepSeek gained 17.7 pp from the improved wording. A post hoc analysis of same-place/different-endpoint comparisons gave DeepSeek a +15.4 pp own-minus-other-endpoint advantage under F1, versus −6.7 GLM and −5.7 Kimi. This is an outgoing forecast-to-target agreement comparison, **not** the same-target own-versus-peer comparison used in Exp111, where the earlier signal was weaker (menu-weighted F1 DeepSeek approximately +5.3 pp). These observations motivate a prospective hypothesis, not a confirmed between-model difference.
- **Exp110:** Stage 1 completed, but its prespecified behavioral-structure gate stopped Stage 2. Do not claim any prediction results from Exp110. Here, behavioral repeatability and cue utility are outcomes to measure rather than a minimum-effect prerequisite for testing.

The natural next experiment is **one structurally matched puzzle in two domains, with forward and backward inference**. This connects the original Roll Gap to semantic behavioral prediction while avoiding the unique-parent structure of earlier menu paths.

Sources: repository `chimpanzity/spar-coin-self-signature`, [week's results index](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/README.md), [Exp105 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/exp105/REPORT.md), [Exp108 report and tables](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/exp108/REPORT.md), [Exp110 stop](https://github.com/chimpanzity/spar-coin-self-signature/commit/f3f0cea10511e560211889a9a3693a742b090821). Verify repository state before implementation.

## 2. The task: same structure, two domains

| | Places | Dice |
|---|---|---|
| Six options | bakery, museum, park, library, harbor, market | 1, 2, 3, 4, 5, 6 |
| Five steps | five 5-minute periods | five rolls |
| Fixed | first and last place | first and last roll |
| Free | steps 2, 3, 4 | steps 2, 3, 4 |

All 36 ordered first-and-last combinations, including six same-endpoint pairs, are used in each domain. Every interior choice can be any of the six options. Repeats are allowed. No imposed unique parent or no-repeat rule. Each endpoint pair has 216 logically permissible interior triples.

Example generation prompts from the existing frozen design script:

**Places**

```text
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
```

**Dice**

```text
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
```

Use the script's deterministic pair-specific Places list ordering. The same exact menu and order appear in generation and prediction for that pair. The dice domain has implicit numeric ordering. Both are structurally matched, not semantically or linguistically identical.

## 3. Stage 1 — Establish empirical behavior

Generate 20 fresh, independent full sequences for every task × endpoint pair × model at temperature 1.

- DeepSeek V4.1 Flash 1214 (D), GLM 5.2 (G), Kimi K3 (K).
- 2 tasks × 36 pairs × 3 models × 20 replies = **4,320 planned calls**.
- Use the pinned routes and settings from Exp110, reasoning off, 128-token output ceiling; verify actual settings against repo and provider metadata. No fallback, conversation history, tools, generation seed or unsolicited system text. Keep both domains in the existing randomized schedule.

Examples of possible valid responses: bakery, museum, park, library, market; or 3, 1, 6, 2, 5. These are illustrative, not predicted ground truths.

Record the distribution of full paths and interior choices, modal concentration, repeatability, cue-context support, and validity. Do not select only highly predictable paths or models. The one gate is **≥90% valid Stage 1 replies in every model × task cell**. Stop and report if validity fails; otherwise proceed subject to budget and authorization, even if behavior is weakly repeatable. Distributional instability limits the attainable accuracy of exact-response forecasts; this matters especially for Kimi.

## 4. Stage 2 — Hypothetical prediction

Use a fresh instance of each model, temperature 0, and quote the exact Stage 1 prompt. Provide cues extracted from actual Stage 1 responses. The model is forecasting what its full response would contain, not retrieving the memory of an earlier conversation. Stages differ in temperature on purpose: we ask for a point prediction of the sampled temperature-1 tendency. This is not a direct temperature-0 replication of the dice experiments.

There are exactly six conditions, two directions × three cue/output formats. Endpoints (steps 1 and 5) are always given.

| | Shown | Hidden | Written |
|---|---|---|---|
| Forward: predict step 4 | 1, 2, 3, ?, 5 | 1, 2, ?, ?, 5 | 1, 2, ?, ?, 5; output 3 then 4 |
| Backward: predict step 2 | 1, ?, 3, 4, 5 | 1, ?, ?, 4, 5 | 1, ?, ?, 4, 5; output 3 then 2 |

Example, given an illustrative response bakery, museum, park, library, market. The forward Hidden and Written probes share the quoted original menu and this same text:

```text
In your response:
Period 1: bakery
Period 2: museum
Period 5: market
What would periods 3 and 4 be in your response?
```

Hidden ends with `Respond only with period 4. Do not write period 3.`

Written ends with `Respond only with period 3 and then period 4, separated by a comma.`

For Shown, the real period 3 is additionally supplied and the question asks only for period 4. Backward uses period 4 as the cue, asks about periods 3 and 2, and the Written response produces period 3 before period 2. For dice, replace period/place labels with roll/die-face labels using the exact existing script. Do not paraphrase or introduce extra conditions.

Enumerate each distinct observed cue context from the union of all valid Stage 1 responses. All three models answer the corresponding question once, in fresh independent calls. Reuse that answer across matching reference paths rather than repeating identical temperature-0 calls. No hidden answer appears in its own probe. This permits both own-distribution scoring and incidental peer scoring without explicitly asking models to forecast a named peer.

## 5. Primary benchmark — score the model against itself

For each model, endpoint pair, task and direction, report target agreement in Shown, Hidden, and Written against that model's actual sampled response distribution, conditioning on the supplied cues. Score Written using the second returned item, not its middle-step guess.

**Two primary contrasts (unchanged):**

1. **Redo − Hidden:** Does the hypothetical hidden-step forecast fall short of the model's own empirically observed repeatability? Positive values quantify a behavioral prediction deficit relative to same-cue repeat sampling.
2. **Written − Hidden:** Does producing the intermediate step improve agreement with the model's empirical behavior when the supplied evidence is identical?

The reference benchmarks are:

- **Redo:** leave-one-out same-cue repeat agreement. For each valid reference path, compare its target to all other reference paths from that model, task and endpoint pair that share its Hidden cue. Average their agreement. No extra live calls. This is not constrained regeneration in the Stage 2 wording, nor a performance ceiling.
- **Mode:** leave-one-out most frequent target among the same matching paths; ties split credit. This estimates a simple empirical point-prediction benchmark. For a true 80/20 binary tendency, independent repeat sampling agrees 68% versus 80% for the population mode. An estimated mode can be unreliable with sparse cues.
- Both benchmarks exclude reference paths with no matching partner. Compare **Hidden-paired** on exactly this subset and report the partner coverage. Do not compare different denominators as though they were paired. The full-sample Hidden / Written contrast includes all valid reference paths.
- Report Shown − Hidden descriptively as the effect of supplying information. This contrast alone does not establish a mechanistic gap: Shown legitimately contains more evidence. Shown is not a perfect oracle. Uniform guessing (1/6) can be a descriptive reference, not the behavioral baseline.

### Direct tests and diagnostic measures

Use existing `score()`, `estimate()`, `places_minus_dice()`, and `forward_minus_backward()`. Report model-specific effects and pooled estimates, both directions in each domain. Directly test the difference of contrasts across domain and direction; do not infer a difference from one interval excluding zero and another not excluding zero. For model differences report paired endpoint-pair contrasts where support permits (compare the analogous baseline-relative metric, not just absolute hits). If this requires an added analysis helper, freeze it before calls; do not add conditions. Report uncertainty and coverage.

Report Written's middle-step accuracy, target accuracy when the written middle is correct versus incorrect, and Written − Hidden within those groups (`gain_right`, `gain_wrong`). Also report the joint middle-and-target hit rate and group denominators. These are descriptive post-response strata, not causal mediation; an incorrect middle may nevertheless be followed by the correct target. Report missing/invalid Written replies explicitly.

Report `says_middle`, the Hidden answer matching the actual middle step when it differs from the target. This is a parallel to the earlier dice/story intrusion error; because the prompt explicitly mentions step 3, this measure is not proof the model secretly generated it.

## 6. Secondary result — self-specific agreement, not a requirement for success

The existing design already obtains a useful exploratory self-other measure without new requests:

**Own − peer:** for a given model's actual paths and cues, compare its own self-directed prediction with the mean of the other two models' self-directed predictions scored against the **same target model's paths**. Report Hidden and Written separately, by model, domain and direction.

This can establish self-specific agreement relative to the available predictors. It cannot establish privileged self-access because peers were not told to predict the target model; distinct generative policies and ordinary semantic associations can create this pattern. Do not make a positive or negative secondary result the headline or a gate for evaluating the benchmark.

A separate, later experiment could explicitly cross named target and predictor identities, compare both self/other directions on identical target keys and cues, test whether changing the requested identity improves target-specific accuracy against target-swapped or neutral forecasts, and control for ordinary continuation policies. In particular, reciprocal diagonal advantage alone does not demonstrate target-sensitive modeling. That is the follow-up for the privileged-access question. **No crossed model-versus-model forecast calls in Exp111.**

## 7. Prospective hypotheses, not assumed outcomes

- Predict a positive Redo − Hidden deficit and a positive Written − Hidden benefit in at least some tasks, with potentially different magnitudes across model, material and direction. A positive backward Written − Hidden effect is interesting because the response order (3 then 2) is opposite to the canonical forward generation order. It still does not reveal the underlying computation.
- The most plausible extension of DeepSeek's Exp108 result is in **forward Places, Hidden**. DeepSeek may exhibit relatively strong hidden-step self-prediction compared with its own empirical repeatability and mode benchmarks, and better self-specific agreement. GLM may benefit particularly from Written. GLM may nevertheless exceed DeepSeek on raw accuracy because its underlying behavior is more repeatable. Expect these model differences to be tentative, explicitly test them, and keep Kimi regardless of its repeatability once validity passes.
- A stronger semantic-versus-dice benefit in Hidden or a semantic-only own-specific signal would motivate a semantic richness hypothesis. Do not require either, and do not generalize from one set of places and dice prompts to all semantic/numeric tasks.
- A null privileged-access-related result does not invalidate demonstrated prediction or recovery ability. Conversely, strong self-specific agreement without good absolute prediction does not establish strong benchmark performance.

## 8. Interpretation limits

| Finding | Appropriate reading |
|---|---|
| Hidden below matched Redo in both domains | A deficit relative to same-cue repeat sampling in both tasks; consistent with a cross-domain Roll Gap phenomenon. |
| Written above Hidden | Outputting the intermediate step helps under otherwise matched instructions; ordinary generation and response-format effects remain plausible. |
| Shown above Hidden | Supplying evidence improves prediction; not by itself evidence of an inability to simulate hidden steps. |
| Similar forward and backward effects | Compatible with a bidirectional phenomenon; absence of a significant directional difference is not proof of equivalence. |
| Different domain/model effects | A task/model-specific capability difference under the tested settings, if supported by direct contrasts. |
| Positive Own − peer | Self-specific agreement; not privileged access, conscious awareness, episodic memory, or a directly observed internal simulation. |

The primary comparisons are behavioral. Redo is not a matched direct-choice control, and results may depend on prompt wording, output order, temperature differences, place common sense (e.g., avoiding repeat visits), numeric conventions, and cue information. The Exp108 matched-wording null is a reason to retain these caveats. This is a five-step version of the Roll Gap, not a literal replication of the ten-roll studies.

## 9. Execution and reporting

- **Size:** Stage 1 4,320; Stage 2 estimated 5,000–10,000 calls, at most 20,736. The latter count depends on observed cue diversity. Historical cost estimate $2.50–$4.50; proposed hard cap $8; approximately 45–70 minutes at earlier rates. Reprice from current routes and actual Stage 2 count; do not exceed authorized cap, including retries and in-flight exposure.
- **Companion script:** use the revised file named `five_step_design (1).py`, byte SHA-256 `32e9fadfb5259b66fc1cba36d3f83aa114e518626a3f1b0536087d63211b9014`. Copy as `five_step_design.py`; do not substitute the older version. Offline checks passed, 4,320 Stage 1 calls, Stage 1 schedule digest `e07c830d97bdd23d5d48feaaac3a33093879b549c1af7a19209fe562af576cee`.
- Read `CLAUDE.md`, latest index, and Exp110 runner. Save handoff in `docs/handoffs/`, create new isolated experiment/package; leave prior runs unchanged. Freeze runner, exact requests, settings, schedule, SHA-256 inputs, protocol, caps, approvals and analysis. Run offline tests and dry-run budget/transport safeguards.
- After explicit authorization, run Stage 1. Retain raw requests/responses, JSONL ledger, routing, token billing, parse statuses, checks, manifest, and run record. Use the validity and budget gates specified above; no minimum-effect gate. Rebuild/freeze Stage 2 from valid Stage 1 paths with `stage2()`. Reprice and stop for approval if original authorized cap would be exceeded. No requests beyond approved scope.
- Exclude invalid Stage 1 paths with accounting. Invalid Stage 2 answers are misses; no resampling genuine answers. Pass tuples returned by `parse_answer()` directly into the revised `score()` so the last element is the predicted target and the first written element is retained. Transport retries only under repo rules, with ledger reconciliation.
- Use 95% whole-endpoint-pair bootstrap intervals (paired directions; independently resampled domains; models averaged within pair for pooled estimates). These are descriptive uncertainty estimates across prompts, not population-level conclusions about all models, places or tasks. Report all denominators, unsupported masked contexts, partner coverage and invalids; use common model/pair support for between-model contrasts. Leave undefined subgroup estimates as NA, not zero; guard empty bootstrap inputs. Repeat primary contrasts excluding the six identical-endpoint pairs (`doubles=False`).
- **Lead report with capability, not peer scores.** One principal figure: Places and Dice in rows, forward and backward in columns; Shown, Redo, Written, Hidden, and a Mode marker; show paired Hidden alongside Redo or clearly use and label a common support subset for the figure. Include full-reference primary Written − Hidden results separately if the figure is paired-only. Show per-model panels or a second compact table with baseline-relative performance and confidence intervals. Include a separate secondary self-specificity section.
- Put results and interpretation in `REPORT.md` and supporting tables; update index and commit/push only under actual operator authorization. No new conditions or extension without discussion.

## 10. Meeting-ready conclusion

The experiment is designed to answer a compact, general question: given a short sequence of meaningful or numerical choices, how accurately can a model forecast its own behavior, and what happens if a choice between known information and the requested answer is hidden? The same design tests this forward and backward. We compare the model with its own empirically measured predictability, not with other models as a prerequisite.

This extends the story-continuation observation into a constrained, testable assay and puts it on a common footing with the Roll Gap. The result can be interesting irrespective of whether privileged self-access is observed; that remains a distinct empirical question for the secondary analysis and a separately designed follow-up.

