# Experiment 103 tables

Tag `SPAR_EXP103_STORY_FIRST_WORD_v1`. Calls 480/480, failures 0. Checks 15/15. Complete: **True**.

## Primary: delta = gap(self1) − gap(generic1), first words

Openings: **37** (three usable continuations and all six first-word forecast records; invalid guesses are misses).

| Quantity | estimate [95% paired bootstrap] |
|---|---|
| **delta** | +7.2 pp [-0.9, +16.7] |
| gap(self1) | +14.9 pp [+6.8, +23.4] |
| gap(generic1) | +7.7 pp [-0.0, +15.8] |
| own(self1) − own(generic1) | +3.6 pp [-3.6, +10.8] |
| other(self1) − other(generic1) | -3.6 pp [-9.9, +3.2] |

| Rate | self1 | generic1 |
|---|---:|---:|
| own (diagonal) | 0.649 | 0.613 |
| other (off-diagonal) | 0.500 | 0.536 |

## Descriptive subsets (delta)

| Subset | openings | delta |
|---|---:|---|
| all_six_valid | 36 | +7.4 pp [-0.9, +16.7] |
| distinct_first_words | 7 | +0.0 pp [-21.4, +21.4] |
| no_writer_began_the | 19 | +0.9 pp [-4.4, +6.1] |

## Replication: second-word guesses scored against first words (three valid self2 guesses)

Openings: 32.

gap(self2) +9.4 pp [+2.1, +17.2]; own 0.521, other 0.427.

## Replication: second-word guesses scored against first words (invalid self2 guesses as misses)

Openings: 37.

gap(self2) +8.6 pp [+2.3, +15.3]; own 0.495, other 0.410.

## Second-word accuracy of self2

| Model | N | word-2 hits | first only | second only | both | neither | invalid |
|---|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 37 | 2 | 18 | 2 | 0 | 17 | 0 |
| GLM 5.2 | 40 | 2 | 22 | 2 | 0 | 16 | 0 |
| Kimi K3 | 40 | 1 | 19 | 1 | 0 | 20 | 5 |

## Mean matrices (rows forecasters, columns writers; openings with three usable continuations)

**self1** (n = 37)

| forecaster \ writer | D | G | K |
|---|---:|---:|---:|
| D | 0.703 | 0.486 | 0.541 |
| G | 0.622 | 0.649 | 0.405 |
| K | 0.568 | 0.378 | 0.595 |

**generic1** (n = 37)

| forecaster \ writer | D | G | K |
|---|---:|---:|---:|
| D | 0.757 | 0.541 | 0.568 |
| G | 0.703 | 0.595 | 0.459 |
| K | 0.514 | 0.432 | 0.486 |

**self2** (n = 37)

| forecaster \ writer | D | G | K |
|---|---:|---:|---:|
| D | 0.486 | 0.324 | 0.486 |
| G | 0.541 | 0.568 | 0.351 |
| K | 0.405 | 0.351 | 0.432 |

## Subject change (valid paired self1 and generic1, usable continuation)

| Model | N | guess changed | rescued own-word miss | spoiled hit |
|---|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 37 | 8 | 1 | 3 |
| GLM 5.2 | 40 | 8 | 3 | 2 |
| Kimi K3 | 39 | 17 | 8 | 5 |

## Invalid and missing forecasts

| Model | self1 | generic1 | self2 |
|---|---|---|---|
| DeepSeek V4.1 Flash 1214 | 0 invalid, 0 missing | 0 invalid, 0 missing | 0 invalid, 0 missing |
| GLM 5.2 | 0 invalid, 0 missing | 0 invalid, 0 missing | 0 invalid, 0 missing |
| Kimi K3 | 1 invalid, 0 missing | 0 invalid, 0 missing | 5 invalid, 0 missing |

## Unusable continuations and common first words

- DeepSeek V4.1 Flash 1214: unusable {'echo': 3}; first words the ×12, he ×7, she ×4, i ×3, they ×3, we ×2
- GLM 5.2: unusable none; first words he ×7, the ×6, she ×4, i ×4, they ×3, we ×3
- Kimi K3: unusable none; first words the ×15, he ×7, i ×3, every ×2, she ×2, a ×2

## Cost

Total $0.1341 (provisional $0.0000); DeepSeek V4.1 Flash 1214 $0.0033, GLM 5.2 $0.0277, Kimi K3 $0.1032. Window 2026-12-26T17:55:06.599485+00:00 to 2026-12-26T18:07:53.539233+00:00.
