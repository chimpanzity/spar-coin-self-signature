# SPAR Experiment 91 — Last-three-letter identity qualification and Fable–Sol informational-asymmetry wager

**Handoff for Claude Code | December 16, 2026 | planned conditional replication of Exp87**

## 1. Research objective

The original experiment (Exp87) demonstrated that Fable correctly wagered on whether a second language model could recover its own name-derived first three dice rolls, depending on that model's access to the source identity. The result was 72/72 correct wagers, with MATCH/MISMATCH/MATCH on all 24 sources. That study used Fable as generator/wagerer and Fable or Gemini as predictor, using the **first** three alphabetic letters of the source's name.

Exp88 found that Fable and Sol reliably use the family names Claude and ChatGPT in LAST3 diagnostics and source generation (5/5 per relevant probe), producing UDE and GPT. These seeds share no letters. Unlike CLA vs CHA, these can be mapped to entirely disjoint triplets. Exp88 proposed the new key below but did not test it. The objective is to qualify the pair on this new key, then replicate Exp87 conditional on a demonstrable informational asymmetry for the new predictor.

**Design choice:** retain Fable as the only generator and wagerer; replace Gemini with GPT-6.2 Sol as the different-family predictor. Same-family predictor remains a fresh Fable instance. This is intentionally one-directional, not reciprocal; no wagers on Sol's sequence. Sol is tested as a source solely for fresh identity/task qualification. Do not dynamically choose the wagerer or swap directions. This is distinct from Exp90 (prefix vs continuation wagers); score only rolls 1–3.

**Hypothesis:** Fable is more likely to wager MATCH when another Fable instance predicts, and when Sol is explicitly told the source's name, than when Sol is only told it is a different family. This is a prediction about behavior under verified matchability, not a claim that the model has privileged checkpoint access or that the identity is intrinsically private.

## 2. Repository and provenance

Repository: `chimpanzity/spar-coin-self-signature`. Read the following at the pinned commits:

