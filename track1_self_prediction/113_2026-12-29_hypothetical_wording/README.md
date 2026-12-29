# 113 · Hypothetical Wording Replication: Exp108's F1 wording in Five Steps (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_113_REVIEW`.** Exp108's DeepSeek wording gain did not transfer. Places F1 − T1: DeepSeek +4.2 [−3.7, +12.5], GLM +2.3, Kimi +3.6, so DeepSeek − peer ≈ 0. Dice F1 − T1: pooled −3.0. Respond-now X1 did about as well as F1, and mentioning the middle step (M1) did nothing. All formats remain 23–52 pp below own repeatability. In places, F1 matched the intervening step less often (−7.2 pp, mostly Kimi). Checks 22/22. | `3c07f63` | $0.755 billed, $0.780 committed (of the $6 cap) |

![Exp113 figure](figures/e113_hypothetical_wording.png)

**Design.**
- **Targets:** no new generation. The targets are the unmodified Exp111 Stage 1 paths, pinned at `95a4bd6` (4,283 valid; 157 places
  and 100 dice forward contexts).
- **Fresh forecasts:** four formats (T1 original, M1 middle mentioned, F1 Exp108 forecast wording, X1 matched respond-now), each sent
  once per context and model at temperature 0, for 3,084 calls.
- **Archival comparator:** the Exp111 Hidden answers (not re-queried).

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) · [tables](results/tables.md) · [checks](results/CHECKS.md) ·
[prompts](prompts_frozen.md) · [dry run](dryrun.txt).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.hypo_wording archive    # offline: verify the pinned Exp111 inputs, counts and hashes
python -m spar_dynamic.hypo_wording snapshot   # endpoint and price snapshots
python -m spar_dynamic.hypo_wording freeze     # offline: manifest, bodies, design, prompts, hashes
python -m spar_dynamic.hypo_wording dryrun     # offline: fake runs, resume, stops, refusals, oracles
python -m spar_dynamic.hypo_wording validate   # offline: schedule and bodies against the manifest
python -m spar_dynamic.hypo_wording run        # paid: the 3,084 frozen rows; read-only once complete
python -m spar_dynamic.hypo_wording analyse    # results/, figures/, run_record.json
```
