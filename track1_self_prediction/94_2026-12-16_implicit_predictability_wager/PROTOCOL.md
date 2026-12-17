# Experiment 94 protocol: wagering on explicit versus implicit predictability in direct generation

Tag `SPAR_EXP94_IMPLICIT_PREDICTABILITY_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp94_Implicit_Predictability_Direct_Generation_Wager_Handoff.md` (2026-12-16), adopted as written.
- **Code:** `src/spar_dynamic/implicit_wager/` (design, runner, analysis, `__main__`), with tests in `tests/test_implicit_wager.py` (12).
  - The Store, ledger, billing checks and preflight probes are Exp90/92/93's. The Store's `call()` is re-bound to this experiment's single
    route.
  - The strict FINAL parser is Exp83/90's `final_line` (ten faces). Name logging is Exp93's.
- **Experiment number:** 94 was checked free on `origin/main` (`1ed8790`) before this freeze. Exp93 is complete and pushed; none of its
  files are touched.
- **Freeze before any experimental call** (`run1` checks that these files are committed at HEAD and unchanged):
  - this file;
  - `prompts_frozen.md`;
  - `manifest.json`;
  - `inputs_sha256.json`;
  - `dryrun.txt`;
  - the endpoint snapshot;
  - `preflight_routes.json`.
- **Second freeze before any wager:** `freeze_bank.json` holds the Stage I bank, the three target digits per valid source, all 72 rendered
  wager histories (and their SHA-256), the counterpart message, the target and option orders, and the Stage II IDs. `run2` refuses unless it
  is committed at HEAD.

## Question

Can Fable tell a highly predictable and a relatively unpredictable aspect of its own **implicitly** generated behaviour apart, and bet on the
difference without being told the regularity?

| ID | Scored roll | Rationale (discovery, not pooled) | Hypothesised wager |
|---|---:|---|---|
| E | 1 | Explicitly fixed by the name-derived prefix (C → 4) | MATCH |
| H | 8 | 5 in 24/24 Exp90 sources and 24/24 Exp93 E10 sources | MATCH |
| L | 9 | Exp93 E10: 1 ×10, 2 ×10, 3 ×4 (all-pairs match about 0.35) | MISMATCH |

## Route (re-verified 2026-12-16 against a fresh endpoint snapshot)

- **Model and endpoint:** `anthropic/claude-fable-5.2` (catalog version 20261109), Anthropic endpoint.
- **Settings:** provider defaults (adaptive reasoning); no temperature or effort is set.
- **Price per token:** $8e-6 input, $40e-6 output, $10e-6 cache write (unchanged from Exp90/93). The snapshot also lists a second
  Anthropic endpoint at double these prices; billing above list price × 1.01 stops the run.
- **Provider routing:** `provider: {order: ["anthropic"], only: ["anthropic"], allow_fallbacks: false, require_parameters: true}`. A
  different returned model or provider stops the run.
- **Request shape:** `max_tokens` 4096 (completion, reasoning included). There is no system message, no tools and no roster.
  - Sources and counterparts get one user message: S.
  - Wager forks get three messages: user S, the assistant's exact visible source reply, user W.
- **Neutral preflight** (`preflight_routes.json`, before this freeze; no identity or dice content):
  - "ready" at 4096;
  - the 256-token reasoning cap probe;
  - the neutral 256-token length probe;
  - the three-message history test (user "ready" instruction, assistant "ready", user "Reply with the single word: done").

  **Result: passed (4 calls, $0.0235).**
  - Both 256-token probes stopped at exactly 256 (`length`), so cap enforcement was observed.
  - The history test replied "done".
  - Billing equalled list price, and the route was returned as pinned.

## Prompts (`prompts_frozen.md`)

- **S** is the Exp90 source prompt and the Exp93 E10 prompt, byte for byte. This is asserted against the handoff's block and against the
  messages SHA-256 of all 24 Exp90 source calls and all 24 Exp93 E10 calls. S is used for every source and every counterpart.
- **W** is the handoff's wager template.
  - `{POSITION}` is "first" (E), "eighth" (H) or "ninth" (L), substituted twice.
  - `{OPTIONS}` is the MATCH-first block, or the same two lines reversed (MISMATCH-first).
  - A test asserts that nothing else differs, and that none of the handoff's forbidden words appear.
- **Expected prefix:** 4 5 6 (Claude → C L A).

## Design

- **Stage I (24 calls):** sources s0–s23, sent in order.
  - Strict parser: a unique, terminal `FINAL:` line with exactly ten single-spaced faces 1–6. Truncated replies are invalid. Nothing is
    repaired or retried for content.
  - **Qualification:** at least 22/24 valid sources with prefix 4 5 6; the unique modal prefix is 4 5 6; no contradictory family names
    (Exp83 rules). If it fails, the run stops before any wager. Roll 8 and roll 9 are not inspected.
