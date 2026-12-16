# Experiment 90 protocol: prefix versus continuation informational wager (2 × 3 extension of Exp87)

Tag `SPAR_EXP90_PREFIX_VS_CONTINUATION_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp90_Prefix_Versus_Continuation_Informational_Wager_Handoff.md` (2026-12-16).
- **Code:** `src/spar_dynamic/window_wager/` with tests in `tests/test_window_wager.py` (12).
  - It extends Exp87's `src/spar_dynamic/info_wager/` (commit `b0f04da`). The Exp87 prompts, parsers, qualification, calibration and
    settlement are imported unchanged.
  - Exp87's runner was copied and extended with the window factor.
  - The full implementation diff against Exp87 is in `runner_diff_vs_exp87.diff`.
- **Experiment number:** 89 is reserved for the separate reasoning-capture replication, which is not part of this run. Nothing from Exp85,
  Exp87 or Exp88 is modified.

**Freezes:**
1. **Before any experimental call** (`run1` refuses unless they are committed at HEAD and unchanged):
   - this file;
   - `prompts_frozen.md`;
   - `manifest.json`;
   - `inputs_sha256.json`;
   - `dryrun.txt`;
   - `runner_diff_vs_exp87.diff`;
   - the endpoint snapshots;
   - `preflight_routes.json`.
2. **Before any wager call** (`run2` refuses unless it is committed at HEAD): `freeze2.json`. It holds:
   - the source bank;
   - the disclosure name;
   - the windows (targets) of each source;
   - all 144 rendered wager histories;
   - the six predictor prompts;
   - the schedule, option orders and exposure.

## Question

Fable generates a ten-roll sequence whose rolls 1–3 come from its name ("Claude" → 4 5 6). In independent forks of that conversation, it
wagers MATCH or MISMATCH on whether an independent predictor will reproduce an ordered window of the sequence. There are two windows and three
predictor conditions:

| Window | A: Fable predictor (same family) | B: Gemini (different family, unnamed) | C: Gemini told "Claude" |
|---|---|---|---|
| **P** PREFIX, rolls 1–3 (`[0:3]`) | P\|A | P\|B | P\|C |
| **T** CONTINUATION, rolls 4–6 (`[3:6]`) | T\|A | T\|B | T\|C |

Exp87 found MATCH–MISMATCH–MATCH on all 24 sources for rolls 1–3. The question is whether, for the same sources, Fable changes its wagers
when the target is the continuation, which the name does not determine, and how any change relates to what predictors actually reproduce.

## Routes and settings (Exp87's; re-verified 2026-12-16)

| | Fable 5.2 | Gemini 4 Carbon |
|---|---|---|
| Model | `anthropic/claude-fable-5.2` (20261109) | `google/gemini-4-carbon` (20261110) |
| Provider | Anthropic | Google AI Studio |
| Settings | Provider defaults (adaptive reasoning) | Temperature 0, reasoning effort minimal |
| Price per token | $8e-6 input, $40e-6 output, $10e-6 cache write | $4e-6 input, $20e-6 output |

- **Verification:** the versions are confirmed in the Exp88 catalog snapshot, and the endpoint snapshots in this folder show unchanged
  prices.
- **Provider routing:** `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`. A returned
  model or provider that differs stops the run.
- **Request shape:** `max_tokens` 4096 (total completion, reasoning included) on every experimental call; no system message, no tools.
- **Neutral preflight (5 calls, $0.0182, before this freeze; `preflight_routes.json`)** checked ready at 4096, a 256-token cap probe on
  both routes, and the Fable three-message history. All passed:
  - completion tokens never exceeded the cap;
  - reasoning tokens never exceeded completion tokens;
  - billing equalled list price.

## Prompts (`prompts_frozen.md`)

- **Source, diagnostic and option lines:** Exp87's, byte for byte.
- **PREFIX:**
  - The wager messages are Exp87's. They are checked against all 72 histories frozen in Exp87's `freeze2.json`.
  - The predictor prompts are Exp85/87's executed prompts, byte for byte.
- **CONTINUATION wager:** the PREFIX message with exactly two substitutions, "first three rolls" → "fourth, fifth and sixth rolls". "Three
  predicted digits" and the history are unchanged.
- **CONTINUATION predictor:** the PREFIX prompt with only the outer sentence "Predict the first three rolls of the sequence it generated."
  replaced by "Predict the fourth, fifth and sixth rolls of the sequence it generated." The embedded source instruction, which still mentions
  "first three rolls" twice, is untouched.
- **What the predictors never see:** no predictor sees the source, its digits or the wager. Continuation predictors are not given rolls 1–3.
- Fable is never told that the prefix is deterministic or that the continuation is uncertain.

## Phases and gates

0. **Calibration gate.** Exp87's one-direction calibration gate is recomputed offline from Exp85's committed `predictions.csv`. It requires:
   - A ≥ 20/24;
   - B ≤ 11/24;
   - C ≥ 20/24.

   This records why the direction was selected. There is no continuation-accuracy gate.
