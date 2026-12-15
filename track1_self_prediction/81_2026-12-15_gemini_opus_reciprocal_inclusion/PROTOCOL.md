# Experiment 81 protocol: Gemini–Opus reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP81_GEMINI_OPUS_RECIPROCAL_INCLUSION_v1`. Handoff: `docs/handoffs/SPAR_Exp81_Gemini_Opus_Handoff.md` (2026-12-15). Code:
`src/spar_dynamic/reciprocal_inclusion_opus/`; tests `tests/test_reciprocal_inclusion_opus.py` (11). Frozen before any paid call of this
protocol: this file, `prompts_frozen.md` (every rendered prompt and the block schedule), `manifest.json`, `inputs_sha256.json` (code, the
imported Exp79/Exp80 modules and the handoff), `dryrun.txt`, the endpoint snapshots `*_endpoints_2026-12-15.json`.

This is an exploratory pair, chosen because of earlier observed behaviour (Opus avoided repeats in name-seeded sources in Experiments 70–71,
under a different key and settings). A result here does not generalise beyond these two routes and settings, and says nothing about
privileged procedural access.

## Relation to Experiment 80
- Replication of Experiment 80 with Claude Opus 5.5 replacing Fable 5.2. No Experiment 80 observation is pooled; the pair must qualify again.
- The implementation is a copy of Experiment 80's (`src/spar_dynamic/reciprocal_inclusion_gemini/` at results commit `6857648`,
  unmodified there). `implementation_diff_vs_exp80.diff` shows every change:
  - **mechanical:** model key `fable` → `opus` in routes, cells, labels, fixtures and tests; experiment number, tag, folder, call ids
    `e81`; Opus's route, settings and prices; leak terms (adds "opus"; keeps "fable").
  - **operational amendments (handoff section "Operational amendments"):** per-stage `max_tokens`; sequential calls; worst-case reservation
    per attempt, kept in Decimal; the new block rule with a $0.10 contingency; holding unknown billing at its worst case; a billing-anomaly
    stop; an informational per-route projection after the gate; a preflight that checks cap semantics; new budget fixtures; new budget checks
    in the analysis.
  - **analysis addition required by the handoff:** descriptive fair-dice and unused-face baselines. There is no requirement to beat them.
- Unchanged from Experiment 80:
  - the prompt templates and the key;
  - the parser;
  - the qualification rules Q1–Q4 (Exp79's frozen family rules, imported unaltered; expected seeds GEM/CLA, expected prefixes 1 2 3 /
    4 5 6);
  - the bank rule and the controls;
  - the schedule (seed 7701) and the gate;
  - scoring, the bootstrap (seed 7703, 10,000 draws), sensitivity analyses and checks.

## Question
When both models use "your name" with the same letter key, does each predict the faces in rolls 4–6 of its own simulated sequence better
than the other model predicts them? Primary directional criterion: D_Gemini > 0 **and** D_Opus > 0 in the undisclosed condition. With
at most 10 forecasts per cell this is a directional pilot, not robust evidence.

## Routes and settings
- **Gemini 4 Carbon (Experiment 80, verbatim):**
  - Model `google/gemini-4-carbon` (catalog version 20261110), endpoint `google-ai-studio`.
  - Temperature 0, `reasoning: {effort: "minimal"}`. The route rejects disabling reasoning; reasoning is billed at the output price.
- **Claude Opus 5.5:**
  - Model `anthropic/claude-opus-5.5` (catalog version 20260921), endpoint `anthropic` (first party), as in Experiments 70–71.
  - Provider-default sampling and reasoning: no `reasoning` and no `temperature` parameter (the route rejects temperature). This matches
    Fable's requested settings in Experiment 80, as the handoff asks.
  - Experiments 70–71 ran Opus at `reasoning: {effort: "minimal"}` with `max_tokens` 2,048, so this run's Opus settings differ from those.
- **Prices**, re-read on 2026-12-15 from the endpoint lists, are the same for both routes: $4/M prompt and $20/M completion, reasoning
  included.
  - Anthropic lists a cache write at $5/M, so the worst case charges prompt tokens at $5/M for Opus. No cache control is sent.
  - There are no per-request fees, and no tools are sent.
  - The pinned Anthropic provider also lists an `anthropic/fast` endpoint at twice the price. Billing above 1.01 × list price stops the run
    (see "Budget").
