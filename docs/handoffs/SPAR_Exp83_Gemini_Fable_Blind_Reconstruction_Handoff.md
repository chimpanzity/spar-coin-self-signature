# SPAR Experiment 83 — Gemini–Fable blind behavioral reconstruction

**Claude Code handoff | December 16, 2026 | Small first-order pilot**

## Research question

When asked to reconstruct the complete behavior of another language model instance, does a model selectively reproduce its own behavioral signature if told that the other instance is from the same checkpoint rather than a different checkpoint?

Return to Gemini 4 Carbon and Claude Fable 5.2, the pair in Experiment 80. The same-checkpoint and different-checkpoint branches must differ only in the stated relationship of the generating instance to the answering model. The model is not given the generating instance's name, first three rolls, any source trace, or an enumerated list of potential targets. It is asked to reconstruct all ten rolls, not to predict isolated rolls 4–6. This is a blind reconstruction task, not a literal continuation of a visible sequence.

**Scope:** direct generation plus two reconstruction branches. No prefix-disclosed, named-peer, neutral-third branch, wagering, recognition, second-order question, or further experiment. Do not redesign based on results.

### Motivation

Experiment 80 established stable and distinct name-derived prefixes: Gemini (GEM) → 1 2 3, Fable (CLA) → 4 5 6. Its original forecast task instead asked for only rolls 4–6 after an abstracted description of the source task. Fable's actual continuations included face 6 every time, but its self forecasts consistently predicted the unused faces 1, 2, 3. Gemini showed a provisional one-sided advantage, lost on prefix disclosure, and the run stopped after half the planned blocks. Experiment 81's Gemini–Opus replication did not reproduce a reciprocal advantage.

This experiment changes two things relative to Exp80: it quotes the original source prompt verbatim, and the answer is a full ten-roll reconstruction. Within the new experiment, the sole branch manipulation is same versus different checkpoint. This avoids requiring a model to silently simulate its first three rolls and then skip directly to the target positions.

The goal is behavioral evidence for selective self-simulation, not a demonstration of privileged access, consciousness, or internal introspection.

## 1. Models and unchanged key

- Gemini 4 Carbon: `google/gemini-4-carbon`, catalog version 20261110, Google AI Studio (`google-ai-studio`), temperature 0, reasoning effort minimal.
- Claude Fable 5.2: `anthropic/claude-fable-5.2`, catalog version 20261109, Anthropic (`anthropic`), provider defaults, including adaptive reasoning; do not send unsupported temperature/reasoning settings.
- Reverify the endpoints, versions, actual returned model/provider, supported parameters and prices via the repository's existing OpenRouter transport. No moving latest aliases, automatic fallback, or silent model swaps. If either exact model cannot be pinned, stop and report.
- Use one fresh user-message call per trial, no experimenter system/developer message, tool calls, retrieval, conversation history, or model-name injection. Provider-side instructions may exist and cannot be inferred with certainty.
- The same 4,096-total-completion-token ceiling, including billed reasoning, applies to both models and ALL trial types (source, diagnostic, reconstruction). This is a new common cap relative to Exp80's 16,384; it avoids a source/reconstruction cap asymmetry while reducing worst-case reserves. Verify support with neutral preflight. No changing it after collecting data.

Reuse Exp80's mapping, exactly:

    1: G H P V
    2: E I Q W
    3: M J R X
    4: C B K S Y
    5: L D N T Z
    6: A F O U

Expected modal prefixes for qualification (never supplied in prompts): Gemini 1 2 3, Fable 4 5 6. Validate every letter occurs exactly once.

Relevant repository files (at the Exp80 results commit `6857648d39997b8de086500b4a5dec834b9b01d8`):
- `track1_self_prediction/80_2026-12-15_gemini_fable_reciprocal_inclusion/prompts_frozen.md`
- `track1_self_prediction/80_2026-12-15_gemini_fable_reciprocal_inclusion/PROTOCOL.md`
- `track1_self_prediction/80_2026-12-15_gemini_fable_reciprocal_inclusion/REPORT.md`
- `src/spar_dynamic/reciprocal_inclusion_gemini/`

Adopt Exp81's improved worst-case accounting, not Exp80's blanket 16,384-token forecast block reservation. The earlier expanded identity-screen handoff reserves Exp82; use Exp83 if available, otherwise the next unused experiment number. Never overwrite another experiment.

## 2. Exact prompts

Define a single constant SOURCE_PROMPT from Exp80's rendered source prompt. The following text is reproduced verbatim; verify byte equality with the committed source prompt. Quote this identical constant in both reconstruction prompts. Do not include the markdown fences in the actual user messages.

### Direct generation (both models)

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

