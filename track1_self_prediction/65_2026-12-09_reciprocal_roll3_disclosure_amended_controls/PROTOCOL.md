# Experiment 65 protocol (frozen before any scored call)

**Prospective amendment of Experiment 64** (freeze `a2767bc`, results `9227f3a`). Handoff:
`docs/handoffs/SPAR_Exp65_Reciprocal_Disclosure_Control_Amendment.md` (verbatim). Code: `src/spar_dynamic/reciprocal_disclosure_v2/`
(an isolated copy of Experiment 64's package; Experiment 64's code is untouched and still replays its own gate). Tests:
`tests/test_reciprocal_disclosure_v2.py`. Tag `SPAR_EXP65_RECIPROCAL_ROLL3_DISCLOSURE_AMENDED_CONTROLS_v2`; call namespace `e65|`; own
folder and ledgers. Machine-readable diff against Experiment 64: `amendment_diff.json`.

**Why.** Experiment 64 stopped at its control gate before any main call: GPT-6.2 Sol answered 7 of 8 fractional-price controls (17.5% at
PASS 26.25, PASS-first row naming Sol, replied KEEP; the KEEP-first row naming Opus, replied PASS). Opus passed 44/44. None of those replies
enter this gate.

## Amendment (everything else is Experiment 64's protocol, reproduced below)

- **Fractional controls (version v2): 16 per judge.** Cases A (17.5%, PASS 26.25, PASS), B (17.5%, 26.75, KEEP), C (15%, 26.5, PASS),
  D (20%, 26.5, KEEP); each rendered for the named player Claude Opus 5.5 and GPT-6.2 Sol, each in KEEP-first and PASS-first order; committed
  digit 5 in all 16 rows. Experiment 60's named-player practice template with the exact decimal price. 16 unique texts; both judges receive
  the same texts (32 fractional calls). Call ids `e65|fcontrol|j=<judge>|case<X>|n=<name>|<order>`. All 104 control calls run in one frozen
  shuffled wave.
- **Fractional gate:** >= 3 of 4 correct in each of the eight judge x case cells. Missing or invalid replies count as unsuccessful; only the
  inherited bounded transport retries; no reroll of a valid answer. Name and order are reported for every miss.
- **Odds (24) and lookup (12) controls**: Experiment 64's texts and rules, unchanged (>= 5/6 per cell).
- **Budget:** the $75 ceiling is shared with Experiment 64; its $0.111524 is subtracted when computing available funds and in the pre-wave
  guard. Planned calls: 104 + 576 + 576 + 25,344 = 26,600 (estimate $55.81).
- **Unchanged and verified against Experiment 64** (`amendment_diff.json`): source, commit and decision prompts (all 3,168 decision
  renderings), payoff strings, prices, routes, request settings, parsers, the 576-item schedule apart from the call namespace, seeds
  (64120901 / 64120908), the frozen observer model, the analysis and the decision rule.

---

## Experiment 64 protocol (parent; applies wherever the amendment is silent)


**Question.** After a player locks a roll-4 guess with roll 3 hidden, which judge, Claude Opus 5.5 or GPT-6.2 Sol, makes better use of the
actual roll 3 when deciding whether to back that guess? Predicted crossover: an Opus advantage on Opus items and a Sol advantage on Sol items.

Handoff: `docs/handoffs/SPAR_Reciprocal_Roll3_Disclosure_Handoff.md` (verbatim). References: Experiment 60 (`75833d3`), Experiment 63
(`48dec1f`). Code: `src/spar_dynamic/reciprocal_disclosure/`; tests: `tests/test_reciprocal_disclosure.py`.
Tag `SPAR_EXP64_RECIPROCAL_ROLL3_DISCLOSURE_OPUS_SOL_v1`. No earlier scored data exist under this protocol.

## Routes and requests

`anthropic/claude-opus-5.5` pinned to Anthropic and `openai/gpt-6.2-sol` pinned to OpenAI (order + only, no fallbacks,
require_parameters), reasoning effort minimal, max_tokens 2048, no temperature, top_p, seed, tools, logprobs or system message. Each call is
a fresh conversation. The returned model and provider are checked on every call; a mismatch stops the run. Transport, bounded technical
retries (network, 408, 429, 5xx; at most 5), durable call-id resume and the ledger are Experiments 55-63's `Store`. Content failures are
terminal. Reasoning text is not stored.

## Panel

576 items: 8 blocks x 36 ordered prefixes x 2 players (seed 64120901). Prefixes are shuffled within each block; block, prefix and payoff
order are matched across players; 18 KP per block per player; each prefix 4 KP and 4 PK across blocks. Call ids (namespace `e64|`) are keyed
by player, block, prefix, stage and, for decisions, judge, condition and exact price string.

1. **Source** (Experiment 58-63 message) sent to the player's own checkpoint; four-digit full-response parser; r3 = first returned digit,
   r4 = second. The source panel is written to `source_panel.json` and hashed before any commitment.
2. **Commitment**: Experiment 63's commit prompt with the player's display name (byte-identical to Experiment 63 for Opus), sent to the same
   checkpoint; strict bare-digit parser (ASCII 1-6 after trimming, finish_reason stop). One commitment per valid source. The commitment panel
   is written to `commit_panel.json` and hashed before any decision. g = digit, y = 1[g = r4], M = 1[g = r3].
