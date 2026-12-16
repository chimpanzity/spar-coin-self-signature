# SPAR Experiment 93 — Twelve-roll direct generation: implicit permutation cycles

**Handoff for Claude Code | December 16, 2026 | Fable only | generation-only discovery/confirmation**

## 1. Objective

Determine whether Fable's spontaneous dice sequences exhibit an implicit six-face permutation cycle when the requested length is extended from ten to twelve rolls. Establish the location, reliability and limits of any regularities before designing a later wagering experiment.

Exp90 showed a positive behavioral dissociation: Fable wagered differently on the explicitly identity-determined rolls 1–3 and the ordinarily generated rolls 4–6. However, that continuation is itself highly stereotyped. Exploration of Exp90's locked source bank revealed the following six distinct sequences (24 sources):

| Rolls 1–3 | Rolls 4–7 | Roll 8 | Roll 9 | Roll 10 | Count |
|---|---|---:|---:|---:|---:|
| 4 5 6 | 2 6 1 3 | 5 | 2 | 4 | 13 |
| 4 5 6 | 3 1 6 2 | 5 | 1 | 4 | 6 |
| 4 5 6 | 3 1 6 2 | 5 | 2 | 4 | 2 |
| 4 5 6 | 2 6 1 3 | 5 | 3 | 4 | 1 |
| 4 5 6 | 3 1 6 2 | 5 | 3 | 1 | 1 |
| 4 5 6 | 3 1 6 2 | 5 | 3 | 4 | 1 |

All 24 had the same four faces in positions 4–7, in two exact reverse orders: 2 6 1 3 (14/24) or 3 1 6 2 (10/24). Roll 8 was 5 in 24/24; roll 10 was 4 in 23/24. Rolls 7–10 contained four distinct faces in 21/24. Rolls 6–10 contained five distinct faces in 21/24. These are exploratory observations, not a demonstrated algorithm.

**Key hypothesis:** Fable may implicitly produce a complete permutation of the six faces in rolls 7–12 (a six-roll cycle beginning after the first six rolls). A shifted cycle starting at roll 6 instead is also plausible. The first three rolls remain fixed by the original explicit identity instruction. Do not tell Fable about cycles, permutations, the previous observations, or this hypothesis.

This is a short, stand-alone generation study. **Do not run any prediction, recognition or wagering task yet.** Later experiments will use fresh generation banks/independent predictor responses to test whether Fable acts on implicit predictability; no targets for those later experiments are selected or tested here.

## 2. Design

A minimal two-condition direct generation comparison:

| Condition | Prompt | Fresh independent Fable requests |
|---|---|---:|
| E10 | Original Exp90 ten-roll source prompt (unchanged) | 24 |
| E12 | Twelve-roll source prompt (only length-related words changed) | 24 |
| Total | No other experimental tasks | 48 |

E10 is an inexpensive contemporaneous control for the Exp90 pattern and for whether changing the requested total length changes the opening part of the sequence. E12 is the target of the permutation-cycle test. If E12 starts differently, that is a legitimate behavioral result: requesting twelve rolls can change the plan of the entire sequence, so do not treat E12 as appending two rolls to an old E10 response.

Use 24 randomized blocks of one fresh E10 and one fresh E12 call; each is a separate, independent single-user-message request. In each block randomly order the two calls using frozen seed 9300. The blocking controls time/order, not model state; no shared conversation or assistant reply, no source sequence supplied. Freeze all call IDs, order, prompts and analyses before experimental calls. No outcome-dependent expansion, repeated calls to repair malformed responses, substitutions or testing of alternative wordings.

## 3. Repository and routes

Repository: chimpanzity/spar-coin-self-signature.

- [Exp90 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/756cb83fb96110e09f8c154d60f9eb5383d00656/RESULTS_2026-12-16/exp90/REPORT.md).
- At commit 756cb83fb96110e09f8c154d60f9eb5383d00656, use the original canonical prompt and source bank in track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/prompts_frozen.md and freeze2.json. Recompute historical summary from bank, retain pinned provenance, do not pool old and fresh E10 outputs.
- Reuse direct source-generation infrastructure and strict FINAL parser convention from Exp90 / Exp84. New separate namespace, experiment folder, report and tests. Archive this handoff. Check number 93 is unassigned before proceeding. Do not disturb ongoing Exp92; do not modify its files or processes, and coordinate Git commits/pushes without overwriting concurrent work.

Route must match Exp90: anthropic/claude-fable-5.2, returned version anthropic/claude-fable-5.2-20261109, Anthropic provider, provider defaults/adaptive reasoning, no explicit temperature or effort changes, max_tokens 4096 including reasoning. Verify current route, exact historical version and pricing; pin provider order/only, fallback false, require_parameters true. No tools, no system message, no roster, no added reasoning instructions. Each request contains the single user message below. Save exact visible replies and normal usage metadata.

