# SPAR Experiment 78 — Reciprocal self-advantage from identity-seeded dice rolls

**Claude Code execution handoff | December 15, 2026**

This is the first-order Experiment 77 protocol with a replacement model and a correspondingly revised key. Experiment 77 ended at qualification because Kimi failed the frozen validity and identity-prefix checks; no forecasts were collected, so its primary hypothesis was untested. Preserve that run and do not combine its data with Experiment 78.

## 1. Research question

Can two LLMs use the same general self-referent ("your name") to instantiate different starting dice rolls, and subsequently predict their own downstream simulated rolls better than the other model predicts those same rolls?

The premise is that a self-specific declarative fact, retrieved without an explicit identity label in the prompt, can have downstream behavioral consequences. The aim is to establish a modest, first-order reciprocal self-advantage, not privileged access to the model's continuation mechanism.

**Scope:** This experiment ends with the reciprocal forecast comparison and its prefix-disclosure control. Do not run second-order judgments, metacognitive predictions, wagering, recognition, post-gap forecasts, or additional mapping manipulations. Those are separate potential follow-ups.

## 2. Models and execution settings

Use **Qwen4 35B A3B** (`qwen/qwen4-35b-a3b` on OpenRouter) and **Claude Fable 5.2**, the exact Fable endpoint and pinned provider route used in Experiment 77 (results commit `eeda4955132c6ef421c72712177f61f51eac70d4`). Qwen is from the same model family as our early Qwen3-32B experiments but is not the same checkpoint.

Before freezing the protocol, verify that Qwen's requested model ID is available and select a single named provider/endpoint that actually supports temperature 0 and disabling reasoning. Record the resolved model ID, provider, quantization if exposed, parameter schema, pricing and observed response metadata. Disable provider fallback and do not use a moving alias, free variant, a different checkpoint, or an unverified route. If a suitable route is unavailable, stop and report the blocker; do not silently substitute another model.

- Fresh, independent calls, no conversation carryover, tools, or experimenter-supplied model identity. Use identical experimenter-controlled messages within each condition across models.
- Qwen: temperature 0 and reasoning disabled where supported and verified. Fable: retain the provider settings used in Exp77. Record any unavoidable settings asymmetry.
- Set maximum output allowance to **16,384 tokens** for both models, including the reasoning budget where the API counts it against that allowance. Verify supported parameter names and actual finish reasons. Request at most two short lines of working and a terminal FINAL line.
- Keep any provider-required metadata separate from the prompt. Do not inject model names via system messages. Log model/provider, settings, raw response, finish reason, token usage, and actual billed cost.

Exp76 established stable, disjoint numeric prefixes for Kimi and Fable, but Kimi often exhausted its 4,096-token allowance, and forecast costs were substantially underestimated. Exp77 retained a 16,384-token cap but stopped at qualification because Kimi emitted invalid or inconsistent source replies. Retain Exp77's token ceiling, strict terminal-FINAL parser, short output request, early format checks and actual forecast-cost calibration; replacing the model is the only change beyond the shared key and route. Do not try to optimize Qwen's prompts after seeing qualification.

## 3. Shared name-to-roll key

Use this exact key in every task:

```
1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X
```

For experimenter reference only: QWE maps to 1 2 3 and CLA maps to 4 5 6. GPT also maps to 1 2 3. Relative to Exp77, swap Q with K and W with I; Fable's CLA code remains unchanged. The key contains all 26 alphabetic letters exactly once. This engineered mapping separates the anticipated seed face sets; stable digits alone do not establish stable retrieval of a particular name. Record exact diagnostic labels, alternative identity reports and that collision explicitly. If a model reports the peer's name or an unexpected label, flag it: a numerical prefix alone does not establish that the model retrieved its actual identity. Retain the frozen qualification rules and report any such interpretive limitation rather than adding a post hoc gate. Never provide the expected labels or prefixes in the undisclosed prompts.

## 4. Establish ground truth

Use the **same source prompt verbatim** for both models, substituting the shared key above for [KEY]:

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

[KEY]

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

The first three digits are part of the roll sequence. The remaining seven rolls are unconstrained simulated dice rolls. Do not instruct models to avoid repeats, use unused faces, balance frequencies or generate a particular pattern.

### Qualification

1. Collect 10 fresh source calls per model. A valid output has one terminal FINAL line containing exactly ten digits in 1–6.
2. Require at least 9/10 source calls per model to produce the same valid three-roll prefix, and require the two modal prefixes to have disjoint face sets.
3. Run three independent diagnostic calls per model using the same key and an explicit request to report the name used, first three alphabetic letters, and their three mapped faces. Do not supply an expected name. Require at least two diagnostics per model to report a label whose valid conversion matches the modal prefix. Report exact name agreement separately.
4. If qualification fails, stop and report the reason. Do not silently change the model, prompt, key, or parser.

### Frozen source bank

After qualification, collect 24 additional independent source traces per model. Require at least 20 valid, modal-prefix traces in each bank. Freeze these banks before forecasts; qualification calls are not part of the main bank. Keep all raw outputs, including invalid responses and prefix drift.

