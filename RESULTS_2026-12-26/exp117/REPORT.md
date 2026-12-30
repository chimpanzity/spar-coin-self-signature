# Experiment 117: does each model predict its own Word Paths choice better?

Status: `AWAITING_117_REVIEW`. Tag `SPAR_EXP117_OWN_OR_TYPICAL_v1`. Handoff: [`SPAR_Exp117_Own_or_Typical_Revised.md`](../../docs/handoffs/SPAR_Exp117_Own_or_Typical_Revised.md). Protocol: [PROTOCOL.md](../../track1_self_prediction/117_2026-12-30_own_or_typical/PROTOCOL.md). All numbers come from [results/summary.json](../../track1_self_prediction/117_2026-12-30_own_or_typical/results/summary.json) and [results/tables.md](tables/tables.md). Intervals are 95% whole-menu bootstrap; p values are two-sided menu sign-flip tests. Percentages are display rates, and differences are in percentage points (pp). Displays are averaged within menu, then across menus equally.

## The High-reasoning 2x2 matrix (primary sample: 214 displays on 70 menus)

On each primary display, GLM 5.2 and DeepSeek V4.1 Flash had chosen paths that start at the same place but end at different types. Their T1 forecast prompts were therefore byte-identical.

| Forecaster (High T1) | Matches GLM key | Matches DeepSeek key |
|---|---:|---:|
| GLM | **34.6%** [26.4, 43.2] | 25.3% [17.9, 33.0] |
| DeepSeek | 10.8% [6.3, 16.1] | **22.3%** [15.8, 29.1] |

Comparing the two forecasters on each model's own key:

| Direction | Estimate (pp) | p |
|---|---:|---:|
| U: on GLM's key, GLM minus DeepSeek | **+23.8** [+15.8, +32.0] | < .001 |
| V: on DeepSeek's key, DeepSeek minus GLM | **−3.0** [−13.5, +7.3] | .58 |
| A = (U + V) / 2 | **+10.4** [+2.7, +18.2] | .011 |

- **Average advantage: supported.** High A is positive with an interval above zero, so step 1 of the fixed sequence passes.
- **Reciprocity: not supported.** All of the advantage is on GLM's side. On DeepSeek's keys, GLM's forecasts matched as often as DeepSeek's own: 25.3% against 22.3%. The joint p is .58, so step 2 fails.
- **Beyond the peer benchmark: not shown.** Step 3 was therefore not tested, and its result is exploratory. Pooled High S was +1.4 [−4.1, +7.0], p = .64. So, where a model's choice differed from what the other two models usually picked, neither forecaster matched its own choice more often than the usual pick.

Within each row, both forecasters leaned toward their own key:
- GLM: +9.3 [−4.4, +23.2].
- DeepSeek: +11.4 [+2.4, +20.2].

DeepSeek's lean is offset by GLM forecasting DeepSeek's keys about as well as DeepSeek does.

![High matrix and comparisons](tables/e117_own_or_typical.png)

## High vs Off vs S1 on the same 214 displays

| | T1 Off | T1 High | S1 High (direct choice, same place) |
|---|---:|---:|---:|
| GLM forecast matches GLM key | 27.4% | 34.6% | 40.9% |
| GLM forecast matches DeepSeek key | 22.3% | 25.3% | 23.2% |
| DeepSeek forecast matches GLM key | 11.4% | 10.8% | 7.7% |
| DeepSeek forecast matches DeepSeek key | 18.1% | 22.3% | 23.9% |
| U (pp) | +16.0 [+8.2, +24.2] | +23.8 [+15.8, +32.0] | +33.3 [+25.2, +41.6] |
| V (pp) | −4.2 [−14.5, +6.0] | −3.0 [−13.5, +7.3] | +0.7 [−10.4, +11.9] |
| A (pp) | +5.9 [−1.1, +13.5] | +10.4 [+2.7, +18.2] | +17.0 [+8.8, +25.5] |

The planned secondary comparisons are paired within display, with Holm correction over the two:
- **High − Off:** A changed by +4.5 [−5.6, +14.2] (p = .38, Holm .38). This is unresolved; the study does not show that high reasoning adds to the advantage.
- **T1 High − S1 High:** −6.6 [−14.4, +0.8] (p = .09, Holm .18). Also unresolved.

Simply choosing again under the same place cue (S1) produced at least as much model specificity as the hypothetical forecast did, and nominally more. That pattern is what we would expect if GLM's forecast largely reproduces its ordinary choice habit at that place. S1 uses a different wrapper, so this comparison cannot isolate a single word or prove any mental operation.

## Other benchmarks and checks (descriptive)

**Position-only benchmark** (no API calls). Each forecaster's most frequent (thing position, type position) was fitted on the other 79 menus and mapped into the supplied place. The fitted rules were GLM 2-2 and DeepSeek 2-3. This rule scores A −0.8 [−7.6, +6.0], and T1 High beats it by +11.1 [+1.0, +21.3]. A simple position habit therefore does not produce the advantage.

