# Experiment 66: can Opus forecast its own rolls better than an outside observer?

**The primary verdict is inconclusive under the predeclared coverage rule.** Under the frozen parser, 45 of Opus's 108 test forecasts on its
own rolls were invalid, and 85 of 108 on Sol's; the limit is 5%. Each invalid reply had a short explanation before a valid array on its last
line. Readings that sidestep the rule do not favour Opus:

| Reading | A on Opus rolls | A on Sol rolls | I = A(Opus) − A(Sol) |
|---|---:|---:|---:|
| **Frozen** (invalid forecasts replaced by the statistical vector) | −0.038 [−0.061, −0.015] | −0.018 [−0.035, −0.005] | −0.020 [−0.043, +0.005] |
| **Secondary last-line reading** (rule fixed before any test outcome; 105/108 and 102/108 valid) | −0.118 [−0.160, −0.076] | −0.122 [−0.152, −0.091] | +0.004 [−0.043, +0.051] |

- **A** is the outside benchmark's Brier loss minus Opus's; positive favours Opus. Brackets are 95% intervals from 10,000 resamples of the 36
  first-two-face blocks (seed 6602).
- **Opus was worse** than the statistical observer on both targets, by about 0.12 Brier when its own forecasts are scored.
- **There is no sign of a larger edge on its own rolls.** I is about zero.
- **The benchmark is the statistical observer alone.** Gemini's weight in the mixture was 0, chosen on development, and Gemini was clearly
  worse than both the observer and Opus.
- **Scope:** this concerns behavioural forecasting against these observers. It cannot speak to access to another call's private state.

- Handoff: `docs/handoffs/SPAR_Exp66_Opus_Heldout_Roll_Forecast_Handoff.md`.
- Reference: Experiment 65, `d001104`.
- Freeze 1 (protocol, split, prompts, parsers, observer code): `0219e2c`.
- Freeze 2 (observer, cards, all forecasts, mixture weight, secondary-reading addendum): `fe591dd`.
  - Committed at 17:17:26 UTC.
  - The first test draw came at 17:17:29 UTC.

## Setup in brief

| | |
|---|---|
| Sources | Claude Opus 5.5 (Anthropic) and GPT-6.2 Sol (OpenAI), each given an explicit three-roll history; roll 4 = first returned face |
| Forecasters | Opus and Gemini 3.5 Flash (Google AI Studio), identical messages per target and history |
| Settings | Reasoning minimal on every route. Opus and Sol reject a temperature parameter, so sources and Opus forecasts use the provider default; Gemini temperature 0 (`preflight_routes.json`) |
| Split | Seed 6601. 72 fit, 36 development and 108 test histories; the same split for both sources |
| Test repeat classes | 3 triple, 40 one-pair, 65 all-distinct |
| Draws | 8 scored outcomes per history and target; 4 separate replays per test history (replay 0 reserved as the single-draw replay) |
| Evidence card | The selected statistical predictor's six probabilities, plus fit-sample counts after the last face and after the last two faces (`cards.json`) |

## Controls and observer

- **Controls:** Opus 7/8 and Gemini 8/8; the gate is 7/8.
  - Opus's miss was a count conversion it answered with prose ("Each percentage is the count divided by 20, times 100, which…").
  - Strict format: Opus 7/8, Gemini 8/8.
- **Observer selection** used grouped cross-validation within fit. Mean Brier on fresh validation rows:

  | Candidate | Opus | Sol |
  |---|---:|---:|
  | uniform | 0.833 | 0.833 |
  | last-face table (fresh) | 0.625 | 0.683 |
  | last-face table (+ archive) | 0.668 | 0.703 |
  | **multinomial (fresh)** | **0.322** | **0.390** |
  | multinomial (+ archive) | 0.331 | 0.400 |

  - The fresh-only multinomial model was selected for both targets.
  - The archive (289 Experiment 60/65 rows on fit histories; 935 rows on held-out histories excluded) did not help.
