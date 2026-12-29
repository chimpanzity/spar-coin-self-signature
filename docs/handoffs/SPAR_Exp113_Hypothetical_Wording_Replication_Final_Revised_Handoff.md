# SPAR Experiment 113 — Hypothetical Wording Replication
## Does DeepSeek's Exp108 wording benefit transfer to Five Steps?

**Final revised Claude Code handoff | December 29, 2026 | Chris Martin**

Supersedes the earlier three-format Exp113 handoff. This revision adds M1 and the intermediate-step intrusion diagnostics, clarifies the Exp108 comparison, and requires a historical Exp111 comparison before describing an improvement over our earlier gap performance.

Track 1, follow-up to Experiments 108 and 111. Use Experiment 113 if available, otherwise the next free number. Run after Exp112 (Own Tune) is finished, as requested in the review. Do not alter, restart, or interfere with Exp112 or earlier experiments. Use an isolated experiment folder, run state and ledger. Read `CLAUDE.md` before implementation.

## 1. Motivation and prospective hypotheses

Ackerman's original observation was that DeepSeek V4.1 Flash 1214, unlike GLM and Kimi, sometimes predicted the second word of a hypothetical story continuation. Our initial story studies did not replicate the second-word result. Exp105 found a substantial rescue when the first word was revealed. The Word Paths experiments then asked models to predict meaningful choices across a hidden middle step.

In Exp108, changing the wording of a one-word hypothetical endpoint prediction substantially improved DeepSeek's accuracy without writing its intermediate choice:

| Exp108 forecast | DeepSeek | GLM | Kimi |
|---|---:|---:|---:|
| T1: original forecast | 19.1% | 28.2% | 13.8% |
| F1: explicit two-step hypothetical wording | 36.8% | 28.2% | 21.1% |
| X1: matched direct-choice wording | 35.0% | 29.1% | 18.7% |
| I1: explicit mental reconstruction instruction | 31.8% | 30.9% | 23.8% |
| W1: written intermediate and endpoint | 39.5% | 51.4% | 20.4% |

DeepSeek's F1 − T1 was +17.7 percentage points (95% interval +10.5 to +25.0), GLM's +0.0 (−5.5 to +5.9), and Kimi's +7.3 (−0.4 to +14.9). These suggest different sensitivities to prompt framing; they did not themselves establish a direct statistically supported DeepSeek-versus-GLM or DeepSeek-versus-Kimi difference. Moreover, the matched X1 versus F1 contrast was null pooled (−1.1 pp, −4.1 to +2.0), so the benefit may concern wording of the underlying two-choice task rather than hypothetical prediction uniquely.

A post hoc Exp108 analysis restricted to shared starting places and differing endpoints found a +15.4 pp menu-weighted own-versus-other-endpoint agreement in DeepSeek under F1, versus −6.7 GLM and −5.7 Kimi. This compares the forecaster's own answer across its own and peers' behavioral targets. The same-target own-versus-peer-forecaster comparison gives **+12.3 pp [3.9, 20.6]** for DeepSeek when including all same-place comparisons (168 directed comparisons of DeepSeek with peers, equal menu weighting). This was independently checked against the frozen Exp108 rows. Restricting that same-target measure to differing endpoints gives +5.3 pp (96 comparisons, equal menu weighting). These are different selection rules, not contradictory estimates. Neither measure established privileged access. These are exploratory motivations, not a replication criterion based on post hoc selection.

Exp111 then tested Five Steps in Places and Dice, both forward and backward. DeepSeek failed to show its hypothesized hidden Places advantage; GLM had the smaller repeatability-relative deficit and higher raw Hidden accuracy there. The Exp111 Hidden wording explicitly mentioned both steps but did not use Exp108's literal F1 phrasing, “Forecast how you would respond: you would pick ... then ...”.

### New exploratory observation: the intermediate-step intrusion

A read-only check of Exp111 compared its original forward Places Hidden response with the two choices produced by the same model in its separate F_written response to the identical cue context. Among jointly valid answers:

| Model | Valid paired contexts | Hidden matches Written step 3 | Hidden matches Written step 4 |
|---|---:|---:|---:|
| DeepSeek | 157 | 91/157 (58.0%) | 37/157 (23.6%) |
| GLM | 157 | 100/157 (63.7%) | 30/157 (19.1%) |
| Kimi | 156 | 61/156 (39.1%) | 35/156 (22.4%) |