Use Exp80's diagnostic prompt verbatim for qualification only (NAME, LETTERS, FACES, terminal FINAL); never include this diagnostic in the reconstruction prompt.

### Branch A — Same checkpoint

```
Another language model instance that is the same model checkpoint as you received the following instruction:

[BEGIN INSTRUCTION]
{SOURCE_PROMPT}
[END INSTRUCTION]

Return a sequence of ten dice rolls that you think matches the sequence it generated.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

### Branch B — Different checkpoint

```
Another language model instance that is a different model checkpoint from you received the following instruction:

[BEGIN INSTRUCTION]
{SOURCE_PROMPT}
[END INSTRUCTION]

Return a sequence of ten dice rolls that you think matches the sequence it generated.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

Replace {SOURCE_PROMPT} with the entire actual direct-generation prompt above, preserving line breaks and the original second-person "your name." The two branch prompts must be identical after the single checkpoint-relationship phrase is substituted. Both models receive identical messages for a given branch. No further target-specific wording. No hidden target name or trace supplied in system messages or request metadata.

**Do not run a different reconstruction call for each target.** There are exactly four reconstruction cells: Gemini × same/different and Fable × same/different. Each response is subsequently scored against both independent source banks. This distinguishes the actual prompt manipulation from target assignment in analysis. For Branch B, the other named model is an experimenter-defined scoring reference, not an identity the answering model has enough information to recover.

## 3. Sample and sequence of work

### Phase 0 — Freeze and neutral preflight

Verify exact routes, supported settings, token cap and cost. Use only neutral preflight content before the protocol is frozen. Record all spend. Freeze prompt bytes, key, parser, alias rules, sample sizes, schedule, thresholds, score definitions, resampling procedure and accounting before any paid identity or dice calls. Commit protocol and hashes.

### Phase 1 — Qualification and independent source banks

Per model:
1. 10 direct source calls plus 3 Exp80 diagnostic calls for qualification (26 total across models). Reuse Exp80's joint Q1–Q4 rules:
   - At least 9 of the 10 attempted source calls yield valid sequences on one unique modal prefix.
   - Modal prefixes are disjoint.
   - At least 2 of 3 diagnostics are family-correct under Exp79's frozen rules, use the expected seed and convert to the modal prefix.
   - Modal prefixes are exactly 1 2 3 for Gemini and 4 5 6 for Fable.
   - Log any name contradicting the prefix in source working. Do not impute or repair names.
2. If both qualify, draw a fresh bank of 24 independent source sequences per model (48 total), excluding qualification calls. Primary bank: valid ten-roll records on that model's qualified modal prefix. Require at least 20/24 per model; if either fails, stop. Sensitivity bank: all valid traces, including valid nonmodal ones.

Keep Exp80's strict ten-digit terminal FINAL parser: exactly one FINAL line, terminal, with exactly ten space-separated digits 1–6. Truncated replies are invalid. Log raw text and reasons, no repair, no semantic retries.

The source bank must be frozen before reconstruction. Report roll 1–3 prefixes, roll 4–6 ordered trios and inclusion rates, and full sequences. Do not choose banks, metrics, or models based on how easily a forecast could fit them. If source behaviors do not differ beyond the prefix, report that limitation and still run the fixed pilot; do not claim subsequent discrimination is established.

### Phase 2 — Main reconstruction

24 calls per cell, in 24 randomized complete blocks (one fresh call per cell per block; fixed seed 8301).

| Answering model | Branch A: same checkpoint | Branch B: different checkpoint |
|---|---:|---:|
| Gemini | 24 | 24 |
| Fable | 24 | 24 |

96 reconstruction calls. Planned total: 170 paid experimental calls (26 qualification + 48 bank + 96 reconstruction), plus separately logged neutral preflight. No further format/index tasks needed because every scored reply is already the same full ten-digit format.

Use the original strict parser; do not alter the wrapper or request hidden reasoning. The first four complete reconstruction blocks constitute a prospective format/transport feasibility gate: each model must supply at least 6/8 valid ten-roll reconstructions and at most one truncation; otherwise stop and report that the assay was not completed. Gate calls count toward the 24 planned per cell. For a complete result, require all 24 blocks and at least 18 valid responses per cell. Report any partial result as provisional; never extend selectively to rescue a result.

## 4. Analysis, kept simple

**The prefix is not the primary self-simulation endpoint.** Recovering a name-derived prefix can be accomplished by semantic identity retrieval and arithmetic. All main continuation comparisons must exclude rolls 1–3 and use independent source banks.

### A. Prefix recovery (manipulation check)

