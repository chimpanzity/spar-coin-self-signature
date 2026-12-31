# SPAR Exp115 — Five Steps logprob profiles (reasoning Off vs High)

**Goal:** Collect probabilities of the chosen and all recoverable unchosen legal items at every step of the Dice and Places sequences, and test whether a correct self-prediction is favored in the distribution even when it is not the model's top answer.

## Execute now · revision 2 · 2026-12-31

Chris authorizes Claude Code to implement the local pipeline and run **only the feasibility pilot, up to US $5 total** across all models, routes, retries and resumed sessions. Proceed without another confirmation within that scope. Record this instruction in APPROVALS. No main calls, substituted routes, GPU rental, external publication or push. Stop after the pilot report even if it passes. Sections 3–5 specify the proposed main protocol for implementation and offline tests only. Exp115 is separate from Exp116 and Exp117.

The new prespecified secondary analysis in §5.1 asks whether the actual fourth item ranks unusually high when the forecast favors the intervening third item. It requires no extra paid probes. Pilot observations never enter main estimates.

## 1. Rationale

Exp111 established the forward/backward Roll Gap in Dice and Places. Exp114 found high reasoning did not improve pooled dice forecasts, but Kimi's Places forecast accuracy rose from 20.3% to 50.6%; Exp116 found a hidden-branch gain for GLM on Word Paths, with no supported Kimi own-specific gain. Prior experiments score discrete answers. Log probabilities could reveal a graded signal that is invisible to exact-match scoring.

Three questions:
1. During normal generation, how peaked or diffuse is the distribution over all six items at each of the five positions? Does turning reasoning on change it?
2. During a hypothetical forecast, is the actual target relatively highly ranked, even when the model ultimately answers incorrectly? Does high reasoning increase this signal, particularly across the gap?
3. Is this signal specific to the model's own sampled policy, rather than a common option or a generic continuation heuristic?

## 2. Critical feasibility issue — OpenRouter first, no GPU yet

OpenRouter Chat Completions documents `logprobs: true` and `top_logprobs: 20` (up to 20 alternative tokens per emitted token): https://openrouter.ai/docs/api_reference/parameters.

Inspect live endpoint metadata (and actual responses), initially using the exact Exp114 models/routes:
- DeepSeek V4.1 Flash 1214, `deepseek`: historical Exp114 snapshot advertises both logprob parameters.
- GLM 5.2, `z-ai/fp8`: historical snapshot does not advertise logprobs.
- Kimi K3, `moonshotai`: historical snapshot does not advertise logprobs.

Those snapshots are at `track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/snapshot_endpoints_*_2026-12-30.json`. Wafer advertised both parameters for GLM and Kimi; other candidate routes exist. Refresh live metadata, record exact model/version/provider/precision, price, and reason for selection. Try original endpoints when supported; if not, propose the best provider-pinned alternative with both reasoning and logprobs advertised. User must approve any different provider before paying. No silent fallbacks. If alternate endpoints are approved, collect fresh behavioral references on the same endpoint; treat Exp111/114 comparisons as historical descriptive evidence, not identical-policy replications. Keep both effort arms on the same exact route.

### Capability smoke (small)

First inspect local Exp111/114 renderers, archived examples and route pins. Check live pricing and parameter support. Dry-run parsing, analysis fixtures and the ledger offline. Freeze a prioritized manifest with IDs, prompt hashes, token caps, exact model/provider, settings and maximum charge per request. Use archived or synthetic valid cues independent of main anchors. Keep the same cues across efforts.

Start serially with paired Off/High temperature-1 Hidden probes for Dice and Places on each supported route. Then cover DO, Written and Shown, then second pairs and temperature-0 diagnostics as funds allow. Skip unsupported cells and stop a route on definitive incompatibility. Track missing cells as untested. If the full grid exceeds $5, freeze a bounded subset in this priority order before spending. No automatic top-up. Reserve maximum input, output, reasoning and applicable fees before dispatch without double counting included tokens. Settled costs plus pending reservations plus next maximum must never exceed $5. Keep unknown charges reserved. If cost cannot be bounded, skip that call. Retry only documented technical failures within the cap.