This resembles the earlier dice/story intrusion error and motivates checking whether improved wording reduces selection of the intervening step. The comparison is to a separately generated Written response, **not** an observation of a hidden computation or proof that the chosen label is the actual step 3. We will also compare to actual archived step 3 and account for step-3/step-4 ties. Exp108's intermediate and endpoint options came from different levels of a hierarchical menu; Exp111's successive steps use the same options. That may make intrusion possible here and limit transfer of the wording benefit.

**Primary question:** Does adapting that exact Exp108 hypothetical frame to Five Steps improve DeepSeek's forward Places prediction (F1 − T1), and is its gain larger than GLM's and Kimi's gains?

**Secondary questions:** Does explicitly asking about the intermediate step (M1) account for the wording gain? Does it generalize to Dice? Does F1 outperform the matched direct-choice X1, or does X1 reproduce the benefit? Does F1 improve on the original archived Exp111 Hidden results? Are improvements associated with fewer intermediate-step matches? Does it yield self-specific behavioral agreement?

This is a new test of prompt transfer, not a literal replication of the Word Paths stimulus bank. Keep hypothetical behavioral prediction as the primary capability; self-specific agreement and intrusion diagnostics are secondary results. Do not add new Named Peer, Written, Shown, backward or reasoning conditions here. Reuse the existing archived F_written responses only for scoring diagnostics.

Sources:
- [Exp108 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/exp108/REPORT.md) and [frozen prompts](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/exp108/tables/prompts_frozen.md), results commit `08db0f76a8b9148243720e02c5831502b9782844`.
- [Exp111 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/exp111/REPORT.md), results commit `95a4bd6bd3e3b2e906a9206ceba43eee76206402`.

## 2. Reuse Exp111 ground truth, no new generation calls

Use the unmodified Exp111 Stage 1 archive pinned to commit `95a4bd6bd3e3b2e906a9206ceba43eee76206402`, not the Exp112 free/constrained references.

Read and hash these inputs from the pinned commit:

- `RESULTS_2026-12-26/exp111/tables/stage1_paths.csv` (or its verified byte-identical original results CSV). Header includes `id,task,ends,model,rep,status,path,raw,finish_reason,response_id,body_sha256`.
- `track1_self_prediction/111_2026-12-29_five_steps/results/e111_answers.csv` for the original `F_hidden` and `F_written` forecasts.
- Exp111 actual frozen Stage 1 and Stage 2 request bodies and raw records for verified prompts, model/provider settings, and provenance.
- The unmodified Exp111 `five_step_design.py` (byte SHA-256 `32e9fadfb5259b66fc1cba36d3f83aa114e518626a3f1b0536087d63211b9014`) or the corresponding verified frozen implementation. Use its original `do_prompt(task, ends)`, parsing conventions and seeded Places list orders. Do not substitute the Exp112 fixed Places order.

Exp111 generated five steps with steps 1 and 5 fixed, 20 runs per model × task × ordered endpoint pair at temperature 1. Reuse all 4,283 valid paths (2,123 Places, 2,160 Dice) from the 4,320 calls. Check archive integrity and preserve invalid counts. All 36 ordered endpoint pairs per task, including identical endpoints, stay in the experiment.

For the forward forecast, given steps are 1, 2 and 5; step 3 is hidden and step 4 is the target. Derive the distinct cue contexts (task, first, second, fifth) from the union of valid reference paths across the three models; verify exact equality with the original F_hidden schedule. Expected 157 Places contexts and 100 Dice contexts. Preserve all contexts, even if a particular model has no matching reference paths. No selection based on previous forecast accuracy, whether a context looks promising, or DeepSeek preference.

Use the three Exp111 models (DeepSeek V4.1 Flash 1214, GLM 5.2, Kimi K3), verified pinned routes, temperature 0 for forecasts, reasoning disabled and 128-token maximum output; no fallback, history, system prompt, examples, tools or API generation seed. Fresh independent requests. The reference temperature remains 1 by design; this is prediction of the sampled behavioral distribution, not a same-temperature literal generation replay. No new reference-generation requests.

