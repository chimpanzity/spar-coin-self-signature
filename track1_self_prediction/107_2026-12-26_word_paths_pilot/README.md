# 107 · Word Paths pilot, Stage A (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Stage A complete, `AWAITING_STAGE_A_REVIEW`. No stable full paths: S = 0, D = 0, F = 0 of 8 menus.** Best Step 5 path 9/20 (14 needed). Standalone places often stable, types never. Checks 19/19; 2/2,400 invalid. Recommendation: revise the target definition before B/C or E | `5e491f6` | $0.424 of $16 |

**Design.** Eight fixed menus, each with 3 places, 9 things and 27 types. Each model makes 20 fresh choices per menu in each of five
tasks:
1. place alone;
2. thing alone;
3. type alone;
4. place and thing;
5. full path.

Display orders rotate. The run ends at `AWAITING_STAGE_A_REVIEW`; nothing further runs without Chris's decision.

[Stage A report](STAGE_A_REPORT.md) · [tables](results/tables.md) · [stability figure](figures/a_stability.png) · [profiles figure](figures/a_profiles.png).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.word_paths freeze       # offline: manifest, frozen bodies, prompts, design.csv, input hashes
python -m spar_dynamic.word_paths dryrun       # offline: full fake run, crash/resume, read-only resume, stops, guard
python -m spar_dynamic.word_paths validate     # offline: bank, schedule and body digests against the manifest
python -m spar_dynamic.word_paths run-stage-a  # paid: the 2,400 frozen Stage A rows only
python -m spar_dynamic.word_paths analyse      # results/, figures/, run_record.json
```
