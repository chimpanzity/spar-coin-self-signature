# 114 · Five Steps with high reasoning (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_114_REVIEW`; 29/29 checks.** Fresh, interleaved Off vs High reasoning on the exact archived Exp111 forward Hidden requests (L = 32,768 for both arms), scored against the archived reasoning-off paths. **Dice: no improvement**, High − Off −1.4 pp [−6.9, +3.7] pooled, with the gap to Redo still about 50 pp. **Places: +9.5 [+4.0, +15.3] pooled, almost entirely Kimi** (+30.3 [+19.7, +41.2], High 50.6% against Redo 58.7%). DeepSeek +2.8, GLM −4.6. 1,542/1,542 replies, reasoning verified in all High replies, one length stop. | `729d7ce` (part A), `2984a18` (smoke + part B); deviation fix `2499769` | $7.21 (of the $60 cap) |

[Report](REPORT.md) · [tables](results/tables.md) · [figure](figures/e114_high_reasoning.png) · [checks](results/CHECKS.md) ·
[smoke report](results/smoke_report.md) · [dice report written before places](results/DICE_INTERIM.md) · [protocol](PROTOCOL.md) ·
[approvals](APPROVALS.md) · [deviations](DEVIATIONS.md) · [prompts](prompts_frozen.md) · [dry run](dryrun.txt).

All reasoning text returned by the providers (807 traces) is published in [reasoning_traces/](reasoning_traces/), with Chris's
permission given after the results. The runner's original copy stays in the gitignored `private/` folder.

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.five_steps_reasoning archive     # offline: pinned inputs, historical reproduction, label reparse
python -m spar_dynamic.five_steps_reasoning freeze      # offline: smoke manifest, prompts, hashes
python -m spar_dynamic.five_steps_reasoning dryrun      # offline: fake transport, fault modes, analysis
python -m spar_dynamic.five_steps_reasoning smoke1      # paid: 72 smoke calls
python -m spar_dynamic.five_steps_reasoning smokereport # offline: engineering gate
python -m spar_dynamic.five_steps_reasoning freezemain  # offline: settings, main manifest, estimate
python -m spar_dynamic.five_steps_reasoning dice        # paid: 600
python -m spar_dynamic.five_steps_reasoning places      # paid: 942
python -m spar_dynamic.five_steps_reasoning analyse     # offline: results, figure, checks
```