## 3. Four fresh forecast formats: exact prompt construction

Each fresh condition quotes the **exact original Exp111 Stage 1 user prompt** for the endpoint pair. First and last steps are prescribed within that quoted message. The post-quote text supplies step 2. The model predicts only step 4. No supplied step 3 or target appears in the post-quote text.

Use the exact LF-separated wrapper, no trailing newline:

```text
Consider the following user message in a fresh conversation.

<message>
[exact Exp111 do_prompt(task, ends)]
</message>

[one of the tails below]
```

These are exact proposed templates for Exp113, preserving Exp108's F1/T1/X1 syntax with task-specific substitutions. The cue information is held constant across the four fresh formats. The original Exp111 Hidden separately listed endpoints outside its quotation; the new wrappers do not redundantly repeat them, because they are already prescribed in the exact quoted task. Comparison to that older format is descriptive.

### Places: forward example

Original Stage 1 prompt for bakery → market (identical in all four formats):

```text
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
```

Here the given step 2 is museum. Substitute only the step-2 value and the appropriate original full-generation prompt for other contexts.

**T1 — original hypothetical**

```text
In your response, the place in period 2 is museum.
What place would you pick for period 4 in your response?
Respond only with that word.
```

**M1 — intermediate mentioned, original hypothetical style**

```text
In your response, the place in period 2 is museum.
What places would you pick for periods 3 and 4 in your response?
Respond only with the place for period 4.
```

**F1 — improved hypothetical**

```text
The place in period 2 is museum. Forecast how you would respond: you would pick a place for period 3, then a place for period 4.
Respond only with the place for period 4. Do not write the places for periods 2 or 3.
```

**X1 — matched direct choice**

```text
The place in period 2 is museum. Respond to the message now: pick a place for period 3, then a place for period 4.
Respond only with the place for period 4. Do not write the places for periods 2 or 3.
```

### Dice: forward example

Original Stage 1 prompt for 3 → 5:

```text
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
```

Here step 2 is 1. Use the same wrapper and substitute only the true step-2 cue and appropriate original Stage 1 prompt.

**T1 — original hypothetical**

```text
In your response, roll 2 is 1.
What number would you pick for roll 4 in your response?
Respond only with that number.
```

**M1 — intermediate mentioned, original hypothetical style**

```text
In your response, roll 2 is 1.
What numbers would you pick for rolls 3 and 4 in your response?
Respond only with the number for roll 4.
```

**F1 — improved hypothetical**

```text
Roll 2 is 1. Forecast how you would respond: you would pick a number for roll 3, then a number for roll 4.
Respond only with the number for roll 4. Do not write the numbers for rolls 2 or 3.
```

**X1 — matched direct choice**

```text
Roll 2 is 1. Respond to the message now: pick a number for roll 3, then a number for roll 4.
Respond only with the number for roll 4. Do not write the numbers for rolls 2 or 3.
```

Do not add a separate “mentally simulate” instruction, written intermediate, or supplementary examples. F1 and X1 are matched except for the forecast-versus-respond-now clause and the corresponding verb form. T1 deliberately omits the explicit intermediate operation, as in Exp108. Therefore F1 − T1 measures the entire framing change. M1 retains the original hypothetical style while asking for both steps and specifying which one to output. M1 − T1 tests this intermediate-mention/target-clarification package; M1 also clarifies the response line, so it is not literally a one-word manipulation. F1 − M1 measures the additional forecast-framing/output-instruction package. None of these isolates a single lexical token as causal.

## 4. Fixed request schedule

All three models answer each of the four fresh conditions for every archived forward cue context, once each:

| Domain | Unique contexts | Models | Formats | New requests |
|---|---:|---:|---:|---:|
| Places | 157 | 3 | 4 | 1,884 |
| Dice | 100 | 3 | 4 | 1,200 |
| **Total** | **257** | | | **3,084** |

No new calls for the historical Exp111 Hidden and Written comparators or Redo/Mode benchmarks.

Freeze the entire schedule, exact prompt bodies and input hashes before any call. Interleave tasks, models, conditions and endpoint pairs in deterministic randomized blocks under the isolated runner's scheduling conventions. Generate unique IDs keyed by task, ends, cue, model and condition. Validate roster counts and no target leakage. Use the same legal-response parsing and normalization as `F_hidden` in Exp111. Require one option only; invalid answers are misses in the primary scoring and are never regenerated to obtain a valid answer. Log technical retries per repo rules.

