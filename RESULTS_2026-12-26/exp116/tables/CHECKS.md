# Exp116 checks: 33/33 pass

| Check | Result | Detail |
|---|---|---|
| pinned Exp108 scoring_key.csv matches Exp108's frozen inputs_sha256 | pass | 8b1eaf2677c0 |
| pinned Exp108 bodies_stage2.jsonl matches Exp108's frozen inputs_sha256 | pass | a6fc74ea229a |
| pinned Exp108 manifest_stage2.json matches Exp108's frozen inputs_sha256 | pass | aad739886616 |
| pinned Exp108 design_stage2.csv matches Exp108's frozen inputs_sha256 | pass | ab8fc82722da |
| 657 valid Exp108 G keys (DeepSeek 220, GLM 220, Kimi 217) | pass | {'D': 220, 'K': 217, 'G': 220} |
| 22 menus x 10 display orders; three invalid Kimi keys excluded | pass |  |
| 1,314 archived T1/T0 bodies, one per valid key and format | pass | 1314 |
| every archived prompt equals the Exp108 renderer's T1/T0 prompt for the archived cue | pass | [] |
| every archived body is word_paths.design.request_body of its prompt (temperature 0, 128 tokens, reasoning none, pinned route) | pass |  |
| the target type is hidden in both formats and the thing is hidden in T1 (outside the quoted message) | pass | [] |
| 2,628 main rows, unique IDs | pass | 2628 |
| each valid key receives every format and arm (Kimi 868, DeepSeek 880, GLM 880) | pass | {'G': 880, 'D': 880, 'K': 868} |
| the two arms of each (unit, format) are adjacent | pass |  |
| each fresh body is the archived body with only reasoning and max_tokens (32,768) changed; no seed | pass | [] |
| blocks of 96 rows (last block partial) | pass | {1: 96, 2: 96, 3: 96, 4: 96, 5: 96, 6: 96, 7: 96, 8: 96, 9: 96, 10: 96, 11: 96, 12: 96, 13: 96, 14: 96, 15: 96, 16: 96, 17: 96, 18: 96, 19: 96, 20: 96, 21: 96, 22: 96, 23: 96, 24: 96, 25: 96, 26: 96, 27: 96, 28: 36} |
| 36 smoke rows on pilot menus outside the main sample | pass | ['01', '03', '13'] |
| Kimi T1 discordant pairs: 101 (53 vs DeepSeek, 48 vs GLM) on 88 displays in 22 menus | pass | {'D': 53, 'G': 48} |
| 43 of the Kimi T1 pairs share the thing (T0 eligibility) | pass |  |
| no pair with differing prompt bytes | pass | [] |
| frozen parser tests pass | pass | 23652 |
| every main record's body hash equals the frozen manifest | pass |  |
| every main record came from the requested model and provider | pass |  |
| no reasoning reported in any Off reply | pass |  |
| every High reply reports reasoning tokens (verification of the manipulation) | pass | 1314/1314 |
| public call records carry no reasoning text | pass |  |
| private reasoning folder is gitignored | pass |  |
| unique provider response IDs | pass |  |
| total committed spend within the $60 cap (smoke + main) | pass | 3.896536 |
| smoke ledger reconciles with its call records | pass |  |
| main ledger reconciles with its call records | pass |  |
| no persisted halt | pass | None |
| main complete (every row resolved) | pass | 0 |
| label-tolerant and strict hits differ only on rescued replies | pass |  |
