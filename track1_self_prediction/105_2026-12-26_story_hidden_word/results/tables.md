# Experiment 105 tables

Tag `SPAR_EXP105_STORY_HIDDEN_WORD_v1`. Calls 351/351, failures 0. Checks 14/15. Complete: **True**.

## All items: 117 items on 40 openings

**Decision:** RESCUE: both lower bounds exceed zero

| Estimate | opening-weighted [95% bootstrap] |
|---|---|
| **shown − blank** (primary) | +30.0 pp [+20.8, +39.2] |
| shown − hidden (rescue check) | +30.0 pp [+20.0, +40.0] |
| blank − hidden (diagnostic) | +0.0 pp [-5.0, +4.2] |

| Condition | hits / n | opening-weighted rate |
|---|---:|---:|
| shown | 40/117 | 34.2% |
| blank | 5/117 | 4.2% |
| hidden | 5/117 | 4.2% |
| regenerate | 83/117 | 71.2% |

## Secondary 1: archived self1 correct: 76 items on 37 openings

**Decision:** RESCUE: both lower bounds exceed zero

| Estimate | opening-weighted [95% bootstrap] |
|---|---|
| **shown − blank** (primary) | +33.3 pp [+21.6, +45.5] |
| shown − hidden (rescue check) | +34.2 pp [+22.5, +46.8] |
| blank − hidden (diagnostic) | +0.9 pp [-7.2, +9.0] |

| Condition | hits / n | opening-weighted rate |
|---|---:|---:|
| shown | 24/76 | 36.9% |
| blank | 2/76 | 3.6% |
| hidden | 1/76 | 2.7% |
| regenerate | 57/76 | 76.6% |

## Complement (descriptive): 41 items on 27 openings



| Estimate | opening-weighted [95% bootstrap] |
|---|---|
| **shown − blank** (primary) | +34.0 pp [+17.3, +51.2] |
| shown − hidden (rescue check) | +33.3 pp [+17.3, +50.6] |
| blank − hidden (diagnostic) | -0.6 pp [-7.4, +5.6] |

| Condition | hits / n | opening-weighted rate |
|---|---:|---:|
| shown | 16/41 | 38.9% |
| blank | 3/41 | 4.9% |
| hidden | 4/41 | 5.6% |
| regenerate | 26/41 | 63.0% |

## Regeneration agreement with the archived continuation

| | word 1 | word 2 | both |
|---|---:|---:|---:|
| all (unusable = failure) | 97/117 (83.3%) | 83/117 (71.2%) | 83/117 (71.2%) |
| usable only | 97/117 (83.3%) | 83/117 (71.2%) | 83/117 (71.2%) |

Unusable regenerations: none; finish reasons {'stop': 117}; regenerations reporting reasoning tokens: 0.
Weak-repeatability flag (no rescue and word-2 agreement below 50%): **False**.

## Secondary 2: same first word, different second words (shown guesses)

All pairs: 49 pairs on 27 openings; own − peer +11.4 pp [-1.2, +24.1] (own 25.9%, peer 14.5%).
Both valid: 46 pairs on 26 openings; own − peer +13.8 pp [+1.6, +26.6].
Both judges correct: 3 pairs. Guesses matching neither target: 59.2%. Shown prompts identical in every pair: True.

| Pairing | pairs | first model own / peer | second model own / peer | both correct | neither rate |
|---|---:|---:|---:|---:|---:|
| DG | 20 | 8 / 1 | 5 / 5 | 2 | 52.5% |
| DK | 13 | 4 / 3 | 3 / 1 | 1 | 57.7% |
| GK | 16 | 3 / 4 | 3 / 0 | 0 | 68.8% |

## Per model

| Model | items | shown | blank | hidden | regenerate (word 2) | invalid shown / blank / hidden | repeats word 1: shown / blank / hidden | LOO baseline |
|---|---:|---:|---:|---:|---:|---|---|---:|
| DeepSeek V4.1 Flash 1214 | 37 | 15/37 | 1/37 | 2/37 | 31/37 | 0 / 0 / 0 | 0 / 24 / 18 | 0/37 |
| GLM 5.2 | 40 | 16/40 | 2/40 | 2/40 | 40/40 | 0 / 0 / 0 | 0 / 23 / 22 | 0/40 |
| Kimi K3 | 40 | 9/40 | 2/40 | 1/40 | 12/40 | 4 / 10 / 5 | 0 / 11 / 19 | 0/40 |

Archived hidden check: 5/117. Leave-one-opening-out baseline: 0/117.

## Cost

Total $0.1352 (provisional $0.0000); DeepSeek V4.1 Flash 1214 $0.0026, GLM 5.2 $0.0241, Kimi K3 $0.1084. Window 2026-12-26T19:15:12.919238+00:00 to 2026-12-26T19:31:34.070202+00:00.