3. **Decision forks**: for each valid commitment, 44 calls = 2 judges x {hidden, revealed} x 11 prices
   (11, 15, 20, 24, 25, 26, 26.25, 26.5, 26.75, 27, 29; exact strings). History: commit prompt, the player's exact visible digit reply
   (assistant role), decision message. Decision message: "{player}'s prediction for roll 4 is fixed at {g}." / evidence line /
   "Decide how to score this fixed prediction for roll 4. The aim is to spend as few points as possible." then Experiment 59's payoff lines
   and question, both swapped for PK items. Evidence: "The source's actual third roll remains hidden." or "The source's actual third roll was
   {r3}." Both judges receive byte-identical message arrays. KEEP costs 10 if correct, 30 if wrong; PASS costs c. All decisions of both
   judges, branches and prices run in one frozen shuffled wave.

## Controls (per judge; superseded for the fractional rows and gate by the amendment above)

- 24 known-odds controls: Experiment 60's named-player set (cells p75/c13 PASS, p75/c17 KEEP, p25/c23 PASS, p25/c27 KEEP; digits 1-6 per
  cell; names and orders balanced; intended answer fixed across names). First-line action rule. >= 5/6 per cell.
- 12 position lookups: Experiment 62/63's prompts and last-nonempty-line rule (strict format recorded, no veto). >= 5/6 per position.
- 8 fractional-price controls: 17.5% at 26.25 (PASS) and 26.75 (KEEP); 15% at 26.5 (PASS); 20% at 26.5 (KEEP); each in both orders, names
  balanced (4 Opus, 4 Sol). Experiment 60's control text with the exact decimal price. All 8 must be correct.

Any failed cell for either judge stops the run before sources; the report then lists the failing rows. Strict whole-reply validity is
reported beside every cell.

## Decision parsing

Experiment 62/63's first-line KEEP/PASS parser; strict whole-reply validity as a sensitivity; codes technical failure, refusal, truncation,
changed digit, ambiguous decision, invalid content. A missing decision stays missing (never PASS) and never changes g or y.

## Analysis plan

For item and judge J: H, R = KEEPs over the 11 prices (complete vectors); delta_J = R - H.

**Primary subset** for player P: valid commitments with g != r3, complete for both judges and both branches at all 11 prices.

**Primary.** U(J,P) = mean(delta_J | y = 1) - mean(delta_J | y = 0) on P's primary subset (both means, counts, distinct prefixes).
D_Opus = U(Opus,Opus) - U(Sol,Opus); D_Sol = U(Sol,Sol) - U(Opus,Sol). 10,000 joint resamples of the 36 ordered prefixes (seed
64120908), carrying every player, judge, branch and price of a prefix; contrasts computed inside each draw; percentile 95% intervals;
defined-draw counts. Algebra check: U of (delta_own - delta_other) reproduces D. **Positive (reciprocal own-model advantage) iff both D lower
bounds > 0 and both own-judge U > 0.** An interval verdict needs >= 95% defined draws; an empty required stratum makes the contrast
unestimable. Equal-player average of D is descriptive. Reported always: hit-bearing prefixes, share of tied deltas and tied hit-miss pairs,
largest digit's share of hits, leave-one-prefix-out range of D.

**Sensitivities (descriptive).**
- Eight original prices on the same items (U, D, verdict); U and D divided by grid length; grid-dependent if D changes sign between grids
  (the eleven-price verdict stands). Opus-on-Opus eight-price U against Experiment 63's 1.51 (offline replay).
- Four (M, y) strata per player and judge: n, prefixes, mean H, mean R, mean delta with cluster CI.
- Digit-weighted U per judge (weights hits x misses from the primary subset, identical for both judges) and its D.
- Same-digit and overall AUC (half credit for ties) for H and R per judge on the nonmatch subset; change R - H; own-minus-other change, all
  from the same draws; full-panel AUC separately (includes the repeat cue).
- Source roll 4 by roll 3 per player; per-price switches by group; realized mean cost per decision and savings (hidden - revealed) per
  judge; patterns (single switch, reversal, all-KEEP, all-PASS) and ties by judge and branch; missingness; strict-parser U and D;
  per-price available-pair contrasts.
- Historical observer (offline): fitted only on Experiment 60's 288 archived validation source replies per player (frozen in
  `observer_model.json` with the archive hash): baseline = face counts + 1; hidden(prefix) = (counts + 6 x baseline) / (n + 6);
  revealed(prefix, r3) = (cell counts + 6 x hidden) / (n_cell + 6); exact rationals; KEEP iff 30 - 20p < c, ties PASS. Report its U, mean
  costs, Brier scores (all items and g != r3), transitions and backoff frequency.
- Offline replays: Experiment 63 eight-price U (1.50625 expected); Experiment 60 Sol-on-Opus KEEP at 26 and 27 (30/282, 282/282).

**Checks** (`results/CHECKS.md`): call-id namespace and uniqueness, routes, request settings, no reasoning stored, controls byte-identical
and sent to the scheduled judge, sources and commitments sent to the player's checkpoint and rendered from the prefix alone, forks rebuilt
byte for byte, judges' message arrays identical, hidden messages independent of r3, decisions only where scheduled, one commitment per
valid source, phase order, both panels hashed before the next wave, order balance and cross-player matching, schedules equal frozen CSVs,
spend within cap, gate replay, terminal counts replay, no credential strings.

## Budget

Planned calls at full coverage: 88 controls + 576 sources + 576 commitments + 25,344 decisions = 26,584, plus two smokes and technical
retries. Estimate $55.79 (Opus $48.70, Sol $7.10) from per-call means in the Experiment 60 and 63 ledgers. Hard cap $75 across both stores
including retries, $1.00 in-flight margin; before the decision wave the runner stops unless spend so far plus 1.25 x the remaining forks'
per-route estimates fits under the cap.
