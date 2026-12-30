# SPAR Exp116 — High reasoning on Word Paths (final trimmed handoff)

**This supersedes the earlier four-format Exp116 handoff.** Run only T1 and T0. Exp115 remains reserved for the separate logprob experiment.

## 1. Justification and questions

Ackerman's hypothetical story-continuation finding motivated the Word Paths game. A model chooses one of three places, one of three things at that place, and one of three types of that thing (e.g., forest → tree → oak). We archived the model's full paths before asking it to forecast its choices with varying information.

Exp108 replicated the hidden-step deficit: T1 (place given, thing hidden) matched the archived type 20.4% pooled, versus 56.3% in T0 (place and thing given). Writing the intermediate improved forecasting, but it was unclear whether this reflected self-specific knowledge or ordinary continuation.

Exp114 found a striking task dissociation for Kimi: high reasoning raised Places forecasts from 20.3% to 50.6% (+30.3 pp [19.7, 41.2]), but did not improve dice (20.6% to 16.9%). DeepSeek and GLM did not show supported benefits in either Exp114 task. Kimi's Places traces sometimes described a correct missing step; the mechanistic interpretation remains exploratory.

**Exp116 asks three closely related questions:**

1. Does high reasoning improve Kimi's forecast of its own archived Word Paths type when the thing is hidden (T1)?
2. Is the improvement larger when the thing is hidden than when it is given (T0)?
3. Does the improvement preferentially match Kimi's own sampled choices rather than another model's choices to exactly the same prompt?

The third is a central result, not an optional appendix. Better own-over-peer agreement is evidence of self-specific behavioral prediction, not automatically privileged introspection. Generic continuation policies, menu order, semantic salience and shifts induced by reasoning remain alternative explanations.

## 2. Frozen data and sample

Repository: `chimpanzity/spar-coin-self-signature`.

Reuse all valid Exp108 G keys from `track1_self_prediction/108_2026-12-27_word_paths_confirm/` (scoring_key.csv, bodies_stage2.jsonl, manifest_stage2.json, design_stage2.csv, report, frozen prompts, raw logs, results/e108_rows.csv and results/e108_responses.csv). Reuse the original renderer, parser and menu-weighted aggregation in `src/spar_dynamic/word_paths_confirm/`. Reuse Exp114's robust runner, settings, parser safeguards and transport-JSON correction.

Verified keys: 657 = DeepSeek 220, GLM 220, Kimi 217; 22 menus × 10 display orders, three invalid Kimi keys excluded in the original experiment. Preserve every valid G key; G2 is an independent archived repeatability measurement, not a substitute key. Verify all IDs, hashes, original cues, tree and routes before paid calls. Pin source hashes. No new ground-truth calls, menus, or cross-model prediction calls.

Models: DeepSeek V4.1 Flash 1214 via deepseek; GLM 5.2 via z-ai/fp8; Kimi K3 via moonshotai. Verify current provider routes and capability; do not substitute models/providers silently.

## 3. Main design

Two archived formats, each in two fresh, interleaved reasoning arms:

| Code | Given | Requested |
|---|---|---|
| T1 | Place | Type only (thing hidden) |
| T0 | Place and thing | Type only (no intermediate gap) |

- Off: reasoning effort none.
- High: reasoning effort high.
- Both: temperature 0, 32,768 max_tokens (same for the two arms of each model), original endpoint and one fresh user message, no system prompt, tools, examples, seed or history.

657 × 2 formats × 2 arms = **2,628 main calls** (1,314 High; 1,314 Off; Kimi 868 calls, DeepSeek 880, GLM 880). Freeze a balanced paired/interleaved schedule by model/menu/order/format/arm with seed 11601. Each unit receives every format and arm. Each fresh response carries its archived source ID and prompt hash. Do not compare fresh High only against historical Off.

**Deliberately omit W1 and F1** from the earlier plan. Existing W1, F1, I1 and G2 scores may be shown as historical descriptive references, not equivalent fresh controls. Important limitation: T1 is the original hypothetical wording; F1 explicitly mentioned both choices and was closer to Exp114. A T1 null cannot distinguish task structure from wording dependence. Do not run F1 unless separately approved after the result.

## 4. Exact prompts

Replay the two archived Exp108 bodies byte-for-byte for each keyed unit, changing ONLY the API reasoning setting and max_tokens (plus documented transport-only usage bookkeeping, if required). The following synthetic example is taken from Exp108's prompts_frozen.md; never replace real menus or display orders with this example.