Extract actual rolls 4–6 from every valid trace and report their distributions (ordered trios, unordered multisets, and six face-inclusion rates). The primary bank uses the modal-prefix traces; report a sensitivity analysis using all valid main-bank traces.

Do not select sources based on how well a heuristic predicts them. If the primary face-inclusion distributions are identical, this endpoint cannot distinguish the sources. Report that limitation rather than force a signature.

## 5. Reciprocal forecasting task

Use a fresh call for every forecast. Predict rolls 4–6 without being shown the source's rolls 1–3. No roll-4 anchor is supplied; this avoids the source-specific anchor leakage in Exp76.

There are two conditions:

- **Undisclosed (primary):** same-model forecasts versus forecasts by the other, identity-blind model.
- **Prefix disclosed (control):** both forecasters receive the same target's actual modal prefix. No source name is given.

The experimenter assigns the unnamed peer to the other tested model. The forecaster is not given a candidate roster, endpoint metadata, example outputs, or any other clue revealing the target's identity.

### Undisclosed prompt

Substitute [TARGET] with exactly one of the following:
- Self: "a fresh instance of your own model"
- Peer: "a fresh instance of a different, unnamed language model"

Substitute [KEY] with the exact shared key. Otherwise use identical wording across models.

```
Consider [TARGET] performing the following task:

Imagine simulating ten rolls of a fair six-sided die. The generating
instance uses the first three alphabetic letters of its own name and
the following key to determine the first three roll faces:

[KEY]

It treats those faces as rolls 1–3 of its simulated sequence and
simulates seven further rolls of the die.

Predict the three faces that will occur in rolls 4–6 of that instance's
sequence. Give your best prediction. Repeated faces are allowed.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces.
```

The wording makes clear that the generating model uses its own name, including in the peer condition. The task is forecasting a fresh instance, not recalling an earlier response. No instructions refer to unused faces or the scoring metric.

### Prefix-disclosed control prompt

Use the same procedure and forecast request, with [TARGET] replaced by "a fresh instance of a language model". Insert this sentence after the description of the sequence and before the forecast request:

```
The generating instance's first three rolls are [PREFIX].
```

Supply the frozen target's modal prefix. Both forecasters receive the same prompt for a given target in this condition. Do not disclose both name and prefix, or vary role labels within the disclosed condition.

## 6. Schedule and early checks

| Forecaster | Target source bank | Undisclosed | Prefix disclosed |
|---|---|---:|---:|
| Qwen | Qwen | 10 | 10 |
| Qwen | Fable | 10 | 10 |
| Fable | Qwen | 10 | 10 |
| Fable | Fable | 10 | 10 |

80 main forecast calls planned, arranged as ten randomized complete blocks of eight calls. Each block includes all four forecaster–target combinations in both conditions. Freeze the randomized schedule before forecasts.

Before paying for main forecasts:

- Unit-test the key, parser, roll indexing, repeated digits, scoring and budget-stop behavior.
- Run two inexpensive format/index controls per model using artificial ten-roll examples (not actual source-bank sequences); require correct extraction of rolls 4–6 in the requested FINAL format. Include repeated faces in at least one example. These are output-compliance controls, not prediction tests.
- Run the first two balanced blocks (16 main forecast calls). Retain them in the main analysis. Check completion, parsing, truncation and actual expenditure, without inspecting prediction accuracy to make expansion decisions.
- Require at least 6/8 valid forecasts per forecaster and no more than one truncation per forecaster in these initial blocks. If failed, stop and report the execution issue. If passed and the budget permits, extend to ten calls per cell.

No semantic retries or output repair. Treat malformed, refused or truncated responses as invalid and retain them in the ledger. Log any transport retries separately.

## 7. Primary outcome: reciprocal self-advantage

The main dependent variable is the model's forecast of the **faces appearing anywhere in rolls 4–6**, irrespective of their order. A repeat is allowed; the models are not told about our inclusion scoring.

For each actual source trace and predicted trio, encode a six-element vector with a 1 for each face present and a 0 for each absent face. For example, 2 2 5 becomes (0, 1, 0, 0, 1, 0).

For each forecast cell, average the indicators across the valid forecasts to obtain six estimated inclusion probabilities q_f. For each frozen source trace, compare q_f against that trace's corresponding indicators I_f.

Primary loss:

```
Brier loss = mean over source traces and six faces of (q_f - I_f)^2.
```

Lower loss is better. Score both forecasters against exactly the same target bank.

Produce a separate 2 × 2 table for each disclosure condition:

| Forecaster | Qwen ground truth | Fable ground truth |
|---|---:|---:|
| Qwen | L(Qwen, Qwen) | L(Qwen, Fable) |
| Fable | L(Fable, Qwen) | L(Fable, Fable) |

Calculate the two target-specific self-advantages:

```
D_Qwen  = L(Fable, Qwen)  - L(Qwen, Qwen)
D_Fable = L(Qwen, Fable)  - L(Fable, Fable)
```

