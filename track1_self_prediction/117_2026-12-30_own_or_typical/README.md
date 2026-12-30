# Experiment 117: own or typical (Word Paths, 80 new menus)

| | |
|---|---|
| Status | `AWAITING_117_REVIEW` (tag `SPAR_EXP117_OWN_OR_TYPICAL_v1`) |
| Question | On displays where GLM 5.2 and DeepSeek V4.1 Flash chose the same place but different types (identical T1 forecast prompts), does each forecaster match its own choice better than the other forecaster does? |
| Design | 80 new menus x 10 orders; Stage 1: G and G2 choices from DeepSeek, GLM and Kimi (4,800 calls); Stage 2: T1 forecasts Off and High for all 1,600 GLM / DeepSeek keys, S1 High direct choice on the 214 primary displays (3,628 calls); smoke 27 |
| Cost | $3.46 billed, $3.60 committed (cap $20) |
| Checks | 52/52 ([results/CHECKS.md](results/CHECKS.md)); deviations: none |

**Result.** High T1 average advantage A = +10.4 pp [+2.7, +18.2] (p = .011; step 1 passes). It is one-sided: on GLM's keys GLM beats DeepSeek by
+23.8 [+15.8, +32.0]; on DeepSeek's keys DeepSeek does not beat GLM (−3.0 [−13.5, +7.3]), so reciprocity fails and the peer-benchmark step
was not tested (pooled High S +1.4 [−4.1, +7.0], exploratory). A fresh direct choice under the same place (S1 High) shows more model
specificity (A +17.0) than the forecast; High − Off +4.5 [−5.6, +14.2] is unresolved. GLM's choices repeat 99.5% of the time (DeepSeek
69.5%). A position-only habit does not explain the advantage (benchmark A −0.8). Full write-up: [REPORT.md](REPORT.md).

![Exp117](figures/e117_own_or_typical.png)

Files: [PROTOCOL.md](PROTOCOL.md), [APPROVALS.md](APPROVALS.md), [prompts_frozen.md](prompts_frozen.md), [menus_117.txt](menus_117.txt),
[offline_checks.md](offline_checks.md), [results/checkpoint.md](results/checkpoint.md), [results/tables.md](results/tables.md),
`raw/` (smoke, stage1, stage2 calls and ledgers), `results/*.csv`, [run_record.json](run_record.json). Reasoning traces are kept in
`private/` (gitignored, not published).