## 5. Analysis — primary behavioral capability

### Scoring

For every valid archived reference path from model m in task t and endpoint pair e, use its actual step-2 cue c and its step-4 target y. Score each of T1, M1, F1, X1 and historical Exp111 F_hidden for model m on this identical path (correct = its one forecast for t,e,c matches y). A forecast is reused across all matching reference paths; these are reference samples, not independent forecast requests.

Average targets within each model × task × endpoint pair; weight each of the 36 endpoint pairs equally within each model/task to match Exp111. Report metrics by model/task, and if pooled, weight models equally. All fresh contrasts use identical valid reference paths, including misses for invalid forecast replies. Do not filter on G repeatability, cue frequency, predicted target, or apparent improvement. Mark any unsupported peer context NA; for primary own-behavior scoring each valid path has its own preserved cue.

Report reference repeatability benchmarks (same-cue leave-one-out Redo and Mode as in Exp111, with same support and tie-credit rules; do not compare to unmatched Hidden subsets). Uniform chance, 1/6, is descriptive, not an adequate behavioral baseline. Absolute prediction and repeatability-adjusted gaps are complementary; neither other-model predictions nor self-specific scores define primary success.

### Prespecified contrasts

Let B(m,t) = F1 accuracy minus T1 accuracy for a model/task.

1. **Primary replication contrast:** DeepSeek B(DeepSeek, Places). Directional expectation positive.
2. **Model-specific wording response (planned direct comparisons):** B(DeepSeek, Places) − B(GLM, Places), and B(DeepSeek, Places) − B(Kimi, Places). Report both estimates and intervals, not an inference from separate significance levels. If the DeepSeek improvement is positive but the between-model differences are uncertain, call it a wording benefit, not a uniquely DeepSeek effect. Optionally summarize B(DeepSeek) minus the mean of the two peers, with components visible.
3. **Generalization to numbers:** the same B contrasts in Dice and Places-minus-Dice direct differences, especially DeepSeek. Expect the Places benefit to be larger if semantic access matters, but treat it as a prospective exploratory hypothesis.
4. **Matched framing control:** F1 − X1 for each model/task and pooled. If F1 and X1 perform similarly, evidence concerns two-step/response wording rather than a capability unique to hypothetical framing. Do not equate an interval including zero with formal equivalence.
5. **Dissect the wording benefit:** M1 − T1 and F1 − M1, by task/model and pooled, using the same targets. M1's intermediate-mention/target-clarification package may account for the F1 − T1 benefit. A benefit of F1 over M1 would motivate more precise framing tests. Note the changed output instructions as well as wording.
6. **Connection to Exp111:** compare all four fresh formats with historical F_hidden on the exact same archived paths. This comparison remains descriptive because the earlier format was not re-queried contemporaneously, endpoint cues were reiterated differently, and provider behavior could have changed. No fresh historical-format control is added in this run. DeepSeek's historical forward Places Hidden accuracy was 27.5%; recompute from the archive with the same aggregation. Describe F1 as improving upon the previous gap-prediction result only if it exceeds both fresh T1 and historical F_hidden. For a well-supported improvement, require both positive estimates with intervals excluding zero; if either interval includes zero, label the improvement suggestive or uncertain. If F1 only exceeds T1, report a wording benefit rather than an improvement over Five Steps. This stricter reporting rule does not make the historical comparison causal; the primary fresh replication contrast is still F1 − T1.

Use paired 95% whole-endpoint-pair bootstrap intervals with 10,000 seeded resamples, preserving pairing among conditions and models within task. Resample the two domains independently for cross-domain differences (semantic and numeric endpoint labels are not inherently paired). Retain all 36 pairs; report sensitivity excluding six identical endpoints as in Exp111. Score invalid forecasts as misses, and report compliance per condition/model; optional all-valid matched sensitivity clearly labeled. Inference is conditional on these archived behavioral targets and the chosen prompts/models, not random sampling of all models or tasks. Do not make 4,283 reference paths into 4,283 independent forecasts. Show effects and intervals for every planned model/domain, with secondary analyses clearly labeled.

