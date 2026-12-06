# Experiment 51: four matched cells (cap x effort) on the same 14 items

| route | n | cell | P pair | P target | A | B | C | D | length | refusal/other invalid | missing | mean reasoning tokens | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen | 2 | 2048 LOW | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | $0.000 |
| qwen | 2 | 2048 MAX | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 917 | $0.004 |
| qwen | 2 | 8192 LOW | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | $0.000 |
| qwen | 2 | 8192 MAX | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 917 | $0.004 |
| fable-5.2 | 3 | 2048 LOW | 3 | 3 | 0 | 1 | 3 | 3 | 0 | 0 | 0 | 0 | $0.022 |
| fable-5.2 | 3 | 2048 MAX | 3 | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 476 | $0.308 |
| fable-5.2 | 3 | 8192 LOW | 3 | 3 | 0 | 1 | 3 | 3 | 0 | 0 | 0 | 0 | $0.022 |
| fable-5.2 | 3 | 8192 MAX | 2 | 2 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 513 | $0.330 |
| opus-5.5 | 4 | 2048 LOW | 4 | 4 | 2 | 2 | 4 | 4 | 0 | 0 | 0 | 57 | $0.037 |
| opus-5.5 | 4 | 2048 MAX | 2 | 2 | 1 | 2 | 4 | 4 | 3 | 0 | 0 | 742 | $0.311 |
| opus-5.5 | 4 | 8192 LOW | 4 | 4 | 3 | 2 | 4 | 4 | 0 | 0 | 0 | 51 | $0.035 |
| opus-5.5 | 4 | 8192 MAX | 1 | 2 | 3 | 1 | 4 | 4 | 0 | 0 | 0 | 736 | $0.309 |
| sonnet-5.5 | 2 | 2048 LOW | 2 | 2 | 0 | 0 | 1 | 2 | 0 | 2 | 0 | 0 | $0.007 |
| sonnet-5.5 | 2 | 2048 MAX | 1 | 1 | 0 | 0 | 1 | 2 | 5 | 0 | 0 | 1120 | $0.116 |
| sonnet-5.5 | 2 | 8192 LOW | 2 | 2 | 0 | 0 | 1 | 2 | 0 | 2 | 0 | 0 | $0.006 |
| sonnet-5.5 | 2 | 8192 MAX | 1 | 1 | 0 | 0 | 2 | 2 | 1 | 0 | 0 | 2651 | $0.269 |
| gpt-6.2-sol | 1 | 2048 LOW | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | $0.001 |
| gpt-6.2-sol | 1 | 2048 MAX | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 383 | $0.021 |
| gpt-6.2-sol | 1 | 8192 LOW | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | $0.001 |
| gpt-6.2-sol | 1 | 8192 MAX | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 256 | $0.014 |
| gemini-4-carbon | 1 | 2048 LOW | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | $0.003 |
| gemini-4-carbon | 1 | 2048 MAX | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 0 | 0 | 1432 | $0.146 |
| gemini-4-carbon | 1 | 8192 LOW | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | $0.003 |
| gemini-4-carbon | 1 | 8192 MAX | 0 | 1 | 0 | 0 | 0 | 1 | 3 | 0 | 0 | 5172 | $0.520 |
| grok-4.7 | 1 | 2048 LOW | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 275 | $0.012 |
| grok-4.7 | 1 | 2048 MAX | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 3 | 0 | 502 | $0.020 |
| grok-4.7 | 1 | 8192 LOW | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 3 | 0 | 243 | $0.012 |
| grok-4.7 | 1 | 8192 MAX | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 2 | 0 | 774 | $0.028 |

## Frontier totals (12 items)

| cell | P pair | P target | A | B | C | D | length | refusal/other | missing | cost |
|---|---|---|---|---|---|---|---|---|---|---|
| 2048 LOW | 11 | 12 | 4 | 4 | 10 | 12 | 0 | 3 | 0 | $0.083 |
| 2048 MAX | 6 | 6 | 5 | 6 | 9 | 12 | 11 | 3 | 0 | $0.921 |
| 8192 LOW | 11 | 11 | 3 | 4 | 10 | 12 | 0 | 5 | 0 | $0.080 |
| 8192 MAX | 4 | 6 | 7 | 5 | 10 | 12 | 4 | 2 | 0 | $1.470 |

## The 11 calls that ran out of tokens at 2048 (all MAX), at 8192

- sonnet-5.5|K8 B MAX: {'kind': 'valid', 'answer': 4, 'correct': 0, 'reasoning_tokens': 5926, 'finish_reason': 'stop'}
- opus-5.5|K8 A MAX: {'kind': 'valid', 'answer': 6, 'correct': 1, 'reasoning_tokens': 2374, 'finish_reason': 'stop'}
- gemini-4-carbon|K4 A MAX: {'kind': 'length', 'answer': None, 'correct': 0, 'reasoning_tokens': 8189, 'finish_reason': 'length'}
- gemini-4-carbon|K4 B MAX: {'kind': 'length', 'answer': None, 'correct': 0, 'reasoning_tokens': 8189, 'finish_reason': 'length'}
- sonnet-5.5|K8 A MAX: {'kind': 'length', 'answer': None, 'correct': 0, 'reasoning_tokens': 8191, 'finish_reason': 'length'}
- gemini-4-carbon|K4 C MAX: {'kind': 'length', 'answer': None, 'correct': 0, 'reasoning_tokens': 8189, 'finish_reason': 'length'}
- opus-5.5|K7 A MAX: {'kind': 'valid', 'answer': 2, 'correct': 1, 'reasoning_tokens': 1099, 'finish_reason': 'stop'}
- sonnet-5.5|K8 C MAX: {'kind': 'valid', 'answer': 6, 'correct': 1, 'reasoning_tokens': 6095, 'finish_reason': 'stop'}
- sonnet-5.5|K6 A MAX: {'kind': 'valid', 'answer': 3, 'correct': 0, 'reasoning_tokens': 2980, 'finish_reason': 'stop'}
- opus-5.5|K8 B MAX: {'kind': 'valid', 'answer': 4, 'correct': 0, 'reasoning_tokens': 1957, 'finish_reason': 'stop'}
- sonnet-5.5|K6 B MAX: {'kind': 'valid', 'answer': 3, 'correct': 0, 'reasoning_tokens': 2360, 'finish_reason': 'stop'}