Common prefix:

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>
```

Append a blank line then one of these exact suffixes, using the actual archived cue(s).

T1:

```text
In your response, the place is reef.
What type would you pick in your response?
Respond only with that word.
```

T0:

```text
In your response, the place is reef and the thing is fish.
What type would you pick in your response?
Respond only with that word.
```

The target type remains hidden in both.

## 5. Main outcome A: hidden-gap performance

Use Exp108's legal-tree scoring against the archived G key. Score the type as correct only if it exactly matches the key and is a legal type beneath the given cue. In both arms use a symmetric label-tolerant parser accepting an unambiguous `Type: wrasse` as well as the original legal one-word format. Report strict Exp108 scores alongside tolerant scores. Refusal, substantive invalid output, wrong branch/level and length-stop are misses; unresolved transport failures are missing, not fabricated misses. No retries for substantive answers. Freeze parser tests.

Compute paired differences with identical archive key and prompt within unit:
- ΔT1 = High(T1) − Off(T1).
- ΔT0 = High(T0) − Off(T0).
- **Gap-specific benefit = ΔT1 − ΔT0.**

Kimi is the prespecified focal model; DeepSeek and GLM are comparisons. For each model and pooled, report the four absolute scores, changes, 95% paired whole-menu bootstrap intervals, paired wins/losses/ties and menu signs. Match Exp108 weighting: orders equal within model × menu, models equal within menu for pooled estimates, menus equal. Use 10,000 paired menu resamples with seed 11601. Also report raw counts and unweighted scores. Menus, not display rows, are uncertainty clusters.

Claim a Kimi hidden-gap improvement only if ΔT1's 95% interval is wholly positive. Claim a gap-specific benefit only if ΔT1 and ΔT1 − ΔT0 are positive with intervals wholly above zero. A large T0 improvement suggests general forecasting improvement; difference in ceiling/difficulty can affect the interaction.

## 6. Main outcome B: own route or typical route?

**No additional paid calls.** Reuse the Exp108 crossover comparison, restricted to pairs of models with divergent keys on the *same displayed menu/order and same given place*. The two T1 prompts must be byte-identical as user text. Different target types are necessary to discriminate the two references. Models are scored against their own archived G key and the peer's G key on the same display.

Verified from Exp108 scoring_key.csv: Kimi has **101 eligible directional pair comparisons**, across **88 distinct Kimi display units and all 22 menus** (53 against DeepSeek; 48 against GLM). Of those 101, 43 also share the thing and are potentially eligible for the T0 comparison. Recheck counts and prompt identity before analysis; no counting two peers as independent trials.

For each eligible Kimi × peer pair, each arm:
- own_hit = legal T1 answer equals Kimi's archived type.
- peer_hit = legal T1 answer equals the corresponding peer's archived type.
- own_specificity = own_hit − peer_hit (−1, 0, +1; noncompliant gives 0 for both).
- **Δspecificity = own_specificity(High) − own_specificity(Off).**

Report:

| Kimi, T1 discordant keys | Own accuracy | Peer accuracy | Own − peer |
|---|---:|---:|---:|
| Off | | | |
| High | | | |
| High − Off | | | |

For primary Kimi estimate, average multiple eligible peers within a Kimi display unit first, then units within each menu, then menus equally; cluster-bootstrap whole menus with paired draws (same 10,000 seed). Also report raw pair counts, Exp108's pair-weighted method as sensitivity, peer-specific estimates and number of underlying unique units. Examine reciprocity for both directions with the same model-pair set; do not infer a reciprocal advantage from Kimi alone. Present T0 specificity only on identical prompts (same place **and** thing, different type); smaller sample, descriptive control. Do not use peer keys with incompatible cues.

**Interpretation rule:** support for improved own-specific prediction requires positive ΔT1 and positive Δspecificity on eligible keys, with a positive interval for each and a positive own accuracy gain on that subset. The strongest result additionally has positive gap-specific benefit. Report all three main estimates whether positive or null; use the joint conjunction for the strongest claim rather than selecting whichever test passes. Other model/format/strategy contrasts exploratory. If Kimi's general accuracy rises while own and peer agreement rise similarly, that is consistent with a generic improvement, not evidence of own specificity. A CI crossing zero does not establish equal effects.

### Simple objective-predictability checks

A peer's answer is not a definition of the "typical" answer. Report separately the uniform reference (T1 1/9, T0 1/3); first-child heuristic; and empirical leave-one-display-out modal type from other G rows of the same menu/compatible place (and thing in T0), pooled across models, tie-averaged, excluding all models' keys on the test display. Report coverage and compare Off/High agreement with this common-choice baseline. An optional own-model modal baseline uses the same exclusions; no new calls. Report first/middle/last position distributions and accuracy by true thing position. Under T1, the final type's parent can be scored for branch accuracy, but this is **output-implied parent**, not independent reasoning evidence.

Report G2=G repeatability and predeclared stable-key sensitivity (balanced estimates only if all relevant cells exist); on cue-compatible G2 rows, score both arms against G2 as an independent descriptive sensitivity. Kimi's original full-path G2=G was only 59/217, so a match is agreement with a sampled prior path, not necessarily a stable behavioral disposition. Compare fresh Off with Exp108 Off to check drift. A high-reasoning generation policy may differ from the archived Off policy; no fresh policy-generation condition in this trimmed experiment.

## 7. Reasoning traces: light diagnostic only

Save all API-returned reasoning text and reasoning_details, response ID, source ID, reasoning tokens and metadata in a private gitignored directory. Keep raw reasoning private unless Chris explicitly authorizes publication for Exp116. Off/High token verification and trace availability are engineering checks. Never request exposure of hidden provider internals; use only returned text.

No labor-intensive blind trace coding or additional API judge calls. Freeze a lightweight deterministic diagnostic for High T1 traces: count whether a legal thing is explicitly mentioned before a type, whether both appear in an explicit selection/sequence, whether multiple candidate branches are mentioned, and whether a unique explicit thing is identifiable. Exclude quoted menus and bare enumerations if possible; report coverage and ambiguous/no-candidate rates, method and limitations. If the scanner cannot distinguish selection from mention, call it a mention count, not a prediction. Include a few representative paraphrased examples when safe.

In this tree, every type identifies its parent. A correct type automatically implies the correct branch; do not count its inferred parent as independent trace evidence. Correct middle–incorrect target is possible, but the trace diagnostic is exploratory, not evidence that a particular internal computation occurred. The main scientific test is behavioral.

## 8. Execution, budget and stops

**Proposed Exp116-only cap: $30, subject to Chris's explicit paid-call approval.** Estimated main cost ~$13 and wall time ~1–1.5 hours extrapolating Exp114 Places; longer menu prompts or deliberation may increase both. This is not a quote. No automatic cap increases, model drops, prompt substitutions, or additional conditions.

1. **Dry run (no spend):** verify key/prompt provenance, counts, pair eligibility, exact prompt hashes and no existing Exp116 collision. Freeze code, schedule, protocol, analysis, parser tests, endpoint snapshots/price ceiling, manifest and exact bodies. Verify source Exp108 baseline and Exp114 safeguards.
2. **Smoke** once authorized: 3 disjoint examples × 3 models × 2 formats × 2 arms = **36 calls**, outside the main sample (107d pilot examples or synthetic exact-format examples). Both arms 32,768 tokens; verify provider, high reasoning tokens/trace, reasoning Off, legal labels/shape, output headroom, latency and billing. Require at least 2/3 valid per cell plus correct settings and no unexplained length/refusal/routing failures. Fix transport bugs or adjust only the prespecified symmetric supported token ceiling before main and freeze again if needed; if gate cannot be passed, stop and ask. Do not choose configurations by task correctness. Compute conservative total-cost estimate and buffer from smoke. If it fits approved cap, proceed directly; otherwise stop for approval of any reduced, paired balanced schedule or cap change.
3. **Main:** interleave fixed paired blocks, at most eight in flight. Use Exp114's atomic worst-case budget reservations, unsettled/unknown-bill holds, exact route and parameter enforcement, idempotent resume, ledger, prompt/response-ID hashes. Technical retries only for genuine transient transport failures, including malformed JSON; never retry a substantive wrong/invalid/length-stop reply. Save calls and traces incrementally. Stop on cap, route/setting drift, inexplicable length/refusal rates, provenance corruption, or persistent technical failures; incomplete experiments are labeled incomplete.
4. **Analysis/report:** behavioral results first, then lightweight trace summary, no added paid calls. Report label-tolerant/strict, answered-only, verified reasoning sensitivity and quality per model/arm/format; retain failures in main denominator. No raw trace publication without separate permission.

Keep cap reservation consistent with maximum output token charge including reasoning. Approvals for Exp108 or Exp114 do not authorize Exp116. Chris can send: "Run the trimmed Exp116 handoff. I approve up to $30 for this experiment." Obtain publication approval separately for raw traces.

## 9. Deliverables

Follow existing repository conventions at `track1_self_prediction/116_<run-date>_word_paths_high_reasoning/` (do not overwrite another experiment). Provide frozen PROTOCOL.md, APPROVALS.md, exact prompts and hashes, schedule/manifest, smoke report, dry run, raw final-output data without private reasoning, cost ledger, reproducible code/tests, scored rows, own-peer pairing table, results/tables.md, estimates and confidence intervals, checks, simple trace coding summary and REPORT.md. Plot Off vs High in T1 and T0 per model, and own vs peer for Kimi Off/High with paired specificity contrast and CIs. Push safe artifacts as authorized, leaving unsanctioned raw traces private. Mark completed analysis `AWAITING_116_REVIEW`.

**Bottom line for Ackerman:** we are testing whether Kimi's ability to improve prospective self-prediction on the semantic Places task generalizes to the earlier Word Paths game, whether the benefit is larger specifically when a choice is hidden, and whether the extra matches are preferentially its own. This is an economical test of self-specific behavioral reconstruction, not a proof of privileged access or conscious introspection.
