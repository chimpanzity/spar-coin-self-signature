# 107b · Word Paths, Stage A follow-ups: order and branching (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_STAGE_A_FOLLOWUP_REVIEW`.** Fixed displays alone: 0/24 stable ternary cells (best 13/20). Binary menus (8 paths): 5/24 stable with a fixed display, 3/24 rotating, mostly paths shared by all three models. Checks 27/27; 1/1,920 invalid. Recommendation: distributional scoring rather than single stable targets | `cf0cddd` | $0.497 (107 total $0.921 of $16) |

**Design.** Step 5 only (the full path in one reply), the eight Stage A menus, temperature 1. Each model × menu gets 20 calls in
each of four conditions:
- ternary (27 paths) with one fixed display;
- ternary with the ten Stage A orders;
- binary (8 paths: a seeded pruned subset) with one fixed display;
- binary with ten filtered orders.

Ternary prompts are the Stage A Step 5 prompts byte for byte. The Stage A folder (`107_…`) is unchanged.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [tables](results/tables.md) · [figure](figures/followup_paired_menus.png).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.word_paths_followup verify-archive  # offline: archived Stage A Step 5 summary
python -m spar_dynamic.word_paths_followup freeze          # offline: manifest, stimuli, bodies, prompts, design.csv, input hashes
python -m spar_dynamic.word_paths_followup dryrun          # offline: fake run, crash/resume, stops, guard
python -m spar_dynamic.word_paths_followup validate        # offline: stimuli, schedule and body digests against the manifest
python -m spar_dynamic.word_paths_followup run             # paid: the 1,920 frozen rows only; read-only once complete
python -m spar_dynamic.word_paths_followup analyse         # results/, figures/, run_record.json
```
