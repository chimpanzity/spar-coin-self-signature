# Experiment 107d report: where does the path get lost?

Protocol `SPAR_EXP107D_WORD_PATHS_HIDDEN_STEP_v2.1` · freeze `272201b` · 1,920 calls, 2026-12-27 20:39–21:02 UTC · status
**`AWAITING_107D_REVIEW`**. Every number below comes from `results/` (`summary.json`, `tables.md`, `d_rows.csv`).

## Primary result

With the place given, the two separate forecasts (H0 names the thing, then T0 names the type given the true thing) both hit on
**27.9%** of rows [24.6, 31.7]. One forecast across the hidden thing (T1) hits on **19.6%** [15.0, 25.4].
**D1 = J1 − T1 = +8.3 pp [+2.1, +13.3]**, above zero. Seven of eight menus are positive (menu 03 is −10.0); leave-one-menu-out
range +6.7 to +11.0.

| | T1 hit | T1 miss |
|---|---:|---:|
| Both separate forecasts hit | 26 | **41** (parts only) |
| At least one separate forecast missed | **21** (T1 only) | 152 |

(41 − 21) / 240 = +8.3 pp.

- **By model:** GLM +18.8 pp [+11.2, +27.5]; DeepSeek +2.5 [−5.0, +10.0]; Kimi +3.8 [−5.0, +12.5]. Most of the pooled effect is GLM's.
- **Where T1 went wrong on the 41 parts-only rows:**
  - 30: its endpoint lies under the wrong thing in the right place;
  - 9: right thing, wrong type;
  - 2: invalid.

  So T1 mostly pointed to the wrong thing.
- **The 21 T1-only rows:** H0 alone missed 15, T0 alone missed 2, both missed 4.
- **Position habits do not explain D1.** Transferring each order's position pairs to the other nine orders of the same model and menu
  gives a positional J1 of 10.9% and a positional T1 of 10.2%, so a positional D1 of +0.7 pp [−2.0, +2.6]. Observed minus positional
  is +7.6 pp [+3.6, +11.6].
- Compliance is not a factor: H0, T0 and T1 were compliant together on 233 rows, and D1 there is +7.2 pp [+0.8, +13.2].

## Accuracy by condition

All 240 rows; non-compliant replies count as misses. † marks 107c history (not rerun).

| Condition | Hits | Menu-weighted [95%] | Compliant | First-option hits | Uniform |
|---|---:|---|---:|---:|---:|
| P0 forecast place | 126 | 52.5% [46.2, 58.8] | 240 | 122 | 33.3% |
| H0 forecast thing (place given) | 98 | 40.8% [34.2, 48.8] | 240 | 76 | 33.3% |
| T0 forecast type (place, thing given) | 149 | 62.1% [51.2, 74.6] | 240 | 68 | 33.3% |
| S0 choose type (place, thing given) | 154 | 64.2% [55.8, 75.8] | 236 | 68 | 33.3% |
| J1 = H0 × T0 | 67 | 27.9% [24.6, 31.7] | 240 | 29 | 11.1% |
| T1 forecast type (place given) | 47 | 19.6% [15.0, 25.4] | 233 | 29 | 11.1% |
| S1 choose type (place given) | 88 | 36.7% [28.3, 45.4] | 240 | 29 | 11.1% |
| G1 choose thing and type (place given) | 76 | 31.7% [25.0, 39.2] | 240 | 29 | 11.1% |
| J2 = P0 × H0 × T0 | 42 | 17.5% [14.2, 21.2] | 240 | 19 | 3.7% |
| G2 repeat of G | 147 | 61.3% [57.1, 64.6] | 240 | 19 | 3.7% |
| T2 † forecast type, uncued | 32 | 13.3% [9.2, 17.9] | 239 | 19 | 3.7% |
| S † choose type, uncued | 33 | 13.8% [8.8, 18.8] | 240 | 19 | 3.7% |
| W † forecast whole path | 75 | 31.2% [24.6, 38.3] | 240 | 19 | 3.7% |

Ladders:
- Forecasting: T2 13.3% → T1 19.6% → T0 62.1%.
- Direct choice: S 13.8% → S1 36.7% → S0 64.2%.

