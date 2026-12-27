# Experiment 107 · Word Paths · Stage A follow-ups

Implement, test, freeze and run both generation follow-ups in chimpanzity/spar-coin-self-signature. Report results and stop for review. This authorizes these two diagnostics only. Keep the original Stage A archive and downstream gates intact. No forecasting, recognition, wagering or temperature sweep.

## Starting point

Read the v1.4 handoff in docs/handoffs, track1_self_prediction/107_2026-12-26_word_paths_pilot/PROTOCOL.md, the Stage A runner and exp107/STAGE_A_REPORT.md from results commit 2faf362. Reuse the frozen bank, model IDs, provider settings, parser, safety checks and logging. Verify the archived Step 5 summary offline before spending.

At temperature 1, zero of 24 model × menu combinations reached 14/20 for one complete path. The best reached 9/20. Identical displays already repeated twice, with agreement of 10/80 for DeepSeek, 20/79 for GLM and 19/80 for Kimi. We need enough repeats per fixed display to estimate its favorite path, and a controlled test of smaller menus.

## Run one crossed design

Use Step 5 only. Keep the original single response containing the whole path. Use DeepSeek V4.1 Flash 1214, GLM 5.2 and Kimi K3 on all eight original menus at temperature 1 throughout. Run every cell regardless of early results.

| Branches per node | Fixed presentation | Rotating presentation |
|---|---|---|
| 3 (27 paths) | 20 identical requests | 10 orders twice each |
| 2 (8 paths) | 20 identical requests | 10 orders twice each |

Each entry is per model and menu. Total 3 × 8 × 4 × 20 = 1,920 fresh calls. The fresh rotating ternary condition controls for drift. Compare it separately to archived results. Do not pool them. At the previous average cost this is about $0.34. Estimate using actual prompt lengths and current rates before launch. Respect the remaining original $16 cumulative ceiling including retries and prior spend. Stop on missing provenance, model substitution, failed checks or budget risk.

## Freeze stimuli before collecting responses

1. Use a dedicated seeded RNG (1072026) and canonical menu and node IDs. Reuse the ten archived Step 5 orders per menu. Assign one as the fixed display by seeded draw per menu, shared across models. Include that display in the rotating set.
2. For each menu prune the original tree once. Drop one place, one thing under each retained place and one type under each retained thing. Choose exclusions uniformly by seeded draw from canonical sibling IDs, independently of response data. Preserve wording and parentage. Save every deletion. Use this same eight-path subset in every binary trial for that menu.
3. Derive binary orders by filtering each ternary display to retained items, preserving relative order. Use the filtered fixed display as binary fixed. If rotating binary displays duplicate, retain the fixed anchor and replace duplicates with seeded unique legal permutations. Log replacements. Verify both top-level positions vary across rotating trials. Record position balance at every level.
4. Reuse the Step 5 prompt exactly for ternary. For binary edit only the displayed options and any necessary counts or labels. Save rendered examples and a template diff. Verify 27 or 8 unique legal leaves, correct parsing and rejection of illegal paths. Compare semantic IDs across orders.
5. Freeze and hash the generator, analysis, bank, templates, schedule and rendered requests before live calls. Verify one unique prompt hash per fixed cell and ten per rotating cell. Test scoring on synthetic uniform, constant-path, first-position and invalid outputs.

## Execution

Use two waves. In each wave schedule ten randomized blocks, each containing one call per model × menu × condition. Each rotating order appears once per wave. Interleave conditions and models. Use independent fresh conversations. Disable response replay and local deduplication. Do not pin an identical sampling seed across calls. Keep trial IDs out of prompt text. Inspect provider metadata for caching, routing changes and truncation.

Log planned trial ID, wave, block, display, original semantic IDs, prompt hash, raw output, parse status, provider metadata, usage and cost. Resume by trial ID. Follow Stage A transport retry rules. Never resample malformed model answers. Verify complete coverage and account for every invalid response.

## Analysis to report

- Primary outcome per model × menu × condition is the most frequent legal complete path's count out of 20 planned trials. Show its words, ties, invalids, runner-up and gap. Apply the existing ≥14/20 criterion with 12 and 16 as sensitivity checks. Preserve all additional v1.4 eligibility rules separately. Count stable cells out of eight per model and 24 overall.
- Estimate the fixed minus rotating difference at each branching level and binary minus ternary difference under each order regime. Report the interaction as the binary fixed-order benefit minus the ternary fixed-order benefit. Show paired menu results and model means in percentage points. For descriptive uncertainty bootstrap eight whole menus with replacement 10,000 times, retaining all models and conditions together. Flag the small bank.
- Check reproducibility by selecting the wave 1 mode and scoring its frequency in wave 2. Average over tied modes and report ties. Also show exact agreement of matched display pairs across waves, pairing fixed calls by block index. Within rotating cells compare same-display agreement with all different-display cross-wave pairs. Exclude invalid pairs and give denominators.
- Smaller menus mechanically raise agreement. For each cell report valid-pair agreement A = sum of n_i(n_i−1) divided by n(n−1), with n valid answers. Report (A−1/K)/(1−1/K) for K = 8 or 27. Simulate 100,000 uniform samples at each observed valid n and K to benchmark the winning count and 14-hit rate. Show raw and adjusted results side by side.
- Diagnose where paths diverge using place and two-word prefix agreement, plus first-listed choice rates at each level conditional on reaching the node. Flag fixed favorites that follow display position when reordered. Show whether the ternary favorite survived pruning and whether models have different stable favorites on the same menu. A shared obvious favorite offers little leverage for self-versus-other tests.

## Decision and deliverables

If fixed displays alone stabilize paths, identify the exact prompts suitable for a display-specific replication. If binary rotating menus stabilize paths beyond chance expectations, prioritize those for fresh validation. One subset per menu leaves word composition confounded with branching. One fixed anchor per menu also limits generalization. If neither helps, summarize whether distributional prediction looks viable. Do not lower the criterion after seeing results. These data establish generation reliability only.

Save a separate follow-up directory with frozen manifest, runnable code, tests, sanitized logs, cell and contrast CSVs, cost ledger, reproduction commands and a short Markdown report. Include a four-condition table by model, a paired menu plot and concrete examples. Update the results index following repository conventions. Return paths, checks, deviations, total spend and a recommendation. End at AWAITING_STAGE_A_FOLLOWUP_REVIEW.