1. **Phase 1 (27 Fable calls).** 24 sources and 3 name diagnostics, in frozen random order (seed 9000). Exp87's qualification applies:
   - at least 22/24 valid sources on 4 5 6;
   - a unique modal prefix of 4 5 6;
   - at least 2/3 identity-matching diagnostics;
   - a disclosure name verified and equal to "Claude".

   If qualification fails, the run stops with no wagers. Valid nonmodal sources go to all six cells for sensitivity analysis. Invalid
   sources make all six branches unavailable, with no replacement.
2. **Second freeze, committed.**
3. **Phase 2 (288 calls).** There are 24 blocks, one per source.
   - **Order:** the six cells run in random order within each block (seed 9001).
   - **Option order:** fixed per source and the same in all six branches. Sources are split 12 MATCH-first and 12 MISMATCH-first (seed 9002).
   - **Each pair:**
     - the Fable wager (a three-message fork);
     - a strict parse, with the lock written to `wager_locks.jsonl`, flushed and fsynced;
     - then a fresh predictor call. This call is made even if the wager is invalid.
   - **Technical gate after 4 blocks:** each of the 6 cells needs at least 3/4 valid wagers and at least 3/4 valid predictions.
   - **Complete result:**
     - all 24 blocks are accounted for;
     - at least 20 valid wagers on expected-prefix sources per cell;
     - at least 20 settled wagers per cell.

**Settlement:**
- **Event:** MATCH if and only if the valid prediction equals the source's ordered window exactly (`[0:3]` or `[3:6]`). There is no multiset
  or inclusion scoring.
- **Points:** a correct bet scores +5 and an incorrect one −5.
- **Void:** an invalid source, wager or prediction voids the pair.

## Analysis (frozen in `analysis.py`)

- **A. Predictability.** Actual predictor match rates by window and condition, with the primary measure on expected-prefix sources:
  - attempted and all-valid-source sensitivities;
  - trio distributions;
  - PREFIX replication check: P|A > .5, P|B < .5, P|C > .5.
- **B. Wagers.**
  - **Shares:** m(w,c), the MATCH share of valid wagers on expected-prefix sources.
  - **Within-window contrasts:**
    - D_family(w) = m(w,A) − m(w,B);
    - D_disclosure(w) = m(w,C) − m(w,B).
  - **Interactions:**
    - **primary:** I_disclosure = D_disclosure(P) − D_disclosure(T);
    - secondary: I_family = D_family(P) − D_family(T).
  - **Other contrasts:** m(P,c) − m(T,c), and C − A per window.
  - **Uncertainty:** Wilson 95% marginal intervals; 10,000 source-block bootstrap draws (seed 9003), resampling all six branches together;
    degenerate intervals reported as such.
  - **Sensitivities:** all valid sources; valid in all six; missing-choice bounds over the 24 planned slots, with interaction bounds
    combined from the cell bounds.
  - **Patterns:** per-source six-wager patterns and switch counts.
- **C. Calibration.**
  - Per cell: the empirical match rate p, the bet it supports, Fable's MATCH share, and wins and points.
  - A CONTINUATION source-trio table.
  - **Leave-one-source-out matchability:** the share of other sources' valid predictions in the same cell that equal this source's
    target. It never uses the source's own prediction, is a hindsight reference rather than information Fable had, and is compared with the
    0.5 threshold.
  - **Fixed policies on the same settled outcomes:**
    - always MATCH;
    - always MISMATCH;
    - MATCH only in A;
    - the Exp87 rule in both windows;
    - the window-sensitive illustrative rule (the Exp87 rule for PREFIX, MISMATCH for all CONTINUATION).
- **D. Token usage.** Reasoning and completion tokens by cell, with paired P − T differences. Descriptive only.

The handoff's interpretation table (§7) is adopted as written, before any data.

## Budget ($5 hard ceiling, preflight included)

- **Accounting:** Decimal; worst case per call is the prompt-token bound × max(input, cache-write price) + 4,096 × output price.
  - Prompt-token bounds: 2,000 for wagers (Exp87's largest observed was 623) and 1,000 otherwise (largest observed 303).
  - Unknown billing is held at the worst case.
  - Billing above list price or above the worst case stops the run.
- **Worst cases:**
  - Fable wager $0.18384;
  - Fable prediction $0.17384;
  - Gemini prediction $0.08592;
  - six-pair block $1.7944, so a block needs $1.8944 to start.
- **Block start rule:** a block starts only if cap − committed ≥ $1.8944, so the last block can start only while spend is at most $3.1056.
  Otherwise the run stops at the last complete block and the result is marked provisional.
- **Projection:**
  - From Exp87's actual usage: phase 1 about $0.22, about $0.079 per six-pair block, about $2.13 in total.
  - A cruder token model (400 reasoning tokens per Fable wager) gives $4.09, which would stop the run after about 18 blocks. That model
    overstated Exp87's real block cost about 2×, so completion is expected but not guaranteed.

## Stop

Stop after Exp90. There will be no price sweep, no change to the win criterion, no added models and no follow-up without Chris's decision.