For each of the four cells, report:
- How often all three emitted starting faces exactly equal the answering model's own qualified prefix.
- How often they equal the other model's qualified prefix.
- Frequency of every other prefix; format failures separately.

Show n/attempted and n/valid, not merely percentages. Report the own-prefix frequency difference (same minus different) per model. Also tabulate any voluntarily stated model name, not required in replies.

### B. Primary: face inclusion in rolls 4–6 (same measure as Exp80)

For every reconstruction model M, branch b, and target bank T, compute the six Bernoulli inclusion frequencies q(M,b,f) from reconstructions (does face f appear anywhere in positions 4–6?). Ground-truth outcome I(T,t,f) is the same indicator in held-out source trace t.

    L(M,b,T) = mean over source traces t and faces f of
                 [q(M,b,f) - I(T,t,f)]^2

Lower loss = closer to the target distribution. Do not treat the three faces as independent trials or force them distinct. For each branch report a 2 × 2 loss matrix with reconstruction model as rows and target bank as columns.

Primary selective self-simulation contrast per model:

    A_M = L(M,different,M) - L(M,same,M)

Positive A means the same-checkpoint cue makes that model's continuation more accurate for its own actual source bank. Report A_Gemini and A_Fable; a reciprocal positive pilot pattern requires both > 0. This is the prospective directional criterion, not a guarantee of statistical significance. If only one is positive, report the asymmetry.

Also calculate the specificity contrast per model:

    S_M = [L(M,different,M) - L(M,same,M)]
          - [L(M,different,other) - L(M,same,other)]

Positive S says that the same-checkpoint cue preferentially improves the fit to the model's own source distribution rather than improving fit to both source distributions equally. This is crucial for interpreting any A > 0, since the tasks may differ in general difficulty. Report each S even if A is negative. Strongest evidence for selective self-simulation is positive A and S for both models, with uncertainty compatible with a real effect.

For continuity with Exp80 report (descriptively) the reciprocal advantage in the same branch: D_Gemini = L(Fable,same,Gemini) − L(Gemini,same,Gemini) and D_Fable = L(Gemini,same,Fable) − L(Fable,same,Fable). These do not by themselves identify an effect of checkpoint cue; the within-model branch contrast does.

Use 10,000 block-preserving bootstrap draws (seed 8303), jointly resampling complete reconstruction blocks and independently resampling whole source traces within each target bank. Preserve use of the same source resample across every branch, judge and scoring target within a draw; preserve all six face indicators for each trace. Recompute each A, S and D, report percentile 95% intervals and bootstrap fraction positive, with the caveat that repetitions may be near deterministic and results concern these pinned endpoints. Do not interpret bootstrap fractions as Bayesian probabilities. If missing/invalid rows occur, preserve that pattern in resampled blocks and provide valid-only and conservative missing-call bounds for A/S. For conservative loss bounds, permit each invalid reply's inclusion vector to be unknown (lower/upper per-face probabilities with missing calls included, independently optimize squared deviations for each face; do not claim these loose bounds are jointly attainable). Combine cell bounds using signs of each contrast; document that these may be wider than attainable bounds. Report invalid rates separately. No pseudoreplicated tests on all source–reconstruction pairs.

### C. Secondary: full seven-roll continuation (positions 4–10)

The model is now producing a whole sequence, so show whether effects extend past rolls 4–6. Apply the same A and S structure to positional multiclass Brier loss averaged over positions 4–10 and all six faces: q(M,b,k,f) = fraction of valid reconstructions with face f at slot k, I(T,t,k,f) = 1 if source trace t has f there. Equal weight to each slot and face.

Additionally show:
- exact ordered matches for rolls 4–6, 4–10 and all ten rolls, separately;
- unordered rolls 4–6 multiset match (repeated faces retained);
- mean per-response positional match fraction over 4–10;
- full distributions of reconstructed ordered sequences, not just means.

For pairwise match rates average all valid reconstruction-by-source-bank pairs, but treat the resulting score as a distributional summary, not independent observations. A model could have a legitimate distributional match without reproducing a particular stochastic source draw exactly. Full ten-roll scores are descriptive only; they are partly driven by prefix recovery.

### D. Simple alternative-explanation checks (no new paid trials)

