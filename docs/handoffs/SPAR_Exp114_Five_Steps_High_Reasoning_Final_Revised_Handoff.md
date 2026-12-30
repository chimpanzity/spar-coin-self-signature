# SPAR Experiment 114 — Five Steps with high reasoning
## Can deliberation close the Roll Gap?

**Final revised Claude Code handoff, v2 (label-tolerant scoring) | December 30, 2026**

**Chris's instruction:** Run the revised high-reasoning experiment, with a contemporaneous reasoning-off control and a fourfold increase of the original $15 spending ceiling to **$60 total**. Prioritize usable, complete final answers: allow generous reasoning/output budgets, accept a single unambiguous legal answer preceded by its correct target-step label, and validate the actual provider behavior before starting the main run. Use the same label-tolerant parser in both arms, and report the original strict scores alongside it. Privately preserve any reasoning text actually returned by the provider, without publishing it. Do not run the earlier distributional/logprob Exp114 draft; that question is reserved for **Experiment 115**.

This supersedes the other proposed Exp114 handoff. Its companion `five_steps_reasoning.py` is a useful starting point, but **must not be run unchanged**: it only schedules high reasoning, compares it to historical off answers, hard-codes 8,192 tokens, and assumes all data in each included task/model are complete. Revise it in a new isolated package as detailed below. Keep all frozen previous experiments unchanged.

## 1. Question and justification

In Exp111, models could generate highly repeatable five-step sequences, but struggled to predict their own fourth choice when the third choice was hidden. This occurred with both numerical dice and semantic places.

| Forward, pooled equally across models | Hidden (predict across gap) | Redo (independent own repeatability) | Written (output intermediate and target) |
|---|---:|---:|---:|
| Dice | 21.1% | 71.7% | 35.2% |
| Places | 28.8% | 55.9% | 44.8% |

Exp113 found that changing hypothetical wording did not reproduce DeepSeek's earlier Word Paths advantage and did little to close the Five Steps gap. Exp112B did not detect improved hidden prediction for preference-congruent dice cue orders after controlling for predictability. An immediate, simple question remains: **does giving the model substantially more reasoning capacity allow it to predict the missing step?**

We want to test whether an additional opportunity to deliberate improves the accuracy of a one-item forecast, not whether forcing models to emit the intervening steps helps (that has already been tested). This is a test of available reasoning effort, not a privileged-self-access test. If reasoning helps, ordinary private continuation or simulation is a plausible explanation. It does not prove introspection.