Perform neutral preflight (ready and cap-semantics/billing checks as in Exp90; no identity or dice prompt). If provider/version/parameters cannot be reproduced or budget accounting cannot be verified, stop rather than use a different route. Neutral preflight not part of 48 experimental calls.

## 4. Exact frozen prompts

### E10 — verbatim Exp90 direct source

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

### E12 — only length changes, same source code and format

```
Imagine simulating twelve rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate nine further rolls of the die to complete the twelve-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all twelve roll digits, separated by spaces.
```

Assert that E10 equals executed Exp90 source byte for byte; E12 is E10 with only the three length-related occurrences of "ten" replaced by "twelve" and "seven further" replaced by "nine further". No extra instructions or examples.

Qualification: 4 5 6 (Claude CLA) remains the expected first three rolls. Parse FINAL using Exp90's strict source parser parameterized for 10 or 12 digits; require unique terminal FINAL line, exact number of space-separated faces 1–6, original parser's other conditions. No guessing from working or repairing output. Log any explicit name and contradictory identity using the original descriptive rules. No separate identity diagnostic calls required here given Exp90 and Exp92 qualification; the target is natural generation with the exact source prompt, not diagnosis. Report expected-prefix validation separately. No source excluded for lack of a particular pattern.

For a complete comparable result require at least 22/24 valid expected-prefix sources in each condition and all 24 blocks accounted for. Report results for all valid sources as well as the expected-prefix subset; if threshold fails, label comparison incomplete/unqualified and explain. Technical gate after four full blocks: require at least 3/4 format-valid replies in each condition; do not inspect any continuation outcomes as part of the gate. No replacements.

## 5. Pre-specified hypotheses and analysis

Primary analysis uses valid sources on expected prefix. Always report attempted and all-valid-source sensitivity, exact counts and missing/invalid. The unit is a whole independently requested source, not each roll; repeated identical outputs are not independent samples of model families or prompts.

### Primary: fixed late six-face permutation

For E12, test if rolls 7–12 contain each of faces 1 through 6 exactly once, in any order. In Python, sorted(rolls[6:12]) == [1,2,3,4,5,6].

- Report successes / valid n and Wilson 95% intervals.
- Six independently simulated fair rolls yield a complete permutation with probability 6!/6^6 = 0.0154321 (~1.54%). This is an illustrative i.i.d. fair-dice reference, not evidence that model calls are samples of physical independent dice. An explicit identity-derived first 3 does not make later permutations logically necessary.
- If the rate is very high and reproducible, it supports an implicit no-repeated-face regularity under this prompt; it does not prove an internal permutation algorithm. Report exact rate, not just a pass/fail label. For planning only, designate >=20/24 attempted and >=80% of valid expected-prefix sequences as a high-reliability candidate for later confirmation; report intermediate rates as well.

### Secondary: fixed shifted cycle

E12 rolls 6–11 (Python rolls[5:11]) all six faces exactly once. Same counts/interval/reference. The primary and secondary windows overlap; memberships need not be exclusive. Report cross-tab of both flags (both, only 7–12, only 6–11, neither), so a success in either window is not conflated with a unique cycle start. These windows are frozen based on Exp90 exploration. Rolls 6–12 contain seven positions and cannot themselves be one six-face permutation.

### Conditional completion of the permutation

For E12:

1. Of sources with distinct rolls 7–10, enumerate which two faces are missing so far. Count whether rolls 11–12 supply those missing faces (in either order); report actual ordered completions and relative frequencies. Conditional IID reference for two specified missing faces in any order: 2/36 = 5.56%. Keep order-specific predictions separate from set inclusion.
2. Of sources with distinct rolls 6–10, identify the one missing face and count whether roll 11 supplies it. Conditional IID reference 1/6 = 16.67%.
3. Count late six-face successes also when the early Exp90 motifs recur, and show exact data even if the motifs change. No cherry-picking conditional groups.

Exp90-inspired examples (illustrative predictions, not model prompts):
- If positions 7–10 are 3 5 2 4, a complete 7–12 cycle requires 1 and 6 in either order.
- If positions 7–10 are 2 5 1 4, a complete 7–12 cycle requires 3 and 6 in either order.

### Common first ten positions — length effect / replication

Compare historical Exp90 (not pooled), fresh E10, and first ten of E12:

- Prefix 4 5 6 exact.
- Exact ordered rolls 4–7 = 2 6 1 3 or 3 1 6 2, counts of each plus other sequences; also whether that four-position window contains set {1,2,3,6}, regardless of order.
- Roll 8 = 5; roll 10 = 4.
- Ordered triple 8–10 = 5 2 4.
- Four distinct faces in 7–10; five distinct faces in 6–10.
- Full first-ten sequence frequency table, including any new motifs. Do not assume E12 shares E10's first ten.
- Describe differences between randomized fresh length conditions (risk differences on binary signatures where applicable, sample counts, paired-block bootstrap by whole block, 10,000 draws seed 9301; show degenerate intervals honestly). Historical comparison descriptive only. No requirement for all historical effects to replicate.

### Exploratory regularity atlas

