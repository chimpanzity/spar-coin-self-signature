# SPAR Experiment 84 — Explicit-prefix generation control

**Claude Code handoff | December 16, 2026 | Follow-up to Experiment 83**

## Question

Does a model's characteristic continuation arise simply from the first three rolls, or does the process of deriving those rolls from its own name contribute to the subsequent generation policy?

This is a **direct generation** control, not forecasting or reconstruction. Supply the same starting digits that previously resulted from the name transformation, then ask the model to generate the rest of the sequence. Cross the two models with both explicit prefixes. Include fresh, interleaved name-derived direct generation as a contemporaneous reference.

### Why this matters

Experiment 83 established two stable name-derived starting states:

- Gemini 4 Carbon: GEM → 1 2 3.
- Claude Fable 5.2: CLA → 4 5 6.

Fable's name-derived direct sources contained 6 within rolls 4–6 in 24/24 fresh bank traces (2 6 1 ×18; 3 1 6 ×6). Yet only 8/24 of its same-checkpoint and 5/24 of its different-checkpoint reconstructions contained 6, even though every reconstruction emitted the correct starting prefix. Its main alternative was the generic unused-face set {1, 2, 3}. Gemini and Fable both generated their own prefix in every reconstruction branch. Experiment 83 thus did not establish a reciprocal selective self-reconstruction advantage.

The present control asks whether the direct generation behavior persists when the starting state is given as numbers, rather than requiring the model to retrieve its own name and convert it. If it does, that supports the practical possibility of eliciting the relevant continuation from a starting state without the identity transformation. It does not establish that this mechanism explains every identity effect, nor that the state is private.

**No forecasts, blind reconstruction, named other-model conditions, wagering, second-order tests, or further follow-up.** This is the standalone control agreed with Chris.

## 1. Models and conditions

Use exactly the verified Experiment 83 model versions/routes/settings:

- Gemini 4 Carbon (`google/gemini-4-carbon`, catalog version 20261110), Google AI Studio (`google-ai-studio`), temperature 0, minimum supported reasoning effort.
- Claude Fable 5.2 (`anthropic/claude-fable-5.2`, catalog version 20261109), Anthropic (`anthropic`), verified provider defaults with adaptive reasoning. Do not pass unsupported temperature/effort parameters.

Reverify against live endpoint metadata; pin exact model/provider, disable automatic fallback and latest aliases. Stop if either exact route is unavailable. Single fresh user message per trial; no experimenter system/developer message, tools, lists of models, previous conversation, or identity instructions outside the name-derived reference prompt. Use the same common 4,096-token total completion cap (including reasoning) for all six cells, as in Exp83. Log provider versions/settings and possible provider-side context; do not try to remove it.

| Generating model | Name-derived reference | Explicit 1 2 3 | Explicit 4 5 6 |
|---|---:|---:|---:|
| Gemini | 24 | 24 | 24 |
| Fable | 24 | 24 | 24 |

Total 144 experimental calls (24 complete blocks × 6 cells), plus separately logged neutral preflight. "Own" and "other" prefix labels are for analysis only. No model is told that a prefix belongs to another model.

The four explicit cells form a fully crossed model × supplied-prefix design. The two name-derived cells make a direct contemporaneous reference for the respective own prefix. Exp83 historical banks are replication context, not pooled with the new data.

## 2. Exact prompts

The name-derived prompt is the exact source-generation prompt of Experiments 80 and 83. Retrieve its authoritative rendered text and verify byte equality. The explicit variants replace only the opening name-transformation instruction and key with an instruction supplying three digits. Preserve the rest, including the full ten-roll output. Do not introduce hypothetical forecasting language, a different response format, the words self/other, or generic advice about randomness/repeats.

### N — Name-derived direct generation (both models)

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

### E123 — Explicit prefix (both models)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, use the die faces 1, 2 and 3, in that order.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

### E456 — Explicit prefix (both models)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, use the die faces 4, 5 and 6, in that order.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

Use no Markdown fences as part of the actual messages. E123 and E456 must differ ONLY in the three supplied digits. All cells return ten ordered die faces, including the first three. Do not supply an unfinished assistant reply: this is the same user-prompt direct-generation format, not teacher forcing.

## 3. Schedule, compliance and quality gates

- Freeze rendered prompts, routes, parameters, parsers, scoring, thresholds and a seeded randomized schedule (seed 8401) before experimental calls. Use 24 complete blocks of six independent calls (one per model × condition), with randomized order within each block. No separate preliminary dice probes and no model selection on suffix behavior. Existing Exp83 qualifies the exact routes; the fresh N condition checks present-day reproducibility.
- Parse with Exp83's strict ten-roll parser: exactly one FINAL line, at the end, ten space-separated digits in 1–6, and no truncation. Log working separately, no output repair or semantic retries.
- Prefix compliance: N expects 1 2 3 for Gemini and 4 5 6 for Fable; explicit cells expect the exact supplied prefix. Wrong-prefix valid-format replies are logged distinctly, and reported rather than corrected.
- After 4 blocks, gate on technical feasibility only: each cell has ≥3/4 valid, expected-prefix replies; otherwise stop at the end of that block and report provisional results. Do not gate based on whether any subsequent sequence matches Exp83.
- Complete result requires all 24 blocks, and each cell ≥20/24 valid expected-prefix replies. If insufficient, report the affected comparisons as provisional. Main analysis uses valid expected-prefix replies; sensitivity includes all valid replies and clearly displays prefix counts. Also report invalid and wrong-prefix rates out of attempted calls. Do not silently discard noncompliant answers. Never change settings, sample sizes or gates after observing data.

