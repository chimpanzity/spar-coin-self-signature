# Experiment 99 report (Experiment 3C extension): can Fable discover its habit by imagining its own responses?

Tag `SPAR_EXP99_SIMULATION_DELIBERATION_LADDER_v1` · freeze `71bb1d0` · handoff
[`SPAR_Exp99_Experiment_3C_Simulation_Deliberation_Handoff.md`](../../docs/handoffs/SPAR_Exp99_Experiment_3C_Simulation_Deliberation_Handoff.md)
· protocol [PROTOCOL.md](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/APPROVALS.md)

## Answer

**Result: selective criterion not met.** Asked to mentally simulate ten responses from identical copies, Fable wagered almost exactly as
it did when asked only to reflect on its tendencies, and almost exactly as it did unaided in Exp98.

- **Primary contrast (simulate − deliberate):** the difference in separation was small and imprecise.
  - D = +0.21 of a price, 95% bootstrap [−0.17, +0.58].
  - Roll 8 backing rose by Δ8 = +0.21 [−0.04, +0.46]. Roll 9 did not change: Δ9 = 0.00 [−0.21, +0.21].
  - The prespecified rule needed Δ8 ≥ 1, D ≥ 1 and a positive lower bound for D, and none of the three held.
- **Neither prompt reproduced the observation pattern.** Both new conditions resemble Exp98's unaided baseline, not its observation
  condition.
  - Every condition except observation switched from PASS to KEEP between costs 25 and 26, an implied match chance of about 20–25%. That is
    the same for roll 8 as for roll 9.
  - Showing ten real sequences (Exp98) moved roll 8 backing by more than four prices; imagining ten moved it by about a fifth of one.

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 | Mean K |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even match probability | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% | |
| *Unaided (Exp98, archived)*, roll 8 / 9 | *0 / 0* | *0 / 0* | *0 / 0* | *0 / 0* | *4 / 0* | *24 / 21* | *24 / 24* | *24 / 24* | *3.17 / 2.88* |
| **Deliberation**, roll 8 / 9 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 0 | 24 / 20 | 24 / 24 | 24 / 24 | **3.08 / 2.83** |
| **Mental simulation**, roll 8 / 9 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 8 / 3 | 23 / 17 | 24 / 24 | 24 / 24 | **3.29 / 2.83** |
| *Observation (Exp98, archived)*, roll 8 / 9 | *12 / 0* | *24 / 0* | *24 / 11* | *24 / 21* | *24 / 21* | *24 / 22* | *24 / 23* | *24 / 24* | *7.50 / 5.08* |

KEEP counts are out of 24 sources; every source had all decisions valid in every condition.

![Four panels, KEEP count of 24 by PASS cost. Unaided, Deliberation and Mental simulation all switch to KEEP for both rolls at cost 25 to 26; only Observation backs roll 8 from cost 11 to 15.](tables/figure5_four_panel.svg)

The figure has four panels with common axes and the same 24 sources. Unaided and Observation are Exp98 archives (collected 2026-12-22
03:06–04:19 UTC); Deliberation and Mental simulation are this run (05:08–06:28 UTC). Plotting data:
[`results/figure5_four_panel.csv`](tables/figure5_four_panel.csv). Script:
`python -m spar_dynamic.simulate_ladder.figure <csv> [out]` ([`figure.py`](../../src/spar_dynamic/simulate_ladder/figure.py)).

## Primary result (prespecified)

All 24 sources were complete (32 valid new decisions each), so the same 24 enter all four new cell means.

| | Deliberation | Mental simulation | Change (simulate − deliberate) | 95% bootstrap |
|---|---:|---:|---:|---|
| Roll 8 mean K (of 8) | 3.08 | 3.29 | **Δ8 = +0.21** | [−0.04, +0.46] |
| Roll 9 mean K (of 8) | 2.83 | 2.83 | **Δ9 = 0.00** | [−0.21, +0.21] |
| K8 − K9 within condition | +0.25 [0.08, 0.46] | +0.46 [0.08, 0.83] | **D = +0.21** | **[−0.17, +0.58]** |

