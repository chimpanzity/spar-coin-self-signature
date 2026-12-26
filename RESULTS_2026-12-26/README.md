# Results, 2026-12-26

**Track 1, experiment 102 (SPAR Story Experiment 1, lightweight pilot): can a model predict the second and third words of its own story
continuation?**

- **Design:** 20 openings × DeepSeek V4.1 Flash 1214, GLM 5.2 and Kimi K3 × 3 fresh calls (generate; forecast word 2; forecast word 3),
  temperature 0, reasoning off.
- **Result: near zero for every model.** Word 2 / word 3 hits: DeepSeek 1/20 and 1/20, GLM 1/20 and 2/20, Kimi 0/19 and 0/19 (Kimi gave
  9 invalid, explanatory forecasts). The informal DeepSeek observation was not reproduced. Many misses were the reply's actual first
  word (exploratory).
- **Cost:** $0.073 of a $2 cap. [Report](exp102/REPORT.md).