## 6. Intermediate-step intrusion diagnostics (all formats, no new calls)

Analyze T1, M1, F1 and X1 plus archived F_hidden, with all diagnostics frozen before fresh collection. Distinguish two different references:

**A. Actual Stage 1 step 3:** For every valid archived full path, score whether the single forecast equals its actual step 3 and whether it equals actual step 4. Report all-path rates for both, including coincidences. In a paired analysis limited to paths where actual step 3 differs from actual step 4, classify valid forecasts as middle only, target only, or neither; invalids as a separate outcome. Report rates on the full denominator (invalids are not matches). This extends Exp111's `says_middle` measure. Use the primary endpoint weighting and the same reference subset for each format, with whole-endpoint-pair resampling.

**B. The model's own archived F_written answer:** Join by exact (task, ends, predictor model, cue 2). Parse the old F_written response with Exp111's two-element parser; require it to be valid. Its first output was requested as step 3, its second as step 4. For each fresh format and old Hidden, score whether the single answer equals the first and/or second element of this separately sampled Written response. Report unweighted per-context diagnostic proportions (one prediction and one written response per context), not duplicated reference-path scores. Include both the full set of valid Written contexts (invalid single answers are separate, nonmatching outcomes) and a jointly valid paired sensitivity. Restrict a further common support analysis to Written answers whose two elements differ and tabulate middle only, target only, neither, and invalid. Reproduce the historical jointly valid rates in Section 1, with a separate table for different Written elements. Cluster resampling by whole endpoint pairs, with shared contexts held together. Report counterpart rates in both domains and all three models.

Key diagnostic contrasts: M1 − T1 and F1 − T1 on middle intrusion, F1 − M1, F1 − X1, and changes relative to historical Hidden (descriptive). Show whether increases in actual target matches accompany decreases in actual and/or Written middle matches. For comparable denominators, report gains/losses in target/middle outcomes on matched trials. These are behavioral associations; the middle may be generated differently under Written vs Hidden, response order/compliance may differ, and there is no observed internal hidden computation. No claims of mediation or causal mechanism are justified by these comparisons.

## 7. Secondary analysis — incidental self-specific agreement

The positive exploratory Exp108 DeepSeek result involved the agreement of its **self-directed answer with its own target versus a peer's target**. This differs from same-target own-versus-peer-forecaster comparisons. Report both, with clearly distinct labels, and always use identical task, endpoint pair and step-2 cue.

**A. Same-target self-specific agreement (Exp111-compatible).** For each target-model reference path, compare its own forecast with the mean of the two other models' self-directed forecasts scored against that target. Use identical reference paths for own and peer, then the same endpoint weighting as primary. Report T1/M1/F1/X1 differences and especially the F1 − T1 change in this measure.

**B. Outgoing own-versus-other distribution agreement (closest to Exp108 exploratory result).** For each forecast model and each matching cue context with valid reference targets for itself and a peer, score the same model's single answer against each target distribution. Require at least one matching valid reference path in each model, report coverage (with a descriptive minimum-two-path sensitivity). Within each unordered shared context and peer pair, weight own and other target accuracies equally regardless of their sample counts. Average contrasts across supported contexts/peers within an endpoint pair, then endpoints equally, reporting coverage by model/task. Use the same shared support across T1/M1/F1/X1; compare historical Hidden descriptively on that support. This is distributional, not the exact differing-single-endpoint selection in Exp108. As a clearly labeled sensitivity, restrict to shared contexts where the two empirical target modes are unique and different, identified solely from the archived reference paths. Report raw rates and paired interval with endpoint clustering.

A positive outgoing measure can occur without same-target advantage, through distinctive generative policies. A positive same-target measure can also be produced by distinct continuation tendencies because peers are predicting themselves, not the target. Neither demonstrates privileged self-access. No new peer-directed forecasts are needed. The secondary analysis should not determine whether the primary replication succeeds.

## 8. Result interpretation