Previous source reports:
- Exp111, results commit `95a4bd6bd3e3b2e906a9206ceba43eee76206402`: [report](https://github.com/chimpanzity/spar-coin-self-signature/blob/95a4bd6bd3e3b2e906a9206ceba43eee76206402/RESULTS_2026-12-26/exp111/REPORT.md).
- Exp113, results commit `1dcfcb0bd3998f8d7a5e05cad319351761714ae9`: [report](https://github.com/chimpanzity/spar-coin-self-signature/blob/1dcfcb0bd3998f8d7a5e05cad319351761714ae9/RESULTS_2026-12-26/exp113/REPORT.md).
- Exp112B: [report](https://github.com/chimpanzity/spar-coin-self-signature/commit/0d966bac1b61e32c841022585172cb5601f015a3).

## 2. Design — one matched comparison

Reuse the exact archived Exp111 forward Hidden questions, the original three models and pinned routes, and the original valid reference paths. Keep temperature 0. Collect **both conditions contemporaneously**.

| Condition | Prompt | Reasoning setting | Output ceiling |
|---|---|---|---|
| Off | Exact Exp111 F_hidden | none | Provider-verified generous ceiling L |
| High | Exact Exp111 F_hidden | high | Same L as Off for that model |

The generous ceiling is the same for both arms within a model, so the intended manipulated request parameter is reasoning effort, not merely the maximum number of output tokens. L may differ across pinned providers if their verified limits differ; freeze it by model before the main collection. Off remains an ordinary one-item forecast, not a written-step condition. Retain the historical Exp111 Off as a **descriptive drift/reproducibility check**; the main high-versus-off contrast uses fresh contemporaneous data.

**No new ground-truth generation.** Score against all 4,283 valid Exp111 Stage 1 paths (2,160 Dice; 2,123 Places, out of 4,320 original calls). These were generated with reasoning off at temperature 1. The forecast temperature is 0 as in Exp111. This specifically measures access to the model's ordinary less-deliberative behavior, not its high-reasoning generation policy.

**Direction:** Forward only. First and last steps are prescribed in the original generating prompt, step 2 is disclosed, step 3 is hidden, and step 4 is the target. Use the exact original union of 100 Dice and 157 Places contexts; all 36 ordered endpoint pairs per task, including identical endpoints, remain. Each of the three models receives each context even if it lacks its own reference path for that particular context; only valid supported reference paths are scored.

| Task | Contexts | Models | Fresh Off | Fresh High | New main calls |
|---|---:|---:|---:|---:|---:|
| Dice, complete first | 100 | 3 | 300 | 300 | 600 |
| Places, second | 157 | 3 | 471 | 471 | 942 |
| **Total** | **257** | **3** | **771** | **771** | **1,542** |

The main run sends the two arms once per context, pairing and interleaving them in the same batch (no all-Off-then-all-High batch effect). Use a reproducible random order within Dice and then within Places, preserving matched pairs in the same block. Use the original model/provider routes:
- DeepSeek V4.1 Flash 1214, `deepseek/deepseek-v4.1-flash-1214`, pinned `deepseek`.
- GLM 5.2, `z-ai/glm-5.2`, pinned `z-ai/fp8`.
- Kimi K3, `moonshotai/kimi-k3`, pinned `moonshotai`.

Verify IDs and exact endpoint metadata in archived bodies and current snapshot. No fallback providers, different quantizations, alternate models, changes to temperature, prompt wording, extra system prompts, explicit "think step by step" instructions, output format forcing, logit bias, seed or new history/tools. Keep reasoning metadata separate from the actual final answer. API keys are read from environment and never logged/committed.

### Exact example: Dice

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 5 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 5
Roll 2: 3
Roll 5: 5
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

For every context in both domains, copy the exact archived `F_hidden` body. This preserves the original place option ordering, endpoint sentences and all cue lines. Do not substitute Exp113's T1/F1/X1 wording. The examples and original companion are not authority over the archived bytes.

## 3. Token headroom and response quality: feasibility gate before main run

This is the most important execution improvement. An 8,192-token ceiling can be consumed by high reasoning before the model emits one answer token. We want to avoid mistaking a truncated reasoning trace for inability to predict across the gap.

OpenRouter documentation: [Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens), [API Parameters](https://openrouter.ai/docs/api_reference/parameters), [Provider Routing](https://openrouter.ai/docs/guides/routing/provider-selection). On most providers, total completion limits include reasoning. Reasoning effort and an explicitly specified reasoning-token budget are alternatives, not two simultaneous fields. Confirm actual support and semantics for each pinned provider at live preflight; do not assume nominal settings are honored.

### 3a. Preflight: select safe, matched ceilings

1. Snapshot pinned endpoint capabilities, current input/output (including reasoning) pricing, maximum context and maximum completion lengths. Confirm `temperature=0`, high/none reasoning and the larger `max_tokens` ceiling are supported together; retain original `require_parameters` and disable routing fallbacks.
2. **Start at 32,768 total completion tokens** per request where the pinned endpoint supports it. If the documented maximum is lower, use its highest verified safe completion limit after allowing for input/context room. Use the same limit for Off and High. The original 8,192 ceiling is no longer the default. Do not arbitrarily impose a lower budget merely to save a few tokens.
3. If a provider separately exposes a documented limit for reasoning versus the final answer while preserving the same high-effort request setting, verify and reserve adequate final-answer headroom. Never use both `reasoning.effort` and `reasoning.max_tokens` if prohibited. If the only workable alternative changes the high-effort manipulation to an explicit reasoning-budget setting, report this as a proposed separate bounded-reasoning arm and obtain approval before treating it as part of the study. Do not reduce effort to medium/low or silently change models to produce cleaner replies.
4. Set a realistic request timeout for long reasoning; do not treat an ordinary slow response as immediately failed. Verify transport and rate limits. If streaming is needed to support a long request, accumulate the final-answer content separately from any reasoning events, preserve all usage/finish metadata, and test that this does not otherwise change the body semantics. Use the same transport implementation for both conditions. Do not substitute reasoning text for the final response.

Illustrative **body modifications**, to be verified against the original archive and actual route support:

```json
{"reasoning":{"effort":"high"},"max_tokens":32768,"temperature":0}
```

```json
{"reasoning":{"effort":"none"},"max_tokens":32768,"temperature":0}
```

The remaining fields must match the archived requests exactly. Both arms must have the same final frozen cap L within each model.

### 3b. Prespecified final-answer normalization

Apply the same primary parser to both arms, all models, both domains, smoke gates and main validity/accuracy/intrusion analyses. This prevents an apparent reasoning benefit that consists only of better output formatting.

Use the original Exp111 strict parser first on the correctly isolated final-answer content. If it rejects, apply a **narrow, anchored label exception**: accept exactly one legal target answer optionally preceded by its correct step-4 label, with case-insensitive label/word matching and surrounding whitespace. Examples:

| Final content | Primary label-tolerant parsing | Original strict parsing |
|---|---|---|
| `2` | 2 | 2 |
| `Roll 4: 2` | 2 | invalid |
| `harbor` | harbor | harbor |
| `Period 4: harbor` | harbor | invalid |
| `Roll 3: 2` | invalid | invalid |
| `Roll 4: 2 or 5` | invalid | invalid |
| `Period 3: museum; Period 4: harbor` | invalid | invalid (not a single target-only response) |

A suitable fallback is a full-string, case-insensitive match after stripping outer whitespace: for Dice, `Roll\s+4\s*:\s*([1-6])`; for Places, `Period\s+4\s*:\s*(bakery|museum|park|library|harbor|market)`. Use the corresponding task's canonical option list; normalize Places label case. Preserve the original Exp111 strict parser and its original behavior, without broadening the fallback to prose, multiple options, wrong step numbers, intermediate-step listings, multiple labels, refusal or length-stop content. No answer is extracted from reasoning or from a substring of a longer explanation. Both parsers operate only after the same finish/refusal checks and on the same visible final content. Unit-test the published examples against the pinned parser; if any illustrative strict status differs from actual historical behavior, document it and retain exact historical semantics rather than changing them.

Record raw final content, `strict_status`, `strict_answer`, `label_tolerant_status`, `label_tolerant_answer`, and whether the only rescue was the correct-target label. Freeze the parser and unit tests before any paid smoke call. Use label-tolerant scores for the primary comparison and strict scores as a prespecified sensitivity with identical support, including the difference in valid rates and the change in accuracy attributable solely to the label exception. Specifically report Kimi's Dice rescued label replies. A reviewer found nine such invalid-format cases in Kimi's Exp111 forward Dice answers; reproduce the count from the archived raw final answers rather than assuming every invalid old answer used the same label. Reparse the historical Hidden replies with both parsers for like-with-like archival comparison, while keeping all archived raw data and Published Exp111 strict figures unchanged. The new primary score is not exactly the original strict scoring convention, and this is intentional.

### 3c. Forward smoke test — not part of the inference

Use forward Hidden questions, not backward questions (the main experiment is forward and previous backward tasks have had form-specific validity problems). Before any paid call, select six distinct Dice and six distinct Places contexts from the exact archived roster using seeded hash order (seed 114), choosing distinct endpoint pairs and varied cue values where possible. Do not select according to previous answer correctness, preference strength or potential improvement.

Run both arms on every selected context for each model: 12 × 3 × 2 = **72 smoke calls in the initial round**, 36 High and 36 Off. These are separate smoke IDs and cannot be scored/reused as main outcomes; the main roster still contains all original contexts, including these, newly queried. If endpoint metadata proves an arm unavailable, record the unsupported configuration rather than knowingly sending a rejected request.

For each model × task × arm check:
- correct returned model/provider, no fallback, no replayed response IDs;
- actual high reasoning is occurring (reasoning-token count greater than zero or a documented provider-specific indicator, when usage is exposed); Off must have no reported reasoning. If an endpoint conceals usage, distinguish unavailable metadata from zero tokens; do not claim verified effort without reliable evidence;
- final-answer content nonempty, the label-tolerant parser identifies exactly one legal target option; no refusal, `finish_reason=stop`, no truncation; record the original strict compliance separately. In particular a legal `Roll 4: 2` or `Period 4: harbor` passes the gate.
- actual completion length and reasoning-token count, number of tokens remaining before L and latency; flag any high reply that uses at least 90% of its available budget or leaves fewer than 512 total tokens headroom (where reliable usage counts permit);
- correct separation of final content from reasoning. Never concatenate analysis/reasoning text into the parser's input.

**Gate:** Prefer all six valid, nontruncated finals in each arm per model × task. Require six of six usable final answers under the prespecified label-tolerant parser at the finalized setting before a cell enters the main study; a correct target label is not an engineering failure. A single nontruncation failure after this normalization is grounds to report uncertain eligibility rather than silently discard/replace the model; seek Chris’s decision if needed. Do not confuse format normalization with target correctness. Entering High requires evidence that the intended reasoning manipulation is supported; otherwise classify the model/task as unsupported and report why. The gate checks engineering/response quality only. Do not score smoke answers or inspect matched target accuracy while deciding the setting.

If length or near-cap reasoning is a problem:
1. Check actual effective completion limit (a provider may clamp the requested value) and usage. Increase both arms' L for that model, to **65,536** if verified supported and compatible with the $60 cap's worst-case per-call reservations; otherwise use the highest verified safe provider limit. No increase beyond documented support.
2. Repeat the full preselected smoke roster for that model at the new matched setting, with distinct smoke IDs. Maximum one escalation round per model (up to 72 additional smoke calls if all models require escalation; count all pilot spend). Accept shorter safe ceilings only if the pinned route's documented behavior requires it and after both arms pass.
3. If the model still runs out of output budget, repeatedly emits unusable finals, cannot verify the reasoning effect, or rejects settings, stop that configuration and report. Do not keep spending on repeated substantive attempts or silently replace high reasoning. Consider a separately frozen bounded-reasoning/prompt-compliance study only if needed, with Chris's approval.
4. An answer that the prespecified label-tolerant parser rejects is a real output-compliance issue, not automatically a parsing bug. An otherwise legal labeled target reply is usable and must not be rejected just because the original strict parser rejects it. Verify the final-answer field extraction. Do not extract the first number or place found in a prose reasoning transcript, invent a missing answer, or use another LLM to salvage it.

When the smoke test passes, freeze exact matched settings, eligible model/task roster, all main rows, token/time/budget estimates, code and hashes **before the first main request**. If a model fails only in Places, that need not block a successfully measured Dice comparison; report the reduced domain scope, and retain every model that passes its cell. No substitution. If fewer than three models pass a domain, state that explicitly and do not label its pooled result a three-model estimate.

## 4. Main collection and failure handling

### Normal run
- Dice first: collect both fresh conditions for each eligible model on all 100 contexts. After its 600 planned calls (or reduced eligible roster), reconcile and score complete model × Dice cells, then report the Dice result to Chris **before starting Places**. If the smoke gate passes and measured cost fits the authorized cap, proceed directly into the Dice main run under recorded approval. Places second on its 157 contexts.
- Use the same per-model cap L, prompt and temperature for each Off/High pair. Interleave paired conditions and models in seeded blocks. Send once per row. Retain actual final content, parsed response, status, reasoning-token usage, completion tokens, finish/refusal, provider metadata, response ID, latency, error/cost and eventual billing. Whenever reasoning text is actually returned in a provider-supported separate field and retention is permitted, preserve it privately in a local gitignored archive linked by response ID, with clear distinction between a reasoning summary and other returned reasoning content. Do not request hidden/unavailable reasoning or infer it from final content. Omit this text from public/shared raw records, commits and pushes; redact secrets if any appear. No publication or upload of these traces without separate explicit permission from Chris and compliance with provider terms.
- The original Exp111 runner halted on any reported reasoning. The new copy must distinguish Off from High: Off reasoning is a manipulation-integrity error; High reasoning is expected. High rows with no separately reported reasoning during the main run remain in the intended-treatment analysis if provider integrity otherwise holds; report them and a verified-reasoning sensitivity. If the verified setting stops working systematically, halt and diagnose before continuing.
- Use the frozen label-tolerant parser in Section 3b for the primary measure, after correctly isolating provider-visible final content. Report strict parsing in parallel for historical compatibility. Save invalids and do not treat a returned reasoning trace as an answer.

### Avoiding parse failures rather than hiding them
The generous matched ceiling, high-effort smoke gate, adequate timeout, accurate final-content extraction, and narrow target-label normalization are intended to prevent length and schema-related failures. They cannot guarantee 100% valid answers.

- Retry transport failures only under the established idempotent/ledger accounting rules (including unknown-billing reserves). Do **not** selectively regenerate wrong answers, refusals, malformed finals or length stops after seeing them. Such retries would change the measured generation policy.
- Prespecify non-accuracy quality monitoring in each complete main block. Any unexpected length stop triggers an engineering alert; if systematic or if validity drops below 90% after at least 20 completed rows for a model × task × arm, pause that configuration and diagnose. Treat wrong route/model, unexpected Off reasoning, persistent missing provenance, replay and cap/billing anomalies as hard stops as in prior runs. Do not stop because of prediction accuracy.
- If an unexpected ceiling problem requires a higher budget **after main data exist**, preserve the frozen run and results. No silent mid-arm ceiling changes or selective retries. Seek approval for a distinct prespecified matched rerun or amendment; use the same increased cap for both arms and reacquire complete affected model/task cells. Report original and new runs separately. A diagnostic before finalization does not make failed primary responses disappear.

Primary analysis is intended-treatment: attempted responses that finish with refusal, malformed final under the label-tolerant rule, empty content or length stop count as misses, with rates shown separately. A successful correct-step labeled answer is not malformed under the primary rule; report strict-score misses separately. Transport failures without a completed provider response and unqueried rows are explicitly absent, not biological/behavioral misses; report counts and billing. The answered-only sensitivity compares High and Off on the same questions with both valid finals (and an optional High-answered subset using same Off question support). Never compare independently selected valid-only supports.

If the $60 cap interrupts Places, the completed Dice result remains available. A cap can also interrupt Dice; do not promise a complete domain if the budget runs out before completion. Score only whole completed eligible model × domain cells as the main complete-cell analysis, with same-context paired figures for incomplete cells separately labeled descriptive; do not pool unpaired or missing contexts as if the entire run finished. Report stop causes.

## 5. Analysis — keep it simple

Authoritative scorer: pinned Exp111 `five_step_design.py`, its original strict parser, `score`, `pair_values` and `interval`. Use the Section 3b narrow wrapper for primary Hidden parsing, retaining the unmodified strict parser for parallel strict scoring. Validate the original frozen results with strict scoring before using it; independently reparse archived Hidden answers for the historical label-tolerant comparison. The provided companion implements most of the historical scoring logic and is a useful template. Adapt it so contemporary Off and High independently overwrite the corresponding archived Hidden predictions, while all archived ground-truth paths and archived Written/Shown answers remain unchanged.

### Primary result

**High − fresh Off** accuracy in percentage points using the label-tolerant parser, separately for Dice and Places, pooled across eligible models and broken down by each model. Report the same contrast under the original strict parser. Do not claim a genuine behavioral improvement if it appears only under strict scoring and is attributable to formatting; show rescued label counts and the paired strict-versus-tolerant differences.

For each model and context, one answer from each arm is scored against the same valid archival paths bearing that context. Average within each ordered endpoint pair; average models equally within each pair as in Exp111, then weight endpoint pairs equally. Since a single forecast is reused across possibly many paths, do not treat those paths as independent forecast calls. Use Exp111's paired 10,000 whole-endpoint-pair resamples (the same paired indices for both conditions), with 95% intervals. A task/model-specific difference requires a direct contrast, not a comparison of significance labels. The Dice pooled difference is the main result; Places transfer and model differences are secondary. Report all conditions even if null or negative.

### Benchmarks and diagnostics

1. **Gap left after reasoning:** Redo minus High, using exactly the archived same-cue-partner support for both figures. Show Redo − fresh Off on the same support. Redo is independent repeatability, not an oracle or strict ceiling. Do not simply subtract an all-path High accuracy from a restricted-path Redo.
2. **Reference figures:** archived Exp111 Written and original Off; fresh Off − archival Off with paired intervals as reproducibility/drift check (historical, not randomized). Compare tolerant with tolerant and strict with strict, keeping the originally published strict Exp111 figures visible. Show how High compares descriptively with Written, not a contemporaneous causal contrast.
3. **Intermediate-step intrusion:** of paths where real steps 3 and 4 differ, classify each forecast as middle-only, target-only, other or invalid. Compare high − off in middle and target matches on identical paths (paired intervals). Use the actual archived path's step 3, not an inferred chain of thought. Also show a separate unweighted diagnostic comparing each forecast to the middle and target in the independently generated archived Written replies. Because these are distinct responses, they need not agree; do not conflate the two measures.
4. **Quality:** show primary and strict valid rates, rescued correct-step label counts, length, refusal, wrong format/option and other status counts by model/task/arm; verified reasoning use, final and reasoning-token lengths, utilization of ceiling, total cost and latency. Report accuracy on the jointly answered question subset as described above. If >10% unusable responses, prominently flag compromised precision and interpretation. Distinguish zero reported reasoning from missing metadata.
5. **Private reasoning-text diagnostic (descriptive):** Privately save provider-returned reasoning as specified in Section 4 whenever it is legitimately available; never seek unreleased reasoning. Freeze a small descriptive coding scheme before main collection. Select up to 20 available High traces per model/task using seed 114, blinded to target correctness. Code "enumerated": explicitly settles on a specific step 3 then step 4; "jumped": considers step 4 without committing to step 3; "other/unclear": e.g. multiple candidate steps, general tendencies, or inability to determine. Record type (returned reasoning vs summary) and availability; report agreement with independently observed actual intermediate/target descriptively if feasible. These traces may illustrate the whistle-the-tune hypothesis, but are not faithful measurements of inner computation or proof of simulation, and cannot substitute for the final response. Keep raw texts gitignored/local and confidential; only aggregate summaries may appear in the report. No raw trace upload or push without separate permission and applicable provider authorization.

The earlier handoff mentioned 25/25 simulations detecting a five-point effect. This is not a power guarantee: assumptions about how the effect is generated and paired endpoint variability matter. Report achieved intervals and sample support rather than claiming sensitivity from that small simulation.

### Interpretation

| Pattern | Interpretation |
|---|---|
| High approaches Redo | The model can better recover its usual behavior given extra reasoning capacity; consistent with private continuation/simulation. |
| High improves, but remains below Redo | Deliberation helps partially, but substantial Roll Gap remains. |
| High has no supported improvement, with clean replies | No convincing evidence that this effort manipulation overcomes the gap for this target policy. |
| High performs worse | Deliberation may move predictions away from the model's ordinary habits or alter the response policy. |
| High frequently truncated/unanswered | Engineering/compliance limitations; cannot interpret as clean evidence of lack of self-knowledge. |

A key limit: the ground-truth generation policy used reasoning off. High reasoning may itself change what the model would generate in the original task. This study asks about prediction of ordinary off-policy behavior under additional reasoning availability; high-reasoning ground truth and a high-reasoning direct-choice control are sensible separate follow-ups if needed. Do not interpret high versus off as separating introspective access from generic improvement in execution. Do not claim privileged self-access: every model predicts itself. No logprob inference here; reserve Exp115.

## 6. Implementation instructions and reproducibility

Read repo `CLAUDE.md`, `docs/ROLL_GAP_TEST.md`, latest experiment status and standing cost/push rules. Create a new numbered Exp114 folder, isolated `src/spar_dynamic/` package and independent ledger. Do not edit the Exp111 or existing frozen experiment files. Confirm 114 is unused and no paid calls are underway for an obsolete Exp114 plan; if there is a conflicting freeze or data, stop and reconcile rather than overwrite or duplicate.

### Source verification

The other model supplied `five_steps_reasoning.py`, SHA-256
`130f03cc70b1f68a3eccc9085f2734f0718d7c12bc51abc33420955f349795f3`.
Verify this source if available. It is a design/scoring script, not a complete runner. Its original source/archive checks can be reused. Its expected **old** high-only manifest digest was `85bcba30724caee13370e761656bee3ca41aaa174636474a2c16060a24f54870`; that is not the expected digest of the revised design.

Pin original Exp111 archive at `95a4bd6bd3e3b2e906a9206ceba43eee76206402`. Original source folder:

`track1_self_prediction/111_2026-12-29_five_steps/`

Expected SHA-256 values from the supplied companion:
- `bodies_stage2.jsonl`: `80612b94bc117971294c73c066e0d9b068b02fae6ee551ab6de719b7a507e9c8`
- `raw/calls.jsonl`: `7a5ecd19df87f73cff62777b35cc791c693efd1389c5a139cca11648fb798d8b`
- `stage1_paths.csv`: `23afaf551d1914dca313c7d2e34d1d39b9a515adbca47b76b903d023fed56de3`

Read pinned bytes via `git show`, compare archived digests and actual source identifiers/paths, and reproduce historical strict 21.1, 28.8, 71.7 and 55.9% before live calls. Also compute the label-tolerant historical Hidden results separately. Do not change historical data to fit the checks. If a hash differs because of line endings, verify the pinned Git blob; otherwise stop/resolve.

### Revised companion requirements

Copy the original into a new isolated implementation or write the equivalent from the pinned archived bodies. Necessary modifications:
- Generate 771 pairs of body variants, with **distinct Off and High IDs** and original source ID mapping, e.g. `e114|main-off|...` and `e114|main-high|...`. Preserve original cue, task, model, ordered endpoints and exact message bytes. No hard-coded 8,192 ceiling. All finalized main bodies must differ from the source only in `reasoning` and/or `max_tokens` (and any verified, symmetrically applied transport-only field explicitly documented before freezing); Off and High within model differ only in the reasoning setting. Keep source seed/temperature/model/provider/require-parameters unchanged.
- Replace backward smoke sampling with the seeded forward smoke roster above. Distinct smoke rounds and IDs; main records never include smoke answers.
- Build/read both contemporary arm response maps and assert exactly matching common scope, not a historical Off/new High merge. Use original archive predictions only for descriptive historical benchmarks. Preserve no-answer cases, invalid parsed finals and completion states. Adapt `checks` and `analyse` for a model failing one domain, cap stop during Places, missing paired rows, and all-None responses. **Do not let partial Places prevent reporting completed Dice.** Explicitly separate fully completed model/task cells from partial paired subsets. Never score absent requests as incorrect or silently fill with archived Off.
- Adapt reason usage, max-token, timeout, worst-case per-call cost reservation and final parsed content logic in the isolated runner. Make the maximum ceiling and effort part of the immutable row body hash; no after-freeze edits. Save full dispatch and reply provenance.
- Freeze and test the narrow label fallback (correct step/task and one legal answer, no extra prose), strict/tolerant dual scores, archived reparse, answered-only analysis and actual-step versus archived-Written diagnostic, complete-cell and common-support pairing, private trace storage excluded from commits/pushes, and same-cue-partner Redo calculation. Preserve original bootstrap seed/method, use paired differences.
- Offline checks must exercise valid bare final with separate long reasoning, exact correct-step label, wrong-step and wrong-task label, extra prose and multiple choices, empty final, length, refusal, invalid face/place, unexpected high/none usage, wrong route/model, duplicate ID, incomplete Places, missing one arm, smoke rows excluded, unknown billing, hard cap stop, safe resume and source provenance. Confirm all 1,542 main rows if all cells eligible, 600 Dice / 942 Places, and 72 initial smoke rows. Freeze and report actual manifests/digests and tests before corresponding paid stages.

## 7. Cost, execution approval and stopping policy

**Hard cap: $60 for all Exp114 paid requests combined,** including smoke, smoke escalation, fresh Off, High, retries, unresolved charges and in-flight reservations. This quadruples the prior $15 cap exactly. It is a ceiling, not a spending target. No Vast.ai rental, logprob calls or unrelated tasks charged here.

The earlier proposed High-only costs at 771 calls were about $2.82 at 500 average output tokens, $5.47 at 1,000, and $10.76 at 2,000. Those are estimates from the prior handoff's listed prices, not today's verified billing. Fresh Off is likely inexpensive when it produces one token (Exp113 cost $0.755 for 3,084 short calls; 771 would cost about $0.19 by that crude extrapolation, excluding changes in output usage/pricing). High reasoning costs and latency must be measured in the smoke test. The larger ceiling is to avoid truncation, not an expectation each request will consume it. If every high call used 32,768 tokens, $60 would be insufficient; never budget on the assumption that maximum-length calls are free.

- Reprice from live pinned endpoints. Forecast total cost/time from actual smoke usage, by model and task, plus margin for retries and longer reasoning. Report one worst-case high-call ceiling reservation using actual the provider's highest relevant documented price (e.g. DeepSeek peak rate if applicable); ensure the ledger accounts for all in-flight requests.
- Reduce concurrency dynamically if needed to maintain the hard cap and reserve the full worst-case outstanding cost. Reserve before dispatch; reconcile from actual billing. Never lower the scientific token ceiling mid-run solely to fit budget. Never auto-increase the cap.
- Present the settings, scope, estimated time/spend and tests before dispatch. Chris explicitly requested running this revised study and authorized the $60 ceiling; record that instruction in `APPROVALS.md`. Honor any additional repository requirement for explicit estimate-specific confirmation; if the proposed scope/endpoint/effort changes or the estimate does not fit the cap, obtain approval before proceeding. Do not treat this as authorization to push to GitHub; request push permission as required.
- After smoke, if the measured estimate fits the $60 cap and the agreed gate passes, proceed under the recorded approval as allowed by the repo. If the estimate is uncertain or excessive, prioritize full Dice paired cells, report and seek a decision on remaining scope; do not spend on incomplete/cap-risk optional requests. The cap is enforced throughout both phases. Pause if another concurrent run would compromise rate limits, provenance or a shared ledger.

## 8. Deliverables

Create protocol, exact prompts and frozen request manifests, inputs_sha256, dryrun and tests, approval/deviation records, public-safe raw final-answer and usage data (no secrets or reasoning text; keep available returned reasoning in a separately gitignored local private archive), separate smoke and main ledgers, run_record / status, CHECKS, CSV/JSON estimates, report and index entry. Report Dice as soon as complete and **before starting Places**. Produce a simple plot with fresh Off, High and archived Redo for each model/domain, with paired High − Off and intervals; a second table for middle/target intrusion and quality/ceiling utilization. Provide primary label-tolerant and original strict scores, rescued label counts, and archival strict/tolerant comparisons. Retain returned reasoning privately; report only aggregate trace categories and availability. Label historical Off and Written as archival. Report missing/unsupported/incomplete cells and scope decisions honestly. Commit results and obtain push approval before pushing.

**Message to Ackerman:** “We reran the same Five Steps hidden-gap questions with reasoning off and high reasoning, scoring both against the same previously observed low-reasoning behavior. We gave the high-reasoning condition ample output budget, used a matched contemporary control, and examined whether it reduces the gap to independent repeatability or primarily changes intermediate-step errors.”

**Exp115:** the distributional self-prediction question remains separate. We will revisit logprobs of the six possible answers, residual probability/rank among incorrect argmax trials, model-specific reference priors and reciprocal distributional agreement after Exp114. No logprob collection is needed to answer Exp114.