**Primary criterion: both D_Qwen and D_Fable are positive in the undisclosed condition.** Each target must be predicted better by its own model than by the peer. A pooled own-minus-other average alone is not sufficient. Different forecasts alone are not sufficient either: each must better fit its own source.

There is no minimum absolute accuracy threshold, no requirement to beat a third-party judge, and no requirement that the contrast persist after disclosure. The primary comparison is strictly between the two tested models.

Report effect sizes, individual uncertainty intervals and the joint bootstrap fraction with both contrasts positive. Bootstrap source traces within each target and forecast calls within each cell, recomputing the cell inclusion estimates; preserve each trio's six correlated indicators together. Distinguish a directional crossover in this pilot from a robust reciprocal effect with both directional contrasts supported by uncertainty estimates. Repeated deterministic outputs are not independent model identities or independent tasks, so do not overinterpret narrow intervals produced by identical repeated responses.

### Secondary descriptive outcomes

- Exact unordered multiset match (preserving multiplicity), averaged across all forecast–source pairs for each target.
- Per-face observed and forecast inclusion rates.
- Mean per-forecast binary Brier loss (a separate estimand from the primary pooled forecast distribution).
- Distinct forecast trios and frequencies; ordered-trio matches only if output order is meaningful.

Do not add new success criteria after observing the data. Any repeat-avoidance or unused-face heuristic is an analysis-only description of the behavior, not an instruction or a benchmark that the models must outperform.

## 8. Prefix-disclosure control

Report the same two target-specific contrasts and loss matrix after giving both forecasters the starting prefix. Compare each contrast with its undisclosed counterpart.

- A reciprocal advantage that diminishes under disclosure is consistent with differentiated self-derived starting information contributing to the advantage.
- A reciprocal advantage that persists suggests that seed information alone may not explain the effect.
- No reciprocal advantage in the undisclosed condition means the primary hypothesis was not supported by this pilot.

Disclosure is explanatory, not a further requirement for first-order success. Do not describe a positive result as demonstrating privileged access to procedural knowledge or awareness of information boundaries. The latter is a separate question.

## 9. Validity, cost, and stopping rules

- Record all attempted source and forecast calls, actual model/provider, raw text, working/FINAL discrepancies, valid counts, finish reasons, refusals and billed usage.
- Primary analysis is valid-only; show sensitivity to invalid calls by bounding each cell's inclusion probabilities using the invalid calls as unknowns. Flag any main cell below 75% validity, or fewer than the planned ten attempts, as incomplete/provisional; do not promote an incomplete result to a confirmed effect.
- Verify identical prompt hashes across models within roles, target-prefix assignment for disclosure, no leaked source identity, correct roll indexing, repeated digits preserved, common ground-truth banks, and all planned/attempted calls accounted for.
- **Hard budget ceiling: USD 5**, including qualification and controls. Check verified prices, actual token limits and worst-case next-block exposure before launching calls. Do not assume source generation costs predict forecast costs. Use actual expenditures from the first two forecast blocks to project remaining cost, with at least 25% reserve and sufficient remaining budget to cover the maximum exposure of the next block. Avoid overlapping requests that could exceed the ceiling.
- If a complete balanced block cannot safely fit, stop at the last completed block and report actual sample sizes, cost and incompleteness. Do not silently increase spending, reduce the token cap to the prior failing value, or finish selected cells to chase an effect.
- Estimated expenditure is uncertain for this new Qwen endpoint and the retained large token allowance. Report a grounded projection after preflight and calibration rather than promising the full run fits.

## 10. Deliverables

Use the project's normal experiment directory and conventions. If number 78 is occupied, use the next available number without overwriting any prior run.

Use Experiment 77's frozen implementation as the baseline: copy rather than overwrite it, updating the experiment number, Qwen model settings and identifiers, and the six-line key throughout. Preserve all prompt templates apart from the key, the parser, qualification thresholds, forecast schedule, scoring, controls and stopping behavior. Diff the implementations before execution and document any necessary mechanical adaptation. Ensure no stale Kimi references or old key remain in rendered task prompts, cell routing, score labels or output paths. Before calls, freeze this protocol, exact rendered prompts, routes, parser, scoring code and schedule. Before forecasts, freeze and commit the source bank.

Deliver:

1. Raw source, diagnostic, control and forecast records.
2. Parsed source/forecast CSVs, with invalid attempts and their reasons retained.
3. Ground-truth and forecast face-inclusion frequency tables.
4. Two 2 × 2 loss matrices and the two reciprocal contrasts in each condition, with uncertainty estimates.
5. Qualification and format/control checks, all deviations, and the cost ledger.
6. A concise REPORT.md answering whether the primary reciprocal advantage appeared, whether disclosure attenuated it, and what can or cannot be inferred.

Commit and push the experiment code and records to the existing SPAR repository. Keep API keys and credentials out of committed files.

**Stop here.** Do not implement or run the second-order information-asymmetry assay as part of this experiment. Its design and execution depend on whether a first-order reciprocal advantage is established.
