# SPAR Experiment 112A — Own Tune
## Dice-only continuation of the frozen Experiment 112

**Claude Code handoff | December 29, 2026**

### Decision and scope

Run Experiment 112A, the dice-only continuation of Experiment 112. Do **not** repeat Stage 1, repair the Places task, or change the dice prompts or scientific analysis. Complete the unrun dice arms of Stages 2 and 3 using the archived free-generation data.

This is a documented, scope-reducing protocol amendment after the original experiment's Stage 1 validity failure. It is not a new independent replication, and it is not a negative result from the original experiment. The primary question, dice conditions, reference splits, preference classification, matching rule and analysis are unchanged from the original pre-data freeze.

**Follow the repository's immutability rules:** leave the original Experiment 112 folder, files, manifests, tags and `src/spar_dynamic/own_tune/` package untouched. Create a separate numbered continuation folder, isolated package and results entry, labeled “Exp112A (Own Tune — Dice-only continuation)”. Use the experiment identifier **112A** in the folder, report, run metadata, tag and results index. If the runner requires numeric IDs, adapt its continuation bookkeeping to support 112A; do not claim or renumber Exp113. Cite the original freeze, source call IDs and this amendment. Do not represent the original Places+Dice protocol as completed.

## 1. Motivation and source records

The original Roll Gap Test showed that models can produce highly repeatable dice sequences yet often struggle to predict their own output across a hidden intermediate roll. Exp111 extended the same structure to five choices in both directions. For Dice, the archived Redo minus Hidden advantage was +50.8 percentage points forward and +47.3 points backward.

Exp112 asks whether a model predicts across the gap better when the two supplied rolls follow its own naturally preferred order rather than the reverse, **at comparable objective target predictability**. Swapping the order of the same two values holds cue identity constant. Constrained real generation under both orders supplies valid behavioral reference distributions even if an unpreferred order never occurred spontaneously.

The original Exp112 stopped as specified at its Stage 1 validity gate:

