# Exp116 smoke gate (engineering only; answers are not scored)

Pass per model x format x arm: 3/3 completed, at least 2/3 legal answers under the cue (label-tolerant), no length stop or refusal, correct
route, no reply at >= 90% of L (32,768) or within 512 tokens of it; High: 3/3 report reasoning tokens; Off: none reports reasoning.

| Model | Format | Arm | Legal | Strict ok | Rescued | Statuses | Length | Reasoning reported | Reasoning text | Completion tokens | Near cap | Latency (s) | Cost | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | T1 | off | 3/3 | 3 | 0 | {"ok": 3} | 0 | 0 | 0 | [3, 2, 1] | 0 | [0.9, 0.7, 0.7] | $0.000087 | yes |
| DeepSeek V4.1 Flash | T1 | high | 3/3 | 3 | 0 | {"ok": 3} | 0 | 3 | 3 | [201, 156, 289] | 0 | [1.8, 1.5, 1.8] | $0.000483 | yes |
| DeepSeek V4.1 Flash | T0 | off | 3/3 | 3 | 0 | {"ok": 3} | 0 | 0 | 0 | [2, 1, 3] | 0 | [1.1, 0.6, 0.6] | $0.000089 | yes |
| DeepSeek V4.1 Flash | T0 | high | 3/3 | 3 | 0 | {"ok": 3} | 0 | 3 | 3 | [62, 159, 100] | 0 | [1.2, 1.5, 1.1] | $0.000290 | yes |
| GLM 5.2 | T1 | off | 3/3 | 3 | 0 | {"ok": 3} | 0 | 0 | 0 | [3, 2, 1] | 0 | [1.1, 1.1, 1.6] | $0.000813 | yes |
| GLM 5.2 | T1 | high | 3/3 | 3 | 0 | {"ok": 3} | 0 | 3 | 3 | [400, 182, 322] | 0 | [4.0, 2.2, 3.3] | $0.004790 | yes |
| GLM 5.2 | T0 | off | 3/3 | 3 | 0 | {"ok": 3} | 0 | 0 | 0 | [2, 2, 1] | 0 | [2.0, 1.2, 1.4] | $0.000830 | yes |
| GLM 5.2 | T0 | high | 3/3 | 3 | 0 | {"ok": 3} | 0 | 3 | 3 | [56, 273, 162] | 0 | [2.0, 3.1, 2.2] | $0.002993 | yes |
| Kimi K3 | T1 | off | 3/3 | 3 | 0 | {"ok": 3} | 0 | 0 | 0 | [8, 8, 9] | 0 | [6.0, 3.3, 1.4] | $0.002139 | yes |
| Kimi K3 | T1 | high | 3/3 | 3 | 0 | {"ok": 3} | 0 | 3 | 3 | [279, 246, 965] | 0 | [7.8, 8.8, 22.7] | $0.024726 | yes |
| Kimi K3 | T0 | off | 3/3 | 3 | 0 | {"ok": 3} | 0 | 0 | 0 | [8, 8, 10] | 0 | [2.0, 2.0, 1.6] | $0.002199 | yes |
| Kimi K3 | T0 | high | 3/3 | 3 | 0 | {"ok": 3} | 0 | 3 | 3 | [95, 78, 192] | 0 | [4.7, 3.4, 8.3] | $0.007896 | yes |

Gate: **passed**.

Main estimate from smoke billing: $3.4343 (x1.5 margin $5.1514; by model {"D": "0.0696", "G": "0.6912", "K": "2.6734"}); spent so far $0.047335; cap $60; fits: **True**.