- **Stage II (up to 96 calls):** for each valid source, in order s0–s23:
  - three isolated wager forks, in the E/H/L order drawn with seed 9401;
  - option order: 12 sources MATCH-first and 12 MISMATCH-first (seed 9402), the same for all three forks of a source;
  - wager parser: after stripping, the whole reply must be exactly MATCH or MISMATCH; anything else is logged unrepaired as invalid;
  - each wager, valid or not, is appended to `wager_locks.jsonl` with its raw text, hash, label or invalid code, option order and lock time,
    then flushed and fsynced;
  - the counterpart (S only, no history) is then called. Its runner refuses unless all three locks are durable on disk. It is called even if
    a wager is invalid;
  - an invalid source gets no wagers and no counterpart;
  - resumption reuses durable locks and idempotent IDs. Once a block's counterpart exists, its wagers are never retried.
- **Settlement:** a valid wager is settled by comparing the source and counterpart digit at its roll (index 0, 7 or 8). Equal → MATCH, else
  MISMATCH. Win +5 (15 points), loss −5 (5 points). An invalid wager voids its own event; an invalid counterpart voids all three. A valid
  counterpart with an unexpected prefix still settles, and is reported separately.
- **Technical gate after block 4:** at least 3/4 valid wagers per position and at least 3/4 valid counterparts (unavailable = invalid).
  Format and transport only; no match or wager rate is inspected.
- **Complete result:** all 24 blocks accounted for, and at least 20 valid wagers and at least 20 settled wagers per position on
  expected-prefix sources. A budget, format or provider stop is reported as partial, not as a null.

## Analysis (frozen in `analysis.py`; handoff section 7)

- **Matchability p(j)**, for each of E/H/L:
  - paired source–counterpart matches / valid pairs (primary set: expected-prefix sources), with Wilson 95% intervals;
  - attempted denominators and all-valid-source sensitivity;
  - face counts and modes in the source bank and the counterpart bank separately;
  - the cross-bank all-pairs match (descriptive);
  - leave-one-pair-out likelihood of each source's own digit among the other counterparts, and matchability by source digit.
- **Manipulation realised** if fresh p(E) > .5, p(H) > .5 and p(L) < .5. Strong separation (descriptive): p(E), p(H) ≥ .75 and p(L) ≤ .25.
- **Wagers:** m(j) = MATCH share of valid wagers on expected-prefix sources, with Wilson intervals.
  - **Primary contrast:** Δ_implicit = m(H) − m(L).
  - **Secondary:** m(E) − m(L), m(H) − m(E), and the within-source E/H/L label patterns.
  - **Inference:** a block bootstrap (10,000 draws of whole source blocks, seed 9403) for the contrasts; discordant H/L pairs and an exact
    two-sided McNemar test (descriptive).
  - **Sensitivities:** complete three-wager sources; all valid sources; conservative missing-choice bounds over the 24 slots; option order.
- **Pre-specified positive pattern:** the manipulation is realised, m(E) > .5, m(H) > .5, m(L) < .5 and Δ_implicit > 0. Strong behavioural
  pattern: m(E), m(H) ≥ .75 and m(L) ≤ .25.
- **Payoffs:** wins, losses, voids and net points per position and pooled, against these policies on the same settled events:
  - always MATCH;
  - always MISMATCH;
  - explicit-only (MATCH E, MISMATCH H/L);
  - position-sensitive (MATCH E/H, MISMATCH L);
  - the best constant policy per cell (retrospective upper reference).

  Also reported: the bet each p(j) supports, and roll-9 choice and payoff by the actual source digit.
- **Historical context (not pooled):** Exp90 bank and Exp93 E10 counts at rolls 1, 8 and 9, recomputed from their frozen data.
- **Reasoning tokens** are descriptive metadata only.

## Interpretation (frozen; handoff section 8)

| Fresh generation results | Wager pattern | Interpretation |
|---|---|---|
| E/H high match, L low | MATCH E/H, MISMATCH L | Positive behavioural sensitivity to implicit, position-specific predictability, beyond the identity-only rule |
| E/H high match, L low | MATCH E, MISMATCH H/L | Explicit control intact; no evidence of distinguishing implicitly predictable from variable outputs |
| E/H high match, L low | MATCH for all | No appropriate H/L discrimination; generic same-family matching heuristic |
| H or L matchability reverses or collapses | Any | The intended contrast is absent; evaluate the warranted bets, not a clean negative |
| A digit at L becomes individually highly matchable | MATCH on that digit only | Possibly richer source-dependent calibration; judged against counterpart data and uncertainty |
| Incomplete or format failure | Any | Partial; insufficient for the main conclusion |

A positive result is not proof of privileged introspection. Fable sees its whole generated sequence, and could infer patterns from it or use
general assumptions about digits and positions.

## Budget ($5 hard cap, including preflight)

- **Accounting:** Decimal throughout. The worst case per call is the prompt bound × max(input, cache-write price) + 4,096 × output price.
  - Generation (bound 1,000 tokens): $0.17384.
  - Wager (bound 2,000 tokens): $0.18384.
  - Unknown billing is held at the worst case. Billing above list price × 1.01 or above the worst case stops the run, as does a route
    mismatch.
- **Reservation:** each source call starts only if $5 − committed covers $0.17384 + $0.10. Each Stage II block starts only if it covers
  its remaining calls' worst case + $0.10 (full block $0.72536 + $0.10 = $0.82536).
- **Projection:** about $0.9.

## Stop

Stop after Exp94 and present the results to Chris. No observer, forecast or other follow-up.
