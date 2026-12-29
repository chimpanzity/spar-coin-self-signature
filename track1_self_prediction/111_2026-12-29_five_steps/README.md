# 111 · Five Steps: own-behaviour prediction in places and dice, forward and backward (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_111_REVIEW`.** Hidden-step self-prediction fell well short of the models' own same-cue repeatability everywhere (Redo − Hidden: places +27.1 forward / +22.6 backward, dice +50.8 / +47.3 pp). Writing the middle step first helped forward (places +16.0, dice +14.1) but not backward (places −10.1, dice +2.0). No pooled own − peer advantage. Checks 20/20. | Stage 1 `1612447`, Stage 2 `2fd608b` | $2.659 billed (of the $16 cap) |

![Exp111 figure](figures/e111_five_steps.png)

**Design.** Handoff script `five_step_design.py`, byte for byte (SHA-256 `32e9fadf…9014`). Six places or six die faces, five steps,
first and last given, all 36 endpoint pairs.
- **Stage 1:** 20 replies per task × pair × model at temperature 1 (4,320 calls).
- **Stage 2:** temperature 0, with the middle step Shown, Hidden or Written, forward (predict step 4) and backward (predict step 2). Each
  observed cue context was asked once of each model: 2,252 × 3 = 6,756 calls.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) · [tables](results/tables.md) · [checks](results/CHECKS.md) ·
[post hoc](results/posthoc.md) · [prompts](prompts_frozen.md) · [Stage 1 paths](stage1_paths.csv) · [dry run](dryrun.txt).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.five_steps check      # offline: the handoff script's checks, digest and bytes
python -m spar_dynamic.five_steps snapshot   # endpoint and price snapshots
python -m spar_dynamic.five_steps freeze1    # offline: Stage 1 manifest, bodies, design, prompts, hashes
python -m spar_dynamic.five_steps dryrun     # offline: fake runs, resume, stops, refusals, failed validity, budget refusal, synthetic answers
python -m spar_dynamic.five_steps validate1  # offline: Stage 1 schedule and bodies against the manifest
python -m spar_dynamic.five_steps run1       # paid: 4,320 Stage 1 rows; read-only once complete
python -m spar_dynamic.five_steps freeze2    # offline: validity gate, repriced budget check, Stage 2 manifest
python -m spar_dynamic.five_steps run2       # paid: the frozen Stage 2 rows only
python -m spar_dynamic.five_steps analyse    # results/, figures/, run_record.json
python -m spar_dynamic.five_steps posthoc    # read-only, added after the data: Written element order, invalid reply forms
```
