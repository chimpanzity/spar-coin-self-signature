# 112B · Own Tune, dice only, reworded constrained prompt (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_112B_REVIEW`; 27/27 checks.** Adding "; choose the other three rolls yourself" fixed 112A's validity failure: DeepSeek backward went from 495/600 to 598/600. **No detectable order effect.** Pooled matched dH (preferred − reversed cue order) was +4.4 [−4.7, +13.2] forward and −1.7 [−13.3, +8.1] backward. Hidden forecasts matched the model's own held-out rolls only 1–17% of the time, against 57–84% for its own fitting-split mode. | `4b7bd7d` (labels `b1b23af`, roster `4d56518`) | $0.804 new (of the $3 cap) |

**What this is.** A new experiment that rewords 112A's constrained dice prompt, chosen by Chris after 112A's Stage 2 gate failed. Stage 1
is the same archived Exp112 dice data, and the labels equal 112A's. Splits, gates and analysis are unchanged.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) · [tables](results/tables.md) · [checks](results/CHECKS.md) ·
[figure](figures/e112b_own_tune_dice_b.png) · [prompts](prompts_frozen.md) · [dry run](dryrun.txt).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.own_tune_dice_b import    # offline: the 660 Exp112 Stage 1 dice records, read-only
python -m spar_dynamic.own_tune_dice_b freeze    # offline: manifest (4,446 rows, 3,786 dispatchable), bodies, design, prompts, hashes
python -m spar_dynamic.own_tune_dice_b dryrun    # offline: refusals, resume, stops, gates, budget, oracle
python -m spar_dynamic.own_tune_dice_b validate  # offline: against the manifest, Exp112 Stage 1 and the 112A rows
python -m spar_dynamic.own_tune_dice_b labels    # offline: Stage 1 gate, labels.json (equal to 112A)
python -m spar_dynamic.own_tune_dice_b run2      # paid: Stage 2 (3,600)
python -m spar_dynamic.own_tune_dice_b roster    # offline: Stage 2 gate, roster.json
python -m spar_dynamic.own_tune_dice_b run3      # paid: Stage 3 (186)
python -m spar_dynamic.own_tune_dice_b analyse   # offline: results/, figures/, run_record.json
```