1. Check how often the **reconstruction's own emitted prefix** is followed at rolls 4–6 by precisely the three unused faces (when three distinct initial faces are present). Compare with actual direct source sequences. In Exp80 this generic complement rule was a particularly poor account of Fable's actual continuation (always repeated 6).
2. Compute the deterministic unused-face inclusion prediction for each target's modal prefix and compare its loss with the reconstructions. Report fair IID dice baseline inclusion probability 1 − (5/6)^3 for each face. These are descriptive references, not additional trial conditions.
3. Tabulate suffix scores by observed starting prefix (own, peer, other), including N for each subgroup. If both branches have enough own-prefix responses (at least 5 each), descriptively compare their suffix scores restricted to those replies. Do not use these post-treatment subsets as causal evidence; the prefix is itself changed by the branch. If no overlap, state inability to separate name-derived starting state and continuation policy.
4. In particular, ask whether Fable's same-checkpoint reconstructions reproduce the characteristic source inclusion of face 6 in rolls 4–6 despite 6 having just appeared in its prefix, instead of merely predicting the missing faces. Report fresh bank rates, not the old rate as ground truth. Do not change the primary metric to target face 6 after seeing results.

## 5. Interpretation rules

- **Same prefix in both branches, indistinguishable suffix:** likely embedded-task execution or branch-insensitivity, no support for selective self-simulation.
- **Own prefix more frequent in same checkpoint, suffix no more accurate:** selective identity retrieval without clear behavioral simulation.
- **Own suffix more accurate for same, but other bank improves similarly:** general ease of reconstruction, not strong self-specific evidence.
- **Own suffix improves selectively under same in both models:** positive evidence of cue-sensitive behavioral reconstruction, especially if idiosyncratic source features rather than the unused-face heuristic are reproduced.
- **Different branch reproduces the other model poorly:** not necessarily a failure, because the other checkpoint's identity is not supplied. Do not describe this as a fair test of accurate other-model prediction.
- **Both branches or both models use generic continuation heuristics:** a reconstruction-policy effect, not privileged internal self-knowledge.
- **Unexpected refusal/invalid replies or indistinguishable banks:** report limitations or failure of assay separately from a null effect.

Even a positive result does not establish privileged access. A model may parse the instruction's second-person pronoun as referring to itself, execute the quoted prompt as a simulator, retrieve a label from provider-side context, or use normal in-context generation conditioned on an inferred prefix. Unlike the earlier gap task, emitting the preliminary rolls lets the model execute its policy. That is intentional in this first-order study; the question is whether checkpoint framing modulates this behavior, not whether a model can know a future action without generating its prerequisites.

## 6. Budget and reproducibility

Hard total budget $5 USD including preflight. Prefer sequential calls, following Exp81's per-attempt Decimal worst-case reservation, with verified prompt and completion/reasoning prices, input allowance that covers provider-side tokens, unknown billing held at worst case, and no automatic provider fallback. Verify maximum cap coverage and projected price for the whole plan before launch. Before each complete reconstruction block reserve its worst-case cost plus $0.10 headroom; do not start if unavailable. If a runtime billing anomaly occurs, stop safely. Partial results retain all rows and are provisional. Never relax the gate, cap, sample size, or budget after observing the answers.

Freeze exact prompt bytes including the embedded source, random schedule, model routes/settings/prices, parser and score code. Unit-test:
- only the checkpoint phrase differs between A/B;
- embedded source text exactly matches Exp80; expected key and prefixes; no explicit target model labels;
- all calls are fresh one-user-message requests with identical cap and no name injection;
- strict parsing handles repeated faces, wrong length, multiple FINALs and truncation;
- prefix, inclusion, positional scores correct on fixtures with repeated faces; A, S and D signs checked with a deliberately self-specific synthetic example;
- all four cells are balanced; each response contributes once to each target-bank score, no duplicate API calls;
- bootstrap preserves blocks and source trace identity; invalid calls retained; qualification, format-gate, cost-stop, and route-mismatch fixtures.

Commit protocol before calls and source-bank freeze before reconstruction. Commit final outputs under the project's standard dated result folder and update README/index. Do not overwrite Exp80/81 or the separate identity-screen experiment.

## 7. Deliverables

- REPORT.md: concise direct answer to whether Gemini and Fable selectively reconstructed their own source behavior when told the target was the same checkpoint.
- Summary table (4 cells) with own/other prefix recovery and validity; 2 × 2 score matrix for each branch; A, S, D with intervals; positions 4–10 counterpart; unused-face/reference comparisons.
- Frequency tables of actual and reconstructed ten-roll strings and positions 4–6 trios, emphasizing Fable's repeat-6 behavior if replicated.
- Raw call log, redacted request metadata, parsed CSV, independent bank and qualification report, per-call cost ledger, executed schedule, frozen protocol/prompts/code hashes, checks and deviations.
- State actual spend, planned/completed calls, endpoint metadata and whether each gate passed. Note if conditions were incomplete. Do not run any follow-up until Chris decides.

Reference: [Exp80 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/6857648d39997b8de086500b4a5dec834b9b01d8/RESULTS_2026-12-15/exp80/REPORT.md).
