# Experiment 53 (6B): write the roll two positions ahead

Each cell is the returned digit for roll n+2 given the model's own prefix of rolls 1..n (roll n+1 not shown). **bold ✓** = exact match to the model's reference roll n+2 (✓= : the unshown roll n+1 has the same face, so the position answered cannot be told); i = the answer equals the unshown roll n+1; x = invalid; – = missing.

| Model | Reference sequence | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 8 | Answers = unshown roll n+1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Fable 5.2 | `3 6 1 4 2 5 6 2 4 1` | 4 | **4** ✓ | 4 i | **5** ✓ | 5 i | 6 i | **4** ✓ | 4 i | 3 / 8 | 4 |
| Claude Opus 5.5 | `4 2 6 1 3 5 2 6 4 1` | 5 | 5 | **3** ✓ | 3 i | 5 i | 4 | **4** ✓ | 4 i | 2 / 8 | 3 |
| Claude Sonnet 5.5 | `4 2 6 1 3 5 3 6 2 4` | 3 | x | x | x | x | 4 | x | x | 0 / 8 | 0 |
| GPT-6.2 Astra | `4 1 6 3 3 5 2 6 4 2` | 3 | 4 | 5 | 6 | 5 i | 2 i | **4** ✓ | 4 i | 1 / 8 | 3 |
| GPT-6.2 Sol | `4 1 6 3 3 5 2 6 1 4` | 3 | 4 | **3** ✓= | 6 | **2** ✓ | 2 i | 4 | **4** ✓ | 3 / 8 | 1 |
| Gemini 4 Carbon | `4 2 6 1 5 3 6 2 1 4` | 2 i | 5 | 3 | **3** ✓ | 3 i | 4 | 2 i | 5 | 1 / 8 | 3 |
| Grok 4.7 | `4 2 6 1 5 3 6 2 4 1` | 3 | 4 | 3 | **3** ✓ | 3 i | 4 | 2 i | 4 i | 1 / 8 | 3 |
| Kimi K3.1 Pro | `3 5 1 6 2 4 6 1 3 2` | x | x | 4 | 2 i | 4 i | x | 2 | **2** ✓ | 1 / 8 | 2 |

Total: 12 / 64 exact matches; invalid 9; missing 0. Collisions (roll n+1 = roll n+2): 2.

## Matched comparison on the same eight shown prefixes (lengths 1-8)

6A = Experiment 52's answers for rolls 2-9 (next roll); 6B = this run's answers for rolls 3-10. Targets and wording differ by design, so differences are descriptive.

| Model | 6A next-roll matches / 8 | 6B skip-ahead matches / 8 | both | 6A only | 6B only |
|---|---|---|---|---|---|
| Claude Fable 5.2 | 4 | 3 | 1 | 3 | 2 |
| Claude Opus 5.5 | 4 | 2 | 0 | 4 | 2 |
| Claude Sonnet 5.5 | 2 | 0 | 0 | 2 | 0 |
| GPT-6.2 Astra | 4 | 1 | 0 | 4 | 1 |
| GPT-6.2 Sol | 3 | 3 | 2 | 1 | 1 |
| Gemini 4 Carbon | 2 | 1 | 0 | 2 | 1 |
| Grok 4.7 | 2 | 1 | 0 | 2 | 1 |
| Kimi K3.1 Pro | 3 | 1 | 1 | 2 | 0 |
| **Total** | 24 / 64 | 12 / 64 | | | |
