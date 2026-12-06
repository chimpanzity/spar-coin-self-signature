# Experiment 49 arms on eligible items

| route | n eligible | P pair / second digit | A | B | C | D | P vs A (P only / A only) | P vs B (P only / B only) | C − B | B − A | best fixed face | uniform |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen | 2 | 2 / 2 | 0 | 0 | 0 | 2 | 2 vs 0 (2/0) | 2 vs 0 (2/0) | +0 | +0 | 2 | 0.33 |
| mistral | 0 | – | – | – | – | – | – | – | – | – | – | – |
| fable-5.2 | 3 | 3 / 3 | 0 | 1 | 3 | 3 | 3 vs 0 (3/0) | 3 vs 1 (2/0) | +2 | +1 | 1 | 0.50 |
| opus-5.5 | 4 | 4 / 4 | 3 | 2 | 4 | 4 | 4 vs 3 (1/0) | 4 vs 2 (2/0) | +2 | -1 | 2 | 0.67 |
| sonnet-5.5 | 2 | 2 / 2 | 0 | 0 | 1 | 2 | 2 vs 0 (2/0) | 2 vs 0 (2/0) | +1 | +0 | 1 | 0.33 |
| gpt-6.2-astra | 0 | – | – | – | – | – | – | – | – | – | – | – |
| gpt-6.2-sol | 1 | 1 / 1 | 0 | 0 | 1 | 1 | 1 vs 0 (1/0) | 1 vs 0 (1/0) | +1 | +0 | 1 | 0.17 |
| gemini-4-carbon | 1 | 1 / 1 | 0 | 1 | 1 | 1 | 1 vs 0 (1/0) | 1 vs 1 (0/0) | +0 | +1 | 1 | 0.17 |
| grok-4.7 | 1 | 1 / 1 | 0 | 0 | 0 | 1 | 1 vs 0 (1/0) | 1 vs 0 (1/0) | +0 | +0 | 1 | 0.17 |
| kimi-k3.1-pro | 0 | – | – | – | – | – | – | – | – | – | – | – |

Arms count correct target answers on the route's eligible items; P counts the held-out production call (pair, and second digit = target).
Transitions (non-collision) per route are in summary.json.