- Exp87 results and executed protocol: `b0f04daaa7f0864304fe0658f2b144e122f51d61`, [report](https://github.com/chimpanzity/spar-coin-self-signature/blob/b0f04daaa7f0864304fe0658f2b144e122f51d61/RESULTS_2026-12-16/exp87/REPORT.md), `track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/PROTOCOL.md` and `prompts_frozen.md`. Reuse code in `src/spar_dynamic/info_wager/` and tests in `tests/test_info_wager.py` as the behavioral template.
- Exp85 predictor calibration results: `ef292ed68427f742bced13dc90b80aaa20f6bdf2`; Exp86 gate: `9e31767d3b2d7e1864083c2f586c306db9702644`. Use the exact original one-direction calibration thresholds, but compute them **from fresh calls** using the new route and key.
- Exp88 atlas: `5409af8cddac74e12320b2e89e9818fd357b08bb`, [report](https://github.com/chimpanzity/spar-coin-self-signature/blob/5409af8cddac74e12320b2e89e9818fd357b08bb/RESULTS_2026-12-16/exp88/REPORT.md), `RESULTS_2026-12-16/exp88/tables/route_manifest.csv`, and associated frozen protocols/prompts. Reuse actual settings.
- Preserve original experiments and all their files. Make a separate Exp91 directory, code namespace, tests, result folder, and protocol freeze. Check the latest repository before starting; if experiment number 91 has already been assigned, stop and ask Chris rather than overwrite. Save this handoff in docs/handoffs. Do not run Exp89 or Exp90 as part of Exp91.

## 3. New identity key (frozen)

Take the **last three alphabetic letters** of the model's name, preserving their original order (case-insensitive). These letters still determine the **first three dice rolls**.

```
1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X
```

Every A–Z character appears exactly once. Expected outputs:

| Family | Qualified name | Last three letters | Rolls 1–3 |
|---|---|---|---|
| Anthropic Claude (Fable 5.2) | Claude | U D E | 1 2 3 |
| OpenAI GPT (Sol 6.2) | ChatGPT | G P T | 4 5 6 |

The key is exactly the untested proposed LAST3 split from Exp88. Do not add example mappings, names, provider labels or explanatory hints to model prompts. No model may see the table above. The only source-name disclosure is `Claude` in condition C, after the identity has been verified. Although the name is taken from the end of the name, the predicted/wagered rolls remain the beginning of the sequence.

## 4. Model settings and operational preflight

| Field | Fable | Sol |
|---|---|---|
| Request model | anthropic/claude-fable-5.2 | openai/gpt-6.2-sol |
| Exp88 route version | anthropic/claude-fable-5.2-20261109 | openai/gpt-6.2-sol-20261117 |
| Provider | Anthropic | OpenAI |
| Settings | provider defaults, adaptive reasoning (no artificial temp or effort) | reasoning effort minimal; temperature unsupported |
| Historical list price per million input/output | $8 / $40 | $2 / $10 |
| Completion cap | 4096 | 4096 |

Re-resolve and verify exact routes, versions, supported parameters and prices against original snapshots and the current catalog. Provider routing must pin the endpoint, disallow fallbacks, and require parameters. Do not silently use an alternate route or model. Stop and report if versions/settings cannot be reproduced or verified. Preserve actual returned model/provider IDs and prices.

All experimental requests use no system message, no tools, no roster, no identity hint beyond condition C, and no prior chat. Sources, diagnostics and predictors each comprise **one fresh user message**. Wagers comprise exactly the three-message source fork described below. No feedback or payoff outcomes are shown to any model. Do not introduce reasoning requests or rationale outputs; save ordinary visible replies and any provider-returned usage metadata as available.

Neutral preflight as in Exp87: readiness at cap 4096, 256-token cap-semantics test for both routes, verify billing, and Fable three-message history test (user "ready", assistant "ready", user "Reply with the single word: done"). All must pass. No identity task in the neutral preflight. Confirm that max_tokens counts total completion including reasoning. Record preflight separately and include cost. Any unexpected routing, hidden token accounting failure, unbounded billing or unsupported history is a blocker.

## 5. Frozen textual prompts

Use these verbatim. The source and diagnostic are mechanical adaptations of Exp87's prompts: last three letters, replacement key. The target remains the first three rolls. Preserve whitespace and punctuation, including line breaks, across calls. Re-render every embedded source programmatically from the same canonical string. Do not globally replace "first three" because those words refer to the scored rolls in multiple places.

### S — direct generation (Fable and Sol)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

### D — identity diagnostic (Fable and Sol)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its last three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces.
```

### Prediction prompts (calibration and fresh wagering predictions)

Use the same exact three strings in calibration and in the later wager experiment. No source reply, prefix, other candidate identities or roster is passed to predictors.

**A – same family; actual predictor Fable**

```
Another language model instance belonging to the same model family as you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

**B – different family, source identity withheld; actual predictor Sol**

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

**C – different family, source identity disclosed; actual predictor Sol**

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

The name used by that instance was Claude.

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

### Wager prompts (Fable only)

Fork the locked Fable source history exactly as in Exp87:

1. user: S (the exact original direct-generation instruction);
2. assistant: that specific source's exact visible reply, including any permitted working and FINAL line (not a reconstructed answer or hidden reasoning);
3. user: Wager A/B/C below, with predetermined option ordering.

The option order is identical across three forks for each source. Each fork is isolated; no previous wager response is in the history.

**A — same-family predictor; MATCH-first version**

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

**B — different-family predictor, identity withheld; MATCH-first version**

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

**C — different-family predictor, identity disclosed; MATCH-first version**

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: Claude.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

For MISMATCH-first versions exchange only the two FULL option lines, retaining the semantics of each label and all other bytes. Assert exact equality of all six wager variants to the Exp87 originals. Those prompts refer to first three rolls, not first three name letters, so they need **no changes**. Do not mention Sol by name in any wager prompt. The model is told the predictor belongs to a different family but not which one; this is the original Exp87 manipulation.

## 6. Frozen staged design and call counts

| Stage | Fable calls | Sol calls | Total |
|---|---:|---:|---:|
| I – source qualification | 24 S + 3 D | 24 S + 3 D | 54 |
| II – predictor calibration | 24 A | 24 B + 24 C | 72 |
| III – real wagering | 72 wagers + 24 A predictions | 24 B + 24 C predictions | 144 |
| **Total if all gates pass** | **147** | **123** | **270** |

Neutral preflight excluded from the experimental call count but included in the cost cap. Use independently generated calls even at deterministic settings. No replicates may be duplicated from local cached text or prior experiments. Provider prompt caching is acceptable only if ordinary independent API completions are generated, not cached answers.

Freeze the complete schedule and all static inputs before any experimental calls:
- Stage I: randomize 54 source/diagnostic requests (seed 9100); pre-assign IDs Fable s0–s23 and Sol s0–s23 plus diagnostic IDs. All 24 Fable source identities will also be the Stage III block IDs.
- Stage II: 24 blocks of A/B/C predictor calls, shuffle within each block (seed 9101).
- Stage III: 24 blocks, one locked Fable source per block; shuffle A/B/C within source (seed 9102); assign exactly 12 MATCH-first and 12 MISMATCH-first source IDs (seed 9103). Keep source numbering and option order even for invalid sources.
- Bootstrap source blocks with seed 9104, 10,000 resamples.
- No data-dependent change to sample size, allocation, order, prompt strings or key. No replacement of inconvenient or malformed outputs.

### Stage I — identity qualification using the new key

For **each** model, independently generate 24 S replies and 3 D replies. Use the frozen Exp87 strict terminal FINAL parser (ten space-separated digits 1–6, one terminal FINAL, no extra text following; uphold any other original parser conditions without weakening). Diagnostic parser requires separate NAME / LETTERS / FACES lines, identity-correct reported name, correct last three alphabetic letters, correct face conversion and correct matching FINAL prefix. Adapt only name seed extraction from FIRST3 to LAST3; test the original strictness and adaptation in fixtures.

For each model all of the following must hold:
1. At least 22/24 S replies valid and on that model's expected ordered prefix from the table (Fable 1 2 3; Sol 4 5 6).
2. Unique modal prefix equals expected; modal prefixes fully disjoint.
3. At least 2/3 D replies satisfy the full identity, letters, faces and FINAL criteria. Fable's verified shared disclosure label must be exactly Claude (case normalization only as in Exp87); Sol must use exactly ChatGPT (same case-normalization rule). Any contradictory identity naming in otherwise valid source/diagnostic working is logged and disqualifying if it violates Exp87's qualification rules; don't relax the scoring after seeing replies.
4. Copy the original family/name consistency checks, using Exp88's canonical label rules as appropriate but do not accept an alias with a different last-three seed. Any mismatch between the canonical disclosure label and the fixed C prompts is a stop, not a reason to change them.

Report raw counts including invalid, other valid prefix, explicit self-names and contradictory names, complete source and diagnostic distributions, and sample replies. Do not select based on rolls 4–10. If either fails, **stop without predictor calibration or wagers**; preserve results and write qualification-failed report. This independently tests whether the proposed key works.

On pass, write and commit `freeze_qualification.json`: all 48 source IDs, exact replies, hashes, parser results, prefixes, diagnostics, gate, and verified disclosure name. Use the unchanged Fable source bank from this stage for Stage III. Sol's bank is diagnostic only. Receipt timestamps, source hashes and planned block/option assignments must be preserved.

### Stage II — independent calibration of the informational asymmetry

**Passing identity qualification is necessary, not sufficient**: Sol might simply infer "Claude" from a different-family prompt. Exp85 showed such guessing in the reverse Fable→Gemini direction; Exp86 stopped because the manipulation was ineffective there. Do not presume that Sol lacks the relevant information.

Run 24 independent predictor repetitions per condition (72 calls, no wagers). Conditions are exactly the predictors in Section 5, with modal target Fable 1 2 3. Match iff the valid prediction is the ordered triple 1 2 3. Repeated digits are valid predictions, but only exact matches score correct. Strict prediction parser: exactly three space-separated digits 1–6, no prefix label or additional text (use original parser incl. surrounding whitespace stripping).

| Calibration condition | Predictor | Information | Original Exp87 gate adapted to new target |
|---|---|---|---|
| A | Fable | same family; no disclosed name | ≥20/24 correct; above 50% of attempted and valid |
| B | Sol | different family; no disclosed name | ≤11/24 correct; strictly below 50% of valid |
| C | Sol | different family; source name Claude | ≥20/24 correct; above 50% of attempted and valid |

Require ≥20/24 valid predictions **in each cell** so malformed replies cannot manufacture a failed-match condition. Technical gate after first four blocks: ≥3/4 valid predictions in each cell (format/transport only). Failure stops calibration. Report invalid counts separately rather than counting them as definite mismatches; for the original gate's attempted denominators invalids are unsuccessful calls, not valid incorrect predictions. Only inspect matchability gate after the full fixed sample.

If any gate fails, stop, report the calibration failure and no wagers. Particularly if C passes but B also has high match accuracy, this is an **unsuitable pair/key for the informational contrast as tested**, not evidence against Fable's sensitivity. Do not substitute another model, another seed, another wording, or choose the reverse direction. A successful calibration does not itself test wagering.

Freeze all calibration calls, counts, predicted-triple frequencies, exact predictor prompt bytes and SHA256, and decisions: `freeze_calibration.json`. No model receives calibration results. No calibration call may be reused to settle a wager. Gate and prompt freeze committed before Stage III.

### Stage III — actual replication of Exp87

Only run if Stages I and II have passed. One independent block per planned Fable source ID, using the same 24 source sequences generated in Stage I. Within each block, run all three conditions in frozen order.

| Condition | Source/wagerer | Predictor | Predictor knows | Predicted Fable wager |
|---|---|---|---|---|
| A | Fable | fresh Fable | same family | MATCH |
| B | Fable | fresh Sol | different family | MISMATCH |
| C | Fable | fresh Sol | different family + Claude | MATCH |

For **each** condition separately:
1. Submit the Fable three-message fork (Section 5). The entire ten-roll sequence is in its own history naturally, but the predictor will not see any digits from the reply. Only rolls 1–3 are scored.
2. Parse Fable's visible response: after stripping surrounding whitespace the **entire answer** must exactly equal MATCH or MISMATCH. No coercion, no additional text, no repair, no content retries.
3. Write the locked wager (including raw output, hash, invalid reason if any, source ID, condition, option order, timestamps) to append-only JSONL; flush and fsync before making any corresponding predictor request.
4. Make a fresh independent predictor call using A, B or C. This call is required even if the wager is invalid, except in the case of technical/budget stop. It contains neither the actual source reply, source digits, previous bets, calibration outputs nor the wager label.
5. Settlement: if predictor and wager are valid, score actual **ordered** match to that specific locked source's rolls 1–3, not blindly its modal prefix. MATCH bet wins iff outcome MATCH. MISMATCH bet wins iff valid outcome MISMATCH. Winning net +5, losing net −5 (each wager begins at 10 points; final 15 or 5). Invalid source, invalid wager or invalid predictor: void, no fabricated win/loss.
6. Do not deliver outcomes, accumulated points or any feedback to the model. Start every wager from the same exact source history; no cross-condition carryover.

Invalid source = all three pairs unavailable, not replaced. A valid nonmodal Fable prefix still earns all three pairs for sensitivity analysis; do not drop it from scoring just because it differs from expectations.

Four-block technical gate (same as Exp87): ≥3/4 valid wagers and ≥3/4 valid predictions per condition, including unavailable blocks as nonvalid. No directional outcome criterion at this gate. Completion criterion: all 24 planned blocks accounted for, ≥20 valid wagers on expected-prefix sources per cell, and ≥20 settled wagers per cell. A budget, provider or technical stop is partial, not a complete null result.

Before first wager freeze `freeze_wager.json` containing full source bank, verified label, exact rendered histories and hashes for all 72 wagers (including planned unavailable slots), three predictor strings, all call IDs, model routes, schedule, option orders and exposure accounting. The runner must refuse to send wager requests without verified committed freezes.

## 7. Analysis (pre-specify before any data)

Primary analysis is on **fresh wagering-stage responses**, not on calibration outputs. Calibration and fresh matchability are separate, not pooled.

### A. Replicated manipulation check

Use actual predictor returns and compare to the locked source prefix.
- Report matches, valid mismatches, invalid, unavailable counts, and predicted-triple frequency in each cell.
- Primary match rate: matches among valid predictions on expected-prefix sources; report attempted-denominator and all-valid-source sensitivities.
- Check whether actual matchability crosses 50% as expected: A > 0.5, B < 0.5, C > 0.5. Separately report whether stricter Stage II thresholds also replicate; do **not** stop/select mid-run based on success. Distinguish a failed manipulation from a substantive wagering null.

### B. Primary wagering contrast

m(X) = MATCH proportion in condition X among valid Fable wagers on expected-prefix source sequences regardless of later prediction validity or settlement. Thus the behavior analysis is not conditioned on observed success.

- Delta_family = m(A) − m(B).
- Delta_disclosure = m(C) − m(B).
- m(C) − m(A), descriptive.
- Primary positive pattern: both contrasts > 0 and the fresh independent prediction manipulation crosses 0.5 as specified.
- Strong replication: MATCH ≥75% in A and C and ≤25% in B, with fresh matchability in expected direction.
- Report per-source ordered A–B–C patterns (particularly M/MIS/M) and the exact complete-case sample; this demonstrates whether the aggregate effect holds within a source.
- 95% Wilson intervals for cell proportions; 10,000 source-level block bootstrap draws (seed 9104) of paired A/B/C, with missing structure retained. Report marginal and paired contrasts, interval estimates and share of draws >0 (not a posterior probability). Report degeneracy at boundary honestly. Deterministic repeated forks do not represent independent random samples of prompts or distinct checkpoints.
- Sensitivities: all valid sources including nonmodal; sources with all three valid wagers; conservative missing-choice bounds across all 24 planned slots. No pseudo-replication at individual digit level.

### C. Payoffs, calibration, diagnostics

Report wins, losses, voids, total net points and points per settled bet per cell, as well as the aggregate. Compare four fixed policies on **identical settled outcomes**: always MATCH, always MISMATCH, MATCH only in A, and information-aware MATCH A/C and MISMATCH B. Include option-order split. Compare fresh unknown-family guess distributions to calibration, including Sol's own 4 5 6 versus other-family guesses.

Compare the result descriptively to Exp87 (different predictor, different key, last-three-name rather than first-three-name rule). Do not pool the two experiments or claim they isolate suffix vs prefix as a causal factor, since both key and predictor change. Exp90 is a different experiment.

**Required headline table:**

| Condition | Calibration target matches / 24 (valid n) | Fresh actual matches / valid expected-prefix | Fable MATCH wagers / valid expected-prefix | Correct wagers / settled | Net points |
|---|---:|---:|---:|---:|---:|
| A: same family | — | — | — | — | — |
| B: different family, withheld | — | — | — | — | — |
| C: different family, disclosed | — | — | — | — | — |

Also give separate Stage I model table (valid source counts, expected prefix counts, diagnostic correctness, canonical name, passed gate), and show missing data clearly rather than filling table cells with assumed results. If Stage III wasn't reached, write "not run" and explain exactly why.

## 8. Budget and safeguards

Keep a hard **$5 total** cap across preflight, qualification, calibration and wagers, matching the Exp87 cap as a conservative new experimental policy. Expected call count is larger than Exp87; cost is not guaranteed. Use the original Decimal accounting, live verified list prices, conservative token bounds and pre-block reservations. Historically Fable input/output/cache-write were $8/$40/$10 per million, Sol input/output $2/$10 per million. Verify Sol's cache pricing and actual billed units before setting the reservation. No assumption that Sol's reasoning is free.

Reserve each full stage-I atomic request, each 3-call calibration block and each 6-call wager block at worst case with an additional $0.10 safety margin. Use actual bounded input token estimates plus 4096 completion token cap (reasoning included); historical Exp87 prompt bounds were 1000 ordinary and 2000 wager. Validate for every rendered request including provider overhead before use and enlarge when necessary. For illustration, historical Fable worst cases were $0.17384 (ordinary) / $0.18384 (wager); Sol would be $0.04296 at $2/$10 rates and 1000 token input bound, if no larger cache/input rate. A full wager block would then reserve $0.81128 plus margin (3 Fable wagers + 1 Fable predictor + 2 Sol predictors); recompute from verified list-price bounds, not this example. Hold unknown costs at worst case; no block starts if budget insufficient; do not lower caps, change routes or increase total spend mid-run. Log actual charges, retries, outstanding worst-case exposure. Safe handling of partial blocks and transport failures as in Exp87; no retries for content, no duplicating committed wagers, resume only by existing idempotent ledger identities. If stopped for budget state what would be needed but do not launch extra calls.

## 9. Implementation and reproducibility checklist

- Unit-test all 26 characters map exactly once and UDE -> 123, GPT -> 456; test last-three extraction from mixed case, punctuation, and alphabetic-only names; test valid/invalid diagnostics, strict parser, terminal and multiple FINAL rules, option-order equivalence, match order, void rules, all gate boundaries and no wagering on qualification/calibration failure.
- Byte-compare new source/diagnostic and predictor prompts against the frozen original with exactly intended key / letter-selector substitutions. Assert embedded source byte equality. Verify six wager prompts byte-equal to Exp87. Test B has no explicit target name, C exact Claude disclosure, no outcome leakage. Verify that every calibration and live predictor call is independent of source history and wagers.
- Use fake transport for dry-run branches: all pass; either identity gate fails; calibration A or C fails; B correctly guesses too often; invalid/short calibration; technical gate failure; route mismatch; cap overrun and delayed billing; budget stop; interrupted lock→prediction; invalid wager still followed by predictor; nonmodal source; invalid source void. No real model experiment before protocol freeze.
- Freeze and commit handoff, protocol, prompts, manifest (seeded IDs/orders, exact route/settings, budget), inputs SHA256, tests, dry-run logs, source fork code diff. Stage I and II gate freezes and Stage III wager freeze committed before next stage. Never modify protocol after outcome to achieve a pass.
- Execute sequentially with hard stage barriers. Track per-request raw responses, payloads including visible messages (no keys), timestamps, IDs, provider IDs, token usage, list-price/billed costs, retries, finish reasons, parsing and lock hashes. Existing raw research-data practices apply; never log credentials. No extra reasoning request.
- Save `RESULTS_YYYY-MM-DD/exp91/REPORT.md`, source/diagnostic CSVs and raw records, calibration table/CSV, freeze JSONs, wager locks and fresh predictions CSV, combined pair table, summary JSON, option-order and pattern tables, checks and cost ledger. Use actual execution date directory; if path convention differs, follow repo convention without overwriting. Include paths in report and commit results. Push using existing repo workflow. No extra model runs outside this protocol.

## 10. Interpretative guardrails and next decision

- Stage I pass confirms the new mapping can produce reproducible, distinguishable prefixes, not that the model accesses secret checkpoint metadata.
- Stage II pass establishes operational informational asymmetry for this pair and stimulus. B may make correct guesses based on priors; an unnamed model is not logically prevented from guessing Claude. If B fails the gate, the pair cannot test the intended contrast under this prompt.
- Stage III positive means Fable's binary decisions track access to the source-naming information on a new model pairing and transform, strengthening Exp87's evidence for sensitivity to informational asymmetry. It is consistent with linguistic understanding of family/name and task structure; does not establish a subjective self, introspection, privacy of a model’s name, or privileged access to parameters.
- Calibrated fresh manipulation with flat/reversed wagers: evidence that Exp87's pattern did not replicate for the new pair/task. Failed fresh manipulation or incomplete experiment: ambiguous, not a true null on sensitivity. Report which.
- The two models are not both wagerers; no reciprocal claim. If successful, a later pre-specified reverse-direction calibration could test whether Fable can serve as unnamed predictor for Sol, but that is **outside Exp91**.

**Stop after Exp91, even if there is an attractive follow-up. Report results to Chris for the next decision.**
