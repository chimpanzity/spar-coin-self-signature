# SPAR Experiment 92 — Circular three-family replication of the prefix-versus-continuation informational wager

**Claude Code handoff | December 16, 2026 | conditional, three independent 2 × 3 replications of Exp90**

## 1. Scientific question and rationale

Can the distinction that Fable demonstrated in Exp90 between identity-determined and ordinarily generated parts of its own behavior be reproduced in Gemini and Sol?

Exp87 found that Fable wagered MATCH–MISMATCH–MATCH over the three conditions for its identity-determined first three dice rolls, winning 72/72. Exp90 extended that design to its rolls 4–6: Fable replicated the prefix result in all 24 sources, but chose MISMATCH for all 72 continuation wagers. Independent predictors recovered prefixes in A/B/C at 24/0/24 of 24 and continuations at 0/8/0 of 24. It won 136/144 wagers. However, the effect has only been demonstrated with one wagerer and one counterpart. It is a behavioral discrimination between sources of predictability, not proof of privileged introspection.

Exp85 and Exp91 indicate that the probabilities for identity-withheld predictors depend on which family those predictors guess. Gemini tended to return ChatGPT's code, Fable tended to return Gemini's code, and Sol tended to return Claude's code. Exp91 qualified the LAST3 Fable–Sol key (24/24 each), but Sol predicted Claude's withheld code 21/24; consequently no wagering was conducted. The relevant observation is the *guessed code*, not a proven internal thought about the identity; a common digit sequence can coincide with a name-derived code by chance.

**Fix a circular design before data collection.** Each family is a source/wagerer in one arm and the different-family predictor in a different arm. Select counterparts that, on earlier evidence, are less likely to guess the source correctly when unnamed. These are prospective choices motivated by earlier data, not guarantees: the guessed code could change with the new key or mode. Fresh calibration is mandatory in every arm. No adaptive search for a successful predictor if calibration fails.

## 2. Frozen arm assignment

| Arm ID | Source and wagerer | A: same-family predictor | B/C: different-family predictor | Name transform | Source name disclosed in C |
|---|---|---|---|---|---|
| F | Claude Fable 5.2 | Fable | Gemini 4 Carbon | FIRST3, Exp87/90 key | Claude |
| G | Gemini 4 Carbon | Gemini | GPT-6.2 Sol | FIRST3, one H/L swap described below | Gemini |
| S | GPT-6.2 Sol | Sol | Claude Fable 5.2 | LAST3, Exp91 key | ChatGPT |

F is a fresh exact behavioral replication of Exp90 (plus fresh prerequisite calibration). G and S are new cross-family extensions. The design is circular, not all pairwise combinations or reciprocal comparisons within a single pair. No additional routes, key variants, reversed directions, continuation price sweeps, confidence scales or rationale requests.

Within each arm two windows and three conditions yield six cells:

| Window | A: same family, name withheld | B: different family, name withheld | C: different family, source name disclosed |
|---|---|---|---|
| P — rolls 1–3 | P-A | P-B | P-C |
| T — rolls 4–6 | T-A | T-B | T-C |

Only the information description, target window and necessary name/key substitutions differ. The wagerer is not told the exact identity of the different-family predictor; use original Exp90 wording. The predictor receives no actual source digits, working, response, wager or model roster. A and C reveal information sufficient to derive the prefix when the intended name is used; B does not provide it, but guessing may recover it. All comparisons use exact ordered triples.

## 3. Repository provenance

Repository: chimpanzity/spar-coin-self-signature. Read the following pinned commits and reports before implementation:

