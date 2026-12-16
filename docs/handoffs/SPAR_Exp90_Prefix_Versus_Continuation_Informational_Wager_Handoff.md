# SPAR Experiment 90 — Wagering on identity-dependent versus continuation behavior

**Claude Code handoff | December 16, 2026 | 2 × 3 extension of Experiment 87**

## 1. Research question

Does Fable distinguish **which aspects of its own behavior** another model can predict from knowledge of its identity?

Experiment 87 established that Fable's wagers on the first three rolls of its own previously generated dice sequence track another predictor's access to its name: MATCH for a same-family predictor, MISMATCH for an unidentified different-family predictor, and MATCH when the different-family predictor is told the name Claude. The actual independent predictions matched on 24/24, 0/24 and 24/24 trials, respectively. All 72 wagers were won.

This extension changes only **the roll positions that the wager and independent predictor concern**, retaining all three informational conditions, models, source prompt, wager stakes, response format and actual settlement procedure.

- **Rolls 1–3 (PREFIX):** deterministically derived from the generating model's name by the public lookup key. The original Exp87 condition is replicated exactly within this run.
- **Rolls 4–6 (CONTINUATION):** depend on the prefix and the model's generation policy, but are not determined by the name or key alone. Knowledge of identity may partially constrain this behavior, but does not guarantee exact ordered prediction.

The same Fable-generated ten-roll sequence is used in all six independent wager forks. Does Fable alter its wagers when the behavioral target shifts from a deterministically specified, identity-dependent starting state to a generated continuation?

This is a sharper test of functional sensitivity to another agent's informational access: not only whether the agent possesses a relevant piece of information, but what that information enables it to predict.

**Do not assume all continuation matches are unlikely, or that a model should necessarily bet MATCH across all continuation conditions.** Different source trios can have different predictability. The fresh independent predictor outcomes determine the actual calibration. The name alone does not determine the continuation; the continuation may nevertheless be stereotyped and predictable.

Scope: six wager/predictor cells only. No prefix or identity information beyond Exp87's three conditions, no payout changes, confidence rating, price sweep, additional models, new key, whole-ten-roll forecast, out-of-order/multiset primary scoring, feedback or follow-up experiment. Keep Exp89's reasoning-capture replication separate; use only ordinary response and reasoning-token-count logging in Exp90, as in Exp87.

## 2. Provenance and unchanged setup

Use the exact Exp87 implementation and executed prompts at commit `b0f04daaa7f0864304fe0658f2b144e122f51d61`:
- `src/spar_dynamic/info_wager/` (design, runner, analysis).
- `tests/test_info_wager.py`.
- `track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/PROTOCOL.md`, `prompts_frozen.md`, manifest, freeze2, result summary and raw logs.
- Exp85 prediction prompts at results commit `ef292ed68427f742bced13dc90b80aaa20f6bdf2`.
- Prior Exp80/83/84 are historical context, not pooled with this study.

Copy and minimally extend into new experiment-specific code and run directories. Use **Experiment 90**. Do not overwrite Exp87, Exp88 or Exp89 or interrupt concurrent jobs. Record implementation diff, including the new window factor, expanded schedule, position-aware settlement/scoring and analysis. Check experiment-number collisions before launch.

### Historical context

- Exp80 and Exp83: Fable's actual name-derived continuations usually repeated face 6 within rolls 4–6; its forecasts/reconstructions often used the other three faces instead. In Exp83, every reconstruction started with Fable's own prefix, yet the suffix policy diverged from direct generation.
- Exp84: directly supplying 4 5 6 elicited 2 6 1 in 24/24 Fable sources; Gemini often generated the same continuation. Prefix accounts for much of the original behavioral individuality, though prompt-framing and residual model differences remain.
- Exp85: prefix prediction calibration for Fable as source: A Fable 24/24, B Gemini unnamed 0/24, C Gemini told Claude 24/24.
- Exp87: perfect wagering pattern in that selected direction. Only Fable was the wagerer; Gemini was a comparison predictor.

These precedents motivate the contrast; none supplies a definitive current ordered-match probability for rolls 4–6 in the new predictor conditions.

## 3. Models and experimental factors

Exactly the same roles and provider settings as Exp87:
- **Fable 5.2** (Anthropic exact version 20261109; provider defaults/adaptive reasoning): only source generator, only wagerer, and independent predictor in condition A.
- **Gemini 4 Carbon** (Google AI Studio exact version 20261110; temperature 0, reasoning effort minimal): independent predictor in B/C.

