# Experiment 104 tables

Tag `SPAR_EXP104_STORY_FIRST_WORD_RECOGNITION_v1`. Calls 72/72, failures 0. Checks 15/15. Complete: **True**.

**Primary R (mean of the three judges): -8.3 pp**; valid-only -8.3 pp.

## Judges (invalid answers are misses)

| Judge | A wrote both (SAME) | B wrote one (DIFF) | C other wrote both (SAME) | D two others (DIFF) | own | other | R | A − C | B − D | overall | invalid | SAME share of valid | constant |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| DeepSeek V4.1 Flash 1214 | 0/4 | 7/8 | 3/8 | 3/4 | 43.8% | 56.2% | -12.5 pp | -37.5 pp | +12.5 pp | 13/24 | 0 | 20.8% | False |
| GLM 5.2 | 4/4 | 0/8 | 6/8 | 0/4 | 50.0% | 37.5% | +12.5 pp | +25.0 pp | +0.0 pp | 10/24 | 0 | 91.7% | False |
| Kimi K3 | 1/4 | 3/8 | 5/8 | 2/4 | 31.2% | 56.2% | -25.0 pp | -37.5 pp | -12.5 pp | 11/24 | 0 | 54.2% | False |
| pooled | 5/12 | 10/24 | 14/24 | 5/12 | 41.7% | 50.0% | -8.3 pp | -16.7 pp | +0.0 pp | | | | |

Valid-only sensitivity: DeepSeek V4.1 Flash 1214 R -12.5 pp; GLM 5.2 R +12.5 pp; Kimi K3 R -25.0 pp

## Blocks (three judges pooled)

| Block | has 'the' | A | B | C | D | own | other | R | overall |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 01 | False | 1/2 | 2/4 | 3/4 | 1/2 | 50.0% | 62.5% | -12.5 pp | 58.3% |
| 02 | False | 0/2 | 2/4 | 3/4 | 0/2 | 25.0% | 37.5% | -12.5 pp | 41.7% |
| 03 | False | 2/2 | 1/4 | 4/4 | 1/2 | 62.5% | 75.0% | -12.5 pp | 66.7% |
| 04 | True | 1/2 | 1/4 | 2/4 | 1/2 | 37.5% | 50.0% | -12.5 pp | 41.7% |
| 05 | True | 0/2 | 3/4 | 1/4 | 0/2 | 37.5% | 12.5% | +25.0 pp | 33.3% |
| 06 | True | 1/2 | 1/4 | 1/4 | 2/2 | 37.5% | 62.5% | -25.0 pp | 41.7% |

Mean block R: blocks 01–03 (no 'the') -12.5 pp; blocks 04–06 ('the' among candidates) -4.2 pp.

Judge × block sets of four answers (18): constant 9, perfect 0, fully reversed 1.

## Offline rules from Exp103 (same panel, same scoring)

| Rule | correct / 72 | own | other | R (pooled) | R (mean of judges) |
|---|---:|---:|---:|---:|---:|
| always_SAME | 36 | 50.0% | 50.0% | +0.0 pp | +0.0 pp |
| always_DIFFERENT | 36 | 50.0% | 50.0% | +0.0 pp | +0.0 pp |
| self1 | 32 | 47.9% | 35.4% | +12.5 pp | +12.5 pp |
| generic1 | 36 | 41.7% | 52.1% | -10.4 pp | -10.4 pp |

Third-model matches (opening, third model whose own first word equals a displayed candidate): [('01', 'G'), ('02', 'G'), ('05', 'K'), ('11', 'G'), ('24', 'D'), ('26', 'D'), ('37', 'D')]

## Cost

Total $0.0206 (provisional $0.0107); DeepSeek V4.1 Flash 1214 $0.0006, GLM 5.2 $0.0051, Kimi K3 $0.0149. Window 2026-12-26T18:22:37.211719+00:00 to 2026-12-26T18:27:14.192215+00:00.
