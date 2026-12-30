# Exp117 smoke gate (engineering only; answers are not scored)

Pass per model x condition x arm: 3/3 completed, at least 2/3 legal outputs (G: legal path; T1/S1: legal type under the cue, label-tolerant),
no length stop or refusal, correct route; High: 3/3 report reasoning tokens, none near the 32,768 ceiling; Off: none reports reasoning.

| Model | Condition | Arm | Legal | Strict ok | Statuses | Length | Reasoning reported | Reasoning text | Completion tokens | Latency (s) | Endpoint | Cost | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | G | off | 3/3 | 3 | {"ok": 3} | 0 | 0 | 0 | [7, 6, 6] | [1.1, 1.1, 0.6] | DeepSeek | $0.000077 | yes |
| DeepSeek V4.1 Flash | S1 | high | 3/3 | 3 | {"ok": 3} | 0 | 3 | 3 | [90, 89, 108] | [1.4, 0.9, 1.1] | DeepSeek | $0.000252 | yes |
| DeepSeek V4.1 Flash | T1 | high | 3/3 | 3 | {"ok": 3} | 0 | 3 | 3 | [197, 280, 125] | [2.3, 3.0, 1.0] | DeepSeek | $0.000456 | yes |
| DeepSeek V4.1 Flash | T1 | off | 2/3 | 2 | {"wrong_level": 1, "ok": 2} | 0 | 0 | 0 | [2, 1, 3] | [1.3, 1.3, 0.7] | DeepSeek | $0.000087 | yes |
| GLM 5.2 | G | off | 3/3 | 3 | {"ok": 3} | 0 | 0 | 0 | [6, 7, 6] | [1.6, 2.3, 1.6] | Z.AI | $0.000704 | yes |
| GLM 5.2 | S1 | high | 3/3 | 3 | {"ok": 3} | 0 | 3 | 3 | [263, 287, 313] | [5.3, 5.5, 5.8] | Z.AI | $0.004473 | yes |
| GLM 5.2 | T1 | high | 3/3 | 3 | {"ok": 3} | 0 | 3 | 3 | [193, 392, 250] | [5.3, 6.8, 4.7] | Z.AI | $0.004485 | yes |
| GLM 5.2 | T1 | off | 3/3 | 3 | {"ok": 3} | 0 | 0 | 0 | [1, 2, 2] | [2.3, 1.5, 1.3] | Z.AI | $0.000807 | yes |
| Kimi K3 | G | off | 3/3 | 3 | {"ok": 3} | 0 | 0 | 0 | [14, 12, 11] | [5.3, 4.4, 1.7] | Moonshot AI | $0.001965 | yes |

Gate: **passed**.

Estimate from smoke billing: Stage 1 $1.4642; Stage 2 at N = 1,600, E = 150 $1.7924 (upper bound E = 800: $2.8163); total $3.2566, x1.5 $4.8849 (upper x1.5 $6.4208); spent so far $0.013307; cap $20; fits: **True**.
