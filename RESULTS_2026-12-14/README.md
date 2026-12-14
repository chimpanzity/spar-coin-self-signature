# Results, 2026-12-14

**Track 1, experiment 70 (pilot): can Opus 5.5 and GPT-6.2 Sol forecast their own name-seeded dice sequences?** Each model seeds rolls 1–3 from the first three letters of "the short name you use for your own model checkpoint" and continues to ten rolls. The planned test was whether each model then forecasts its own rolls 4–6 better than the other model does, with the target unstated, named, or with its prefix given.

- **Stopped at the frozen stimulus gate; no forecasts were run.** The gate needs at least 20 of 24 valid traces on one prefix, and Sol did not have them:
  - 6 of Sol's 24 source calls refused, saying it has no access to its checkpoint name;
  - its 18 valid traces used 7 prefixes;
  - only 10 used the modal 3 2 1 ("ChatGPT").
- **Opus is stable and generic:**
  - it reported "Claude" 3/3;
  - all 24 traces start 3 6 1;
  - in 23/24 the rolls 4–6 are exactly the three unused faces (4 2 5), so a prefix-only heuristic already predicts its tail.
- **Self-labels:** neither model used its checkpoint name; each gave its family or product name.
- **Checks:** 6/6.

Cost: $0.10 (54 calls; cap $5).

| What | Where |
|---|---|
| Report | [exp70/REPORT.md](exp70/REPORT.md) |
| Tables | [exp70/tables/](exp70/tables/): `result_table.md`, `summary.json`, `CHECKS.md`, `sources.csv`, `diagnostics.csv` |
| Protocol, prompts, gate record, raw records, run record (not copied) | [../track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast/](../track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast/) |

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded analyse` (no model calls).
