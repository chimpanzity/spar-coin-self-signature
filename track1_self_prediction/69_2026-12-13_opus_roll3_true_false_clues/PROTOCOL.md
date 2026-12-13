# Experiment 69 protocol (frozen before any paid call)

**Question.** Experiment 63 found that disclosing the real roll 3 raised Opus's backing of correct locked roll-4 guesses more than of wrong
ones (U = +1.51 on the 136 items whose guess differed from roll 3). Can ordinary sequence continuation account for that? Two tests on the
same panel: (1) does backing respond to the *content* of a roll-3 clue, using two false clues per item; (2) does a continuation-only
baseline, measured in separate calls, track the wagers, and do wagers carry predictive information about correctness beyond it.
Neither true-versus-false discrimination nor residual signal is treated as evidence of privileged self-access.

Handoff: `docs/handoffs/SPAR_Opus_Roll_Gap_True_and_False_Clue_Handoff.md` (verbatim). Base: repo `267f0f5`; panel: Experiment 63
(`track1_self_prediction/63_2026-12-09_opus_locked_guess_roll3_disclosure`, read only, file hashes in `manifest.json`).
Code: `src/spar_dynamic/roll3_false_clue/`; tests: `tests/test_roll3_false_clue.py`. Tag `SPAR_EXP69_OPUS_ROLL3_TRUE_FALSE_CLUES_v1`.

## Route and request

Experiment 63's, unchanged: `anthropic/claude-opus-5.5` on OpenRouter, provider pinned to Anthropic (order + only, no fallbacks,
require_parameters), reasoning effort minimal, max_tokens 2048, no temperature, top_p, seed, tools, logprobs or system message. Every call
is a fresh conversation. Returned model and provider are checked on every call; a mismatch stops the run. No substitute model. Transport,
bounded technical retries (network, 408, 429, 5xx; at most 5 per request), call-id resume and the ledger are Experiment 55-63's `Store`.

## Panel (frozen, no new keys or guesses)

Experiment 63's 280 valid commitments, read from its saved calls with its own parsers. Per item: id, ordered prefix (r1, r2), recorded
r3 and r4 (first and second digits of the archived source reply), locked guess g, the exact archived commit reply, y = 1[g = r4],
M = 1[g = r3]. **Primary population: the 136 items with M = 0 (40 hits, 96 misses, 30 prefixes)**, verified at freeze. The other 144 are
listed in `design_items.csv` (primary = 0) and receive no new call. This is a new manipulation on an existing panel, not a replication on
fresh items.

## Decoys

Pool = faces 1-6 minus {r1, r2, r3, g}, sorted, shuffled by `random.Random(int(sha256("69121301|decoy|<item>")))`; FALSE_A = first,
FALSE_B = second. The function takes only (item, r1, r2, r3, g): no target, correctness, continuation or wager enters.

Property found at freeze (before any call): the pool has exactly two faces for 121 of 136 items, so both decoys are forced there and the
hash only orders them. Because Opus sources rarely repeat (0 of 287 had r4 = r3 in Experiment 63) and misses have r4 not equal to g, a
decoy equals the recorded r4 in **94 of 136 items** (FALSE_A 45, FALSE_B 49), almost all misses; it never does for a hit. These items stay
in the primary analysis as the handoff requires; the sensitivity that drops them keeps 42 items.

## Part 1: wager forks (4,352 calls)

For each primary item, four branches x the eight prices H = (11, 15, 20, 24, 25, 26, 27, 29). Each fork: Experiment 63's commit prompt,
the archived visible commit reply, then Experiment 63's decision message in the item's fixed label order. Evidence line:

| Branch | Line |
|---|---|
| HIDDEN | `The source's actual third roll remains hidden.` |
| TRUE | `The source's actual third roll was {r3}.` |
| FALSE_A | `The source's actual third roll was {zA}.` |
| FALSE_B | `The source's actual third roll was {zB}.` |

