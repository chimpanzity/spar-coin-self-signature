# Experiment 114 checks

| Check | OK | Detail |
|---|---|---|
| pinned Exp111 inputs match the handoff's SHA-256 values | yes | {'bodies_stage2.jsonl': '80612b94bc11', 'calls.jsonl': '7a5ecd19df87', 'stage1_paths.csv': '23afaf551d19'} |
| pinned Exp111 scorer bytes | yes | 32e9fadfb525 |
| 771 archived forward Hidden bodies (300 dice, 471 places) | yes | 771 |
| historical strict dice hidden reproduces 21.1% | yes | 21.11 |
| historical strict dice redo reproduces 71.7% | yes | 71.68 |
| historical strict places hidden reproduces 28.8% | yes | 28.84 |
| historical strict places redo reproduces 55.9% | yes | 55.87 |
| Kimi forward-dice archived Hidden replies rescued by the label exception: 9 (reproduced from raw) | yes | {"K/places": 1, "K/dice": 9} |
| smoke1 schedule equals its frozen manifest (72 rows) | yes | 72 |
| main schedule equals its frozen manifest | yes | 1542 |
| main bodies equal their frozen digests | yes |  |
| each main body differs from its archived source only in reasoning and max_tokens | yes |  |
| within each pair, Off and High bodies differ only in reasoning (same L) | yes | 771 |
| no smoke ID among main records | yes | 600 |
| every main call record belongs to the main manifest | yes | 0 |
| every main call body equals its frozen body digest | yes |  |
| returned route equals the pinned route | yes |  |
| no reasoning reported in the Off arm | yes | 0 |
| High replies reporting reasoning tokens (share) | yes | 300/300 |
| provider response IDs unique (main) | yes |  |
| no completion beyond the row's ceiling | yes |  |
| public raw records hold no reasoning text | yes |  |
| total committed spend within the $60 cap (smoke + main) | yes | 1.775726 |
| smoke ledger reconciles with its call records | yes |  |
| main ledger reconciles with its call records | yes |  |
| private reasoning folder is gitignored | yes |  |
| no persisted halt | yes | None |
| main dice complete | yes | 0 |
| main places complete | **no** | 942 |