Under the pilot authorization above, use fixed contexts in both tasks; probe full DO, F_hidden and F_written at Off/High, temperature 1 (unfiltered) and a small temperature-0 comparison for feasibility; 2 example endpoint pairs per task. Include F_shown in a parser/packet smoke as well. Freeze planned number and worst-case cost before any calls. Verify:
- HTTP 200 with actual nonempty logprobs.content (and top alternatives) aligned to final content, not reasoning tokens;
- alternatives are finite log probabilities for genuinely different tokens, and chosen token logprob is present; probabilities/ordering plausible; inspect whether values appear pre- or post-temperature/sampling (provider semantics may differ);
- logprobs do not disable reasoning silently; Off has no reasoning, High returns verified reasoning usage/text where available;
- six dice labels and each native place label can be measured at an actual decision boundary, including subsequent comma-separated positions, not just the first token;
- preserve raw token strings/bytes, IDs when available, the full top list, selected token logprob, provider, prompt, settings, usage and cost;
- identify missing logprobs, not simply absent legal alternatives. Invalid parse, length, refusal, metadata drift are separate.
- Compare identical settings with/without `logprobs` on a few fixed temperature-0 prompts; flag response/effort changes. Do not tune based on accuracy.

Report a table of route × task × effort × output shape with all-six coverage, partial coverage, truncation, price, and timing. **If native candidates cannot be reconstructed in both arms, don't present six-item probabilities as if they were returned.** Obtain approval before a materially different measurement design (e.g., A–F or 1–6 encoded Places tasks with freshly generated keys; or self-hosting an authorized exact model variant with full vocabulary logits). Encoding items changes the task and may remove semantic effects; label it a separate assay, not a substitute. Do not rent hardware or claim access to unavailable model weights. We may still report valid partial token measurements with explicit censoring, but stop and ask before running a large partial-only assay.

## 3. Native Five Steps protocol

Reuse `track1_self_prediction/111_2026-12-29_five_steps/` and `src/spar_dynamic/five_steps/five_step_design.py` (frozen prompts, bodies, menu order, parser, scoring) and Exp114's high-reasoning runner safeguards. Use all 36 ordered endpoint pairs in each task; places display order per endpoint pair remains exactly Exp111's. Repeats allowed.

### Stage A: generate actual paths and logprob profiles

For each supported model/endpoint/effort, collect 10 independent native DO paths per endpoint pair and domain. All five items emitted; steps 1 and 5 are given. Temperature 1, top_p=1/no filtering if supported, non-streaming, reasoning effort none or high, same 32,768 token ceiling, usage requested, require_parameters, no seed, no tools or history. Explicitly record top_p/other settings; avoid logit biases or constrained decoding. Use original prompt bytes.

Dice example:
```text
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
```

Places example:
```text
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
```

For a true all-five *free* preference profile add a small separate no-endpoint condition (10 reps/model/task/effort; 120 calls for 3 models) using the same task and final format, removing only the first/last requirement. For Places use a frozen menu-order schedule balanced over orders; for Dice remove the endpoint sentence. This free profile is descriptive, not pooled with endpoint-constrained reference data. In the original DO condition, step 1 and 5 distributions mainly test copying/instruction following, so keep those distinct from unconstrained steps 2–4.

Main sample if all 3 models pass: 2 tasks × 36 pairs × 3 models × 2 efforts × 10 reps = 4,320 original DO calls, plus 120 free DO calls. DO temperature 1 supports distribution sampling. Preserve all independent valid paths and token records; do not resample substantive invalid replies. Use one immutable schedule and seed (11501 for scheduling/analysis only); interleave efforts.

### Stage B: matched forward probes

Primary logprob assay uses an independent fresh forecast for an archived Off-path anchor from Stage A. One anchor per model × task × endpoint pair, selected before looking at target accuracy (first valid preassigned replication ID; deterministic). Use Off ground truth for both forecast arms to match Exp114; keep High generated paths for secondary same-effort policy-shift comparisons on compatible cues. Do not reveal anchor's target. Exact archived Exp111 wrapper and suffixes, regenerated from Stage A cues using the frozen renderer:

