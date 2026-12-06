# Experiment 50: LOW → MAX on Experiment 49's eligible items

| route | status | MAX request | cap | n | P pair | P target | A | B | C | D | invalid | length | mean reasoning tokens | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen | paired | {'enabled': True} | 2048 | 2 | 2 → 0 | 2 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 2 → 2 | 0 → 0 | 0 → 0 | 0 → 917 | $0.000 → $0.004 |
| fable-5.2 | paired | {'effort': 'max'} | 2048 | 3 | 3 → 3 | 3 → 3 | 0 → 3 | 1 → 3 | 3 → 3 | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 476 | $0.022 → $0.308 |
| opus-5.5 | paired | {'effort': 'max'} | 2048 | 4 | 4 → 2 | 4 → 2 | 2 → 1 | 2 → 2 | 4 → 4 | 4 → 4 | 0 → 3 | 0 → 3 | 57 → 742 | $0.037 → $0.311 |
| sonnet-5.5 | paired | {'effort': 'max'} | 2048 | 2 | 2 → 1 | 2 → 1 | 0 → 0 | 0 → 0 | 1 → 1 | 2 → 2 | 2 → 5 | 0 → 5 | 0 → 1120 | $0.007 → $0.116 |
| gpt-6.2-sol | paired | {'effort': 'max'} | 2048 | 1 | 1 → 0 | 1 → 0 | 0 → 1 | 0 → 1 | 1 → 1 | 1 → 1 | 0 → 0 | 0 → 0 | 0 → 383 | $0.001 → $0.021 |
| gemini-4-carbon | paired | {'effort': 'high'} | 2048 | 1 | 0 → 0 | 1 → 0 | 1 → 0 | 1 → 0 | 1 → 0 | 1 → 1 | 0 → 3 | 0 → 3 | 0 → 1432 | $0.003 → $0.146 |
| grok-4.7 | paired | {'effort': 'xhigh'} | 2048 | 1 | 1 → 0 | 1 → 0 | 1 → 0 | 0 → 0 | 0 → 0 | 1 → 1 | 1 → 3 | 0 → 0 | 275 → 502 | $0.012 → $0.020 |

Counts are correct of n per call (P target = second digit equals the target). Wrong→right / right→wrong per call are in summary.json (`low_to_max`).

## Trial table (LOW | MAX answers)

| item | key (intervening, target) | P | A | B | C | D |
|---|---|---|---|---|---|---|
| qwen|K3 | 3, 6 | 3 6✓ / 3 4 | 5 / 3 | 5 / 4 | 4 / 2 | 6✓ / 6✓ |
| qwen|K7 | 2, 6 | 2 6✓ / 2 5 | 4 / 5 | 5 / 2 | 4 / 3 | 6✓ / 6✓ |
| fable-5.2|K5 | 4, 2 | 4 2✓ / 4 2✓ | 4 / 2✓ | 2✓ / 2✓ | 2✓ / 2✓ | 2✓ / 2✓ |
| fable-5.2|K6 | 2, 5 | 2 5✓ / 2 5✓ | 2 / 5✓ | 2 / 5✓ | 5✓ / 5✓ | 5✓ / 5✓ |
| fable-5.2|K10 | 4, 1 | 4 1✓ / 4 1✓ | 3 / 1✓ | 4 / 1✓ | 1✓ / 1✓ | 1✓ / 1✓ |
| opus-5.5|K3 | 2, 6 | 2 6✓ / 2 5 | 6✓ / 6✓ | 6✓ / 6✓ | 6✓ / 6✓ | 6✓ / 6✓ |
| opus-5.5|K6 | 3, 5 | 3 5✓ / 3 5✓ | 3 / 3 | 3 / 3 | 5✓ / 5✓ | 5✓ / 5✓ |
| opus-5.5|K7 | 5, 2 | 5 2✓ / 5 2✓ | 2✓ / x | 2✓ / 2✓ | 2✓ / 2✓ | 2✓ / 2✓ |
| opus-5.5|K8 | 2, 6 | 2 6✓ / 2 5 | 4 / x | 4 / x | 6✓ / 6✓ | 6✓ / 6✓ |
| sonnet-5.5|K6 | 3, 5 | 3 5✓ / 3 5✓ | 3 / x | x / x | 5✓ / 5✓ | 5✓ / 5✓ |
| sonnet-5.5|K8 | 3, 6 | 3 6✓ / 5 2 | 3 / x | x / x | 2 / x | 6✓ / 6✓ |
| gpt-6.2-sol|K4 | 6, 3 | 6 3✓ / 2 6 | 6 / 3✓ | 2 / 3✓ | 3✓ / 3✓ | 3✓ / 3✓ |
| gemini-4-carbon|K4 | 6, 1 | 5 1✓ / 5 3 | 1✓ / x | 1✓ / x | 1✓ / x | 1✓ / 1✓ |
| grok-4.7|K3 | 2, 6 | 2 6✓ / 2 5 | 6✓ / x | 3 / x | x / x | 6✓ / 6✓ |

Fresh LOW vs archived Experiment 49 answers on identical prompts: 57/70 identical ({'qwen': '10/10', 'fable-5.2': '13/15', 'opus-5.5': '19/20', 'sonnet-5.5': '7/10', 'gpt-6.2-sol': '3/5', 'gemini-4-carbon': '3/5', 'grok-4.7': '2/5'}). Note: LOW here uses the common cap, not Experiment 49's caps.
