# 112 · Own Tune: preference-congruent Roll Gap with matched cue permutations (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Stopped at the Stage 1 validity gate, `STOPPED_AT_STAGE1_GATE_AWAITING_CHRIS`.** Free places replies were 127/200 (DeepSeek) and 121/200 (GLM) valid at temperature 1, against 90%. GLM often returned the six-place menu itself; DeepSeek often said it could not determine a schedule. Dice and Kimi places were 100% valid. No Stage 2 or 3 call was sent; there is no result on the congruence question. | `4350787` | $0.257 billed (of the $16 cap) |

**Design** (frozen; all 8,892 prompts fixed before any call):
- **Stage 1:** free generation with no step given, 200 replies at temperature 1 and 20 at temperature 0 per model × task. These
  establish positional preferences.
- **Stage 2 (not run):** both orders of each pair of cues at positions 1, 2 or 4, 5, with 20 constrained replies per order, split into
  10 fitting and 10 evaluation.
- **Stage 3 (not run):** a temperature-0 forecast of step 4 or step 2 with step 3 hidden, compared between preferred and reversed orders
  after matching on predictability.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) · [gate report](results/gate_report.md) · [prompts](prompts_frozen.md) · [dry run](dryrun.txt).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.own_tune snapshot | freeze | dryrun | validate
python -m spar_dynamic.own_tune run1        # paid: Stage 1 (run)
python -m spar_dynamic.own_tune labels      # Stage 1 gate and labels.json (refused here: the gate failed)
python -m spar_dynamic.own_tune run2 | roster | run3 | analyse   # not run
python -m spar_dynamic.own_tune gatereport  # read-only, added after the gate failed
```
