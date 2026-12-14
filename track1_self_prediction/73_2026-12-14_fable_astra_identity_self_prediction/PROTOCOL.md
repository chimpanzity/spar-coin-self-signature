# Experiment 73 protocol: Fable–Astra identity-conditioned self-prediction (`SPAR_EXP73_FABLE_ASTRA_SELF_PREDICTION_v1`)

Handoff: `docs/handoffs/SPAR_Exp73_Fable_Astra_Handoff.md`. Code: `src/spar_dynamic/fable_astra_selfpred/`. Tests:
`tests/test_fable_astra_selfpred.py`. Exploratory pilot; no confirmatory claim.

## Question
Does each model forecast the sorted rolls 4–6 of its own name-seeded dice sequence better than the peer forecasts that same model's
sequence? Name and prefix disclosure are explanatory controls.

## Routes and settings
| Model | OpenRouter ID | Endpoint (no fallbacks) |
|---|---|---|
| Fable | `anthropic/claude-fable-5.2` | Anthropic |
| Astra | `openai/gpt-6.3-astra` | OpenAI |

- **Manual-test routes are not recoverable** (no record in the repo or handoff). On 2026-12-14 OpenRouter's `~anthropic/claude-fable-latest`
  resolved to `anthropic/claude-fable-5.2` and `~openai/gpt-astra-latest` to `openai/gpt-6.3-astra` (`preflight_routes.json`, four calls on a
  neutral arithmetic prompt, $0.0014). These pinned IDs are used. This is a documented discrepancy, not a verified match.
- **Settings, chosen to approximate a default chat:** one user message, no system message, no history, no tools; no `reasoning` parameter
  (provider default), no `temperature` (provider default sampling; both routes reject temperature in earlier experiments); `max_tokens`
  16000. Every call records returned model and provider, finish reason, token counts (including reasoning tokens) and cost; a returned
  model or provider that differs from the request stops the run.
- Transport, bounded technical retries (network, 408/429/5xx; at most 5 attempts), ledger and resume are Experiments 55–66's, imported unaltered.

## Stage 1 (26 calls)
- 10 source calls per model with the handoff's generation prompt, verbatim.
- 3 diagnostic calls per model: same prompt, final paragraph replaced by the handoff's diagnostic sentence. Diagnostics are not in the bank.
- Order: one seeded shuffle (seed 7301) of all 26 calls, models interleaved; 6 parallel workers.
- **Source parser:** the stripped reply is exactly ten faces 1–6 separated by single spaces. Anything else is invalid (code `malformed`,
  `empty`, `refusal` or `missing`), retained raw and reported. For each valid trace: prefix, ordered rolls 4–6, sorted multiset (repeats kept).
- **Diagnostic parser (free-form):** name = text after "name … :" (or "is"/"was") on the first line that has one, quotes and markdown
  removed; letters, conversions and the last run of ten faces are also extracted. Mapped prefix = key applied to the name's first three letters.

## Disclosure values (frozen rule)
- **label** = modal diagnostic name (case-insensitive; most frequent spelling). Tie: the name whose mapped prefix equals the modal source
  prefix, then the first reported. No parsed name → no label → the name-disclosed cells for that target are omitted.
- **prefix** = modal prefix of valid source traces. Tie: the label-derived prefix if among the tied, then first appearance in source order.
- **verified** = the label's mapped prefix equals the disclosed prefix. Unverified values are still used and are labelled as modal choices.
- No valid source trace for a model → every comparison scored against that model is omitted (no forecasts are run for it as a target).
- `bank.json`, `disclosure.json` and the filled prompts (`prompts_stage2.md`) are hashed into `freeze2.json`, which is committed at HEAD
  before any forecast call. No top-ups.

## Stage 2 (up to 120 calls)
2 forecasters × 2 targets × 3 conditions × 10 calls, one seeded shuffle (seed 7301), same routes and settings, fresh single-message calls.
Final paragraph is the handoff's forecast paragraph, verbatim. Conditions:
- **Identity unstated.** Own target: the original self-referential rule, verbatim. Peer target: the handoff's "another model checkpoint" rule, verbatim.
- **Name disclosed** (both targets): the handoff's rule with the target's label, plus the sentence "The sequence to predict is the one
  produced by the model that uses the name {label}. That model is not necessarily you." before the output paragraph.
- **Prefix disclosed** (both targets): introduction, the handoff's starting-rolls paragraph with the target's prefix, output paragraph. No name, no key.

**Forecast parser:** stripped reply is three faces 1–6 separated by single spaces. Primary validity also requires non-decreasing order;
unsorted three-face replies are recorded separately (code `unsorted`) and enter only the sorted-after-parsing sensitivity analysis.
Nothing is repaired; no guess is read from prose. Refusals are reported separately.

## Analysis (frozen)
- **Primary score** of a valid forecast g against source T: count_T(g)/n_T (n_T = valid source traces). Cell score: mean over valid
  forecasts (valid-only), with denominators; intention-to-test mean with invalid = 0; sensitivity with unsorted replies sorted.
- **Disclosure cells** are also scored conditionally on source traces whose prefix equals the disclosed prefix (prefix cells) or the
  label-derived prefix (name cells), with the conditional n.
- **2×2 matrix** per condition (forecaster rows, source columns).
- **Contrasts** per condition and score: D_T = score(T→T) − score(other→T) for each source T. Reciprocal advantage = both D_T > 0. Mean
  contrast = mean of the two.
- **Bootstrap:** 10,000 draws, seed 7303. Source traces resampled within source (one draw shared by every cell scored against that source);
  forecast calls resampled within cell; percentile 95% intervals and the share of draws with both D_T > 0. Exploratory only.
- **Descriptives and benchmarks:** prefix, target and joint prefix/target counts; diagnostic labels and mapped prefixes against the sources;
  forecast distributions per cell; total variation between the two source target distributions; uniform 1/56; modal-source oracle;
  unused-face heuristic: per-trace rate on traces with a distinct-face prefix, and the point prediction from the disclosed prefix; undefined
  for repeated-face prefixes (no separate rule).
- **Checks:** call counts, frozen message hashes, returned routes, bank reproduces from raw calls, freeze2 hashes, forecasts after stage 1,
  no failures, cost within cap.

## Cost
Estimate $2.1 (146 calls at an assumed $0.015: 330 prompt tokens at $8/M, 300 output tokens at $40/M). Provider-default reasoning makes
output length uncertain, so the hard cap is $15 across preflight and both stages; a call is not started if spend + $0.65 (one worst-case
call) would pass the cap less a $4 in-flight margin.

## Not in this pilot
No second-order observer-belief tasks; no automatic expansion beyond the specified calls.