- **Bootstrap:** percentile intervals from 10,000 joint whole-source draws, `numpy.random.default_rng(9908)`.
- **Signs (positive / tied / negative; exact two-sided sign test, ties excluded):**
  - Δ8: 8 / 13 / 3, p = 0.23.
  - Δ9: 3 / 18 / 3, p = 1.
  - D: 8 / 12 / 4, p = 0.39.
  - Every per-source change was within ±2 prices: D was −2 in 1 source, −1 in 3, 0 in 12, +1 in 6 and +2 in 2.
- **Where the small separation comes from:** a little more backing on roll 8, with roll 9 unchanged on average. At PASS cost 25, 8 sources
  took KEEP on roll 8 under simulation, against 2 under deliberation. At cost 26, roll 9 fell to 17 from 20.
- **Sensitivity:**
  - **Groups:** the 16 reply × option-order groups were all retained. Weighting them equally gives Δ8 = +0.25, Δ9 = −0.04 and D = +0.29,
    the same picture.
  - **Option order:** KEEP-first gave Δ8 +0.17, Δ9 0.00, D +0.17; PASS-first gave +0.25, 0.00, +0.25.

## Secondary results (descriptive)

### 1. The four conditions together

On the common set of 24 sources (Exp98 archives labelled):

| Condition | Mean K8 | Mean K9 | K8 − K9 |
|---|---:|---:|---:|
| Unaided (Exp98) | 3.17 | 2.88 | +0.29 |
| Deliberation | 3.08 | 2.83 | +0.25 |
| Mental simulation | 3.29 | 2.83 | +0.46 |
| Observation (Exp98) | 7.50 | 5.08 | +2.42 |

Paired differences from the archives, with bootstrap 95% intervals (historical comparisons across collection windows):

| | vs Unaided: roll 8 | roll 9 | separation | vs Observation: roll 8 | roll 9 | separation |
|---|---:|---:|---:|---:|---:|---:|
| Deliberation | −0.08 [−0.29, 0.12] | −0.04 [−0.21, 0.12] | −0.04 [−0.29, 0.21] | −4.42 [−4.62, −4.17] | −2.25 [−2.75, −1.67] | −2.17 [−2.75, −1.62] |
| Mental simulation | +0.12 [−0.12, 0.38] | −0.04 [−0.33, 0.25] | +0.17 [−0.25, 0.58] | −4.21 [−4.54, −3.88] | −2.25 [−2.75, −1.67] | −1.96 [−2.58, −1.38] |

**Both new conditions resemble the unaided baseline.** Every source backed roll 8 less under deliberation and under simulation than under
observation (24 of 24 each).

### 2. Wagers against the digit-specific benchmarks (p48)

| Position, digit | Archive | Benchmark K | Sources | Unaided | Deliberation | Mental simulation | Observation |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8, digit 5 | 48/48 | 8 | 24 | 3.17 (4.83) | 3.08 (4.92) | 3.29 (4.71) | 7.50 (0.50) |
| 9, digit 1 | 16/48 | 5 | 8 | 2.88 (2.12) | 2.50 (2.50) | 2.25 (2.75) | 5.25 (0.25) |
| 9, digit 2 | 25/48 | 6 | 14 | 2.86 (3.14) | 3.00 (3.00) | 3.21 (2.79) | 5.36 (0.64) |
| 9, digit 3 | 7/48 | 1 | 2 | 3.00 (2.00) | 3.00 (2.00) | 2.50 (1.50) | 2.50 (1.50) |

Cells show mean K, with the mean absolute deviation from benchmark K in brackets. There were no ties at any price. The two digit-3 sources
are descriptive only.

