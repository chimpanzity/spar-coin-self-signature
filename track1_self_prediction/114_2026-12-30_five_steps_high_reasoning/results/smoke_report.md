# Exp114 smoke gate (engineering only; answers are not scored)

Pass: 6/6 completed, 6/6 usable under the label-tolerant parser, no length stop, correct route, no reply at >= 90% of L or within 512
tokens of it; High: 6/6 report reasoning tokens; Off: 0 report reasoning tokens or text.

| Model | Task | Arm | Round | L | Usable | Strict ok | Rescued | Statuses | Length | Reasoning reported (metadata present) | Reasoning text | Completion tokens | Max | Near cap | Latency (s) | Cost | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | dice | off | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 0 (6) | 0 | [1, 1, 1, 1, 1, 1] | 1 | 0 | [1.2, 1.4, 1.2, 0.7, 0.6, 1.0] | $0.000102 | yes |
| DeepSeek V4.1 Flash | dice | high | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 6 (6) | 6 | [267, 357, 160, 291, 253, 162] | 357 | 0 | [2.4, 2.7, 1.5, 1.9, 1.9, 2.5] | $0.001016 | yes |
| DeepSeek V4.1 Flash | places | off | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 0 (6) | 0 | [1, 1, 1, 1, 1, 3] | 3 | 0 | [1.1, 0.7, 0.7, 0.7, 0.8, 0.6] | $0.000136 | yes |
| DeepSeek V4.1 Flash | places | high | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 6 (6) | 6 | [354, 322, 430, 589, 868, 231] | 868 | 0 | [2.7, 2.1, 2.9, 3.3, 7.7, 2.6] | $0.001831 | yes |
| GLM 5.2 | dice | off | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 0 (6) | 0 | [1, 1, 1, 1, 1, 1] | 1 | 0 | [1.8, 1.5, 1.2, 1.1, 1.2, 1.3] | $0.000950 | yes |
| GLM 5.2 | dice | high | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 6 (6) | 6 | [355, 387, 193, 356, 236, 314] | 387 | 0 | [5.0, 5.3, 3.8, 5.0, 3.8, 3.9] | $0.009075 | yes |
| GLM 5.2 | places | off | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 0 (6) | 0 | [1, 2, 2, 1, 1, 1] | 2 | 0 | [1.2, 1.5, 1.1, 1.2, 1.4, 1.5] | $0.001270 | yes |
| GLM 5.2 | places | high | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 6 (6) | 6 | [292, 330, 252, 351, 237, 280] | 351 | 0 | [4.3, 5.0, 4.2, 5.5, 3.8, 5.0] | $0.008950 | yes |
| Kimi K3 | dice | off | smoke1 | 32768 | 6/6 | 5 | 1 | {"ok": 6} | 0 | 0 (6) | 0 | [8, 8, 7, 8, 13, 8] | 13 | 0 | [3.1, 3.4, 1.5, 1.5, 3.8, 4.3] | $0.002976 | yes |
| Kimi K3 | dice | high | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 6 (6) | 6 | [210, 962, 549, 300, 1444, 323] | 1444 | 0 | [7.1, 32.0, 15.5, 10.2, 42.5, 11.3] | $0.060240 | yes |
| Kimi K3 | places | off | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 0 (6) | 0 | [8, 8, 8, 8, 7, 7] | 8 | 0 | [5.6, 2.1, 2.6, 3.5, 2.0, 1.7] | $0.003552 | yes |
| Kimi K3 | places | high | smoke1 | 32768 | 6/6 | 6 | 0 | {"ok": 6} | 0 | 6 (6) | 6 | [913, 958, 804, 634, 4150, 1165] | 4150 | 0 | [24.3, 30.2, 18.5, 14.6, 98.1, 30.1] | $0.133446 | yes |

Eligible model x task cells: D|dice, D|places, G|dice, G|places, K|dice, K|places.
Not eligible: none.
Committed spend so far: $0.223544.