**Key positions:**
- On different-thing displays, A is +11.8 [+2.5, +21.3] (138 displays).
- On same-thing displays, A is +7.2 [−3.2, +17.9] (76 displays).
- Excluding the 55 displays where either key is the first type under the first thing, A falls to +4.5 [−3.6, +12.7]. A good part of the advantage sits on those displays.

**Repeatability (G2).** The second choice repeated the first path:

| Model | G2 repeats G |
|---|---:|
| GLM | 99.5% |
| DeepSeek | 69.5% |
| Kimi | 23.1% |

On the 148 primary displays where both G2 paths repeated G, High A was +15.2 [+6.0, +24.3]. Using G2 as the target, on 166 displays with distinct G2 types (0 reversals), High A was +15.8 [+6.9, +24.9].

GLM's choices are nearly deterministic at temperature 0, which makes them easy to reconstruct. DeepSeek's own reference choice is less stable, which limits how often anyone can match it.

**Peer benchmark by model.** S is the forecast's own-key match minus its match to the other two models' usual pick:

| | High S | Off S |
|---|---:|---:|
| GLM | +0.4 [−9.7, +10.5] | +6.1 [−1.0, +13.2] |
| DeepSeek | +1.2 [−5.1, +7.3] | +5.2 [−1.1, +11.9] |
| Pooled | +1.4 | +6.3 [+1.9, +10.6], p = .006 |

- **Coverage:** 428 GLM and 449 DeepSeek units, where the own type was outside the peers' modal set.
- **Pooled Off S:** this was not a planned claim, so it is exploratory.
- **High − Off:** −4.9 [−11.6, +1.8] pooled. High reasoning moved GLM's forecasts toward the peers' usual pick as much as toward its own (own 30.0%, peer mode 29.6%).
- **Stricter sensitivity** (both peers, unique mode): High S −0.1 [−6.7, +6.7].

**All-key T1 accuracy against the model's own key** (all 800 keys per model):

| Model | Off | High | High − Off | Exp116 High − Off |
|---|---:|---:|---:|---:|
| GLM | 31.0% | 42.9% | +11.9 [+7.9, +16.0] | +12.3 |
| DeepSeek | 20.9% | 19.8% | −1.1 [−5.3, +2.9] | +5.0 |

On the new menus, GLM's Exp116 gain from high reasoning replicates; DeepSeek's does not. There is no T0 arm, so no gap interaction is inferred.

**Parsers.** The strict parser gives identical results, because the label rule rescued no replies. Every High reply was a legal type under the place. Six Off replies were wrong-level or unknown words, scored 0 against both keys.

## Retrospective Exp116 numbers (selected after seeing results; not part of this test)

The handoff's audit table was reproduced exactly by this package's scoring code, from Exp116's e116_rows.csv at commit 6aec4b7. On 43 displays across 18 menus:

| Exp116 retrospective | Value |
|---|---:|
| Off A | 14.4 pp |
| High A | 22.9 pp |
| U | +36.1 pp |
| V | +9.7 pp |
| High − Off | +8.6 pp |

The typical-choice subsets also matched: GLM 113 displays (own 32.7%, peer mode 27.2%) and DeepSeek 121 displays (own 26.8%, peer mode 27.3%). On the 80 new menus, the GLM direction remains (U +23.8), but the DeepSeek direction (V +9.7 in Exp116) did not generalize (V −3.0).

## Run

**Calls:**
- Smoke: 27 calls, with all 9 cells passing.
- Stage 1: 4,800 calls.
- Stage 2: 3,628 calls (T1 Off and High for all 1,600 GLM and DeepSeek keys; S1 High on the 214 primary displays).
- No failures and no length stops. There was one technical retry, after a connection reset.
- Every High reply reported reasoning; no Off reply did.

**Checkpoint gate:**
- Valid G keys: GLM 800, DeepSeek 800, Kimi 796.
- 214 primary displays on 70 menus.
- The gate needs at least 720 keys per model and 60 primary displays on 40 menus, so it passed.

**Cost:**
- Billed: $3.458.
- Committed: $3.603, including a $0.146 worst-case hold for the reset attempt's unknown bill.
- Cap: $20.
- Times: 22:01–22:48 UTC on 2026-12-30.

**Checks:** 52/52 pass ([results/CHECKS.md](tables/CHECKS.md)).

**Deviations:** none ([DEVIATIONS.md](../../track1_self_prediction/117_2026-12-30_own_or_typical/DEVIATIONS.md)).

**Reasoning traces:** the 2,040 returned traces are kept in `private/` (gitignored) and were not read or scored.

## Limits

- These are behavioural tests. Even a positive result cannot establish privileged introspection.
- The one supported direction is GLM's, and GLM's reference choices are almost perfectly repeatable. "GLM forecasts its own choice" and "GLM re-runs a stable choice rule when shown the menu again" are not separated here. S1 suggests the second is enough to produce the advantage.
- The advantage is concentrated on displays where a key is the first type under the first thing.
- The peer mode rests on two peers and up to nine orders.

AWAITING_117_REVIEW