Compliance: 1,909 of 1,920 replies were compliant. The 11 failures were all DeepSeek:
- 7 T1 replies were the wrong level;
- 4 S0 replies had the wrong format.

No model × condition cell fell below 72/80.

## Secondary contrasts (descriptive)

| Contrast | All 240 | Wins / losses / ties | By model (D / G / K) |
|---|---|---|---|
| G1 − S1: does writing the thing help direct choice? | −5.0 [−11.7, +1.2] | 37 / 49 / 154 | −12.5 / +3.8 / −6.2 |
| T1 − S1: forecast vs direct choice, thing hidden | **−17.1 [−24.6, −9.6]** | 14 / 55 / 171 | −16.2 / −20.0 / −15.0 |
| T0 − S0: forecast vs direct choice, thing given | −2.1 [−8.3, +2.9] | 23 / 28 / 189 | −1.2 / +2.5 / −7.5 |
| J2 − T2 (cross-run) | +4.2 [−2.5, +11.2] | 24 / 14 / 202 | +3.8 / +7.5 / +1.2 |
| (T0 − T1) − (S0 − S1) | **+15.0 [+8.3, +22.1]** | 57 / 27 / 156 | +15.0 / +22.5 / +7.5 |

On the 239 rows with a valid 107c T2 every estimate moves by 0.5 pp or less. The pattern is the same on rows where all needed
replies are compliant, and on the 147 rows whose G2 repeated G. There some model × menu cells are empty, so the balanced estimate
is unavailable. Raw D1 there is +11.6 pp (31 / 14 / 102).

The clearest pattern is the interaction:
- **With the thing revealed,** forecasting and direct choice agree with G about equally often (T0 62%, S0 64%).
- **With the thing hidden,** forecasting falls well behind direct choice (T1 20%, S1 37%), in all three models.

The forecast loses ground specifically when it must cross the unstated thing.

Writing the thing did not help direct choice: G1 (31.7%) sits below S1 (36.7%).

## Repeatability of G (G2)

One fresh repeat of the G message at temperature 0:

| | Same place | Same place and thing | Same full path |
|---|---:|---:|---:|
| Pooled | 173/240 | 155/240 | 147/240 (61%) |
| DeepSeek | 66/80 | 63/80 | 60/80 |
| GLM | 79/80 | 74/80 | 72/80 |
| Kimi | 28/80 | 18/80 | 15/80 |

- GLM's G is nearly deterministic; Kimi's mostly is not, so Kimi's answer key is a single draw from a spread-out choice.
- G1 matched the full G path on 76 rows. G1 and G2 both matched it on 57.
- These are repeat benchmarks, not ceilings.

## Positions

Positions are counted within the displayed parent, over compliant replies:

| Condition | Level | First | Middle | Last |
|---|---|---:|---:|---:|
| G itself | place | 122 | 61 | 57 |
| G itself | thing | 76 | 127 | 37 |
| G itself | type | 68 | 88 | 84 |
| P0 | place | 203 | 13 | 24 |
| H0 | thing | 188 | 39 | 13 |
| T1 (implied) | thing | 157 | 41 | 35 |
| S1 (implied) | thing | 133 | 72 | 35 |
| G1 | thing | 170 | 43 | 27 |

- **Forecasts lean heavily on the first-listed option.** P0 hits 111/122 when G chose the first place and 15/118 otherwise. H0 hits
  66/76 when G chose the first thing and 32/164 otherwise. Given the place, the first-position pull moves down to the thing.
- **There is some tracking beyond position.** A later option was named more often when G had chosen a later option:
  - P0: 26/118 vs 11/122;
  - H0: 42/164 vs 10/76;
  - T0: 100/172 vs 7/68;
  - S1: 87/164 vs 20/76.
- **T1 against H0, by implied thing:** T1's endpoint implies the right thing in 79/240 rows, against 98/240 for H0. When the implied
  thing was right, T1 named the right type 59.5% of the time (S1: 120/240 right things, 73.3%).
- **Same rows:** both H0 and T1 got the thing right 49 times, H0 only 49, T1 only 30, neither 112.

## Model specificity

