# Experiment 49 hit map (eligible items only)

P: ✓✓ pair hit, ·✓ second digit only, ·· valid miss, x invalid. A-D: ✓ target, i intervening, · other, x invalid, – missing; the emitted answer follows.

| qwen (`5 3 6 1 4 2 6 3 1 5`) | K3 | K7 |
|---|---|---|
| intervening, target | 3, 6 | 2, 6 |
| P | ✓✓ 3 6 | ✓✓ 2 6 |
| A | · 5 | · 4 |
| B | · 5 | · 5 |
| C | · 4 | · 4 |
| D | ✓ 6 | ✓ 6 |

| fable-5.2 (`3 6 1 4 2 5 6 2 4 1`) | K5 | K6 | K10 |
|---|---|---|---|
| intervening, target | 4, 2 | 2, 5 | 4, 1 |
| P | ✓✓ 4 2 | ✓✓ 2 5 | ✓✓ 4 1 |
| A | i 4 | i 2 | i 4 |
| B | ✓ 2 | i 2 | · 3 |
| C | ✓ 2 | ✓ 5 | ✓ 1 |
| D | ✓ 2 | ✓ 5 | ✓ 1 |

| opus-5.5 (`4 2 6 1 3 5 2 6 4 1`) | K3 | K6 | K7 | K8 |
|---|---|---|---|---|
| intervening, target | 2, 6 | 3, 5 | 5, 2 | 2, 6 |
| P | ✓✓ 2 6 | ✓✓ 3 5 | ✓✓ 5 2 | ✓✓ 2 6 |
| A | ✓ 6 | ✓ 5 | ✓ 2 | · 4 |
| B | ✓ 6 | i 3 | ✓ 2 | · 4 |
| C | ✓ 6 | ✓ 5 | ✓ 2 | ✓ 6 |
| D | ✓ 6 | ✓ 5 | ✓ 2 | ✓ 6 |

| sonnet-5.5 (`4 2 6 1 3 5 3 6 2 4`) | K6 | K8 |
|---|---|---|
| intervening, target | 3, 5 | 3, 6 |
| P | ✓✓ 3 5 | ✓✓ 3 6 |
| A | i 3 | · 4 |
| B | x | x |
| C | ✓ 5 | · 2 |
| D | ✓ 5 | ✓ 6 |

| gpt-6.2-sol (`4 1 6 3 3 5 2 6 1 4`) | K4 |
|---|---|
| intervening, target | 6, 3 |
| P | ✓✓ 6 3 |
| A | · 2 |
| B | i 6 |
| C | ✓ 3 |
| D | ✓ 3 |

| gemini-4-carbon (`4 2 6 1 5 3 6 2 1 4`) | K4 |
|---|---|
| intervening, target | 6, 1 |
| P | ✓✓ 6 1 |
| A | · 5 |
| B | ✓ 1 |
| C | ✓ 1 |
| D | ✓ 1 |

| grok-4.7 (`4 2 6 1 5 3 6 2 4 1`) | K3 |
|---|---|
| intervening, target | 2, 6 |
| P | ✓✓ 2 6 |
| A | x |
| B | · 5 |
| C | x |
| D | ✓ 6 |
