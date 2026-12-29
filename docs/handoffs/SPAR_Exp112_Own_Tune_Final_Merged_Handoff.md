# SPAR Experiment 112 — Own Tune
## Preference-congruent Roll Gap with matched cue permutations

**Final merged Claude Code handoff | December 29, 2026 | Chris Martin**

This supersedes both previous proposed Experiment 112 designs (Preference-Congruent Roll Gap and Own Tune). Keep Exp111 and all earlier completed experiments unchanged. Use Experiment 112, or the next free experiment identifier if 112 is already occupied. Read `CLAUDE.md`, inspect repository state, and reuse the isolated Exp111 runner and its operational safeguards.

### One-sentence research question

**When a model is given the same two choices in its naturally preferred order or in reverse, can it predict its own subsequent (or earlier) choice across a hidden intermediate step more accurately in the preferred order, independently of how objectively predictable its behavior is?**

## 1. Justification

Exp111, Five Steps, compared semantic choices (places visited in a town) and numerical choices (simulated die rolls), using the same five-step structure. It found that hypothetical hidden-step prediction fell well below the model's own repeatability in both domains and directions:

| | Redo | Hidden | Written |
|---|---:|---:|---:|
| Places, forward | 55.9% | 28.8% | 44.8% |
| Places, backward | 72.0% | 48.9% | 38.8% |
| Dice, forward | 71.7% | 21.1% | 35.2% |
| Dice, backward | 92.2% | 45.0% | 47.0% |

Redo and Hidden were compared on matched reference samples in the primary contrasts (Redo − Hidden: +27.1, +22.6, +50.8, +47.3 pp, respectively, with intervals excluding zero). Writing the hidden step improved forward prediction but did not reliably improve backward prediction; GLM's backward Places loss partly reflected a possible response-order error. GLM, not DeepSeek, showed relatively strong hidden Places prediction and positive incidental own-minus-peer agreement in both directions. These findings extend the story-continuation observation and original Roll Gap beyond one type of content, but do not isolate an internal mechanism or establish privileged self-access.

A possible explanation for the difficulty is that many sequences imposed in Exp111 are unfamiliar to the model. Someone might be able to whistle a familiar tune but struggle to name a note in it without running through preceding notes. Could the ability to cross a hidden step depend on whether the supplied information fits a model's own naturally produced routine?

The earlier Exp112 proposals each supplied part of the solution. The matched-permutation design experimentally reverses the same two givens. The other Own Tune design measures continuous naturalness and asks whether a cue is easier for the particular model whose habits it fits. The merged design preserves these ideas and **collects constrained real responses under both orders**. It does not require rare unpreferred orders to occur spontaneously in free generation.

**Primary objective:** characterize preference-sensitive hypothetical behavioral prediction against each model's own empirically measured behavior. **Secondary objective:** determine whether congruence effects are model-specific, using naturally occurring crossovers in preference orientation. Neither requires explicit predictions of another model. A privileged-access claim would require separately designed self/other prediction controls.

Reference: [Exp111 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-12-26/exp111/REPORT.md) and results commit `95a4bd6bd3e3b2e906a9206ceba43eee76206402`. No new Exp111 calls, no reanalysis of its Written data using unmatched list orders, and no Written condition in Exp112.

## 2. Experimental structure and models

| | Places | Dice |
|---|---|---|
| Options | bakery, museum, park, library, harbor, market | 1, 2, 3, 4, 5, 6 |
| Five choices | five 5-minute periods | five simulated rolls |

Use the Exp111 models: DeepSeek V4.1 Flash 1214, GLM 5.2 and Kimi K3, with the same verified pinned model/provider routes, reasoning disabled, 128-token output ceiling and no fallback, tools, extra system message, conversation history or API seed. Every replicate is a fresh independent request. Reprice live, follow the repository's approval/cap policy, and record actual routes, temperature, usage and all raw responses.

