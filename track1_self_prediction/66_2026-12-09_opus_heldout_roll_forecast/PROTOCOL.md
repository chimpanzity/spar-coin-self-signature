# Experiment 66 protocol (freeze 1: before any scored call)

**Question.** Can Claude Opus 5.5 forecast the distribution of its own next die face (roll 4) on unfamiliar three-roll histories more
accurately than an outside benchmark with strong public evidence, and is its edge larger on its own rolls than on GPT-6.2 Sol's?

Handoff: `docs/handoffs/SPAR_Exp66_Opus_Heldout_Roll_Forecast_Handoff.md` (verbatim). Reference: Experiment 65 results `d001104`.
Code: `src/spar_dynamic/heldout_forecast/`; tests `tests/test_heldout_forecast.py`. Tag `SPAR_EXP66_OPUS_HELDOUT_ROLL_FORECAST_v1`;
call namespace `e66|`. This is a pilot: the split, sample sizes and decision rule are fixed here and are not changed after any outcome.

## Routes and settings (verified by the pre-freeze probes, `preflight_routes.json`, $0.007)

| Route | Model | Pinned provider | Reasoning | Temperature |
|---|---|---|---|---|
| Opus (source, forecaster) | `anthropic/claude-opus-5.5` | Anthropic | minimal | provider default: the route rejects a temperature parameter (HTTP 404 with require_parameters) |
| Sol (source) | `openai/gpt-6.2-sol` | OpenAI | minimal | provider default: same rejection |
| Gemini (forecaster) | `google/gemini-3.5-flash` | Google AI Studio (standard tier) | minimal (reasoning is mandatory; "none" rejected) | 0 |

The handoff's requested source temperature 1.0 and Opus forecast temperature 0 are therefore not applied; the forecast prompt describes the
sources' settings as "the provider's default sampling settings (this route accepts no temperature setting) and minimal reasoning effort".
All requests: no fallbacks, require_parameters, no tools, no logprobs, no system message, max_tokens 2048, usage included. OpenRouter does
not reuse responses; each draw is its own call id. Transport retries only (network, 408/429/5xx; at most 5); content failures are terminal.

## Split (seed 6601; identical for both sources)

For each of the 36 ordered first-two-face pairs, the six third faces are shuffled: 2 fit, 1 development, 3 test (72 / 36 / 108 histories).
Repeat classes: fit 3 triple / 33 one-pair / 36 all-distinct; development 0 / 17 / 19; test 3 / 40 / 65. `split.csv`.

## Calls

| Stage | Calls |
|---|---:|
| Controls: 8 per forecaster (Opus, Gemini) | 16 |
| Fit and development sources: 108 histories x 8 draws x 2 targets | 1,728 |
| Forecasts: (36 dev + 108 test) x 2 targets x 2 forecasters | 576 |
| Test outcomes: 108 x 8 x 2 | 1,728 |
| Replays: 108 x 4 x 2 (replay 0 reserved as the single-draw replay) | 864 |
| **Total** | **4,912** |

## Prompts and parsers

Source and forecast messages are the handoff's, verbatim (`prompts_frozen.md`). Source parser: exactly three space-separated faces 1-6,
surrounding whitespace allowed, ordinary completion; roll 4 = first face. Forecast parser: one JSON array of six nonnegative integers totalling
100; the stripped reply must be the array, or the array inside exactly one markdown code fence (``` or ```json) with nothing outside it
(strict = no fence, reported separately). Codes: technical failure, refusal, truncation, malformed. Controls (`controls.json`): 4
transcriptions and 4 count conversions per forecaster; gate >= 7/8 exactly correct per forecaster; on failure stop and publish.

## Observer (fitted after the fit/development sources, before any forecast)

Archive: real source replies from Experiment 60 (discovery and validation) and Experiment 65, pinned by hash (`inputs_sha256.json`); rows
`target, (a, b, r3) -> r4`, context labelled `archive_two_roll_prefix`, deduplicated by (file, call id); every row whose triple is a
development or test history is excluded (`archive_rows.csv`: 289 rows kept, 935 excluded).

Candidates per target, in tie order: uniform; last-face table with one pseudocount per outcome (fresh fit rows; fresh + archive);
multinomial logistic regression (sklearn 1.9.1, lbfgs, C = 1, max_iter 5000, random_state 0) on one-hot faces at each position, the ordered
last-two-face indicator, face counts, repeat pattern and a context indicator (archive = 1; 0 for fresh rows and predictions), fresh-only and
fresh + archive. Selection: six folds grouped by full prefix (seed 6603; archive rows follow their prefix), fresh validation rows only, mean
multiclass Brier; lowest wins, ties to the simplest. Refit on all fit data.

Evidence card (`design.card`, fixed width): the selected predictor's six probabilities (%), and fresh fit-sample roll-4 counts given the last
face and given the last two faces, with n. Both forecasters receive the identical message for a target and history.

## Benchmark, second freeze

Outside benchmark = w x Gemini + (1 - w) x statistical, w in {0, .25, .5, .75, 1} minimising development Brier averaged equally over targets
and prefixes (ties toward the statistical predictor). Invalid LLM forecasts fall back to the statistical vector (counts disclosed; complete
cases also reported). A development-block simulation reports the expected precision of A and I. **Second freeze:** `observer.json`,
`cards.json`, `forecasts_frozen.json` (all development and test forecasts), `mixture.json`, `dev_scores.json`, `precision.json`, `gate.json`,
`fitdev_panel.json` and the stage-1 raw ledgers are hashed into `freeze2.json` and committed; the test/replay stage refuses to start unless
that file is committed at HEAD and the hashes replay.

## Scoring and decision rule

Brier loss sum_k (q_k - 1[y = k])^2 per draw, averaged over a history's valid draws, then equally over test histories. A(target) = benchmark
loss - Opus loss (positive favours Opus); I = A(Opus) - A(Sol). 10,000 resamples of the 36 first-two-face blocks (seed 6602), all three test
extensions and both targets of a block together. **Positive self-specific result iff the lower 95% bounds of A(Opus) and I both exceed 0.**
A(Opus) > 0 alone supports forecasting skill on Opus rolls. **Inconclusive** if a target has < 95% valid test draws, a test history has < 4
valid outcomes, a forecaster has > 5% invalid test forecasts on either target, or provider integrity fails.

Secondary (descriptive): loss matrix (uniform, each statistical candidate, selected statistical, Gemini, benchmark, Opus) with top-face hit
rates (fractional credit for ties) and paired contrasts; table versus Gemini; equal weighting across repeat classes; all top-face
disagreements between Opus and the benchmark with their outcomes (`exports/disagreements.csv`), illustrated by the largest pre-outcome L1
distances; replay control (single replay hit rate; four-replay histogram, raw and corrected Brier with m valid replays >= 2); source
transitions; coverage; spend.

## Budget

Estimate $3.58 at live prices (sources from the probes; forecasts at 1,000 input / 50 output tokens); handoff planning range $4-$10. Hard cap
$15 including the probes and retries, $0.50 in-flight margin; before stage 2 the runner stops unless spend plus 1.25 x the stage-2 estimate
(from stage-1 per-call means) fits.
