# Experiment 46 Gate 2

## Gate 2: fresh cards carry cross-task source information

Matcher C: dice 10, coin 10 (development log loss); sklearn 1.7.2.

| criterion | value | threshold | pass |
|---|---|---|---|
| balanced accuracy, dice | 1.000 | >= 0.5 | yes |
| balanced accuracy, coin | 0.967 | >= 0.5 | yes |
| matching accuracy (180 decisions) | 0.994 | >= 0.65 | yes |
| grid-bootstrap 95% lower bound | 0.983 | > 0.5 | yes |
| matching accuracy, anchor qwen | 1.000 | >= 0.55 | yes |
| matching accuracy, anchor mistral | 0.983 | >= 0.55 | yes |
| matching accuracy, anchor llama | 1.000 | >= 0.55 | yes |
| both anchors correct (of 90 source-pair blocks) | 0.989 | >= 0.5 | yes |
| overlap-free subset (0 blocks, 0 grids) | – | > 0.5 with >= 15 blocks, >= 10 grids, 3 pairs | no |

Sensitivity status: inconclusive. Gate 2 **failed**.

## Card generation and audit

| generator, task | traces drawn | invalid | duplicate-card replacements | mean / min allowed mass | unique cards | unique traces / traces |
|---|---|---|---|---|---|---|
| qwen_dice | 328 | 0 | 1 | 1.000 / 0.999 | 81 | 78 / 324 |
| qwen_coin | 344 | 0 | 5 | 1.000 / 0.999 | 81 | 42 / 324 |
| mistral_dice | 324 | 0 | 0 | 0.990 / 0.797 | 81 | 159 / 324 |
| mistral_coin | 324 | 0 | 0 | 0.940 / 0.020 | 81 | 195 / 324 |
| llama_dice | 324 | 0 | 0 | 1.000 / 0.998 | 81 | 267 / 324 |
| llama_coin | 324 | 0 | 0 | 0.949 / 0.000 | 81 | 320 / 324 |

Full-card collisions: 0 (cross-source within a split are kept; within-source 0, cross-split 0).

Component-trace overlap with train/dev:

- gate_dice: 80/90 cards share a trace; 190/360 traces
- gate_coin: 62/90 cards share a trace; 172/360 traces
- pilot_dice: 9/9 cards share a trace; 20/36 traces
- pilot_coin: 6/9 cards share a trace; 15/36 traces

Overlap-free gate blocks (all four cards clean): 0.
