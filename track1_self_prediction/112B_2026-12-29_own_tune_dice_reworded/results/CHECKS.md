# Experiment 112B checks

| Check | OK | Detail |
|---|---|---|
| schedule equals the frozen manifest (all three stages) | yes | 4446 |
| planned counts 660 (imported) / 3,600 / 186; dice only | yes | [660, 3600, 186] |
| every call record belongs to the manifest | yes | 0 |
| every call body equals its frozen body digest | yes |  |
| returned route equals the pinned route | yes |  |
| no reasoning reported | yes |  |
| provider response IDs unique | yes |  |
| request temperature equals the row's | yes |  |
| fitting/evaluation split recorded as frozen | yes |  |
| 10 fitting and 10 evaluation reps per constrained context (360 context/split cells) | yes | 360 |
| new 112B committed spend within the $3 cap | yes | new 0.804003; archived Exp112 0.256925 not counted |
| rows equal 112A rows except the e112b| prefix and the added clause (Stages 2-3); Stage 1 identical | yes | {"1": {"equal_after_undo": true, "n": 660, "prompts_with_clause": 0, "clause_once_per_prompt": true}, "2": {"equal_after_undo": true, "n": 3600, "prompts_with_clause": 3600, "clause_once_per_prompt": true}, "3": {"equal_after_undo": true, "n": 186, "prompts_with_clause": 180, "clause_once_per_prompt |
| new ledger reconciles with the new call records (archived Stage 1 charges kept separate) | yes |  |
| no Stage 1 record and no places record among the new calls | yes | 3786 |
| 660 imported Stage 1 dice records: exactly the frozen Stage 1 dice IDs, 200 t1 + 20 t0 per model | yes | 660 |
| imported Stage 1 ledger lines match the imported records (archival charges, not new) | yes | 660 |
| no persisted halt | yes | None |
| stage 1 complete (by import) | yes | 0 |
| stage 2 complete | yes | 0 |
| stage 3 complete | yes | 0 |
| labels.json equals a recomputation from Stage 1 | yes |  |
| labels equal the 112A labels (same imported Stage 1) | yes |  |
| labels.json committed before the first Stage 2 call | yes | 2026-12-29T22:17:23-05:00 < 2026-12-30T03:17:29.209746+00:00 |
| roster.json equals a recomputation from Stage 2 fitting data | yes |  |
| roster.json committed before the first Stage 3 call | yes | 2026-12-29T22:36:35-05:00 < 2026-12-30T03:36:36.696085+00:00 |
| forecasts quote the exact prompt; no hidden step or target given | yes | 0 |
| constrained prompts differ from the free prompt only by the cue sentence | yes |  |