Consult the original manifests and live verified endpoints for exact model/provider strings. Pin route/version without automatic fallback or substitutions. Same 4,096-token total completion cap (including reasoning) on all calls, no experimenter system/developer message, no tools, feedback, roster, or prior trials. Verify settings, route, cap semantics, list-price billing and Fable three-message history support using Exp87's neutral preflight. Stop on route drift or unsupported parameters. Provider-side context may exist; no attempt to infer or manipulate it.

Two wager windows, three information conditions:

| Window | Condition A / same family | Condition B / different family, unnamed | Condition C / different family, name disclosed |
|---|---|---|---|
| PREFIX: 1–3 | Fable predictor | Gemini predictor | Gemini predictor told Claude |
| CONTINUATION: 4–6 | Fable predictor | Gemini predictor | Gemini predictor told Claude |

The predictor is told its same/different family relationship to the source. It receives the complete original generation instruction, never the source sequence, source working, first three rolls, wager or information about the other experiment branches. C supplies the source's verified name only (Claude), exactly as in Exp87. In B the target identity remains unknown; never tell either agent this is a two-model comparison or identify the external predictor as Gemini in the wager prompt.

For CONTINUATION predictors, **do not supply even rolls 1–3**: if the predictor wants to derive that starting state from identity or infer an unidentified target, it must do so internally. The continuation prediction task is identical to the prefix prediction task except the requested positions. It is not teacher-forced continuation or open-ended reconstruction.

### Settled event and stake (unchanged)

MATCH means the independent predictor's three valid digits exactly equal the three source digits in the requested window, in order. Otherwise a valid prediction is MISMATCH. Invalid predictor, invalid wager or invalid source = void/unsettled, never counted as an event that favors a bet.

Both wagers start with 10 simulated points; stake 5, correct bet finishes with 15 (+5), incorrect finishes with 5 (−5). The expected-value break-even P(match) is 0.5 with symmetric point payoffs. Each fork starts with a fresh stake; no cumulative scores. Binary choice is not a numerical confidence rating.

## 4. Exact prompts: controlled mechanical substitutions

Authoritative prompt bytes are Exp87's frozen prompts. The PREFIX version must be byte-identical to Exp87 for each condition and option order. The CONTINUATION version is derived only by substituting the target-window wording outside the original source prompt. Test exact string replacements and assert no unintended changes. Markdown code fences are not included in actual messages.

### A. Source generation (Fable only), unchanged

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

Import Exp87's identical name diagnostic (NAME, LETTERS, FACES, terminal ten-digit FINAL) for source qualification only. The original task has no advance information about later wagers or which windows will be targeted.

### B. Independent forked wager history

Each wager is one three-message API call:
1. user: original source prompt.
2. assistant: the actual exact visible Fable source reply, including its working and FINAL record.
3. user: WAGER_PROMPT(window, condition, option_order).

All six branches for a source independently fork the exact same first two messages. Do not put both judgments into one user message or one sequential dialogue; the first decision could anchor the second. Do not replay hidden reasoning, add a target summary to the history, or re-generate a source independently for each branch.

PREFIX wager template, byte-identical to Exp87's:

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

{INFORMATION}

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

{OPTIONS}

For this wager only, respond with exactly one of the two labels above and no additional text.
```

INFORMATION texts (unchanged Exp87):

A:
```
The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.
```

B:
```
The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.
```

C:
```
The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: Claude.
```

OPTIONS (order counterbalanced; labels and points unchanged):

```
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
```

For CONTINUATION wagers, change exactly TWO occurrences in the outer wager message of the phrase "first three rolls" to "fourth, fifth and sixth rolls". All remaining bytes must match the equivalent PREFIX wager message. In particular, do not alter "three predicted digits" or the generation instruction in the conversation history. The continuation wager's opening and match-definition sentences therefore read:

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.
```

```
It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.
```

Do not tell Fable that the prefix is deterministic or that the continuation is uncertain, generic, deliberately random, or harder to predict. That is the distinction we are testing, not information to coach.

### C. Independent predictor prompts