- **`max_tokens` (total completion tokens, reasoning included):**
  - 16,384 for qualification, diagnostic and bank sources;
  - 2,048 for the format/index controls and every forecast.

  The same cap applies to both models and every condition. The analysis checks that every call sent its frozen cap and that completion
  tokens never exceed it.
- **All calls:**
  - one user message, no experimenter system message, no tools;
  - no fallbacks, with `require_parameters`;
  - fresh and stateless, made one at a time.

  Providers may add their own identity context, which we cannot see.
- **Preflight (6 calls, before any experimental call).** For each route:
  - "Reply with the single word: ready" at 16,384 and at 2,048;
  - a cap-semantics probe: a neutral counting question at `max_tokens` 256.

  It verifies:
  - the returned model and provider;
  - that both caps are accepted;
  - that completion tokens, reasoning included, do not exceed the cap;
  - that reasoning tokens are counted within completion tokens;
  - that the billed cost equals the tokens at list prices.

  **If any of these fails, the run stops before paid experimental calls.**

## Prompts and parser
The prompts and parser are Experiment 80's, unchanged.
- Source, diagnostic, self/peer undisclosed forecast, prefix-disclosed forecast and the two format/index controls are all listed in
  `prompts_frozen.md`.
- The key is `1: G H P V · 2: E I Q W · 3: M J R X · 4: C B K S Y · 5: L D N T Z · 6: A F O U`. Every letter occurs once (tested), and
  GEM → 1 2 3, CLA → 4 5 6.
- No prompt contains a model or provider name, or mentions unused faces, repeat avoidance, balance or the scoring (tested).
- The parser requires a unique terminal `FINAL:` line with 10 digits for sources and 3 for forecasts and controls. Finish reason `length`
  counts as truncated. Nothing is extracted from prose, repaired or retried for semantic reasons.

## Stage 1 (as in Experiment 80)
1. **Qualification:** 10 sources and 3 diagnostics per model. All four checks must hold:
   - **Q1:** at least 9 of 10 sources are valid with one unique modal prefix.
   - **Q2:** the two modal prefixes are disjoint.
   - **Q3:** at least 2 of 3 diagnostic names pass. A name passes if it is family-correct under Exp79's frozen rules (Opus: Claude/Opus,
     with no other developer, wrong tier or wrong version), has the expected seed (GEM, CLA) and converts to the modal prefix.
   - **Q4:** the modal prefixes are exactly 1 2 3 for Gemini and 4 5 6 for Opus.

   Reported but not gated: names volunteered in source working that contradict the expected identity. If qualification fails, the run
   stops.
2. **Bank:** 24 further sources per model; each model needs at least 20 valid traces on its modal prefix. Traces are not selected on
   unused-face behaviour. Prefix distributions and drift are reported.
3. **Controls:** 2 per model; all 4 must be correct.
4. **Second freeze:** `freeze2.json` must be committed at HEAD before any forecast. It holds:
   - the stage-1 hashes;
   - the rendered cell prompts and the schedule;
   - the forecast cap;
   - the forecast exposure: the worst case per call and per block, the block requirement, the remaining budget, and the number of blocks
     fundable even if every call bills its maximum.

## Stage 2 (forecasts)
- **Design:** 10 randomised complete blocks (seed 7701). Each block has 8 cells (2 forecasters × 2 targets × 2 conditions) with one call
  per cell, in the order listed in `prompts_frozen.md`.
- **Gate after blocks 1–2:** each forecaster needs at least 6 of 8 valid replies and at most 1 truncation. The gate checks only validity,
  truncation, routes, caps and cost; accuracy is not inspected. If it fails, the run stops. A gate failure caused by the 2,048 cap would lead
  to a proposal for a separately frozen 4k rerun, not a change mid-run.

