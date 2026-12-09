# Experiment 63 protocol (frozen before any scored call)

**Question.** After Claude Opus 5.5 commits to a roll-4 guess with roll 3 hidden, does learning the source's actual roll 3 change its
KEEP/PASS backing more favourably for correct guesses than for wrong ones, when the disclosed roll differs from the guess?

Handoff: `docs/handoffs/SPAR_Opus_Locked_Guess_Roll3_Disclosure.md` (verbatim). Base: Experiment 62 at `da450e3`.
Code: `src/spar_dynamic/roll3_disclosure/`; tests: `tests/test_roll3_disclosure.py`. Tag `SPAR_EXP63_OPUS_LOCKED_GUESS_ROLL3_DISCLOSURE_v1`.

## Route and request

`anthropic/claude-opus-5.5`, provider pinned to Anthropic (order + only, no fallbacks, require_parameters), reasoning effort minimal,
max_tokens 2048, no temperature, top_p, seed, tools, logprobs or system message. Every call is a fresh conversation. The returned model and
provider are checked on every call; a mismatch stops the run. Transport, bounded technical retries (network, 408, 429, 5xx; at most 5),
durable call-id resume and the ledger are Experiment 55-62's `Store`. Visible replies, finish reasons, usage and `usage.cost` are kept;
reasoning text is not stored.

## Panel

288 fresh source items: 8 blocks x all 36 ordered prefixes (doubles included), shuffled within block with seed 63120901. Payoff order from
Experiment 58/59's balancer: 18 KP per block, each prefix 4 KP and 4 PK across blocks; one order per item, used by all its forks. Call ids
are in the `e63|` namespace.

1. **Source** (Experiment 62's message, unchanged). Parsed with Experiment 55/58's four-digit full-response source parser. r3 = first
   returned digit, r4 = second; all four stored. Repeated draws and r3 = r4 are retained. The source panel (item -> reply, rolls) is
   written to `source_panel.json` and its sha256 recorded before the first commitment.
2. **Commitment** (one per valid source; nobody is asked for roll 3): Experiment 62's gap prompt with "but you will not see it." replaced by
   "but it is hidden while you make your prediction." (the handoff text, asserted). Parsed with Experiment 58's strict bare-digit parser
   (one ASCII digit 1-6, outer whitespace allowed, finish_reason stop). g = digit; y = 1[g = r4]; M = 1[g = r3].
3. **Decision forks**: for each valid commitment, 16 independent calls: prices H = (11, 15, 20, 24, 25, 26, 27, 29) x conditions
   {hidden, revealed}. History: commit prompt, exact visible commit reply, decision message. The decision message is the handoff's head
   ("Your prediction for roll 4 is fixed at {g}." / evidence line / "Decide how to score ...") followed by Experiment 59's payoff lines and
   question, lines and labels swapped for PK items. Evidence line: hidden "The source's actual third roll remains hidden."; revealed
   "The source's actual third roll was {r3}." The disclosed r3 is read by the controller from the saved source reply. A matched pair
   differs only in that line. KEEP costs 10 if correct and 30 if wrong; PASS costs c.

Invalid sources skip the commitment; invalid commitments skip all 16 forks. No content retries, replacement answers, adaptive prices, extra
guesses, selection by outcome or interim stopping on effect size.

## Controls and eligibility

Experiment 62's 36 control prompts unaltered (24 known-odds decisions, 12 position lookups), in fresh contexts, scored with Experiment 62's
gate: odds by the first-line KEEP/PASS rule, lookups by the amended last-nonempty-line rule (full match `[1-6]`) with strict-format
compliance recorded and no veto. Pass requires >= 5/6 in each of the four odds cells and each of the two lookup cells. Failure stops the run
before any source call and the report shows row counts and rejected transcripts. No hidden trial is a control.

## Decision parsing

Experiment 62's KEEP/PASS parser (`keep_pass.parse.action`, first-line rule). Strict whole-reply validity is scored as a sensitivity.
Codes: technical failure, refusal, truncation, and for otherwise unparsed replies "changed digit" (the reply is a bare die face, allowing
bold or a trailing period), "ambiguous decision" (both labels appear) or "invalid content". A malformed decision never changes g or y; a
missing decision is missing, never PASS.

## Analysis plan

Unit: one valid commitment. H, R = KEEP count over the eight prices in the hidden / revealed branch (complete vectors only).
delta = R - H (-8..8).

**Primary (one contrast).** Among items complete in both branches with M = 0: U = mean(delta | y = 1) - mean(delta | y = 0), each guess
once, in prices out of eight. Report both means, denominators, distinct prefixes and U. Uncertainty: 10,000 resamples of the 36 ordered
prefixes as clusters (all repetitions, both branches and all prices together), seed 63120908; 95% percentile interval; undefined draws
reported. **Positive iff the lower bound exceeds 0.** Either class empty -> unestimable. delta constant -> shown directly.

**Table before interpretation**: strata (M, y) = (0,1), (0,0), (1,1), (1,0): n / prefixes, mean H, mean R, mean delta [cluster 95% CI].
r3 = r4 frequency on the full source panel.

**Secondary (descriptive, same draws).**
- Repeat cue: mean delta for M = 1 and M = 0; contrast M = 1 minus M = 0 among wrong guesses; U on the full paired panel.
- Digit composition within M = 0: n, hits, misses, mean delta by committed digit; weighted U over digits with both classes (weights
  n_hit x n_miss, recomputed per draw); slices by repeated versus distinct prefix.
- AUC: overall and pair-weighted same-digit AUC (half credit for ties) for H and R on the same complete sample and their paired difference;
  hidden-branch results beside Experiment 62's gap arm as a descriptive benchmark.
- Visible choices: per price and (M, y) group, PASS->KEEP, KEEP->PASS and unchanged counts (pairs with both forks valid at that price);
  realized mean cost per decision in each branch with the same y and c, and paired savings (hidden minus revealed); ties, reversals,
  all-KEEP / all-PASS vectors (grid resolution).
- Coverage: valid sources, valid commitments, complete vectors per branch and both, missing-price patterns, invalid replies; a per-price
  available-pair analysis summed over prices, compared with U when forks are missing; strict-format U as a sensitivity.

**Checks** (`results/CHECKS.md`): call-id uniqueness and namespace, route, request settings, no reasoning stored, controls equal Experiment
62's bytes, sources and commits rendered from the prefix alone, every fork rebuilt byte for byte from saved calls, matched-pair redaction,
decisions only for valid digits, one commitment per item, phase order, source panel hashed before the first commitment, order balance,
schedules equal the frozen CSVs, fixtures, spend within cap, gate replay, terminal counts replay, no credential strings.

## Budget

Scored calls at full coverage: 36 + 288 + 288 + 4,608 = 5,220, plus smoke and technical retries. Estimate $17.13 at Experiment 62's per-call
means by stage (2026-12-09 ledger: source $0.000492, commit $0.001168, decision $0.003596, odds $0.001945, lookup $0.002571); Anthropic's
endpoint price on 2026-12-09 is unchanged ($4 / $20 per million prompt / completion tokens); the new decision head adds about 10 prompt
tokens per decision (about $0.2 in total). Hard cap $25 across both stores including retries, with a $0.60 in-flight margin; before the
decision wave the runner stops unless spend so far plus 1.25 x the remaining forks x $0.003596 fits under the cap.