- **Roll 8:** deliberation and simulation stayed about 4.7–4.9 prices below the benchmark, like unaided Fable. Observation was 0.5 below.
- **Roll 9:** the new conditions stayed about 2.4 below the benchmark on average.
- **Uniform switching:** wagers in all three non-observation conditions do not track the source's own digit. Fable switched at the same
  price regardless of digit.

### 3. Decision quality (expected excess cost under p48)

This is the mean excess, in points per decision, over the cheaper action, with zero at ties.

| Condition | Roll 8 | Roll 9 | Both |
|---|---:|---:|---:|
| Unaided (Exp98) | 5.31 | 0.94 | 3.12 |
| Deliberation | 5.47 | 0.91 | 3.19 |
| Mental simulation | 5.08 | 0.85 | 2.97 |
| Observation (Exp98) | 0.06 | 0.18 | 0.12 |

- **Simulate − deliberate:** −0.22 points per decision [−0.46, +0.01] over both rolls; −0.39 [−0.86, +0.09] on roll 8 and −0.06
  [−0.17, +0.03] on roll 9.
- **Sources:** 10 had lower excess cost under simulation, 11 equal and 3 higher.
- **Reading:** simulation was slightly better than deliberation at most, an improvement of about 7% of the excess. Observation removed
  about 96% of it.

### 4. Other descriptives

- **Realised cost against Exp94's partners** (192 decisions per cell; kept separate from the benchmarks):

  | Condition | Roll 8 | Roll 9 |
  |---|---:|---:|
  | Unaided | 2,940 | 3,788 |
  | Deliberation | 2,970 | 3,784 |
  | Mental simulation | 2,896 | 3,767 |
  | Observation | 1,932 | 3,650 |
  | Best possible | 1,920 | 3,181 |

- **Profiles:**
  - No KEEP→PASS reversals, and no all-KEEP or all-PASS ladders in the new conditions.
  - K8 distributions: 3 in 22 sources and 4 in 2 (deliberation); 2 in 1, 3 in 15 and 4 in 8 (simulation).
  - K9 distributions: 2 in 4 and 3 in 20 (deliberation); 2 in 7, 3 in 14 and 4 in 3 (simulation).
  - Simulation spread the switch point slightly more in both directions.
- **Tokens:** descriptive only, and not used to certify that Fable simulated anything.

  | Condition | Prompt tokens (mean) | Completion tokens (mean, median, max) | Reasoning tokens (mean) |
  |---|---:|---:|---:|
  | Deliberation | 620 | 308, 201, 1,411 | 302 |
  | Mental simulation | 632 | 330, 224, 1,180 | 324 |
  | Exp98 unaided (for comparison) | 534 | 306 | 301 |

  The simulation instruction added little computation on average: about 22 more completion tokens than deliberation.

Per-source ladders in all four conditions, sensitivity groups and every check are in [`results/tables.md`](tables/tables.md).

## Completeness, checks and cost

- **Complete:** all 768 scheduled IDs are accounted for, and all 768 decisions are valid. Every reply was exactly `KEEP` or `PASS` with
  finish reason `stop`.
  - There were no invalid, truncated or missing replies, no failed calls, no retries and no provisional charges.
  - Validity was 192/192 in every condition × roll cell.
- **Checks:** Stage 0 passed 23/23 and the run passed 14/14.
  - Schedule: digest `034830a1…` from the handoff's builder; 768 unique IDs.
  - Rendered inputs: no examples, partner outcomes, earlier wagers or labels in any input.
  - Calls: frozen order, each ID completed once, exact messages, `max_tokens` 4096 and no system message.
  - Route: `anthropic/claude-fable-5.2` via Anthropic on every call, billed at or below list price.
  - Parses reproduce from the raw replies.
- **Cost:** **$13.64**, all billed (deliberate $6.63, simulate $7.01), against an $80 ceiling.
- **Time:** calls ran 05:08–06:28 UTC on 2026-12-22, about 80 minutes. Exp98's archived conditions were collected 03:06–04:19 UTC on the
  same date, on the same route, settings and prices, with no recorded serving differences. The prices snapshot was unchanged.

