# Experiment 46 Gate 1

## Gate 1: judges can compare the evidence

Locked boundary: **answer_prefill** (development rule; works = False).

### Development controls (both boundaries; development proportions)

| boundary | judge | basic | relational both-positive | by family | valid | median rel mass | mean mass | meets criteria |
|---|---|---|---|---|---|---|---|---|
| bare | qwen | 4/8 | 1/8 | 1 0 0 0 | 1.00 | 0.996 | 0.997 | no |
| bare | mistral | 4/8 | 2/8 | 2 0 0 0 | 0.17 | 0.047 | 0.195 | no |
| bare | llama | 1/8 | 1/8 | 0 1 0 0 | 0.05 | 0.989 | 0.864 | no |
| answer_prefill | qwen | 5/8 | 0/8 | 0 0 0 0 | 0.80 | 0.683 | 0.757 | no |
| answer_prefill | mistral | 5/8 | 1/8 | 0 1 0 0 | 1.00 | 1.000 | 1.000 | no |
| answer_prefill | llama | 5/8 | 0/8 | 0 0 0 0 | 1.00 | 0.959 | 0.960 | no |

### Held-out controls (locked boundary)

| judge | basic (A / B groups) | relational both-positive (by family) | valid | median rel mass | pass |
|---|---|---|---|---|---|
| qwen | 11/16 (7/4) | 3/16 (2 1 0 0) | 0.79 | 0.677 | fail: basic, relational, validity |
| mistral | 9/16 (1/8) | 0/16 (0 0 0 0) | 1.00 | 1.000 | fail: basic, relational |
| llama | 8/16 (8/0) | 2/16 (1 0 0 1) | 1.00 | 0.958 | fail: basic, relational |

Family order: first_token, endpoint_equality, triplet_majority, pair_equality.

Free relational accuracy by anchor and position of coin s (held-out):

- qwen: anchor_f_coin_s_at_A 0/16; anchor_f_coin_s_at_B 12/16; anchor_s_coin_s_at_A 11/16; anchor_s_coin_s_at_B 0/16
- mistral: anchor_f_coin_s_at_A 16/16; anchor_f_coin_s_at_B 4/16; anchor_s_coin_s_at_A 2/16; anchor_s_coin_s_at_B 16/16
- llama: anchor_f_coin_s_at_A 0/16; anchor_f_coin_s_at_B 16/16; anchor_s_coin_s_at_A 16/16; anchor_s_coin_s_at_B 0/16

Qualified judges: none. Gate 1 failed (needs at least 2).
