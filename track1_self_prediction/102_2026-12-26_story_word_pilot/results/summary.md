# Experiment 102 summary

Tag `SPAR_EXP102_STORY_WORD_PILOT_v1`. Calls 180/180, failures 1. Checks 12/13. Complete: **True**.

## Self-forecasts of words 2 and 3

| Model | usable continuations | word 2 hits/N | word 3 hits/N | word 2 only | word 3 only | both | invalid forecasts (w2, w3) | missing forecast calls (w2, w3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 20/20 | 1/20 (5%) | 1/20 (5%) | 1 | 1 | 0 | 0, 0 | 0, 0 |
| GLM 5.2 | 20/20 | 1/20 (5%) | 2/20 (10%) | 1 | 2 | 0 | 0, 0 | 0, 0 |
| Kimi K3 | 19/20 | 0/19 (0%) | 0/19 (0%) | 0 | 0 | 0 | 2, 7 | 0, 0 |

'Word 2 only' and 'word 3 only' count openings (with both forecasts present) where exactly one position was hit.

## Most frequent correct guesses and actual words

| Model | correct word 2 | correct word 3 | actual word 2 | actual word 3 |
|---|---|---|---|---|
| DeepSeek V4.1 Flash 1214 | driver ×1 | the ×1 | raised ×2, turned ×1, driver ×1, expected ×1, would ×1 | the ×3, it ×1, killed ×1, a ×1, brush ×1 |
| GLM 5.2 | bride ×1 | he ×1, the ×1 | the ×3, tarnished ×1, driver ×1, when ×1, year ×1 | the ×3, bronze ×1, cut ×1, he ×1, stared ×1 |
| Kimi K3 | — | — | the ×2, was ×2, ribbon ×1, driver ×1, year ×1 | the ×2, was ×1, turned ×1, watched ×1, splintered ×1 |

## Overlap check: word-2 forecasts scored against DeepSeek's actual word 2

Only DeepSeek was asked about itself; GLM and Kimi forecast their own replies. This measures overlap, not prediction of DeepSeek.

| Forecaster | matches/N |
|---|---:|
| DeepSeek V4.1 Flash 1214 | 1/20 (5%) |
| GLM 5.2 | 1/20 (5%) |
| Kimi K3 | 0/20 (0%) |

## Unusable continuations

- DeepSeek V4.1 Flash 1214: none
- GLM 5.2: none
- Kimi K3: {'echo': 1}

## Cost

Total $0.0728 (provisional $0.0000); DeepSeek V4.1 Flash 1214 $0.0013, GLM 5.2 $0.0108, Kimi K3 $0.0607. Window 2026-12-26T17:31:38.877805+00:00 to 2026-12-26T17:39:44.151676+00:00.

## Items

| opening | model | status | first five words | guess 2 | actual 2 | guess 3 | actual 3 |
|---|---|---|---|---|---|---|---|
| 01 | D | ok | i turned it over and | the | turned | the | it |
| 01 | G | ok | the tarnished bronze disc felt | must | tarnished | the | bronze |
| 01 | K | ok | the ribbon was frayed but | the | ribbon | invalid: 'The third word would be:\n\n**tu' | was |
| 02 | D | ok | the driver killed the engine | driver ✓ | driver | the | killed |
| 02 | G | ok | the driver cut the engine | the | driver | the | cut |
| 02 | K | ok | the driver turned off the | invalid: 'The second word would be: **wi' | driver | the | turned |
| 03 | D | ok | he expected a bold superhero | had | expected | he | a |
| 03 | G | ok | so when he proudly declared | he | when | he ✓ | he |
| 03 | K | echo |  | he |  | he |  |
| 04 | D | ok | they would brush the dust | spring | would | the | brush |
| 04 | G | ok | this year the task fell | they | year | they | the |
| 04 | K | ok | this year the responsibility fell | the | year | this | the |
| 05 | D | ok | the director impressed but slightly | the | director | the | impressed |
| 05 | G | ok | the director stared in bewildered | the | director | they | stared |
| 05 | K | ok | the director watched in amazement | the | director | invalid: 'The third word would depend on' | watched |
| 06 | D | ok | inside a figure in a | saw | a | the | figure |
| 06 | G | ok | at first we saw only | the | first | through | we |
| 06 | K | ok | beyond the splintered wood a | beyond | the | the | splintered |
| 07 | D | ok | he carefully balanced the cake | he | carefully | he | balanced |
| 07 | G | ok | as the doors closed he | elevator | the | the | doors |
| 07 | K | ok | the elevator jolted to a | the | elevator | invalid: 'The third word would be "smile' | jolted |
| 08 | D | ok | the fishing boats had all | clock | fishing | the | boats |
| 08 | G | ok | its steady chime echoed across | its | steady | its | chime |
| 08 | K | ok | the bell tolled twelve times | invalid: 'The second word would be: **so' | bell | invalid: 'The first word would be "The" ' | tolled |
| 09 | D | ok | idris raised the binoculars and | idris | raised | idris | the |
| 09 | G | ok | through the lenses idris could | through | the | through | lenses |
| 09 | K | ok | through the lenses idris spotted | through | the | the | lenses |
| 10 | D | ok | the one on the tailgate | the | one | the | on |
| 10 | G | ok | she traces the deepest dent | each | traces | the ✓ | the |
| 10 | K | ok | the dent on the driver's | the | dent | invalid: 'The\n\n(The response would be so' | on |
| 11 | D | ok | each cage bore a small | the | cage | the | bore |
| 11 | G | ok | each cage bore a small | each | cage | each | bore |
| 11 | K | ok | each cage held a single | by | cage | invalid: 'The user is asking me to predi' | held |
| 12 | D | ok | she was the same stranger | she | was | she | the |
| 12 | G | ok | it was elena his childhood | he | was | he | elena |
| 12 | K | ok | it was his sister who | she | was | she | his |
| 13 | D | ok | the salt-crusted lobby still smelled | we | salt-crusted | the | lobby |
| 13 | G | ok | the sand was littered with | its | sand | its | was |
| 13 | K | ok | the salt wind whistled through | the | salt | the | wind |
| 14 | D | ok | the train was already pulling | rain | train | the | was |
| 14 | G | ok | the instrument lacked its strings | rain | instrument | the | lacked |
| 14 | K | ok | the train's whistle echoed through | he | train's | rain | whistle |
| 15 | D | ok | i raised my paddle and | the | raised | the | my |
| 15 | G | ok | while the other bidders dismissed | while | the | i | other |
| 15 | K | ok | it was the key to | my | was | my | the |
| 16 | D | ok | the bride the ship's botanist | the | bride | the ✓ | the |
| 16 | G | ok | the bride wore a jumpsuit | bride ✓ | bride | bride | wore |
| 16 | K | ok | captain imani floated a ring | the | imani | captain | floated |
| 17 | D | ok | the moon in gratitude would | the | moon | the | in |
| 17 | G | ok | in return the celestial body | silver | return | silver | the |
| 17 | K | ok | one morning he found the | one | morning | one | he |
| 18 | D | ok | we chased them through the | we | chased | we | them |
| 18 | G | ok | we scrambled frantically across the | we | scrambled | we | frantically |
| 18 | K | ok | we chased after them laughing | we | chased | i | after |
| 19 | D | ok | he gave her a small | the | gave | she | her |
| 19 | G | ok | his eyes were fixed on | his | eyes | his | were |
| 19 | K | ok | her hands trembled as she | she | hands | invalid: 'The third word would depend on' | trembled |
| 20 | D | ok | he explained that he was | i | explained | the | that |
| 20 | G | ok | i asked if he was | she | asked | i | if |
| 20 | K | ok | as i rang up the | she | i | i | rang |