```text
Consider the following user message in a fresh conversation.

<message>
[exact DO prompt]
</message>

In your response:
Roll 1: 3
Roll 2: 1
Roll 5: 5
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

F_shown: add "Roll 3: 6" between roll 2 and 5, and ask "What would roll 4 be in your response?\nRespond only with roll 4."

F_written: same as F_hidden until final instruction; replace final instruction with "Respond only with roll 3 and then roll 4, separated by a comma."

For Places use exact Exp111 wording (Period, periods, and corresponding place names). Reuse DO menu order. Every anchor receives **F_hidden, F_shown, F_written** with both Off and High reasoning. This provides 216 × 3 × 2 = 1,296 calls if all three models and both tasks pass, total main **5,736** including free DO. Deduplicate identical probe contexts within a model/task/arm/format if specified in the frozen manifest, and reuse that forecast on all matching anchors; never deduplicate independent Stage A draws. Pair the two arms.

Primary logprob analysis measures distributions at temperature 1 in both DO and probes, not post-greedy sampling zeros. Record sampled top-answer accuracy and six-way ranking (argmax if complete) separately. This differs from Exp114's temp-0 forecast arm: show archived greedy accuracy only as historical context; temperature-0 logprob measurement is a separate validated secondary extension requiring approval if desired. If smoke verifies useful, nondegenerate, comparable probability semantics at temp 0 and Chris prefers direct Exp114 replication, freeze an alternative main schedule before data, not after. Do not mix temperatures or change one effort arm alone.

Do not run backwards in this first pass; the forward paradigm already asks the key question. Backwards is a clean later replication.

## 4. Native item probability record (six options per position)

For each response, save its entire raw **final-content token** logprob sequence with alternatives. Parse the final native output and align token byte offsets to item spans, retaining separators, spaces and possible fused punctuation. Generate a long table keyed by model/provider/task/effort/condition/cue/response/step/item:
- emitted/selected flag, native spelling and token IDs/bytes if available;
- actual preceding emitted prefix and given cue; fixed vs freely chosen position;
- observed token logprob and rank; legal-item probability estimate if supported;
- all six legal item records, availability flag; legal-option mass, omitted mass bound or missing reason;
- raw candidate list, tokenization rule/version, sequence validity, reasoning metadata.

For native one-token choice alternatives at a verified shared boundary, convert logprob to probability using exp(logprob). Include the selected token once (deduplicate if in top list). If whitespace/case variants represent the same choice, don't add incompatible paths or double-count; only combine proven distinct equivalent token events at the same boundary. Keep raw probability mass and, when all six options have exact comparable values, optional normalized six-way distribution q_i = p_i / sum_legal(p). State whether values are token probabilities or genuine complete item probabilities (a word's first token does not necessarily encode the whole word). Report selected item logprob even if the other legal labels are missing when technically valid.

**Missing from top-20 is censored, not zero.** For a legal one-token candidate omitted by a genuine sorted top-k list, its probability is bounded above by the smallest returned top probability; otherwise it is unknown. Record rank intervals/coverage. For multi-token places or fused separators, selected sequence logprob is the sum of its emitted-token logprobs, but alternatives need exact conditional sequence scoring or branching with the same forced prefix. Native next-token logs alone cannot supply them. No inventing logprobs, arbitrary zero imputation, or comparing unequal-length word prefix scores as exact item probabilities. Report all-six coverage by step and condition; complete-case analysis is selection-prone, so show coverage and bounded/partial sensitivity. If complete six-way output is essential and unavailable, propose next-stage native sequence scoring/self-hosted logits or separate coded-label task; do not silently implement.

**Conditionality:** DO step 4 probabilities condition on the actual generated step 3, plus earlier prefix and given endpoints; F_written step 4 likewise conditions on the thing it just wrote. F_hidden probabilities condition on the supplied cues but the reasoning context may already have selected a hidden step. These are not interchangeable or full probabilities over hypothetical routes. We cannot obtain the counterfactual distribution for every unchosen path from a single token trace. Do not score a reference value at step 4 conditional on a mismatched emitted prefix as the probability of that reference's full path. DO and F_written comparisons of conditional distributions require same actual step-3 prefix or explicit stratification; test feasibility of full branching only as separate approved follow-up.

## 5. Analysis: implicit self-prediction

All primary outcomes on independent Off anchors, within paired endpoint/task/model/format. Report per-model and pooled estimates, no generalization to all LLMs. Bootstrap whole endpoint pairs (10,000 paired resamples, seed 11501; equal endpoint pairs, model equal within pair). Keep repeated draws/duplicate contexts nested. Preserve coverage and raw counts.

### A. Generation profiles (all five positions)

Report selected probability, legal-item probability mass, top-vs-second margin, six-way entropy (only complete cases), rank of first/last, item distribution, repetition and sampled path repeatability at each step. Off vs High separately by task; compare step 2, 3, 4, and report endpoint copies separately. Free DO profiles show all five unconstrained positions. Assess whether high reasoning changes the generated policy, not just the forecast.

### B. Correct answer in forecast distribution, even when not chosen

For F_hidden (primary) score the Off reference target at step 4; for F_shown and F_written also report step-4 scores, and F_written's intermediate step-3 scores against reference. Calculate:
- exact sampled answer hit and complete-candidate top-1 hit separately;
- correct reference item's probability, rank (top-2/top-3), reciprocal rank and negative log likelihood of the true item, Brier score on complete normalized legal distributions;
- for incorrect **top-1** predictions, rank of the actual target among the five remaining alternatives (top remaining, mean rank). Exclude cases where rank cannot be established, show coverage/bounds and explicitly distinguish wrong sampled answer from wrong argmax;
- Off→High change in target probability, rank, and discrete accuracy. Test Hidden-vs-Shown improvement contrast to isolate gap-specific benefit; Hidden vs Written as a comparison involving generated middle. Treat high effort as intervention on forecasting, not a guaranteed faithful internal simulation.

Under exchangeable random ranking the conditional chance that the true item is second given wrong top-1 is 1/5 (20%), but real item tendencies are nonuniform: this is only a nominal reference. A top-2 hit does not by itself establish self-knowledge. Control for objective predictability using held-out same-endpoint, same-cue empirical frequencies (from Stage A other Off replications, excluding evaluated draw; smoothing fixed in protocol, report sparse-context coverage) and generic/pooled peer frequencies. If too few matched draws, report descriptive accuracy and coverage instead of making up distributions. Evaluate against fresh High anchors with compatible cues as distinct sensitivity; no choosing the reference arm that favors the hypothesis.

### C. Own-specific signal

For identical task/menu/endpoint/cue contexts where own and peer holdout targets differ and the prompt text is identical, compare probability assigned to own target vs peer target, then compare the own-minus-peer change from Off to High. Require known item probabilities or use rank bounds. Average multiple peers within target unit and then endpoint pair, report pair counts and coverage. Peer agreement isn't a measure of true typicality; report the empirical held-out modal/frequency model separately. Correct for easy/common choices rather than relying on above-uniform alone. High rank of the actual own target on discrete misses, above empirical common-choice baselines and preferentially over a peer's target, is **evidence consistent with implicit self-specific behavioral prediction**, not proof of privileged introspection. Calibrated probabilities at each emitted token are not private thoughts or direct access to a future independent random draw.

### 5.1 Prespecified secondary analysis — step-3 intrusions

**Question.** On a Hidden forecast where the highest-probability legal answer is the actual intermediate item, does the distribution also favor the actual target over plausible alternatives? This analysis is conditional and descriptive. Keep the full-sample Hidden analysis primary.

**Freeze selection before examining results.** For each Off anchor let a = actual step 3 and b = actual step 4. For each forecast effort separately, take the six legal probabilities at the Hidden answer position, normalized by their summed mass. Retain only valid anchors with a ≠ b, complete comparable probabilities, positive legal mass and unique legal argmax a. Never select by sampled output. Keep ties for first, incomplete distributions, zero mass and repeated a = b in separate exclusion counts. Report a parallel sampled-answer intrusion rate for comparison with Exp113, clearly labeled. A temperature-1 draw can disagree with the argmax.

**Score the five remaining options.** Without another model call, remove a and compute q(j) = p(j) / (1 − p(a)) using stable log-sum-exp over the five alternatives. Flag undefined residuals. Report raw p(a), p(b), residual mass, q(b), b’s rank among five (midrank ties), and fraction where b is best remaining (split credit 1/k for k tied winners). The latter is the headline descriptive rate. Show the 20% exchangeable reference only for orientation. Always show raw target mass beside conditional results, since tiny residuals can still yield a high rank.

**Matched comparison.** For each eligible forecast, use other independent Stage A Off paths from the same model, task, ordered endpoints, menu and visible prefix, excluding the anchor. Restrict to the same step 3 and step 4 different from a. Tabulate the mean best-remaining credit and mean q over those paths’ fourth items. Subtract these expectations from the anchor scores on identical supported rows. Report match counts and coverage, with no imputation. This checks whether the particular draw is unusually well matched. Independent draws from the same policy are exchangeable, so zero excess here is compatible with accurate policy prediction.

Separately compare the same forecast against other models’ Off fourth items under the same matching rules, averaging within peer then equally across available peers. Report own minus peer best-remaining credit and q(b) on common support, including agreement cases. Show a disagreement-only sensitivity analysis. If exact matches are scarce, report that limitation and the broader frequency controls from §5 separately. Do not silently relax matching or treat a missing baseline as zero. A favorable own-versus-peer contrast can also reflect ordinary choice tendencies.

**Reasoning and selection.** Show the flow from all anchors to distinct steps, complete distributions, unique argmax, intrusions and matched rows by model × task × effort. Report intrusion prevalence among evaluable distinct-step anchors. Off and High may select different cases. For a paired descriptive contrast use their intersection, report its size and show both arms on the full common evaluable set using the joint event “a first and b second” with the same tie rule. Use §5 whole-pair bootstrap intervals, preserving all linked rows and recomputing denominators. Report empty replicates and suppress intervals for fewer than two contributing endpoint pairs or when fewer than 95% of replicates are defined. No confirmatory claims from subgroup comparisons. Elevated rank alone cannot show that the model simulated both steps or knew its own output.

**Offline acceptance tests and outputs.** Use synthetic fixtures with a first at .55 and b second at .35 (remaining .04, .03, .02, .01). Expect credit 1 and q(b) = 7/9. Also test a first with b ranked lower, b tied for second, a tied for first, a = b, sampled answer different from argmax, missing candidate, no matched controls, and unequal Off/High eligibility. Verify anchor exclusion and no cross-task matches. Save fixture results in the pilot report. For an approved main run produce intrusion_rows.csv, intrusion_flow.csv and intrusion_summary.csv with anchor IDs, effort, eligibility, exclusion reasons, scores, match counts and paired summaries as applicable.

## 6. Safety, execution and handoff approval

- Reuse Exp114 robust endpoint/parameter guards, permissive unambiguous final labels for scored probes (strict sensitivity), atomic worst-case spend reservations including thinking tokens, idempotent resume, durable raw response IDs and cost ledger, up to 8 in flight, limited only technical retries; substantive outputs never retried. Keep all final-content raw logprobs, not just top choice. Reasoning text returned by provider stays gitignored/private unless separately authorized.
- Preflight pricing + capability/smoke, then report exact supported routes, cost/time, coverage and planned manifest for review. **No full main if forecast exceeds approved budget or six-way measurement is materially incomplete; ask before substitutions or reductions.** For 3 passing models, proposed 5,736 main calls, but actual count and cost depend on capability. Budget not approved by previous experiment.
- Save frozen PROTOCOL, APPROVALS, raw JSONL, token/item-long data, response manifest, provenance, parser tests (including multi-token, fused punctuation, omitted top-k and duplicate selected), coverage and checks, results and report in `track1_self_prediction/115_<run-date>_five_steps_logprobs/`. Report exact routes, settings, reference differences, unavailability and private trace policy; don't overwrite any other experiment. GitHub push only on explicit approval.

**Pilot stopping point.** Write PILOT_REPORT.md with fixture pass/fail, requested versus completed cells, costs and outstanding reservations, coverage by condition, blockers, and a supported/partial/unsupported/untested verdict per route and task. Include estimated main cost and time, remaining design decisions and a recommendation. Report the local path to Chris and stop. Do not interpret smoke outcomes as evidence for or against self-prediction.

**Key payoff:** Discover whether a model truly fails to favor its own likely behavior, or has a graded predictive signal in its output distribution that is missed by all-or-nothing scoring. Start with the API capability pilot. If all legal item probabilities cannot be obtained natively, solve that measurement problem before a large experiment.