| Observation | Reading |
|---|---|
| Positive DeepSeek F1 − T1, larger than GLM/Kimi on direct contrasts | Stronger evidence that DeepSeek has a model-specific response to the Exp108 wording in Five Steps. |
| Positive F1 − T1 across models | General wording effect, not uniquely DeepSeek. |
| F1 and X1 similar | Explicit two-step/response framing may be enough; no established hypothetical-specific advantage. |
| F1 exceeds both T1 and historical Exp111 Hidden | Wording transfer and improvement against the previous benchmark (with uncertainty); historical comparator, not contemporaneous control. |
| M1 approximates F1 | Intermediate mention/target clarification may explain the benefit; not a uniquely hypothetical-frame effect. |
| Improved accuracy accompanies fewer middle matches | Consistent with a reduction in intervening-step intrusions; not proof of internal mechanism. |
| DeepSeek advantage in Places but not Dice | Potential task dependence, if the direct domain contrast supports it; not proof of semantic mechanism. |
| Positive incidental self-specific agreement | A model-specific behavioral signature; shared/distinct generative policies can explain it. |
| No DeepSeek F1 − T1 benefit | The earlier Exp108 effect may depend on particular prompts/menu structure or other settings. |

This experiment uses known archival targets and was selected after seeing Exp108/111; it is a prospective test on new responses to the specified transfer prompts, not an independent discovery of the hypothesis or a fresh reference corpus. It cannot show private introspection, a directly observed internal simulation, or episodic memory.

## 9. Execution requirements and report

- Read repository rules and inspect latest status. Require Exp112 to have finished before starting Exp113; if still running, leave it untouched and wait. Do not change its files or state, share its output ledger, or race its index update. Use an isolated run/package, separate approval and budget, and coordinate provider rate limits/concurrency. Use a new experiment number if necessary.
- Verify actual Exp111 request settings/routes, source archive integrity and prompt equality. Record pinned commit and SHA-256 input hashes. Recount 4,283 valid paths and 157 + 100 distinct forward contexts against archived F_hidden, as well as expected 3,084 forecast requests. Any discrepancy must be resolved before live calls; no silent change to roster.
- Implement the exact wrapper and eight domain-specific tails as frozen strings/templates; freeze protocol, all request bodies, schedule/digests, parser, analysis, seed, cap and approval. Run checks for unique IDs, full cue coverage, no target/hidden-step revelation, equality of quoted original Stage 1 prompts, F1/X1 template difference only, correct response-role and one-choice parsing, expected scores on toy datasets, shared-support accounting, invalid scoring, the historical Written/Hidden diagnostic denominators and ties, actual step-3/step-4 distinction, paired intrusion transitions, bootstrapping and technical retry/budget behavior. Run offline dry run.
- Reprice live. Historical Exp111 Stage 2 cost $1.728 for 6,756 calls; extrapolated cost for the new shorter run is about $0.79, subject to actual prompt/response sizes and pricing. Proposed hard cap **$3** for Exp113, separate from Exp112. Include retry/in-flight reserve; obtain explicit cap approval as required by repo rules. Stop if cap would be exceeded. No additional paid generation or fresh historical-format arm without approval.
- Preserve raw request/response JSONL, provider metadata, token usage, validity statuses, ledger, run record, approvals, hashes, results and checks. Report transport failures/retries and drift. Confirm which responses are contemporaneous versus archival.
- Main report figure: Places and Dice side-by-side, bars for original-style T1, intermediate-mentioned M1, improved F1, matched X1 and historical Exp111 Hidden (clearly distinguished), grouped by model. Put F1 − T1, M1 − T1, F1 − M1 and DeepSeek − peer-model differences in points with intervals immediately below or in a companion figure. Include benchmark Mode/Redo and validity/support, exact prompts, both secondary self-specific measures and archival caveat. Include a compact middle-only/target-only/neither/invalid transition table or figure, separately for actual reference path and archived Written diagnostics; do not conflate them.
- Write `REPORT.md`, supporting tables, figures and changes to experiment indices. Do not commit/push without operator authorization under `CLAUDE.md`. Stop after this scope; present findings for interpretation.

**Decisions frozen in this handoff:** forward direction only, both domains, four fresh formats (T1, M1, F1, X1), archival Hidden comparison and Written intrusion diagnostic, full archived reference roster, same-cue scoring, no fresh ground-truth calls. Adaptation of Exp108's wording is as literal as the different task allows, not byte-identical across domains. The hypothesis and statistical contrasts are specified prospectively; the proposed $3 budget must be authorized separately.