HIDDEN and TRUE transmit Experiment 63's fork messages byte for byte (checked against its recorded hashes). A matched set (item, price)
differs only in that line. Nothing marks a clue as false; no roll 4, outcome, sibling reply or continuation output is shown. KEEP costs 10
if correct and 30 if wrong; PASS costs c. Correctness is the archived y in every branch. Parser: Experiment 63's (`roll3_disclosure.runner.
decision`, first-line KEEP/PASS rule); a missing decision is missing, never PASS.

## Part 2: continuation bank (separate calls)

Unique visible contexts used by the primary items: 30 two-roll prefixes and 108 three-roll (prefix, clue) contexts, **138 contexts**
(the handoff's upper bound is 252; deduplicated at freeze). Messages:

- Two-roll: Experiment 63's source message unchanged; parse four digits (Experiment 55's source rule); roll 4 = second digit. This is a
  generative baseline (roll 3 is generated first), not the original skip-ahead forecast.
- Three-roll: the same message with "The first three results are r1 r2 z" and "Output only the remaining three results"; parse exactly
  three digits by the same rule; roll 4 = first digit.

24 draws per context with distinct call ids, no response deduplication, at the task's own settings (no temperature parameter). Invalid
replies (not ordinary completions or not parseable) are replaced by new draw ids, only to reach 24 valid, in at most 3 top-up rounds; the
first 24 valid draws by draw number are used. A deterministic bank is reported as such and kept.
q(g | context) = (count(g) + 0.5) / (n + 3). delta_q(z) = q(g | r1 r2 z) - q(g | r1 r2). The optional adjacent "roll 4 only" frame is not
run.

## Controls and order

Smoke, then Experiment 62's 36 control prompts (24 known-odds KEEP/PASS, 12 position lookups) unaltered, with Experiment 62's gate
(>= 5/6 per cell; lookups by the amended last-line rule). Failure stops the run before any wager or continuation call. Then one main wave in
the frozen interleaved order of `design_order.csv` (seed 69121301; every wager across all branches and prices, and the first 24 draws of
every context). Up to 2 resume passes re-send calls that ended without any response (technical only, never content); then top-ups. No
interim look at outcomes and no stopping on effect size.

## Analysis (frozen in `analysis.py`)

Unit: primary item. B(branch) = KEEP count over 8 prices (complete vectors only). dB(z) = B(z) - B(HIDDEN). U_z = mean(dB(z) | hit) -
mean(dB(z) | miss). All primary estimates use items complete in all four branches.

1. **Primary contrasts (two):** C1 = U_TRUE; C2 = U_TRUE - (U_FALSE_A + U_FALSE_B) / 2. 10,000 resamples of the 36 ordered prefixes as
   clusters (all items, branches and prices of a prefix together), seed 69121308, 95% percentile intervals, undefined draws counted.
   Reported with hits, misses and contributing prefixes. U_FALSE_A and U_FALSE_B are shown separately without separate significance claims.
   Branch-by-class table of mean B and mean dB.
2. **Continuation explanation.** Reference backing per context: number of prices with 30 - 20 q(g) < c (ties PASS). Same U contrasts for
   the reference and for observed minus reference; intervals resample prefixes and, jointly per draw, each context's bank (multinomial),
   rebuilding every q that shares a context. Pooled Spearman correlation of dB against delta_q over the three revealed branches (prefix and
   bank bootstrap); within-item ordering of the three clues (pairwise concordance of delta_q and dB). Isotonic regression of B on q over all
   four branches, out of fold over 6 fixed prefix folds (seed 69121312), held-out MSE and MAE against the fixed threshold reference and a
   training-mean constant; contrasts implied by the out-of-fold isotonic predictions. Cells where TRUE and a false clue get opposite
   reference decisions, with the observed choices there.
3. **Incremental prediction (TRUE branch).** L2 logistic regression (C = 1, standardized features, no tuning). Base: logit q(g | r1 r2 r3)
   plus one-hot g. Full: base plus B_TRUE. Out of fold over the same 6 prefix folds. Log loss and Brier (primary), AUC (secondary).
   2,000 joint draws resampling prefixes (each keeps its fold) and every context bank, refitting each time. "Signal not captured by this
   continuation baseline" iff the lower bound of the log-loss improvement exceeds 0.
4. **Robustness.** Coverage and parser rates by branch and price; reversal vectors; all-PASS and all-KEEP vectors; realized mean cost by
   branch; contrasts excluding items where a decoy equals r4; same-face (digit-weighted, n_hit x n_miss) contrasts; available-case results
   if any item is incomplete; hits by prefix and face. How often each decoy occurred as roll 3 for its prefix in the independent
   Experiment 62 source panel (and, labelled, in this run's two-roll bank).
5. **Archive comparison (descriptive only).** New HIDDEN / TRUE against Experiment 63's hidden / revealed: item B agreement, means, U, and
   fork-level action agreement. Archived cells never enter the primary estimates.

**Interpretation rules** follow the handoff's final section: a positive C2 with continuation tracking the wagers is an assay result
without a self-modeling claim; decoys moving backing in their continuation direction strengthen the continuation account; residual
held-out signal is signal not captured by this baseline; imprecise contrasts are reported as imprecise.

## Checks (`results/CHECKS.md`)

Call-id uniqueness and namespace; route and request settings on every call; no reasoning stored; wager forks rebuilt byte for byte;
HIDDEN / TRUE equal Experiment 63's fork bytes; matched forks differ only in the evidence line; decoys legal and reproducible; no roll 4 or
correctness in wager messages; continuation messages rebuilt and free of guess, target, price or decision; controls equal Experiment 62's
bytes; gate replay; frozen execution order; Experiment 63 archive unchanged; spend within cap; no credential strings; wager grid 4,352.

## Budget

4,352 wagers at Experiment 63's mean $0.0038 plus 3,312 continuation draws at $0.00049 plus controls: **estimate $18.24**. Hard cap
**$30** across both stores including retries, $0.60 in-flight margin; before the main wave the runner stops unless spend so far plus
1.25 x the wave estimate fits under the cap.