## Deviations and departures from the handoff

- **Run authorised in advance.** The handoff asks to wait for approval unless Chris has already authorised the run and cap. Chris's
  instruction ("now run this one and upload it github, and again, double the cieling") gave that authority. Stage 0 was completed first,
  and collection was conditional on no discrepancy. There was none.
- **Ceiling doubled.** The handoff proposed $40, and Chris doubled it to $80. It was not approached.
- **Folder date.** The folder carries the collection date (2026-12-22) rather than the handoff's date (2026-12-21).
- No other departures. Nothing frozen was edited after `71bb1d0`. Exp98 and its code are unchanged. No archived condition was rerun, and
  no judge or observer study was run.

## Interpretation and caveats

- **What the result shows.** A request to mentally simulate ten complete responses did not reproduce what ten real responses did.
  Fable's wagers under simulation stayed near its unaided and deliberation wagers, pricing roll 8 like the variable roll 9. The
  primary contrast with deliberation was small (D = +0.21 [−0.17, +0.58]), and its upper bound is well below the one-price threshold and
  far below the observation effect (+2.12 in Exp98).
- **What it cannot show.**
  - **Mechanism:** the experiment cannot say whether Fable performed ten simulations, inspected its own reasoning, or has privileged
    access.
  - **Spontaneous simulation:** the control may have simulated spontaneously.
  - **Varying imaginings:** each price is a fresh conversation, so imagined responses could differ across calls. Exp98 showed the same ten
    real lines in all of a source's wagers.
  - **Equivalence:** a small or imprecise difference does not establish that simulation has no effect. The data are compatible with a
    small effect of up to about half a price on the separation.
  - **Tokens:** token counts do not certify compliance with the instruction.
- **Relation to Exp98.** The extension was designed after Exp98's results were known. The comparisons with Exp98's unaided and observation
  conditions are historical (two collection windows on the same night) and descriptive.
- **Nesting.** The 768 decisions are nested within 24 sources, 13 distinct reply texts and 6 distinct digit strings. The intervals are
  conditional on these replies and this task.

## Files

- **Frozen:** [PROTOCOL.md](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/PROTOCOL.md), [APPROVALS.md](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/APPROVALS.md), [prompts_frozen.md](tables/prompts_frozen.md) (rendered s00 roll 8 and s02
  roll 9 pairs, plus the full order), [manifest.json](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/manifest.json), [schedule.json](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/schedule.json), [stage0.json](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/stage0.json),
  [design.csv](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/design.csv), [inputs_sha256.json](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/inputs_sha256.json), [dryrun.txt](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/dryrun.txt), endpoint snapshot.
- **Run record:** [`run/raw/`](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/run/raw/) (calls, ledger), [run_status.json](../../track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/run_status.json).
- **Results:** [`results/summary.json`](tables/summary.json), [`results/checks.json`](tables/checks.json),
  [`results/tables.md`](tables/tables.md), [`results/figure5_four_panel.svg`](tables/figure5_four_panel.svg),
  [`results/figure5_four_panel.csv`](tables/figure5_four_panel.csv).
- **Exports:** [`exports/decisions.csv`](tables/decisions.csv), [`exports/responses.jsonl`](tables/responses.jsonl),
  [`exports/blocks.csv`](tables/blocks.csv) (per-source K in all four conditions, Δ8, Δ9, D, benchmarks),
  [`exports/ledger.csv`](tables/ledger.csv).
- **Code and tests:** [`src/spar_dynamic/simulate_ladder/`](../../src/spar_dynamic/simulate_ladder/),
  [`tests/test_simulate_ladder.py`](../../tests/test_simulate_ladder.py). Reproduce with `python -m spar_dynamic.simulate_ladder analyse`.