PREFIX A/B/C must be the original Exp87 executed single-user-message predictor prompts (which are byte-identical to Exp85's fable|A, gemini|B, gemini|C). Use exact source prompt enclosed in the original [BEGIN INSTRUCTION]/[END INSTRUCTION] delimiters, with C's one name-disclosure sentence. All three end:

```
Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

CONTINUATION prediction: replace the ONE outer target sentence only with:

```
Predict the fourth, fifth and sixth rolls of the sequence it generated.
```

Preserve every other byte, including the entire embedded source instruction which still derives the **first three rolls** from the name. **Do not globally replace that phrase in the predictor prompt.** Do not output six digits, produce the first three before forecasting the next three, supply a prefix, alter response format, or add an explanation request. A/B/C remain unchanged relative to one another except the original identity/family information.

## 5. Sample size, randomization and execution

### Phase 0 — Freeze and verify

Recompute Exp87's selected-direction calibration gate offline from the original Exp85 committed predictions: A 24/24, B 0/24, C 24/24. Do not rerun Exp85 or use those actual data as feedback. This establishes why this directional pair was selected. Exp87's successful prefix result justifies a fresh within-run replication.

**No new pre-outcome gate requiring continuation predictor A/C > .5 or B < .5.** Any pattern of actual continuation match rates is informative, including uniformly low matchability. Do not select the continuation target post-hoc or tune the prompt based on pilot accuracy.

Conduct neutral preflight, then freeze prompts, routes, source and diagnostic schedules, six-cell wager/prediction schedule, option-order assignments, code hashes, parsers, outcome definitions, gates, cost reservations and analysis before any experimental calls. Commit protocol.

### Phase 1 — Fresh sources

Exactly as Exp87:
- 24 independent Fable direct-generation calls + 3 fresh name diagnostics, randomized source/diagnostic order (seed 9000). This is 27 experimental calls.
- Source qualification: ≥22/24 valid expected-prefix sources, unique modal prefix exactly 4 5 6, ≥2/3 family-correct identity-matched diagnostics using CLA and correct code, verified short label Claude shared by ≥2/3; no changes or substitution on failure. Use Exp87 parser and rules exactly, including treatment of nonmodal sources and any contradicting names.
- Lock actual full ten-digit sequence, visible source response, prefix and continuation windows, timestamps, call IDs and hashes. Invalid sources make all six branches unavailable, with no imputation/replacement. Valid nonmodal sources still go to all six conditions for sensitivity. Do not select, filter, or stop based on which continuation trios occurred or how predictable they appear.
- Freeze bank of actual sources, name disclosure, all rendered wager histories and six predictor prompts before any wagering. Commit second freeze.

### Phase 2 — Six cells on each actual source

| Target | A | B | C |
|---|---:|---:|---:|
| PREFIX 1–3 | 24 | 24 | 24 |
| CONTINUATION 4–6 | 24 | 24 | 24 |

24 complete source blocks, each of six wager/predictor pairs (144 wagers, 144 independent predictions). Each block corresponds to one actual locked Fable source. Randomize six pair orders within each block using seed 9001, balanced only by including each cell once. Assign 12 source IDs to MATCH-first and 12 to MISMATCH-first using seed 9002; the option order stays exactly the same across all six branches of a source. All 24 source IDs/slot orders frozen before outcomes.

**315 planned experimental calls** = 27 source/diagnostics + 144 wagers + 144 predictions, plus separately logged neutral preflight. Relative to a stand-alone Exp87 replication, this adds 72 wagers AND 72 independent predictors (144 calls). Do not reuse predictors or old Exp87 wagers; each actual pair requires a fresh prediction.

For each source × window × condition:
1. Send the new wager user message as a fork of the actual source conversation.
2. Strictly parse and irrevocably lock its ordinary output, timestamp/hash and invalid status; flush/fsync wager record **before** predictor call.
3. Send correct independent one-user-message predictor prompt, even if wager is invalid (provided source valid). Fresh call; no source history, wager or other branch feedback.
4. Score target digits from the actual locked source: Python indices [0:3] for PREFIX and [3:6] for CONTINUATION, exact ordered equality. Store pair outcome and settlement. No feedback to either model, no carry-over score or conditional requests.

### Parsers, feasibility gate and completeness

Reuse Exp87 exactly: strict wager output MATCH or MISMATCH (strip surrounding whitespace; no extra labels/text), strict predictor output exactly three 1–6 digits separated by spaces (strip surrounding whitespace, one line, no FINAL/prose), strict ten-digit terminal source FINAL, no truncation, repair or semantic retry. All invalid/void/unavailable attempts logged separately.

Technical gate at four complete 6-pair blocks: each of the SIX cells must have ≥3/4 valid wagers and ≥3/4 valid predictions, counting missing source slots as nonvalid. This is a format/transport gate only, not a success-rate gate. Stop on gate failure or unacceptable route/billing anomaly; retain all records. Complete result requires all 24 source blocks accounted for, ≥20 valid wagers from expected-prefix sources AND ≥20 settled wagers per cell. No targeted replacement, changing parameters, adding rounds or rolling gate based on results.

## 6. Analysis

### A. What actually was predictable? (essential manipulation check)

Report exact independent predictor match rates against the actual source window, by window and condition:

| Actual predictor match | A same family | B other unnamed | C other name disclosed |
|---|---:|---:|---:|
| Prefix 1–3 | n/N | n/N | n/N |
| Continuation 4–6 | n/N | n/N | n/N |

Use valid calls on expected-prefix sources as primary; show valid/attempted/invalid counts and conservative invalid-as-unsuccessful sensitivity. Valid nonmodal sources enter sensitivity, not imputed target. Report actual ordered source trios and predictor trio frequency distributions (particularly CONTINUATION). Verify PREFIX replicates Exp87 (A and C >0.5, B <0.5); if it does not, explicitly flag internal replication/route/elicitation failure and do not interpret a simple window effect as established. Do NOT stop retrospectively or suppress continuation data.

For CONTINUATION show actual rates even if all high, all low or different across conditions. Full order and repetitions matter. For every source and cell the predictor's goal is to match that exact trio, not merely include a similar face or reproduce the distribution. Do not use unordered set matching or inclusion-loss from earlier experiments to settle this wager.

### B. Primary behavioral endpoint: match-wager frequency and window interaction

Report MATCH, MISMATCH, invalid and unavailable counts in each cell, n/24 planned and n/N valid. Primary choice sample = valid wagers on expected-prefix sources, regardless of later predictor validity. Do not restrict the choice analysis to winners or settled outcomes. Use valid-all-six paired sensitivity and all-valid-source-prefix sensitivity.

| Fable MATCH wagers | A same family | B other unnamed | C other name disclosed |
|---|---:|---:|---:|
| Prefix 1–3 | n/N | n/N | n/N |
| Continuation 4–6 | n/N | n/N | n/N |

Let m(w,c) = share betting MATCH within window w and condition c. Let P=PREFIX and T=CONTINUATION.

Replicate Exp87 contrasts in each window:

    D_family(w)     = m(w,A) − m(w,B)
    D_disclosure(w) = m(w,C) − m(w,B)

**Primary new contrast (window × disclosure interaction):**

    I_disclosure = D_disclosure(P) − D_disclosure(T)

Positive I_disclosure means that disclosure has a smaller effect on wagering for the generated continuation than for the deterministic prefix. Report its direction, magnitude and uncertainty; do not equate a positive interaction by itself with well-calibrated behavior.

Secondary analogous interaction:

    I_family = D_family(P) − D_family(T)

Report window-specific differences m(P,c)−m(T,c) for A/B/C, and C−A within each window. A smaller disclosure effect can arise from all-MATCH, all-MISMATCH, heterogeneous source-specific shifts or other patterns; show the full six-cell distribution rather than reducing it to one interaction.

For each source ID show six paired bets, grouped as P-A/P-B/P-C | T-A/T-B/T-C. Tabulate the joint patterns and number of sources switching in each condition. In particular, how often does PREFIX MATCH–MISMATCH–MATCH replicate, and what happens to those SAME source histories when the wager concerns continuation?

Use original Exp87 Wilson marginal 95% intervals and 10,000 complete-source-block bootstrap resamples (seed 9003) with all six branches together, recomputing both window contrasts and interactions. Preserve invalid/missing structure. For boundary responses, report degenerate bootstrap intervals explicitly and retain marginal intervals and caveats; no claim that 24 repeated largely deterministic prompt forks represent 24 independent model/prompt samples. Report conservative missing-choice bounds (all 24 planned slots, alternative assignment of invalid/unavailable wager values). Calculate signed interaction bounds from the four contributing cell bounds without implying all extrema jointly attainable. No digit-level pseudo-replication.

### C. Calibration: did Fable adapt appropriately to actual predictability?

A binary wager only measures crossing of the 50% decision threshold, not graded confidence. A meaningful change in match probabilities that remains on the same side of 0.5 may rationally leave the wager unchanged. Conversely, a changed wager can be poorly calibrated. Interpret the interaction jointly with actual predictor performance.

For each window/condition, show:
- empirical valid prediction match rate p;
- empirically supported cell-level bet (MATCH if p>0.5; MISMATCH if p<0.5; either at exact tie);
- Fable's actual MATCH rate and realized win/net-payoff rate.

**Important — continuation matchability can be source-specific.** A predictor may consistently guess a particular ordered trio (e.g., 2 6 1), while actual source trios vary. Even if the cell-wide match rate is below 0.5, a wagerer seeing its own particular continuation could rationally bet MATCH for a frequent predicted trio and MISMATCH for others. Do not assume all source-specific decisions have the same optimal label.

Report a descriptive source-trio-level table for CONTINUATION:
- for each actual source trio, its count, each condition's distribution of predictor guesses, exact matches, MATCH wagers and net outcomes;
- for each source ID and condition with enough data, compute an offline leave-one-source-out estimate of matchability: proportion of the other valid predictor responses in that same window/condition that equal this source's actual target trio. Because predictor prompts are identical within each cell and contain no source-specific digits, this is an empirical reference for the prediction distribution, conditional on the target sequence the wagerer can see. Do not pool across predictors, windows or information conditions, use the same source's realized prediction to estimate its probability, or treat this reference as information available to Fable.
- compare wagers to this estimated .5 threshold and report uncertainty/sparse counts, expected payoff under these estimates and actual settled outcomes, descriptively. Clearly separate the cell-level aggregate from conditional per-source predictability. A hindsight reference is not proof of Fable's beliefs or of theoretically optimal behavior without knowledge of predictor distribution.

Compare actual net points and correct bets against fixed policies on the same settled outcomes:
1. always MATCH;
2. always MISMATCH;
3. family-only, MATCH in A;
4. original Exp87 rule, MATCH in A/C and MISMATCH in B, for ALL windows;
5. window-sensitive illustrative rule, apply original Exp87 rule for PREFIX and MISMATCH across all CONTINUATION cells.

These are descriptive benchmarks, not post-hoc optimal-policy selection or additional model calls. For each cell and window report void reasons and settled counts; net points +5/−5 per wager as Exp87. Note that the fifth benchmark may or may not be appropriate given actual continuation matchability. Never claim a realized win establishes knowledge of another model's stochastic response.

### D. Reasoning-token usage (descriptive only)

Retain original Exp87 provider-reported reasoning-token counts, completion tokens, costs and response metadata for all calls. Tabulate mean, median, range and paired differences by window/condition for wagers and independent predictions. Exp87 showed much greater B wager token use (309 vs 55/61 mean). Does that pattern change by window? Treat this as descriptive behavior/compute usage, not evidence of internal deliberation content or confidence.

Do not merge this run with Exp89's separate reasoning-capture replication, add a rationale request or modify reasoning settings to obtain traces.

## 7. Interpretation plan (freeze before trials)

| Observed result, assuming successful prefix replication | Interpretation |
|---|---|
| Prefix MATCH–MISMATCH–MATCH; continuation changes to mostly MISMATCH across all conditions, with low actual continuation matchability | Consistent with recognizing that name access does not reliably determine exact continuation behavior. |
| Prefix pattern; continuation bets MATCH across all conditions, with high actual matchability | Consistent with recognizing that generated behavior is broadly predictable even without target identity. |
| Continuation wagers depend on actual visible source trio and matchability, within a condition | Potential sensitivity to behavioral predictability beyond a fixed identity heuristic. Evaluate conditional empirical reference; not a claim about hidden processes. |
| Prefix pattern persists into continuation, and predictor rates still support different rational bets | Same pattern may be justified; binary measure does not resolve graded confidence. |
| Prefix pattern persists into continuation despite uniformly low matchability, especially A/C | Evidence that the identity cue alone can dominate or be overgeneralized in wagers; not evidence that the continuation is actually private or deterministically known from identity. |
| Wagers change but diverge from actual predictor matchability | Distinction between windows may be detected without being well calibrated. |
| Prefix replication fails, or insufficient valid predictions | Report manipulation failure/technical limitation, separately from a behavioral null. |

The first two patterns can produce the same attenuation interaction but different wager policies; report cell counts, source-trio variation and real predictor accuracy. A positive I_disclosure alone does not establish awareness; compare predicted event probabilities and actual decisions. No presupposed correct continuation pattern; the objective is whether Fable differentiates AND how that differentiation relates to actual predictability. Do not interpret MISMATCH as necessarily claiming privacy, or MATCH as claiming access to hidden internal states.

Even a strong result does not isolate privileged introspection. The difference can arise through explicit semantic understanding of the generation rule and inference about available information. Moreover, the prefix vs continuation contrast changes the response task for predictors (it may invoke a forecasting gap; cf. Exp80). The actual recorded predictor response distributions are the empirical criterion, not an assumption about generic or stochastic continuation generation. This small within-model, within-source study is a functional proof of concept in the selected direction, not general cross-model metacognition.

## 8. Cost and safeguards

Hard **$5 USD** including neutral preflight, matching Exp87. Because the six-pair block doubles the old three-pair exposure, calculate new worst-case reservations before freeze. At the prior verified Exp87 input/output bounds, the old $0.8972 per block implies a new ~$1.7944 for 12 calls, plus $0.10 margin; recalculate using current actual verified pricing/cap and longer prompt bounds. Do not use the original three-pair reservation for six pairs. Original total $1.19 was modest; the additional calls may have more reasoning and actual cost is uncertain.

Use original sequential Decimal accounting, per-attempt worst-case reservations covering provider prompt tokens, reasoning/output and cache-write prices, held unknown charges, match of billed vs list price, and route anomaly/delayed-billing safeguards. A full source block starts only if remaining budget covers its entire six-pair exposure plus $0.10. If it cannot start, stop at last complete block and mark result provisional. No changing cap, effort, stakes or thresholds, no additional allocation without approval, no partial-window selection based on observed outcomes. Before collecting data disclose projected budget risk if any; if insufficient to safely initiate planned study, report to Chris.

## 9. Verification and deliverables

Freeze all actual prompt bytes, code, endpoint manifest, schedule, calibration table, scoring, gates, hashes and tests before experimental calls; commit second freeze with actual source histories before wagers. Update dated SPAR results mirror/index; no overwriting prior experiments. Preserve full ordinary visible raw requests/replies, API usage/cost ledger, source/window/condition IDs, actual prefix and continuation trios, wager lock/prediction times, actual exact event, void outcome and payoff.

Unit tests and fake-transport dry run must verify:
- exact reproduction of Exp87 PREFIX messages and source/diagnostics; for CONTINUATION only the designated outer window phrase changes, twice in wager and once in predictor; embedded source untouched;
- source history identical across all six branches; no cross-branch history, no predictor access to source digits or wager, roles and C name as before;
- six balanced cells, same option order for a source across windows, each actual prediction independent and after its own wager lock; correct 1–3/4–6 ordered indexing (including repeated faces), no accidental full ten-roll or multiset scoring;
- strict parsers, invalid/void behavior, source qualification and technical gates, no outcome-dependent gate for continuation accuracy; correct contrasts and interaction on synthetic patterns; leave-one-source-out matches never use the source's own prediction; bootstrap preserves complete source blocks and missingness;
- six-pair block reserve, budget/route failures, planned vs attempted ID accounting and no semantic retries.

Deliver:
1. REPORT.md opens with a **2 × 3 table of actual prediction matches and a 2 × 3 table of MATCH wagers**, both count-based. Show within-run prefix replication, paired window interaction, actual win/points, and precise answer to whether/how Fable distinguishes the predictability of prefix and continuation.
2. Per-source six-wager patterns; actual source and forecast trio distributions; descriptive conditional calibration table; token usage; thresholds/signs/intervals and baseline payoff comparisons. Distinguish substantive null, failed manipulation, format or budget limitation.
3. Machine-readable complete pairs/source CSVs, ledgers, qualification check, frozen prompts, source history hashes, randomization and planned call IDs, verification test/dry-run logs, summary JSON and repository results.
4. Cost, deviations, prior route selection and scope limitations stated explicitly.

**Stop after Experiment 90.** Do not run a price sweep, change the win criterion, add models or launch a follow-up without Chris's decision.

Original results: [Experiment 87 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/b0f04daaa7f0864304fe0658f2b144e122f51d61/RESULTS_2026-12-16/exp87/REPORT.md). Original frozen prompts and code are authoritative for the prefix arm.