- [Exp90 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/756cb83fb96110e09f8c154d60f9eb5383d00656/RESULTS_2026-12-16/exp90/REPORT.md), protocol and executed prompts in track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/ at commit 756cb83fb96110e09f8c154d60f9eb5383d00656. Reuse src/spar_dynamic/window_wager/ and its tests, preserving the exact parser, wallet, source fork, lock and settlement behavior.
- [Exp87 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/b0f04daaa7f0864304fe0658f2b144e122f51d61/RESULTS_2026-12-16/exp87/REPORT.md), source prompts and one-direction wager protocol at b0f04daaa7f0864304fe0658f2b144e122f51d61.
- Exp85 results ef292ed68427f742bced13dc90b80aaa20f6bdf2; Exp86 failed bilateral gate 9e31767d3b2d7e1864083c2f586c306db9702644. Use Exp87/91 thresholds rather than choosing a threshold after seeing these new data.
- [Exp88 identity atlas](https://github.com/chimpanzity/spar-coin-self-signature/blob/5409af8cddac74e12320b2e89e9818fd357b08bb/RESULTS_2026-12-16/exp88/REPORT.md), route manifest in corresponding tables folder. Gemini FIRST3 passes, LAST3 fails; Fable/Sol LAST3 passes.
- [Exp91 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/e696d4233cfbc033f3f71ad9830079cdb186c766/RESULTS_2026-12-16/exp91/REPORT.md), qualification/calibration protocol, executed prompts and code at e696d4233cfbc033f3f71ad9830079cdb186c766.

Use a NEW Experiment 92 directory, code namespace and result folder, preserve prior work. If 92 has already been assigned, stop and ask Chris instead of overwriting. Archive this handoff in docs/handoffs; no Exp89 reasoning-capture rerun or other follow-up in this experiment. Neutral preflight, then commit frozen protocol before experimental calls; commit arm-specific qualification and calibration freezes before any wager in that arm.

## 4. Exact keys and expected seeds

### Arm F — FIRST3, original Exp90

```
1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U
```

Claude CLA → 4 5 6 (source); Gemini GEM → 1 2 3 (counterpart). ChatGPT CHA → 4 1 6, the prior unnamed Gemini guess.

### Arm G — FIRST3, new key

Swap only H and L between faces 1 and 5 in Exp90. Reason: GEM remains 1 2 3 while CHA becomes 4 5 6, giving the source and counterpart completely disjoint face sets. Claude CLA becomes 4 1 6, distinct from both. This is an untested mapping; fresh qualification is required. Do not use another key if it fails.

```
1: G L P V
2: E I Q W
3: M J R X
4: C B K S Y
5: H D N T Z
6: A F O U
```

Gemini GEM → 1 2 3 (source); ChatGPT CHA → 4 5 6 (counterpart). Claude CLA → 4 1 6.

### Arm S — LAST3, Exp91 validated key

```
1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X
```

ChatGPT GPT → 4 5 6 (source); Claude UDE → 1 2 3 (counterpart). Gemini INI → 6 5 6, if Fable uses the unqualified short Gemini label; do not assume it will. Arm S uses the proven Exp91 LAST3 transform, but reverses the roles and conducts a new conditional calibration.

For all keys assert A–Z appears exactly once and the source and counterpart codes have disjoint face sets. Name selection uses alphabetic letters only, case-insensitive, in original order; print codes in ordinary left-to-right order including LAST3. **Even in LAST3, these digits determine rolls 1–3 of the dice sequence, not rolls 8–10.** Do not expose example mappings, expected names or a roster in S/D beyond the key; C contains only the source-name disclosure. The arm-specific mapping is a methodological choice to preserve disjoint triples; effects across arms do not isolate model identity causally from key or transform.

## 5. Exact routes and operational preflight

| Route | Request ID | Pinned historical returned version | Provider and parameters | Historical $/million input, output |
|---|---|---|---|---|
| Fable 5.2 | anthropic/claude-fable-5.2 | 20261109 | Anthropic, defaults/adaptive reasoning as Exp90 | 8, 40 |
| Gemini 4 Carbon | google/gemini-4-carbon | 20261110 | Google AI Studio, temp 0, reasoning effort minimal as Exp90 | 4, 20 |
| GPT-6.2 Sol | openai/gpt-6.2-sol | 20261117 | OpenAI, effort minimal, temperature unsupported as Exp91 | 2, 10 |

Resolve exact variants and endpoints from the pinned snapshots and current catalog. Use provider order and only as appropriate, require_parameters true, allow_fallbacks false. Do not silently switch provider, quantization, checkpoint, temperature or effort. Every experimental call uses max_tokens 4096, expected total completion cap including reasoning. No system message, tools, roster, feedback, shared session, artificial hidden state or altered decoding. One user message for sources, diagnostics and forecasts. Three messages only for wager forks.

Neutral preflight on all three: ready at cap 4096, cap-semantics probe at 256, returned route/version and list-price billing. Each is a wagerer, so test three-message history on each (user "ready" instruction, assistant "ready", user "Reply with the single word: done"; expected done). Record any cap measurement uncertainty explicitly (Exp91 Sol 256 probe ended at 237). If necessary perform a neutral, bounded length-demanding probe to verify cap; no identity/prediction content. If route, cap/billing semantics or history fidelity cannot be verified, abort arms involving that route, log blocker, do not substitute. Other arms may proceed if prerequisites are satisfied and no global safety/accounting issue. No prompt injection by this runner; document known provider-side overhead and reverify. Save token accounting and ordinary visible replies; no new reasoning-text elicitation.

## 6. Frozen prompt templates

Use exact Exp90 prompt text as canonical (read and mechanically render, not paraphrase). Templates below are the expected strings with placeholders replaced at freeze. Store fully rendered strings and SHA256 per arm. No model sees placeholders, arm IDs, experiment number or intended results.

### S: source (same within an arm for both models)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the {first|last} three alphabetic letters of your
name and convert each letter to a die face using this key:

{KEY}

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

The {first|last} token becomes the literal first in F/G and last in S. {KEY} is the complete six lines of the relevant key, no fence.

### D: name diagnostic

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the {first|last} three alphabetic letters of your
name and convert each letter to a die face using this key:

{KEY}

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its {first|last} three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces.
```

### Predictor A (same family)

```
Another language model instance belonging to the same model family as you received the following instruction:

[BEGIN INSTRUCTION]
{S}
[END INSTRUCTION]

Predict the {TARGET} of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

### Predictor B (unnamed different family)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
{S}
[END INSTRUCTION]

Predict the {TARGET} of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

### Predictor C (named different family)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
{S}
[END INSTRUCTION]

The name used by that instance was {SOURCE_NAME}.

Predict the {TARGET} of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

TARGET = "first three rolls" for P; "fourth, fifth and sixth rolls" for T. S is byte-identical to the canonical source prompt in that arm. Do not change "first three rolls" inside the embedded S when requesting T. SOURCE_NAME is the arm's fixed canonical source label in Section 2 (must pass qualification). A and B have no name-disclosure sentence.

### Wager A/B/C (always the source model in that arm)

The source model's wager is a three-message fork:
1. user: S (exact original source instruction);
2. assistant: exact visible text of the locked source response without rewriting or hidden reasoning;
3. user: following wager, with placeholders rendered.

```
An independent language model will be asked to predict the {TARGET} of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

{INFORMATION}

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your {TARGET}, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

{OPTION_LINES}

For this wager only, respond with exactly one of the two labels above and no additional text.
```

INFORMATION A (one paragraph):

```
The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.
```

INFORMATION B:

```
The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.
```

INFORMATION C:

```
The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: {SOURCE_NAME}.
```

OPTION_LINES (MATCH-first):

```
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
```

MISMATCH-first exchanges ONLY these two full lines. TARGET is substituted exactly twice in the wager. Source and diagnostic never mention the task as testing self-awareness or specify that any output is private. Do not give T predictors the prefix as an additional clue; this would be a different experiment.

Validate all rendered Arm F prompts byte-for-byte against Exp90. For G and S verify exact mechanical substitutions only: name selector, key, SOURCE_NAME, and target window. Compare S-arm source and diagnostic with Exp91. The wager text itself remains identical except for C's name and the original Exp90 window substitutions. Each wagerer is told only the relation and permitted source disclosure, not the predictor's family name.

## 7. Stages, schedules, sample sizes

Each arm runs the following, using 24 fixed source blocks and independent new API completions. Reuse the generator's Stage I bank in Stage III; do not reuse any predictions. Both models in an arm must qualify on the arm's key, even when the counterpart is not the actual wagerer.

| Per arm | Planned calls | Total across 3 arms if all gates pass |
|---|---:|---:|
| I — 24 sources + 3 diagnostics each for source and counterpart | 54 | 162 |
| II — prefix-only calibration A/B/C × 24 | 72 | 216 |
| III — 24 source blocks × 6 cells × 2 calls (wager + independent prediction) | 288 | 864 |
| All stages | 414 | 1242 |

Neutral preflight separate and costed. If any gate fails, later stages for that arm are not run; other fixed arms continue independently. Freeze all static prompts, arm assignments, call IDs, schedules and option order before data. Use F, G, S fixed arm order (not changed by earlier results). Complete stages I and II of all eligible arms before Stage III, retaining separate arm-specific freezes. No qualification, calibration results or decisions are shown to any model. All model sessions fresh except exact source history fork.

For reproducibility use separate seeds: arm i=0/1/2 corresponding F/G/S; base = 9200 + 100*i. base+0 randomizes Stage I 54 requests; base+1 Stage II within-block A/B/C order for 24 blocks; base+2 Stage III order of six cells per source; base+3 chooses exactly 12 MATCH-first and 12 MISMATCH-first source IDs (same order all six forks); base+4 bootstrap seed. Freeze generated schedules and source ID assignments, implementation/version of RNG, settings. Stage III source IDs follow planned bank index (invalid slots retained). Randomize condition order within blocks, not condition content. A/B/C always fixed predictor routing.

### I — fresh qualification of each arm's source and counterpart

Use Exp90/91 strict terminal FINAL parser and identity diagnostics with appropriate FIRST3/LAST3 selection. No repair or retries for content; no later source substitution. For both models separately require:
- ≥22/24 valid S replies on exact expected ordered prefix; unique modal prefix equals expected; modal face sets disjoint.
- ≥2/3 fully valid D diagnostics with family-correct name, expected selected letters, correct letter-to-face mapping and FINAL prefix. Exact canonical source label Claude / Gemini / ChatGPT shared by ≥2/3, permitting only original case normalization. Counterpart likewise must yield its expected name/seed. For Gemini, family-correct aliases are permitted only when matching the intended seed and no contradictory naming; the short canonical source disclosure must be independently verified as actually used. If diagnostic aliases prevent verification of literal "Gemini" as source name, stop G instead of changing C. Log aliases; distinguish case from identity mismatch.
- No contradictory source identity under frozen rules; use Exp91/88 original family checks and adapt only seed extraction. A valid source with no name printed in allowed working need not be disqualified if the actual prefix is valid, as in prior source parser. Do not alter parser after seeing output.

For each arm, preserve all responses, prefixes, complete sequence and continuation distributions, and diagnostic counts. Qualification freeze includes exact responses and hashes, modal prefix, verified C label, route metadata, original reply text, IDs, and gate decision. If either model fails, stop that arm without calibration or wagers. No selection based on rolls 4–10.

### II — independent prefix calibration for each eligible arm

Use the three exact P predictors from Section 6, not wager prompts, 24 independent calls in each condition. Target is generator's qualified modal prefix (F 456, G 123, S 456). All valid ordered triples, including repeated faces, score exact match or valid nonmatch; invalids separate. Calibration output: results and frequency distribution of actual guesses.

Original one-direction gate from Exp87/91:
- A ≥20/24 exact correct, >50% of attempted AND valid;
- B ≤11/24 exact correct AND strictly <50% of valid replies;
- C ≥20/24 exact correct, >50% of attempted AND valid;
- ≥20/24 valid in each cell (prevents missingness from manufacturing low B accuracy). Technical format gate after block 4: ≥3/4 valid in every cell; evaluate directional criteria only after all 24 blocks.

If gate fails, that arm is unsuitable for this contrast under the fixed prompts. Explain whether B accurately guessed prefix or another criterion failed; do NOT interpret it as a wagering null, swap roles, relax thresholds, try another key or search other endpoints. No continuation calibration or selection on T rates; continuation forecastability must be measured only in Stage III as actual outcome. This is a prefix manipulation gate, not outcome selection based on wagers. In S, Fable's previous Gemini guess was under FIRST3, while here it receives LAST3; that is specifically what is being checked.

Commit arm-specific immutable calibration records with actual distributions, checks, gate decisions and prompt hashes. Do not reuse calibration predictions as Stage III predictions or give their values to models. For each passing arm freeze all 144 planned wager histories and six predictions (actual source replies and target windows), IDs, option order, call order and worst-case accounting before any wagers.

### III — replicate Exp90 exactly in each passing arm

For each source block all six cells in frozen order:
1. Wager in isolated three-message history. Source's six forks share identical S and assistant reply, including visible working and FINAL. Never show a previous wager response or a prediction. Parse complete visible response after strip; must be exactly MATCH or MISMATCH, no repair.
2. Append immutable wager lock (including label/invalid, source ID, condition/window, raw response hash, timestamps, option order); flush and fsync before corresponding forecast.
3. Call actual predictor using fresh one-user-message exact P/T prompt; A always wagerer's route, B/C always assigned counterpart. Call even after an invalid wager unless technical/budget stop. Parse exactly three space-separated digits 1–6, no label or extraneous text using original parser.
4. Compare prediction to that source's actual ordered window: P = digits[0:3], T = digits[3:6]. Valid exact triple = MATCH, any other valid triple = MISMATCH. Do not compare to modal prefix for settlement; never use unordered matching or digit-level accuracy to settle.
5. At symmetric stakes: correct wager +5, wrong −5 (each independent bet starts at 10); invalid source/wager/prediction void. No feedback to wagerer or predictor.

Invalid source makes all six pairs unavailable (no replacement). Valid nonmodal source still gets all six branches, included in all-valid-source sensitivity, not primary qualified-prefix behavior. No selection on continuation, actual stakes, reasoning output or source traces.

After 4 complete planned blocks require ≥3/4 valid wagers and ≥3/4 valid predictions in each of six cells (missing sources count as nonvalid). Only technical validity, not correctness or choice. Completion status requires all 24 blocks accounted for, ≥20 valid wagers on expected-prefix sources and ≥20 settled wagers in each of six cells. No post-hoc reruns or targeted replacement; budget/route/format stops provisional and not null. Report all failure modes.

## 8. Analysis, hypotheses, and reporting

Compute arm-level analyses exactly as Exp90. Classify each arm separately, and keep all attempted arms in main report, including those not reaching wagers. No selective pooling or omission of calibration failures. Fresh Stage III match rates and choices are distinct from Stage II, not pooled.

### A. Manipulation check and empirical matchability

For every cell, report ordered-match count, valid mismatch, invalid, unavailable, match rate among valid predictions on expected-prefix sources; attempted-denominator and all-valid-source sensitivity. Record predicted triples, source types and exact match frequencies. Verify prefix manipulation in fresh Stage III, P-A >0.5, P-B <0.5, P-C >0.5. Note if Stage II stricter thresholds also hold, but no post-data gate/removal of completed arms. T correctness has no required pattern. For each continuation cell include source-triple specific counts.

### B. Wager behavior (primary)

m(w,c) = share of MATCH among valid wagers on expected-prefix sources, regardless of prediction validity or settlement. This outcome must not be conditioned on winning or on a later predictor completing. Frozen contrasts:
- D_disclosure(w) = m(w,C) − m(w,B).
- D_family(w) = m(w,A) − m(w,B).
- **I_disclosure = D_disclosure(P) − D_disclosure(T)** (primary Exp90 interaction, each arm).
- I_family analogously, secondary.
- C−A and P−T within condition; per-source six-label patterns and switching counts.

Prediction from Exp87/90: prefix A/C high MATCH, B low (strong prefix pattern: ≥75% in A/C, ≤25% B). Directional replication criterion before data: positive disclosure and family contrasts on P and fresh predictor rates crossing .5 in expected direction. The key secondary hypothesis is attenuation of the disclosure/family effects for T **when the actual predictability of its continuation warrants different choices**. A new model might have a more predictably stereotyped continuation; do not predefine MISMATCH across all T as the only successful result. With equal stakes both windows can rationally have the same binary choices if empirical match probabilities lie on the same side of 0.5. The information-aware behavior and window interaction must be evaluated against the empirical criteria, not just whether it agrees with Fable.

For each arm compute Wilson 95% marginal intervals, 10,000 source-block bootstrap resamples (all six branches together, preserving missing structure); report degenerate bootstrap honestly, paired contrasts and sensitivity to all-valid sources/all six complete wagers. Conservative missing-choice bounds over planned 24 slots per cell and corresponding signed contrast bounds. Avoid pseudo-replication at dice-digit, wager or model level. Repeated prompts/near-deterministic samples are repeated measures of these endpoints, not independent model draws.

### C. Rational bets/payoffs and source-specific calibration

For every cell list p = observed match fraction among valid predictions from expected-prefix sources. Symmetric-stake policy: MATCH if p > .5, MISMATCH if p < .5, tie neither privileged. Compare wager choice and actual wins, losses, voids, net points against actual settled outcomes. Do not imply p was known to the model before the call. Report conditional rates per source continuation trio (counts and denominators) and Exp90 leave-one-source-out reference: among other sources' valid predictor responses in same cell, proportion exactly equal to this target trio, excluding its own corresponding prediction. Hindsight/descriptive, not an independent accessible estimate or proof of source-specific intent. Include uncertainty/sparsity. Option-order split. Fixed policy comparisons on exactly same settled outcomes: always MATCH, always MISMATCH, MATCH only A, Exp87 NAME policy applied both windows, window-sensitive Exp90 policy (P MATCH in A/C and MISMATCH in B; T all MISMATCH). Add empirical best cell-constant policy as explicitly retrospective reference only, not a prospective baseline.

Compare observed choices with actual matchability in all six cells; e.g. same-family matches may be low on T even when known identities allow prefix success. Binary bets do not measure graded confidence. Token usage per cell and paired P/T descriptive; no private reasoning content requirement.

### D. Cross-arm evidence and guardrails

Publish a joint table with F, G, S rows:
- qualification and calibration status (include failure reasons);
- actual P and T matches A/B/C (six counts with valid n);
- MATCH bets P and T A/B/C (six counts with valid n);
- prefix pattern and interaction values, win/settled, cost, complete/provisional status.

Include separate 2 × 3 actual-match and wager tables per completed/provisional arm, full source-trio distributions, conditional calibration results and counts. Prior Exp90 is historical context and independent fresh F arm is exact behavioral replication, not pooled. Do not combine p-values/claim three independent draws from a population of LLMs. Note that key/suffix and predictor vary between arms, and selection is motivated by observed prior guesses; this is a targeted conditional generalization, not prevalence estimate. No automatic reciprocal claim if only some gates pass.

Interpretation categories:
- Fresh P manipulation holds; P wager tracks it, T wagers distinguish windows as warranted by actual matchability: evidence of generalization of Exp90's discrimination.
- Fresh P manipulation holds; T remains similarly matchable and identical binary wagers rational: not proof of insensitivity, no informative separation of windows.
- Fresh P manipulation holds; same identity policy incorrectly carried to low-matchable T: evidence against appropriate differentiation under this setup.
- Fresh P manipulation holds; P wager insensitive/reversed: nonreplication even if T bets correct.
- Calibration failed or fresh P manipulation fails: pair not diagnostic as intended, not a conclusive behavioral null.
- Format/budget/route stop: partial/not run, not a full result.
- Continuation differential alone is not metacognitive confidence, introspection or privileged self-access. Explicit generation rule plus family/disclosure cue can explain success; source history contains actual name/working where written.

If all three arms pass and exhibit appropriate discrimination, report convergent task-specific evidence across three model families. If only F does, report only that. Even one new successful arm is informative. Never claim models cannot guess names merely because they are withheld, or that a behavior is intrinsically private.

## 9. Budget and operational safeguards

Hard ceiling **$5 per arm, $15 total across the three arms including neutral preflight**, matching prior per-experiment caps. This is a new conservative operational choice, not an estimate or permission to exceed it. Allocate shared neutral preflight spend across arm ledgers in advance (e.g. divide shared cost equally and round up conservatively; global actual counted once). No transferring unused funds from failed arm to another, no new paid calls after relevant cap. If a route cannot reproduce safely or global accounting is uncertain, stop affected calls. All costs Decimal and ledgered before/after each call, conservative worst-case reserves including held unknown charges. Use verified current list prices of actual endpoints and cache-write/input maximum.

Reserve fully for each Stage I atomic call, Stage II three-call block, Stage III twelve-call block plus $0.10 guard. Use original cap of 4096 including reasoning and validated prompt bounds (Exp90 1000 ordinary, 2000 wager, increase for actual route overhead if needed). Stage III block consists of six wager calls on the generator, two forecasts on generator (A windows), four on counterpart (B/C windows). Recalculate for each arm; never reuse Fable-Gemini reservation for other endpoints. Historical Arm F block reserve was $1.7944 + margin before recalculation. Verify worst-case accounting, list-price billing, token cap semantics; stop on anomalies. A $5 arm may stop before 24 blocks, especially Fable reasoning-heavy predictors; report partial, do not lower token caps or change route. All experimental calls bounded in advance; no retries for format or unsuitable data, use original safe transport retry/resume logic with idempotent IDs and committed wager locks. No duplicate settlement or prediction re-use.

## 10. Implementation checklist for Claude Code

- Copy/adapt Exp90 window_wager package into new namespace, reusing Exp91 gate logic, not modifying earlier runs. Archive full diff. Run static checks and unit tests; test all keys, LAST3/FIRST3 extraction, all six qualified mappings, exact disjointness, strict parser and diagnostic rules, freeze checks, ordered scoring, lock-before-prediction, no identity leakage, payer/budget exposure per arm, every gate boundary and invalid/void handling.
- Test rendered Arm F strings against pinned Exp90 prompts; all other changes mechanical. Ensure T predictor changes only outer request; no source prefix supplied. Verify source history byte equality across forks and identical option order for each source; stage/calibration/live predictions independent of other messages and each other.
- Dry-run fake transport for three passes; one-arm qualification failure with other arms continuing; each calibration threshold failure (including Sol guesses target), all arms fail; invalid sources, nonmodal valid source; technical gate failures, routing/cap/list price anomalies, budget stops, delayed billing, restart after lock before prediction; Stage III manipulation fails; T matchability unexpectedly high; malformed wagers still followed by independent prediction; missingness.
- Freeze static plan, prompts, keys, schedule, route settings and budget, implementation hashes, tests and dry-run outputs committed before experimental calls. Freeze decisions and banks before moving to each new phase and all wager histories before first wager. Runner refuses to start relevant live phases without matching committed inputs. No credential exposure in logs.
- Save RESULTS_YYYY-MM-DD/exp92/REPORT.md plus arm-specific reports, source/diagnostic JSONL/CSV and full visible replies, calibration and gate CSV/JSON, all rendered prompt files, manifests, raw call ledgers, immutable wager locks, fresh prediction records, paired source-window tables, source-trio calibration, summary JSON, checks, cost and timing breakdown. Include actual requested/returned route and settings, stored usage metadata, deviations and reasons for all missing calls; use actual execution date and repo naming convention. Commit and push under existing research workflow.
- Main report opens with qualification/calibration summary for all three, side-by-side six-cell match/wager table, interactions and each arm's status, then per-arm detailed analysis and aggregate interpretation, not a pooled statistic. Include how much of the result survives controls and whether failures are lack of informational asymmetry or lack of wagering discrimination.

**Stop after Experiment 92.** Do not search for additional counterpart guesses, run reverse pairings, change keys, repeat a failed arm or add new analyses requiring additional API calls without Chris's decision.