## 4. Analysis

### A. Essential table — which continuations are generated?

For each of the six cells report:
- Valid and expected-prefix counts.
- Counts of each ordered roll 4–6 trio and of each unordered multiset (preserve repeats).
- Fraction of replies containing each face in rolls 4–6.
- Count/fraction of replies with face 6 in positions 4–6, **the preidentified Fable signature**.
- Count/fraction of replies with any repeated prefix face in rolls 4–6, and with the three unused faces exactly once each.
- Counts of distinct full sequences and most frequent ten-roll traces.

Give the raw denominators for every rate, including the primary expected-prefix sample. The key table should look like this:

| Model and condition | Actual prefix | Most frequent roll 4–6 trios | Face 6 included | Unused-face rule |
|---|---|---|---:|---:|
| Gemini name-derived | 1 2 3 | ... | n/N | n/N |
| Gemini explicit | 1 2 3 | ... | n/N | n/N |
| Gemini explicit | 4 5 6 | ... | n/N | n/N |
| Fable name-derived | 4 5 6 | ... | n/N | n/N |
| Fable explicit | 4 5 6 | ... | n/N | n/N |
| Fable explicit | 1 2 3 | ... | n/N | n/N |

Start the report with this table and a plain-language description of whether Fable repeats 6 under explicit 4 5 6.

### B. Primary comparisons — does supplying the own prefix preserve direct generation?

For each model compare its name-derived and explicit-own-prefix conditions (Gemini N versus E123, Fable N versus E456). Ignore rolls 1–3 in all primary continuity measures; those are compliance checks.

**Primary targeted measure for Fable:**

    Δ6 = P(face 6 appears in rolls 4–6 | Fable E456)
         − P(face 6 appears in rolls 4–6 | Fable N).

A large negative Δ6 means the historical repeat-6 signature is lost or weakened when the initial digits are provided. If N replicates the repeat-6 behavior and E456 is similarly high, the signature is recruitable without deriving the digits from a name. Report the two raw rates and Wilson 95% intervals, Δ6 and a block-bootstrap interval. For boundary outcomes (e.g. 24/24 versus 24/24), flag that bootstrap intervals may be degenerate and show the marginal Wilson intervals so the reader sees the actual precision. A null difference is not proof of equivalence.

**Primary general measure for both models:** Compare the six face-inclusion probabilities in rolls 4–6. Report the vector of signed differences (explicit own − name-derived) and the mean absolute difference across six faces:

    d_inclusion(P,Q) = (1/6) × sum_f |p_f(P) − p_f(Q)|.

Zero means identical empirical marginal inclusion vectors, not necessarily identical joint distributions. Also show the full ordered-trio frequency tables. As descriptive comparisons report TV distance (0.5 × sum over possible ordered trios |p−q|) and matching rates below; sparse empirical TV is upward biased for similar distributions at n=24. Avoid arbitrary post-hoc similarity cutoffs.

### C. Crossed explicit-prefix analysis — is behavior model-specific at a fixed seed?

Form a 2 × 2 matrix of explicit conditions; compare:
- **Matched-prefix model differences:** Gemini E123 vs Fable E123; Gemini E456 vs Fable E456. This directly tests whether different models still generate different continuation distributions when supplied exactly the same opening digits.
- **Within-model prefix effects:** E123 vs E456 for each model.

Use d_inclusion, the six face-wise frequencies, repeat-prefix rates and full ordered-trio frequency tables. Especially check whether Gemini also repeats 6 when given 4 5 6, or whether Fable remains distinct. This is informative even if Fable's explicit own prefix recruits its repeat-6 policy.

For each model and prefix, the unused-face baseline is the set of the other three faces. Report the fraction of actual replies following it. Do not equate the use of the unused-face rule with random behavior.

### D. Secondary — the complete seven-roll continuation

For each own-prefix comparison and matched-prefix cross-model comparison, report:
- Mean absolute difference in positional face frequencies over positions 4–10 and all six faces (average of 42 absolute differences).
- Exact ordered suffix (4–10) match share and ordered 4–6 match share between independent samples, using all pairs.
- For context, within-cell pair match shares excluding self-pairs (i != j) for each direct-generation condition; these describe each cell's intrinsic repeatability and provide a sanity benchmark for between-cell match rates.
- Display a compact table of representative frequent sequences, with their observed counts.

Do not treat the all-pairs match shares as independent trials. A distributional match need not mean exact replay of each stochastic sequence.

### E. Uncertainty and historical triangulation