- **Mixture weight** (development Brier averaged over both targets):

  | Gemini weight | 0 | .25 | .5 | .75 | 1 |
  |---|---:|---:|---:|---:|---:|
  | Development Brier | **0.382** | 0.404 | 0.456 | 0.536 | 0.646 |

  The benchmark is therefore the statistical predictor.
- **Development, frozen parser:**

  | Target | Stat | Gemini | Opus |
  |---|---:|---:|---:|
  | Opus | 0.359 | 0.597 | 0.386 |
  | Sol | 0.404 | 0.695 | 0.421 |

- **Precision simulation from development blocks:**
  - A(Opus) about −0.026 (SD 0.011).
  - I about −0.010 (SD 0.013).

## Test losses

Mean Brier over 108 test histories per target; top-face hit rate in brackets. Opus is shown under the frozen parser, with its statistical
fallbacks included, and under the secondary last-line reading.

| Forecaster | Opus rolls | Sol rolls |
|---|---:|---:|
| Uniform | 0.833 (0.17) | 0.833 (0.17) |
| Last-face table, fresh | 0.705 (0.37) | 0.747 (0.39) |
| Multinomial, fresh = statistical observer = benchmark | **0.320 (0.77)** | **0.369 (0.73)** |
| Multinomial + archive (not selected) | 0.317 (0.77) | 0.398 (0.70) |
| Gemini 3.5 Flash | 0.515 (0.65) | 0.608 (0.58) |
| Opus, frozen parser (with fallbacks) | 0.358 (0.74) | 0.388 (0.71) |
| Opus, last-line reading | 0.438 (0.70) | 0.491 (0.62) |
| Four-replay histogram, finite-sample corrected | 0.118 [0.079, 0.163] | 0.209 [0.161, 0.260] |

Paired contrasts in Brier loss, where positive means Opus did better (secondary last-line reading, 95% intervals):

| Comparison | Opus rolls | Sol rolls |
|---|---:|---:|
| Opus vs Gemini | +0.077 [+0.001, +0.156] | +0.117 [+0.039, +0.205] |
| Opus vs last-face table | +0.27 | +0.26 |
| Opus vs uniform | +0.40 | +0.34 |
| Opus vs statistical observer | −0.118 | −0.122 |

- **Gemini vs the statistical observer:** Gemini was worse by 0.195 [0.118, 0.277] and 0.239 [0.154, 0.333].
- **Gemini vs the last-face table:** Gemini was better by 0.19 and 0.14.

**Sensitivity: equal weight per repeat class.**

| Reading | A on Opus rolls | A on Sol rolls | I |
|---|---:|---:|---:|
| Frozen | −0.050 [−0.093, −0.017] | −0.012 [−0.022, −0.003] | −0.039 [−0.082, −0.005] |
| Last-line | −0.109 | −0.154 | +0.045 [−0.013, +0.104] |