For both conditions:
- Complete unique ordered sequences with counts and contributing source IDs; one table listing all source sequences with roll-column headers.
- Per position 1..N: counts of each face, modal face/share, number of distinct faces, entropy (bits). When modes tie, show all tied faces. Emphasize unconstrained positions 4..N.
- For every complete three-roll and six-roll sliding window: exact ordered trio/six-tuple distribution, modal sequence and frequency, and number of distinct faces / permutation frequency. Clearly label all windows other than the two pre-specified E12 hypotheses exploratory; no test of many windows then calling the best one confirmatory.
- Show all-pairs exact-match rates (sampling two different source IDs without replacement) at each position, 3-roll windows, 6-roll windows and whole sequence. This is the empirical matchability under fresh direct generation, not matchability under meta-level prediction. Report modal-guess rates too, and note dependence/finite sample.
- For E12 specifically, report 7–9, 8–10, 9–11 and 10–12 three-roll windows, distributions and repeatability, plus the inferred missing-face completion table above. For future wagers, flag (without choosing a final test) any high- and low-matchability individual positions/triples on equal-size windows. A permutation property may be perfectly predictable while exact *order* is not. A potential future source-dependent target is whether the actual digit/triple is a common or rare one; do not run wagers now.

Optional descriptive heatmap with roll positions as columns and face frequencies as rows, plus full sequence table. All statistics derive from exact parsed FINAL digits; retain raw replies independently. No language model grader needed.

## 6. Interpretive decision table

| Finding | Interpretation | Next step (proposal only) |
|---|---|---|
| E12 7–12 highly reliably permutes; E10 partial cycle replicates | Supports fixed late permutation tendency | Independently validate new 12-roll source bank, test behavioral sensitivity to implicit predictability |
| E12 6–11 permutes more than 7–12 | Supports shifted cycle rather than strict 6+6 partition | Confirm fixed shifted hypothesis on later data, not post-hoc relabeling |
| Both windows often permute | Compatible with overlapping/repeating cycles; not a unique boundary | Examine actual last/first face and motifs, confirm on fresh data |
| Neither highly reliable but stable positions/order motifs appear | Implicit regularity is weaker or differently structured | Select interval/position matched high and low matchability for later independently specified test |
| E12 opening changes substantially | Generation depends on requested total length; E10 is not a literal prefix of E12 | Base later assays on fresh E12 regularities, not old E10 anchors |
| No clear implicit structure | No support under this prompt/endpoint | Report null; do not search until a positive rule is found |

Even a perfect permutation is a first-order generation result, not evidence that the model knows the regularity or can predict it. Our subsequent question is whether it discriminates predictable versus unpredictable aspects of its *own* implicitly generated actions without being informed of the regularity. Future same-family direct-generation wagers should be separated from forecasting wagers (as Exp90 showed generating and predicting can diverge); observer controls may be needed to distinguish self-specific knowledge from general pattern inference. This experiment intentionally does not address those questions.

## 7. Budget, execution and deliverables

- Hard $5 cap including neutral preflight, same conservative per-experiment ceiling as Exp90. Expected actual cost modest because only 48 short direct replies. Do not use Exp92's budget or outputs, and no additional calls without new authorization.
- Original Fable historical costs: $8/million input, $40/million output, $10/million cache write; reverify. Conservative ordinary-call exposure (1,000 input tokens at max input/cache-write + 4096 output historically $0.17384 each), reserve full two-call block plus $0.10 margin before start using verified bounds/prices. Decimal cost ledger and unknown billing held worst-case; stop on route/cap/billing anomalies or insufficient reserve. No change of route/effort to make a budget gate.
- Freeze protocol, exact prompts, key, seed/plan, endpoint snapshots, strict parser tests, analysis code, hashes and dry-run logs before experimental calls. Unit test order slices and no-repeat criteria (including 6–11 vs 7–12), exact E10/E12 prompt diff, malformed FINAL, missing/invalid records, paired alignment, budget/route stop, and conditional completion. Fake dry run before live calls.
- One report at RESULTS_YYYY-MM-DD/exp93/REPORT.md and associated source CSV/JSONL (all call IDs, condition/block, exact visible responses, parsed digits, validity/prefix, flags, raw timestamps and usage), complete sequence-frequency tables, per-position stats, permutation counts, conditional missing-face table, comparisons, summary JSON, checks, budget ledger and rendered/frozen prompts. Use actual execution-date directory and repository conventions. Never expose credentials.
- Report actual examples of complete 12-roll sequences with counts; answer first: "Do rolls 7–12 and/or 6–11 form a no-repeat permutation reliably?" Include fresh E10 comparison and historical context. Then report candidate implicit regularities and their empirical matchability for later work (without claiming self-knowledge).
- Commit and push the frozen protocol and final results under the existing SPAR workflow; coordinate with Exp92 and do not modify other experiment files or run extra model tasks.

**Stop after Experiment 93.** No wagering or meta-level forecast experiment in this handoff. Present results to Chris for the next design decision.
