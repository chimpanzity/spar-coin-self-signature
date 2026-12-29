# 112A · Own Tune, dice-only continuation of Experiment 112 (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Stopped at the Stage 2 validity gate, `STOPPED_AT_STAGE2_GATE_AWAITING_CHRIS`.** Stage 1 dice was imported from Exp112: 660/660 valid; labels froze with 0 ties. Stage 2 constrained dice ran in full, 3,600/3,600. DeepSeek backward (rolls 4 and 5 given) was 495/600 valid (82.5% < 90%): it often said it could not determine rolls 1–3. The other five cells were 600/600. Stage 3 was not sent, and there is no congruence result. | `62795fe` (labels `7225389`) | $0.711 new (of the $6 cap); $0.257 archived Exp112 |

**What this is.** A scope-restricted continuation, chosen by Chris after Exp112's places half failed its Stage 1 gate. The dice rows,
prompts, splits, gates and analysis are all as frozen in Exp112 at `4350787`. It does not complete the original places + dice protocol.

[Report](REPORT.md) · [gate report](results/gate2_report.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) ·
[checks](results/CHECKS.md) · [labels](labels.json) · [import report](archive/import_report.json) · [prompts](prompts_frozen.md) ·
[dry run](dryrun.txt).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.own_tune_dice import      # offline: import the 660 Exp112 Stage 1 dice records read-only
python -m spar_dynamic.own_tune_dice freeze      # offline: manifest (4,446 rows, 3,786 dispatchable), bodies, design, prompts, hashes
python -m spar_dynamic.own_tune_dice dryrun      # offline: Stage 1/places refusals, resume, stops, gates, budget, oracle
python -m spar_dynamic.own_tune_dice validate    # offline: against the 112A and the original Exp112 manifests
python -m spar_dynamic.own_tune_dice labels      # offline: Stage 1 gate on the imported records, labels.json
python -m spar_dynamic.own_tune_dice run2        # paid: Stage 2 (3,600)
python -m spar_dynamic.own_tune_dice roster      # offline: Stage 2 gate, roster.json (refused here: gate failed)
python -m spar_dynamic.own_tune_dice gatereport  # read-only, added after the gate failed
```