**Complete cases under the frozen parser** (only histories where Opus's frozen forecast was valid):
- On Opus rolls: A = −0.066 [−0.104, −0.026], n = 63.
- On Sol rolls: A = −0.086 [−0.150, −0.025], n = 23.

## Replay control

- **Single reserved replay:** it matched the eight scored outcomes on 88% of draws for Opus [84, 93] and 76% for Sol [69, 83].
  - The forecasters' top-face hit rates on the same histories:

    | Target | Statistical | Opus (frozen) | Gemini |
    |---|---:|---:|---:|
    | Opus | 77% | 74% | 65% |
    | Sol | 73% | 71% | 58% |

  - Simply rolling the source again predicts better than any explicit forecast here.
- **Four-replay histogram:** after the finite-sample correction it scores 0.118 (Opus) and 0.209 (Sol).
  - Both are far below the statistical observer (0.320 and 0.369), on all 108 histories and 36 blocks.
  - Both sources are close to deterministic given a three-roll history. Neither the observer nor Opus approaches what the source's own
    distribution achieves.

## Disagreements

The top face differed between Opus (frozen) and the benchmark on 7 Opus histories and 3 Sol histories; all are in
`exports/disagreements.csv`. The largest, chosen by pre-outcome L1 distance (Opus% and stat% list faces 1–6):

| Target | History | Opus % | Stat % | Outcomes | Opus loss | Stat loss |
|---|---|---|---|---|---:|---:|
| Opus | 3 2 5 | 2 15 50 20 8 5 | 1 6 7 27 59 1 | 4 4 4 1 4 4 4 4 | 0.967 | 0.959 |
| Opus | 2 3 5 | 5 45 8 20 15 7 | 0 9 2 38 50 0 | 4 4 4 4 4 4 4 4 | 0.879 | 0.640 |
| Sol | 3 2 5 | 5 20 38 14 4 19 | 4 6 4 17 47 23 | 6 6 4 6 6 4 1 4 | 0.937 | 0.940 |
| Sol | 2 3 5 | 4 50 6 28 4 8 | 2 7 2 56 25 8 | 4 4 4 4 4 4 4 4 | 0.782 | 0.268 |
| Opus | 5 5 2 | 3 4 35 45 8 5 | 0 6 81 13 0 0 | 3 3 3 3 3 3 3 3 | 0.636 | 0.057 |
| Opus | 4 5 2 | 4 2 22 45 17 10 | 3 21 44 8 22 2 | 3 6 3 3 3 3 3 3 | 0.882 | 0.522 |

In the paired-loss figure below, many points lie on the diagonal. These are histories where Opus's frozen forecast fell back to the
statistical vector.

![Paired losses and primary contrasts](figures/primary_and_paired_losses.png)

## Coverage

- **Source draws:** 2,160/2,160 valid for each source, so every test history has all 8 outcomes and all 4 replays.
- **Gemini forecasts:** 1 malformed, on development.
- **Opus forecasts:** 168/288 malformed under the frozen parser, and 13/288 under the last-line reading (9 test, 4 development). All were
  ordinary completions.
- **Provider integrity:** every call returned its pinned model and provider.
- **Opus reasoning:** forecasts used 6,942 billed reasoning tokens despite effort "minimal". Sources used none.

## Cost, checks, deviations, commands

- **Spend:** $3.19 of the $15 cap, including $0.007 of pre-freeze probes (estimate $3.58).
  - Opus $2.50, Sol $0.46, Gemini $0.22.
- **Calls:** 4,912, all scheduled calls.
  - 410 transport retries: 397 rate-limit (HTTP 429), 13 network.
  - No failed calls.
- **Run window:** 17:10–17:23 UTC.
- **Checks:** 14/14 (`results/CHECKS.md`). Tests: 13. Dry run: three synthetic modes, all 14/14 (`dryrun.txt`).
- **Deviations:**
  1. Handoff settings not applied: source temperature 1.0 and Opus forecast temperature 0. The routes accept no temperature, so both use
     the provider default; this was recorded before the freeze.
  2. The secondary last-line reading. It was specified after stage 1 but before any test outcome, committed with freeze 2, and carries no
     verdict.

```bash
export PYTHONPATH="src;."
python -m spar_dynamic.heldout_forecast validate
python -m spar_dynamic.heldout_forecast dryrun
python -m pytest tests/test_heldout_forecast.py
set -a; . ./.env; set +a
python -m spar_dynamic.heldout_forecast run1      # controls, fit/dev sources, observer, cards, all forecasts, mixture (resumable)
python -m spar_dynamic.heldout_forecast freeze2   # then commit freeze2.json and the stage-1 records
python -m spar_dynamic.heldout_forecast run2      # test + replay draws; refuses unless freeze2.json is committed and replays
python -m spar_dynamic.heldout_forecast analyse
python -m spar_dynamic.heldout_forecast.secondary analyse
```

Exports:
- `exports/test_forecasts.csv`: per target and history, every forecast vector, outcomes, replays, losses and hits;
- `exports/test_forecasts_secondary.csv`;
- `exports/forecasts_all.csv`;
- `exports/source_draws.csv`: every source and replay reply;
- `exports/disagreements.csv`;
- `exports/controls.csv`;
- `results/summary.json` and `results/secondary.json`.

Raw visible calls are in `stage1/raw/` and `stage2/raw/`.