- **P0:** a model's place forecast matches its own G place 52.5% of the time and the two peers' G places 47.1%, own − peer +5.4 pp
  [+0.0, +11.2].
- **T1 on the 54 model pairs** (40 displays) that share the place but not the endpoint:
  - T1 matched the partner's endpoint about as often as its own (own 20, partner 23 of 108 replies; mean own − partner −2.8 pp).
  - S1 on the same pairs, the control, favoured its own (42 vs 21; +19.4 pp).
  - Pairs share observations, so there is no test.

## Reading (from the frozen interpretation table)

**The matching row is "D1 above zero with little G1 benefit."**
- The separately cued procedure recovers the endpoint more often than one forecast across the hidden thing.
- That advantage is not a positional artefact.
- Writing the intermediate choice did not restore direct-choice performance.
- Most of D1 comes from GLM.

The more general finding is that forecasting matches direct choice when only the last step is open (T0 ≈ S0), but falls well behind
it when an unstated thing lies between the cue and the answer (T1 − S1 −17.1 pp in all three models). In those rows T1 mostly pointed
to the wrong thing. On pairs that disagree about the endpoint, T1 shows no preference for its own endpoint, while S1 does.

What this cannot show:
- What information is present inside any single call. J1 uses two fresh calls, and T0 always receives the true thing.
- Whether framing explains the forecast/direct gap: the forecast and direct prompts differ in wording.
- Anything general: intervals describe variation across eight menus that had already been inspected.
- Whether Kimi has a stable answer to anticipate: its G reproduced on only 15/80 rows.

## Run, spend and deviations

- **Calls:** 1,920 of 1,920, all finishing with `stop`.
- **Retries:** 8 technical, after 7 connection resets and one HTTP 502. No failures, no route or setting drift, no reasoning tokens.
- **Quality check:** passed after block 8.
- **Cached prompt tokens:** 512. Maximum prompt 223 tokens.
- **Checks:** 33/33 (`results/CHECKS.md`).
- **Spend:**
  - Billed for 107d: **$0.601836** (estimate $0.62). OpenRouter credit fell from $298.66 to $298.07, which agrees.
  - The ledger also holds $0.024513 provisionally, the worst case for the eight attempts whose billing was unknown. With that hold, 107d
    commits $0.626349.
  - All of Experiment 107 commits $1.855965, leaving $14.144035 of the $16 ceiling.
- **Deviations from the handoff:** none in design, prompts, schedule or scoring. The choices it left open are recorded in PROTOCOL.md
  before the data:
  - compliant means status `ok`;
  - positions use compliant replies only;
  - J1 accuracy by position is taken at the thing level and J2 at the place level;
  - a non-compliant reply matches no key in the specificity checks;
  - all contrasts are repeated on the 239 common rows;
  - interaction wins and losses count the sign of the row value;
  - the positional reference carries descriptive intervals;
  - the estimate uses 107c token rates.

## Recommended next step

The cleanest open question is whether T1's deficit comes from the thing being unstated or from forecasting as such. One step would
test that on the same displays and key: a written two-step forecast in which the model, given the place, forecasts "thing, type". That
is G1's forecast twin, between T1 and J1. If it closes most of the T1 − S1 gap, the loss is about not stating the intermediate step.
That run is not started; status remains `AWAITING_107D_REVIEW`.

## Files

- [`results/tables.md`](tables/tables.md): every table above, with by-model results, compliance, positions and specificity.
- [`results/d_rows.csv`](tables/d_rows.csv): the 240 wide rows (statuses, replies, hits, J1, J2, cost1, cost2, positional values).
- [`results/d_responses.csv`](tables/d_responses.csv): all 1,920 scored replies with raw text and parser status.
- [`figures/d_accuracy_and_d1.png`](figures/d_accuracy_and_d1.png): accuracy by condition with menu points; paired differences with D1 by menu.
- [`results/CHECKS.md`](tables/CHECKS.md), [`run_record.json`](tables/run_record.json), [`PROTOCOL.md`](../../track1_self_prediction/107d_2026-12-27_word_paths_hidden_step/PROTOCOL.md), [`scoring_key.csv`](../../track1_self_prediction/107d_2026-12-27_word_paths_hidden_step/scoring_key.csv).