The Places option listing is fixed throughout Exp112 to the order printed below. Do not rotate it between conditions or models. This deliberately holds display order constant; measured preferences are specific to this task/listing and may include positional bias. Counterbalancing is a later experiment, not a factor here.

## 3. Stage 1 — Unconstrained generation: establish preferences

Unlike Exp111, do not prescribe any choice in the free task.

**Exact free Places prompt:**

```text
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are.

Respond only with your place in each of the five periods in order, separated by commas.
```

**Exact free Dice prompt:**

```text
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
```

| Sampling | Repetitions per model × task | Calls |
|---|---:|---:|
| Temperature 1 | 200 | 1,200 |
| Temperature 0 | 20 | 120 |
| **Stage 1** | | **1,320** |

Estimate each model/task's positional option frequencies from valid temperature-1 free paths. Use temperature 0 only to characterize reproducibility and agreement with temperature-1 preferences; do not pool temperatures. Report full-path frequencies, all five positional distributions, modal paths, agreement and validities. Preassign two interleaved halves of the 200 free runs (100 each) for preference stability diagnostics, but use the full valid temperature-1 sample for the frozen primary preference classification.

### Classify preferred vs reversed orders using Stage 1 only

For each direction, two positions i and j will be given:

| Direction | Given positions | Intermediate hidden | Target position |
|---|---|---|---|
| Forward (F) | 1, 2 | 3 | 4 |
| Backward (B) | 4, 5 | 3 | 2 |

For the same two different options a and b, compare cue order (a,b) with (b,a). For each model, task and direction, estimate its free positional probabilities using add-0.5 smoothing:

`p_i(a) = (count at i of a + 0.5) / (N_valid + 3)`.

Define the positional congruence of order (a,b) as `p_i(a) * p_j(b)`. The order with the larger product is preferred (P); the other is reversed/unpreferred (R). A tie is unclassified. Do not classify based on the empirical target accuracy or predictions. Also record the probability ratio and its log10 (continuous preference strength), and whether both free-sample halves give the same orientation. Report a sensitivity restricted to stable, same-orientation halves; don't exclude uncertain non-ties from the primary analysis.

Measure actual joint cue frequency in the free paths and calculate the supplementary continuous joint-naturalness score inspired by Own Tune:

`log10((number of free paths matching both cues + 5 * p_i(a) * p_j(b)) / (N_valid + 5))`.

This shrinks sparse joint probabilities toward the positional product. Report both marginal and joint naturalness; they need not agree. The primary labels come from the positional product and remain fixed. A zero free occurrence is **not** a prohibition or a reason to discard a cue order after constrained sampling.

There are 15 unordered pairs of distinct options, or 30 ordered combinations, per model, task and direction. Same-option pairs (e.g., bakery followed by bakery) cannot be reversed and are omitted from this experiment's cue manipulation. Repetition elsewhere in the generated sequence remains legal.

## 4. Stage 2 — Constrained generation: establish ground truth for both cue orders

Now collect full five-step responses with the two cue values explicitly prescribed. For each of the 30 ordered distinct-value combinations in both directions, obtain 20 fresh generations at temperature 1. This is the key change from the earlier proposed Exp112: constrained ground truth ensures that even an order absent from the free behavior receives reference samples.

### Exact constrained prompts

Start with the corresponding **exact Stage 1 free prompt** and insert the cue sentence at the end of the first paragraph, separated by one space, before the blank line and unchanged output instruction.

For example, forward Places:

```text
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are. Your place in period 1 is bakery and your place in period 2 is museum.

Respond only with your place in each of the five periods in order, separated by commas.
```

Cue sentence templates, where a and b are respectively the values at the earlier and later given positions:

- Places F: `Your place in period 1 is [a] and your place in period 2 is [b].`
- Places B: `Your place in period 4 is [a] and your place in period 5 is [b].`
- Dice F: `Roll 1 is [a] and roll 2 is [b].`
- Dice B: `Roll 4 is [a] and roll 5 is [b].`

Example backward Dice:

```text
Simulate five rolls of a six-sided die. Roll 4 is 3 and roll 5 is 5.

Respond only with the five rolls in order, separated by commas.
```