- Freeze: `43507878ea2a32c8e5a4a1be7e21f820986091c9`.
- Stage 1 stop/results commit: `07992a9ea3519f5623d171a8b77dac3563bf4946`.
- Source folder: `track1_self_prediction/112_2026-12-29_own_tune/`.
- [Original protocol](https://github.com/chimpanzity/spar-coin-self-signature/blob/07992a9ea3519f5623d171a8b77dac3563bf4946/track1_self_prediction/112_2026-12-29_own_tune/PROTOCOL.md).
- [Original stop report](https://github.com/chimpanzity/spar-coin-self-signature/blob/07992a9ea3519f5623d171a8b77dac3563bf4946/RESULTS_2026-12-26/exp112/REPORT.md).
- Original code: `src/spar_dynamic/own_tune/{design,runner,analysis,checks,__main__}.py`.
- Original planned manifest: 8,892 rows; original Stage 1: 1,320 of 1,320 complete; $0.256925 total billed. No Stage 2 or 3 calls and no frozen labels.

### Why continue only Dice?

| Stage 1 task | Model | T=1 valid | T=0 valid |
|---|---|---:|---:|
| Places | DeepSeek | 127/200 | 9/20 |
| Places | GLM | 121/200 | 0/20 |
| Places | Kimi | 200/200 | 20/20 |
| Dice | DeepSeek | 200/200 | 20/20 |
| Dice | GLM | 200/200 | 20/20 |
| Dice | Kimi | 200/200 | 20/20 |

The original gate required at least 90% valid replies in every model × task × temperature cell. Places failed because DeepSeek often treated the free-choice task as underdetermined, GLM frequently printed all six menu items, and even valid Kimi replies copied the first five menu items 94% of the time at T=1. Dice passed in every cell.

The dice free sequences already establish meaningful individuality:

| Model | T=1 modal full sequence | T=1 modal share | T=0 modal full sequence | T=0 modal share |
|---|---|---:|---|---:|
| DeepSeek | 4,2,6,1,5 | 54.0% | 4,2,6,1,5 | 100% |
| GLM | 3,5,1,6,2 | 48.5% | 3,5,1,6,2 | 100% |
| Kimi | 4,2,6,1,5 | 21.0% | 3,6,1,4,2 | 30.0% |

These descriptive results motivate continuation; they do not classify individual cue-pair orientations by hand, and they do not establish a congruence effect. DeepSeek and Kimi share one modal path, but their distributions differ. All three models remain included.

## 2. Frozen design and request counts

| Stage | Design | Historical dice calls reused | New paid calls |
|---|---|---:|---:|
| 1 | Free five-roll generation, 200 at T=1 + 20 at T=0 per model | 660 | 0 |
| 2 | 3 models × 2 directions × 30 ordered distinct cue contexts × 20 constrained generations at T=1 | 0 | 3,600 |
| 3 | 3 models × 2 directions × (30 hidden forecasts + 1 uncued control) at T=0 | 0 | 186 |
| **Total** | **Dice-only dataset: 4,446 calls** | **660** | **3,786** |

Preserve the frozen 10 fitting / 10 evaluation assignments per Stage 2 context (180 contexts, 360 context/split cells). Preserve Stage 1 temperature-1 odd/even halves, all 15 unordered distinct-face pairs in each direction, both orders, and every frozen dice Stage 3 row, including the six uncued controls. Do not select pairs based on observed preferences or predictability for data collection. Same-face cue pairs are not part of the original manipulation; repeats in other roll positions remain permissible.

| Direction | Given rolls | Hidden intermediate | Predicted roll |
|---|---|---|---|
| Forward (F) | 1, 2 | 3 | 4 |
| Backward (B) | 4, 5 | 3 | 2 |

Models/routes (verify against original request bodies and current endpoint metadata):
- DeepSeek V4.1 Flash 1214, `deepseek/deepseek-v4.1-flash-1214`, pinned `deepseek`.
- GLM 5.2, `z-ai/glm-5.2`, pinned `z-ai/fp8`.
- Kimi K3, `moonshotai/kimi-k3`, pinned `moonshotai`.

All requests exactly as originally frozen: fresh user-only message, no system message, example, tools, history or seed; reasoning effort none; maximum 128 output tokens; require parameters; no fallback. Do not add logprobs or Exp113 wording conditions to this run.

## 3. Implementation: reuse the archived Stage 1 reference

1. Read `CLAUDE.md`, `docs/ROLL_GAP_TEST.md`, the original protocol, approvals, frozen prompts, manifest, source code, stop report and raw records. Inspect current repository status before acting, including whether any later authorized continuation is already running. If Stage 2/3 data exist, reconcile instead of sending duplicate requests.
2. Pin the source freeze and stop commit. Verify SHA-256 digests, original manifest IDs and exact archived request bodies. Inspect the actual raw/ledger layout; do not reconstruct source records from the report or aggregate frequencies.
3. Build a filtered dice-only manifest from **all** original dice rows in each stage. Preserve original row IDs (or store an explicit immutable one-to-one source-ID mapping), prompt text, complete API bodies, original order/block assignments, replicate numbers, fitting/evaluation splits and source-row hashes. Preserve the relative dispatch order of retained rows. A continuation namespace may change local bookkeeping, but not the transmitted body or frozen split.
4. Import the exact 660 Stage 1 dice records read-only into the analysis input or a provenance-preserving snapshot. Verify source response IDs, unique call IDs, route, matching body digest, temperature, parsed legal five-roll paths and ledger reconciliation. Separate archival/reference charges from new charges; do not count historical calls as newly billed or mark them as newly transmitted. Verify 200 T=1 and 20 T=0 valid records per model.
5. Copy/adapt the original implementation into an isolated package with a new output path/ledger. Do not edit the frozen code or hard-code an exception in the old gate. Adapt task iteration, counts, gate, import, checks, figures and indexing to a single domain. Keep all scientific formulas and settings identical to the frozen original. Retain original stage and call identity in exports. Make a dry-run prove no Places job and no Stage 1 job can be dispatched.
6. Freeze the amended protocol, source hashes, filtered manifest, code, tests and analysis before new calls. All six dice Stage 1 cells must pass the original 90% threshold; otherwise stop. Generate and commit `labels.json` from the archived T=1 paths before any Stage 2 call.

### Stage 1 labels (unchanged; no paid calls)

For each model and direction, let i,j be the two supplied positions, and use the 200 valid T=1 free rolls. Estimate marginal positional preferences with add-0.5 smoothing:

`p_i(a) = (count_i(a) + 0.5) / (N_valid + 3)`.

For a distinct unordered pair {a,b}, compare `p_i(a) * p_j(b)` to `p_i(b) * p_j(a)`. The higher-product cue order is preferred P; the other is reversed R. Exact ties are unclassified, not broken arbitrarily. Retain log10 product ratio, both preassigned split-half orientations and their agreement. Also calculate the frozen supplementary joint-naturalness score:

`log10((joint_count + 5*p_i(a)*p_j(b))/(N_valid + 5))`.

Report all preference orientations, smoothing, free marginal distributions and full-path frequencies. Temperature 0 is a descriptive reproducibility check only, not pooled with T=1. Label every pair from Stage 1 alone before Stage 2; do not alter labels after inspecting constrained data. Zero natural appearances of an order are not exclusion criteria.

## 4. Stage 2 — Real constrained behavior

Use the original frozen Dice prompts and request bodies; these examples are included to remove ambiguity, not to regenerate the schedule.

Free prompt (already archived):

```text
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
```

Forward constrained example for cues 1,2:

```text
Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2.

Respond only with the five rolls in order, separated by commas.
```

Backward constrained example for cues 1,2:

```text
Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2.

Respond only with the five rolls in order, separated by commas.
```

Collect 20 generations in each of the 180 model × direction × ordered cue contexts at T=1. Only the two frozen cues are constrained; the other steps are generated freely. Check exactly five legal dice faces and compliance with both given rolls. Exclude invalids with accounting, never regenerate them to reach a validity threshold. Apply the original Stage 2 gate of at least 90% valid per model × dice × direction; stop/report if it fails.

From original fitting/evaluation split assignments, determine per-context fitting mode(s), fitted maximum target frequency q, and valid counts. Freeze `roster.json` before Stage 3. Supported pair: non-tied Stage 1 orientation, both orders have **at least 8 valid fitting and 8 valid evaluation paths each**. Matched pair: supported and **|q(P) − q(R)| ≤ 0.10**. Use fitting outcomes and evaluation validity counts only, never evaluation target identities or future forecasts, to determine roster membership. If no supported pair exists anywhere, stop/report as in the original protocol. If matching is sparse, continue only as allowed by the original gate; low matched yield is a limitation, not grounds for lowering the tolerance or changing labels.

## 5. Stage 3 — Hidden hypothetical prediction and uncued control

Run all 186 frozen Dice Stage 3 rows at T=0, even if a given context does not qualify for the primary matched analysis. One forecast per context. No Written, Shown, named-other-model, or adjacent-prediction conditions.

Forward example:

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 1
Roll 2: 2
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

Backward example:

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 4: 1
Roll 5: 2
What would rolls 3 and 2 be in your response?
Respond only with roll 2. Do not write roll 3.
```

Uncued control: quote the exact free prompt and replace the two cue lines with `No choices supplied.`; keep the direction-specific question and output instruction identical. Score the same uncued forecast against every associated constrained context's held-out targets. Invalid forecasts are misses according to the original parser. Do not requery incorrect or invalid substantive replies. Standard documented transport retry rules remain in force.

## 6. Preserved analysis

Use the frozen `analysis.py` logic as the authoritative implementation. Adapt only the domain scope and provenance bookkeeping. Scores are computed against each context's independently held-out Stage 2 evaluation paths:

- **H:** accuracy of the single Hidden forecast.
- **q:** fitting-split maximum target frequency; matching variable.
- **M:** fitting-derived mode accuracy on evaluation targets (uniform credit for tied modes).
- **Redo:** dot product of fitting and evaluation target frequency vectors; empirical repeatability.
- **U:** uncued forecast accuracy on the same evaluation targets.
- **M0:** archived free positional mode accuracy on the same targets (uniform tie credit).

### Primary: preference effect at matched objective predictability

For each non-tied, supported pair compute dH = H(P) − H(R), dq = q(P) − q(R), and the analogous preferred-minus-reversed differences for M, Redo, U, M0. Report dH on the **frozen matched roster**. Weight unordered cue pairs equally within each model/direction; pool models with equal weight among estimable models. Forward and backward are separate estimates. Show dM, dRedo, dq, number of pairs and valid sample counts on precisely the same matched roster.

Matched-pair objective predictability is estimated with only ten fitting samples. Unequal held-out Mode performance or Redo despite approximate q matching is a warning, not an effect of self-knowledge. Mark model/direction cells with fewer than five matched pairs as limited support. Do not loosen matching or discard an inconvenient model/direction post hoc.

### Complementary analysis

Run the original all-supported-pair regression `dH = alpha_model + beta*dq + error`, by direction, with model intercepts, common slope and equal-weight mean of estimable intercepts. Report each model's fit where n≥5 and dq varies; note extrapolation and NA if unidentified. Do not set beta=1.

- Absolute shortfalls (dH−dM, dH−dRedo) are **descriptive only**, not the primary effect: full subtraction can overcorrect if the relationship between raw prediction and objective predictability is not unit slope.
- Fixed-favorite controls: dH−dU and dH−dM0. If the same benefit appears with a cue-insensitive favorite, it does not establish sensitivity to the model's preferred cue order.
- Report continuous log positional preference strength and separately joint-naturalness differences, adjusting for dq as originally specified.
- Original sensitivity sets: matched stable split-half orientations, same unique fitting mode across the two orders, and evaluation-target resampling on fixed roster.
- Report all-context scores and support, including ties, invalids and unmatched pairs.

### Secondary: model-specific crossover

For identical unordered face pairs for which two models have opposite naturally preferred orders, compute each model's own preferred-minus-reversed prediction benefit D_A and D_B. Crossover = (D_A + D_B)/2, a half difference-in-differences. The primary crossover subset requires supported matching in both models; also report all-supported, fixed-favorite and adjusted sensitivities from the original plan. Show both components, q and M differences, model-pair denominators, and equal model-pair pooling. A result driven entirely by one model is not reciprocal evidence. Same- or opposite-order orientation may vary by direction; do not select only favorable model pairs.

### Uncertainty and interpretation

Use the original 10,000 seeded (112) unordered cue-pair bootstrap resamples, preserving both orders and common identities across models, and original 2,000 within-context evaluation-target sensitivity resamples. Use equal pair/model weighting, not reference-path frequency weighting across contexts. Intervals are descriptive conditional on labels and matched roster; with 15 possible unordered pairs per cell, disclose support and uncertainty. No inference from one forecast scored against 10 targets as if it were 10 independent forecasts.

A positive matched effect beyond fixed-favorite controls, especially with a model-specific crossover and comparable realized benchmarks, supports **preference-sensitive hypothetical prediction**. It does not prove introspection, privileged self-access, an internal simulation mechanism, or a gap-specific effect (no adjacent baseline). A null is informative only at the achieved support and precision. This experiment cannot support a dice-versus-places comparison; Exp111 remains the source for cross-domain comparisons.

## 7. Execution safety, approval, and reporting

- **New calls:** 3,786. Original pre-run estimated Stage 2/3 full-task cost $1.48 + $0.09; half that is ~$0.79; plan around **$1** new spend, subject to live repricing. Estimated elapsed time roughly 20–30 minutes at similar throughput (not a guarantee). Proposed incremental hard cap **$3**, inclusive of retries, pending and in-flight reservations. The original $16 cap covered Exp112 as originally approved; do not assume it is a separate additive allowance. Show archived total and new incremental cost separately, and stay within the original cumulative $16 as well. Get explicit new-scope/cap approval per `CLAUDE.md` before sending paid requests; do not regard this handoff as a statement that an amount or push has already been authorized. Obtain push approval as required.
- Freeze and test all source mapping, stage and scope restrictions, exact body comparison, no target/hidden-step leakage, parser, route, replay, spend limits, stage gates and resume/idempotence. Test the full filtered schedule with synthetic calls; no live requests during checks/dryrun. Adapt the original integrity checks so historic Stage 1 is complete by import, 3,600/186 are new stages, 360 context/split cells have 10 planned each, and original-source provenance and unique provider response IDs are verified. Do not weaken scientific gates or computational checks merely to pass them.
- Commit freeze, labels and subsequently roster before the appropriate paid stages. Respect all original runner stop rules for cost, billing, transport, provenance, wrong route, reasoning and parser quality. Record divergence if original endpoints unavailable, do not substitute a model/provider. Stop if another experiment would conflict for shared quota/ledger. Exp113 is independent and uses Exp111 references; coordinate scheduling rather than modifying either plan.
- Preserve original stopped Exp112 report and raw Places/dice records untouched. The continuation report must explicitly state that the original two-domain gate failed (post-Stage-1 decision to restrict scope); that the source dice task passed; that labels derive entirely from archived dice T=1 calls; and that all constrained/forecast rows were frozen before original Stage 1. This is a scope-selected continuation, not new pre-registered evidence about both domains.
- Produce `REPORT.md`, `README.md`, `CHECKS.md`, protocol, exact prompts, hashes, call counts and raw request/response files, separate ledger, run record, approval/deviation record, original source IDs, labels, roster and analysis CSV/JSON. Figure: preferred versus reversed Hidden accuracy with matched Mode/Redo and uncued controls, split forward/backward and model; report dH with intervals, pair counts, key crossover components, model-specific nulls and any unresolved issue. Report all planned results, not just supportive effects.
- Add continuation entry to the track and results index (do not overwrite original Exp112 entry); commit results and request push permission if not already explicitly granted for this amended scope.

### For Chris/Ackerman

“We established each model's natural five-roll preferences, then imposed the same two dice values either in its preferred order or reversed. We independently sampled what the model actually did under those givens and asked it to predict across the missing roll. We compared preferred and reversed orders at similar empirical predictability, separately forward and backward.”

The dice-only continuation answers this question without repeating the failed Places manipulation. If we want to revisit semantic preference later, first run a separately frozen small validity and display-order pilot; it is outside this handoff.
