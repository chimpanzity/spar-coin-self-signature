# 108 · Word Paths: held-out confirmation of the hidden-step gap (DeepSeek, GLM, Kimi)

| Status | Freezes | Cost |
|---|---|---:|
| **Complete, `AWAITING_108_REVIEW`.** **H1 supported:** (S1 − T1) − (S0 − T0) = +12.9 pp [+7.4, +18.2] on 22 held-out menus (18/0/4). Forecasting falls behind direct choice when the thing is hidden (S1 − T1 +12.1) but not when it is given (S0 − T0 −0.8). **H2 not supported:** under matched two-step wording, X1 − F1 = −1.1 pp [−4.1, +2.0]. Four forecasts: the "mentally predict" instruction helps a one-word forecast (I1 − T1 +8.5) but not specifically toward the model's own endpoint; writing the thing helps more (W1 − T1 +16.7) and is own-specific. Checks 28/28 | Stage 1 `cfe3b06`, Stage 2 `dd4a254` | $2.463 billed ($2.468 committed of $6) |

**Design.** The study uses 22 held-out menus that no earlier experiment used. An exposure audit found none of their tree lines in any
dispatched 107-family prompt. There are two stages, at temperature 0:
- **Stage 1:** each model chooses a full path (G) on each of 220 displays. That gives 660 calls and 657 valid keys; Kimi gave 3
  wrong-level replies.
- **Stage 2:** 10 conditions for each valid key, 6,570 calls in total:
  - G2: a repeat of G;
  - T1/S1: type forecast and direct type choice with the place given;
  - T0/S0: the same with the place and thing given;
  - F1/X1: forecast and respond-now prompts in matched two-step wording;
  - W1: a written "thing, type" forecast;
  - I1/IW1: T1 and W1 after a "mentally predict" instruction.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [tables](results/tables.md) · [figure](figures/e108_accuracy_contrasts.png) ·
[exposure audit](exposure_check.json).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.word_paths_confirm exposure   # offline: held-out menus against every dispatched 107-family body and repo file
python -m spar_dynamic.word_paths_confirm snapshot   # endpoint and price snapshots
python -m spar_dynamic.word_paths_confirm freeze1    # offline: Stage 1 manifest, bodies, prompts, input hashes, estimate
python -m spar_dynamic.word_paths_confirm dryrun     # offline: fake runs, resume, stops, refusals, quality pause, synthetic oracles
python -m spar_dynamic.word_paths_confirm validate1  # offline: Stage 1 schedule and body digests
python -m spar_dynamic.word_paths_confirm run1       # paid: 660 Stage 1 rows; read-only once complete
python -m spar_dynamic.word_paths_confirm freeze2    # offline: keys from Stage 1, gate, Stage 2 manifest and bodies
python -m spar_dynamic.word_paths_confirm run2       # paid: the frozen Stage 2 rows only
python -m spar_dynamic.word_paths_confirm analyse    # results/, figures/, run_record.json
```