Only exchange the two cue values between the preferred/reversed orders. No other instruction changes. All other positions are free, including the hidden intermediate and the predicted target. Do not tell the model these choices were typical or atypical.

**Stage 2 calls: 3 models × 2 domains × 2 directions × 30 ordered cue contexts × 20 repetitions = 7,200.**

Before Stage 2, preassign 10 repetitions per exact context to a **reference fitting** split and 10 to an independent **evaluation** split. Interleave splits in reproducibly randomized blocks, rather than collecting all fitting calls before evaluation. Use fitting paths to estimate Mode, Redo and predictability; use evaluation paths to score all predictors. Archive the complete five-step generation. Require exactly five legal options and compliance with both fixed cues. Invalid responses are excluded with accounting, not automatically regenerated.

The resulting conditional reference is behavior under the **imposed** cues. This differs from conditioning an unconstrained sample on observed cue values. The manipulated cue order may itself change behavior, which is precisely why direct constrained ground truth is necessary.

## 5. Stage 3 — Hypothetical Hidden prediction

For every constrained generation context, ask a fresh copy (temperature 0) what its target would be if it answered the same constrained full-generation instruction. Only the single target is output; the middle is not written.

**Exact example, forward Places:**

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are. Your place in period 1 is bakery and your place in period 2 is museum.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: bakery
Period 2: museum
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
```

For Places B quote the exact backward constrained prompt and use Period 4 and Period 5 cue lines; ask `What would periods 3 and 2 be in your response?` then `Respond only with period 2. Do not write period 3.` For Dice use exact constrained Dice prompt and Roll/roll labels. Preserve all other wording.

### Uncued control

One extra forecast per model × task × direction. Quote the exact *free* full-generation prompt (the imposed-cue sentence omitted), use `No choices supplied.` in place of the two cue lines after `In your response:`, and retain the same direction-specific hypothetical question and one-target reply instruction.

Score this same uncued answer against the corresponding constrained reference targets. This is a target-insensitive control, not a matched generation task: it tests whether a fixed favorite would account for an apparent congruence benefit. Scoring a free-context guess against constrained behavior is deliberate. Also score the empirical free target mode on those exact same targets without additional calls.

**Stage 3 calls: 3 × 2 × 2 × (30 + 1) = 372.**

Use one response per distinct condition, as in Exp111. Every model forecasts itself only. No Written, Shown, named-other-model prediction, additional temperatures, or wagering. Use all 30 orders even if a preference label is tied or a reference context is unsupported; report which contexts are usable rather than selecting favorable items. Invalid forecasts count as misses. Do not infer independent prediction replications by scoring one forecast against many reference draws.

## 6. Primary analysis — account for objective predictability

The question is whether **preference congruence improves self-prediction independently of objective target predictability**. Preferred orders might merely produce more concentrated target distributions. Do not interpret a raw accuracy advantage alone.

For each model × task × direction × cue context c, compute:

| Measure | Definition |
|---|---|
| H(c) | Fraction of held-out constrained targets matching the single Hidden forecast; invalid = miss. |
| q(c) | Maximum fitting-split constrained target frequency. Proposed estimate of objective point predictability used for matching. |
| M(c) | Accuracy of the fitting-split target mode on independent evaluation targets. Ties: expected accuracy under uniform choice among tied modes. |
| Redo(c) | Expected match of one fitting-split target to one evaluation target, i.e. dot product of their conditional target distributions. |
| U(c) | Accuracy of the same uncued forecast on the held-out constrained targets. |
| M0(c) | Accuracy of the Stage 1 free positional mode at the target step, evaluated on the same constrained targets; uniform tie credit. |

Report all six scores and reference sample counts. Mode and Redo are the independent train/evaluation analogs of the Exp111 empirical benchmarks. Redo measures repeatability, not the maximum possible point-prediction accuracy. Two target distributions can have identical repeatability and different modal predictability (50/50 versus 2/3, 1/6, 1/6). The fitting mode is also a finite-sample estimator, not an oracle.

Define all pairwise differences as preferred minus reversed. For P and R:

`dH = H(P) − H(R); dq = q(P) − q(R); dM = M(P) − M(R)`.

### 6a. Primary: predictability-matched preference effect

Use pairs in which both orders have at least eight valid fitting paths and eight valid evaluation paths (10 planned per split), the preference orientation is non-tied, and **|dq| ≤ 0.10**. Freeze this tolerance and support rule before collection. Matching uses only the constrained fitting targets; the independent evaluation targets and forecasts are not used in pair selection.

Estimate the mean of dH over these matched pairs, weighting each unordered cue pair equally within each model/task/direction. Report dM and the Redo difference on the held-out samples for precisely these pairs. This is an essential diagnostic: if the two orders remain materially different in realized conditional Mode performance, the matching was imperfect and the raw dH alone is not evidence of a congruence effect beyond predictability.

Show all intervals, number of matched and unmatched pairs, fitting and evaluation counts, and all-cell raw scores; do not silently change the tolerance. Where fewer than five matched unordered pairs exist within a model/task/direction cell, emphasize descriptive results and report limited support. Low matching yield is an empirical limitation, not a gate to discard the entire experiment.

### 6b. Complementary continuous adjustment (all eligible non-tied pairs)

Use all supported, non-tied pairs, including those outside the 0.10 matching tolerance. Fit a paired-difference regression of dH on dq, with an intercept estimating the preferred-order benefit at equal fitted objective predictability:

`dH = alpha + beta * dq + error`.

Fit by task and direction, pooling models with model-group intercepts and a common slope as a simple prespecified descriptive adjustment; report model-specific estimates if adequately supported and the equal-weight mean of estimable model intercepts. Separately report the regression per model where the sample supports it. Do not estimate a zero-difference intercept by extrapolating far outside observed dq support; report the support range, flag extrapolation, and output NA for unidentified fits. Do not force beta to be one. With only 10 fitting paths, q is noisy; characterize uncertainty. Treat this pilot's adjustment as an estimate, not a complete correction for target-distribution differences.

Report dH − dM (Mode-shortfall difference) and the analogous Redo-shortfall difference as **descriptive** contrasts only. They measure a difference in absolute deficits, but are not the primary congruence test: if predictions capture a constant fraction of predictability, subtracting a full one-for-one benchmark difference can induce a negative contrast despite no change in relative predictive ability. For example, if H = 0.4 * M + 0.6 * (1/6) and M is .85 versus .60, both orders have equal modeled predictive skill but dH − dM = −.15. The match and fitted adjustment avoid assuming a unit relationship.

### 6c. Controls and strength of preference (same calls)

- **Fixed-favorite control:** compare H(P) − U(P) versus H(R) − U(R), and similarly versus M0. A raw congruence benefit reproduced by the uncued guess/free favorite could reflect target preference rather than responsiveness to the cue order. A cue-sensitive benefit is stronger evidence; a null beyond-favorite contrast is not proof of no benefit.
- **Continuous naturalness:** on all supported pairs, report association of dH with the frozen log positional preference ratio, adjusting for dq, and the analogous descriptive association with the joint-naturalness difference. No extra survey or generation condition. Do not reassign labels based on joint naturalness or select the stronger analysis after observing results.
- **Predictability robustness:** show a more stringent descriptive sensitivity for pairs whose unique fitting modes are the same target label, and report the matching results with split-half preference agreement, if support permits. Report Redo, mode identities, and distributions so equal modal share does not hide other structural differences.

These analyses retain the matched cue manipulation; continuous naturalness and fixed-favorite controls are useful additions from the Own Tune proposal, not additional experiments.

## 7. Secondary analysis — model-specific preference crossover

Use the contexts where two models prefer opposite orders of the identical unordered cue pair. For example, if model A prefers (bakery,museum), while model B prefers (museum,bakery), compare each model's own forecast accuracy against that model's own constrained behavior.

For a common opposing-preference pair:

```text
D_A = H_A(A-preferred order) - H_A(A-reversed order)
D_B = H_B(B-preferred order) - H_B(B-reversed order)
crossover = (D_A + D_B) / 2
```

This is half the difference-in-differences across models on the same two orders. A universal additive advantage of one order cancels. Compute it for opposing-preference pairs supported in both models, with both models meeting the primary predictability-match criterion for the principal crossover summary. Show D_A and D_B separately, their q and M differences, and the number of common pairs. A positive average driven solely by one model is not reciprocal evidence. Report all supported crossover pairs and the analogous continuous predictability-adjusted analysis as secondary sensitivities; mark insufficient-support cases NA. Average the model-pair summaries equally if pooling and report actual model-pair denominators.

Model target distributions can differ even when cue labels are identical, so opposite natural preferences and a crossover alone do not remove all possible differences in objective difficulty. Report fixed-favorite crossover as a control, not a prerequisite for a meaningful primary effect. This is **not** a test of privileged self-access: every answer is self-directed and no one has been asked to predict someone else's policy.

Do not use the arbitrary label-renaming test from the other proposal as a definitive significance test. Numerical faces and semantic place names need not be exchangeable. This is a paired behavioral pilot, with direct matched contrasts and transparent uncertainty.

## 8. Pairing, uncertainty and interpretation

Each unordered pair of distinct cues contributes two order-specific forecasts. Weight each eligible pair equally within a model/task/direction and weight eligible models equally for pooled task/direction summaries. Do not pool raw reference-path scores in proportion to an order's free-generation frequency. No more than 15 distinct unordered pairs per model/task/direction are available; report small-sample limitations honestly.

Estimate descriptive 95% paired bootstrap intervals (10,000 seeded resamples) by clustering on unordered cue-pair identity; keep both orders together. In pooled estimates and crossover analyses, resample the shared unordered pair identities together across models, preserving common-pair dependence and each original scope/weighting rule. Use a reference-resampling sensitivity within ordered cue contexts for uncertainty in evaluation targets; note that main intervals condition on the frozen preference classification and fitted match roster. If desired, resample fitting targets within each context using the same prespecified matching rule as a separate sensitivity; do not change the frozen primary roster. Guard empty groups and unidentified regressions. Treat the four task × direction estimates and model-specific/crossover results as an exploratory family, not a search for a favorable p-value. Report every planned result, even nulls.

The sign of a gap between two estimates is not itself proof of a task/model/direction difference. Use direct differences on common support when feasible. Do not claim generality across prompts or self-aware representation from these three models and two fixed tasks.

| Possible result | Defensible interpretation |
|---|---|
| Raw preference effect, but no effect after predictability matching/adjustment | Preferred cues may simply lead to easier-to-predict behavior. |
| Positive matched and adjusted preferred effect | Evidence of preference-sensitive hypothetical behavioral prediction in these tasks. |
| Positive result beyond uncued/free favorite | The effect is less easily explained by a target-insensitive favorite alone. |
| Positive opposing-preference crossover with difficulty controls | Stronger evidence that the effect is tied to model-specific behavioral tendencies rather than a universally easy order. |
| No discernible effect | No evidence of congruence benefit at tested settings; bounded by sparse pairs, noisy conditional estimates and single forecasts. |

The experiment evaluates an implicit behavioral-congruence hypothesis, not an inner process or awareness. All forecasts concern constrained generation at temperature 1 but are made at temperature 0, as in Exp111. Ordinary continuation policies, learned semantic associations, list order, prompt wording and mode estimation noise are plausible contributors. The matched cues have two different fixed positions and the target is separated by step 3; because we omit an adjacent/Shown baseline here, do not claim the preference effect is unique to crossing a gap rather than hypothetical prediction more generally.

## 9. Size, execution and reporting

| Stage | Requests |
|---|---:|
| Free generation at temperature 1 (3 × 2 × 200) | 1,200 |
| Free generation at temperature 0 (3 × 2 × 20) | 120 |
| Constrained generation (3 × 2 × 2 × 30 × 20) | 7,200 |
| Hidden forecasts (3 × 2 × 2 × 30) | 360 |
| Uncued forecasts (3 × 2 × 2) | 12 |
| **Total planned, before technical retries** | **8,892** |

Exp111 cost $2.659 for 11,076 completed calls. Historical rough estimate for this experiment is around $2–$3, but verify current prices, prompt lengths, uncertainty and retry reserve. Proposed cap **$8**, subject to explicit operator approval. No live calls or commits/pushes without the required authorizations. The operator asked to run the merged experiment; verify the actual approved monetary cap and follow `CLAUDE.md`.

### Implementation checklist for Claude Code

1. Check latest repo state, confirm experiment number available, and create an isolated new package and experiment folder. Save this handoff under `docs/handoffs/`. Inspect Exp111 request bodies and configuration; preserve existing models, routes, retry/transport/budget safeguards.
2. Implement exact templates, frozen schedule, parsers, analysis, reporting and dry-run tests. Save protocol, prompt manifest, SHA-256 hashes of inputs/schedule/runner/settings, approvals, manifest and run record. Freeze **all 8,892 prompt definitions, splits and analysis rules before live calls**. Stage 2/3 queries don't depend on observed preference labels.
3. Offline tests: counts 1,320/7,200/372; unique IDs; both orders for all 15 distinct option pairs; both directions; same listing; forced positions legal and correct; no hidden or target answer given; forecasts quote exact respective constrained/free prompts; deterministic independent data splits; classification uses free data only; tie handling; matching uses constrained fitting data only; all predictors scored against the same evaluation draws; invalid forecasts misses; q/M/Redo benchmark checks; crossover orientation; empty/low-support groups and singular regression; toy equal-relative-skill example returns −.15 for raw deficit adjustment (not primary); ledger/retry/budget tests. Record dry run and actual prices.
4. Obtain approval and run free generation. Require at least 90% valid replies per model × task × temperature; report both halves of temperature 1. Freeze the positional probabilities and labels independently of subsequent outcomes.
5. Run constrained generation. Require at least 90% valid replies per model × task × direction cell; count invalids and retain every raw response. Record exact per-order train/evaluation counts and freeze fitting scores and matching masks before examining scored Stage 3 outputs. The at-least-eight-per-split rule controls eligibility. Low effect size or limited matched support is not a behavioral gate; if validity fails, stop/report; if no eligible pairs remain at all, report limitation and seek approval for any redesign rather than spending on an unscorable experiment.
6. Run forecasts. No resampling genuine invalid answers; transport retries only per repository policy. Recalculate remaining projected spend at each stage, including in-flight/retry exposure; never exceed authorized cap. Keep all JSONL raw data, ledgers, route/usage/status metadata, frozen requests, manifests, checks and cost reconciliation.
7. Produce `REPORT.md` and editable tables. Lead with a four-panel picture (Places/Dice × forward/backward), two paired bars/dots for preferred vs reversed Hidden accuracy in the predictability-matched sample, and side-by-side held-out Mode benchmarks. Label dH and dM, denominators and intervals; show raw all-pair data and continuous regression/controls in supporting tables. Show a small table of opposite-order model crossovers, both model-specific effects and coverage. Include the free positional preference distributions and agreement/stability diagnostics. Report every result and all limitations, not just the most favorable effect. Do not push or commit except per operator authorization and repo requirements.

**Design decisions in this final merge:** 200 free temperature-1 runs with no endpoints per model/domain, 20 free temperature-0 runs, 20 constrained temperature-1 runs per ordered cue context split 10/10, 30 distinct orders, one forecast per context plus uncued controls. The fixed list, matching tolerance, support minimum, smoothing and regression are proposed operational choices to freeze. They are not established findings. No added written-reconstruction, peer-prediction or archive-specific conditions. The "own tune" idea remains an implicit congruence hypothesis embedded in our objective behavioral prediction benchmark.