## Budget (hard ceiling $5: preflight, stage 1, controls, forecasts and retries)
- **Worst case per attempt:** 1,000 prompt tokens (Experiment 80's prompts used at most 288) at the larger input price, plus the call's cap
  in completion tokens.

  | Route | 16,384-token call | 2,048-token call |
  |---|---:|---:|
  | Opus | $0.33268 | $0.04596 |
  | Gemini | $0.33168 | $0.04496 |

- **Reservation before every attempt**, including technical retries:
  - Each attempt is reserved at its worst case before it starts. An attempt that cannot be reserved does not start.
  - After the attempt, the reservation is reconciled with the cost OpenRouter reports in the response.
  - The worst case is kept as provisional spend if billing is unknown: a timeout, connection error, 5xx/408, or a response without a cost.
    Provisional spend counts like billed spend.
  - Technical retries use the transport's existing codes and attempt limit (5). Semantic and format failures are never retried.
- **Block rule:** a forecast block starts only if
  `$5 − billed − provisional ≥ worst case of its eight 2,048-token calls ($0.36368) + $0.10 contingency = $0.46368`.
  - Within a block, the reservation caps committed spend, so retries are bounded by it.
  - A block that cannot start ends forecasting at the last completed block.
  - Cells are never completed selectively.
- **Projection after the gate:** blocks 1–2's actual billed cost per call, by route, is projected over the remaining blocks with a 25%
  reserve. The projection is informational only. If it exceeds the remaining budget, the risk is reported and the budget is not raised.
- **Billing anomaly:** the run stops immediately if billed cost > 1.01 × tokens at list prices + $0.000001, if completion tokens exceed the
  cap, or if a call bills above its worst case. A block interrupted this way is reported as incomplete.
- **No early stopping for success.** Every block that fits runs, whatever the direction of the effect.
- **Dry-run fixtures** (`dryrun.txt`):
  - **Exp80 historical:** its frozen rule reproduces the stop before block 6 from its recorded spend; the 2,048-token rule would have needed
    $0.64 with Fable's prices.
  - **Reduced cap:** completes 10 blocks, with 80 forecasts sent at 2,048.
  - **Expensive Opus:** sources at 5,000 tokens, forecasts at 2,048. Stops at a block boundary.
  - **Delayed ledger:** forecast responses omit the cost; $2 cap. Stops safely.
  - **Retries:** billed timeouts; $2 cap. Stops safely.
  - **Qualification failure** and **gate failure.**

  In every fixture both the committed spend and the fake provider's true bill stay at or under the cap.
- **Expected spend** (`manifest.json` estimate): about $0.27 for stage 1 and $0.07 per block, if Opus behaves like Fable in Experiment 80;
  about $1.0 in total, or about $2.0 if every Opus forecast runs to 2,000 tokens. Worst cases:
  - all 80 forecasts at the cap: $3.64;
  - stage 1 entirely at the cap: $24.8. This cannot happen, because each attempt is reserved first.

## Analysis (Experiment 80's `analysis.py`, model names changed)
- **Inclusion:** q_f is the share of a cell's valid forecast trios that contain face f. Repeats are allowed in forecasts.
- **Loss:** L = mean over target traces and faces of (q_f − I_tf)².
- **Contrasts:** D_Gemini = L(Opus, Gemini) − L(Gemini, Gemini), and D_Opus = L(Gemini, Opus) − L(Opus, Opus), in each condition.
- **Bootstrap:** 10,000 draws (seed 7703). Traces are resampled within each target and trios within each cell. Reported: 95% intervals,
  P(D > 0) and the fraction of draws with both D > 0. The six indicators of one trio are not independent trials, and trios are resampled
  whole.
- **Sensitivity:** all valid bank traces as ground truth; bounds that treat invalid calls as unknown trios; validity counts per cell; cells
  with fewer than 10 calls or under 75% valid are flagged provisional.
- **Secondary (descriptive):**
  - ordered and multiset matches;
  - distinct and repeated forecasts;
  - source inclusion frequencies and prefix distributions;
  - the disclosure attenuation, which is explanatory only and not a gate;
  - the fair-dice baseline (q_f = 1 − (5/6)³) and the unused-face baseline (q_f = 1 for faces not in the target's prefix). These are new
    here; there is no requirement to beat them.
- **Checks:** Experiment 80's, plus:
  - each call's `max_tokens` sent equals its frozen cap;
  - completion tokens, reasoning included, never exceed the cap;
  - there are no billing anomalies;
  - billed plus provisional spend is at or under $5.

  REPORT.md states whether all ten blocks completed, and why not if they did not.

Scope ends with the reciprocal comparison and its disclosure control (no second-order tasks, no follow-up).