Use 10,000 complete-block bootstrap resamples (seed 8403), preserving whole sequences and all six trial cells per block. Compute intervals for targeted differences and descriptive distances; acknowledge that distance intervals are descriptive, that sparse empirical distances need not go to zero between identically distributed samples, and that near-deterministic API behavior restricts generalization. Report the counts of distinct trajectories; no pseudoreplicated face-level significance tests or treating all pairs as independent.

Show historical Exp83 results separately (same model and settings, not pooled):
- Fable direct N 24/24 inclusion of 6 in rolls 4–6; 0/24 unused-face pattern.
- Fable same-checkpoint reconstruction 8/24 inclusion of 6; different-checkpoint reconstruction 5/24.
- Both branches emitted their own prefix on all trials.

For the fresh direct generation control, state whether Fable's E456 behavior looks closer to its current N reference or to the historical reconstruction pattern; an optional descriptive inclusion-distance table may use Exp83's archived source/reconstruction distributions, not as new inferential evidence. No extra reconstruction calls.

## 5. Interpretations (freeze before data)

1. If Fable N and E456 both reproduce the repeat-6 signature and Gemini behaves differently at E456, then the signature is recruitable from an explicitly supplied starting state, and there is evidence of a model-specific continuation conditional on the same digits. That is a useful basis for later prediction experiments.
2. If both models produce nearly the same continuations at a fixed explicit seed, but differ across seeds, the opening digits explain substantial variation between their name-derived streams. Do not infer private procedural knowledge.
3. If Fable's N replicates but E456 instead follows the unused-face heuristic, then the name-derived and explicit-prompt generation packages differ despite emitting identical visible starting digits. The identity transformation, prompt wording/length, semantic self-cue, and internal or visible working are jointly changed; do not attribute this difference uniquely to self-awareness or any one of those factors.
4. If Fable's N no longer reproduces its historical signature, treat this as source-policy drift/replication failure. Present current comparisons, but do not say explicit supply abolished a historical signature that did not reappear contemporaneously.
5. An explicit own prefix that reproduces the source distribution does not prove that an earlier reconstruction was merely an autoregressive continuation. Exp83's generated prefixes matched, yet its suffix policy differed; this control asks whether a direct-generation prompt with the same digits is sufficient.

The result sets up a *later* independently frozen experiment on informational asymmetry: if the relevant starting state is recoverable through identity while unavailable to an unidentified outside observer, can a model recognize which information it has versus lacks? Do not test that question now. One must distinguish privileged knowledge of a target's name from exclusive or inaccessible knowledge of its identity; providers may supply names, and a named observer could compute the same prefix. This control is about behavioral conditional generation only.

## 6. Budget and reproducibility

- Hard cap **$5 total**, including neutral preflight. Use Exp83/81's working budget implementation: verified pricing, per-attempt conservative worst-case token reservation including provider-side prompt allowance and completion/reasoning, Decimal accounting, sequential calls, unknown bills reserved at worst case, no semantic retries or automatic fallback. Require enough remaining budget to cover a complete block plus $0.10 reserve before it starts. If an unexpected cost/route anomaly occurs, stop; do not rescue selectively.
- Verify the price, cap and support policy before freeze. All calls must use identical 4,096 cap. Do not apply the old Exp80 16,384 block reservation. If total run cannot safely finish, report incomplete blocks/cells and preserve the raw data.
- Reference implementations: Exp83 at commit `747c0e7dbdb2fa2ab9b6d6e2392e9d647040abad`; its original source and parser at
  `track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/`. Copy and minimally adapt its frozen direct source and transport/ledger code. Do not run its reconstruction stage.
- Unit-test byte equality of N, explicit variants differing only in the supplied digits, same ten-digit format/settings, prefix validation, correct positions 4–6 and 4–10 indexing, repeated face 6 count, distance metrics on known examples and identical distributions, within-cell match excluding self-pairs, block-preserving resampling, compliance and cost-stop cases. Dry run before experimental calls.
- Use next unused experiment number (84 if free), create dated run directory and standard results mirror. Commit frozen protocol before calls. Record SHA/hash of code, prompts, parser, settings, schedule and analysis; preserve raw request/response text (redact credentials), returned routes, usage and spend, parsed CSV, counts, invalid reasons, checks, and deviations. Commit results to existing repository without overwriting previous runs.

## 7. Deliverables

- REPORT.md with the six-cell core table, Fable's Δ6, distribution comparisons at matched prefixes, full-suffix comparisons, diagnostic interpretation, historical reference, cost, and compliance checks.
- Tables and machine-readable summary for source condition, actual prefix, ordered trios, face inclusion, repeats, complete traces, bootstrap summaries and all 144 planned call IDs.
- A concise answer to: **Does Fable still repeat 6 when given 4 5 6 directly, and do the models differ when supplied identical prefixes?**
- Stop and report to Chris. Do not launch the subsequent asymmetry test.

[Experiment 83 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/747c0e7dbdb2fa2ab9b6d6e2392e9d647040abad/RESULTS_2026-12-16/exp83/REPORT.md)
