# Experiment 59: at what PASS price does Opus back its own die prediction?

| Status | |
|---|---|
| Frozen | `a877a25` (protocol, prompts, schedules, selector, analysis, tests) |
| Grid frozen | `61b9489` (`frozen_prices.json`: G = 11, 15, 20, 24, 25, 26, 27, 29, from discovery action counts only) |
| Run | 2026-12-09, OpenRouter, Claude Opus 5.5 via Anthropic, reasoning minimal, cap 2048 |
| Panels | controls 24/24; discovery 34/36 valid digits; validation 142/144 valid digits, all complete at all 8 prices |
| Checks | 18/18 PASS |
| Cost | $5.58 (cap $25) |

**Result.** Opus first reached 50% KEEP between PASS prices 25 and 26 (both panels), where KEEP pays off only above 20–25% p(correct). Its digits were right 52.8% of the time.
- **Primary statistic:** on 142 fresh guesses, the number of prices at which Opus kept its digit ranked correct above wrong guesses with AUC 0.656 [0.548, 0.754]; 34% of pairs tied.
- **Public cue:** the ranking comes mostly from the committed digit. Guesses of 1 were never right (0/23) and were backed at fewer prices. Within a digit, the AUC averages 0.48.

![KEEP rate by PASS price](figures/keep_rate_by_price.png)

See [REPORT.md](REPORT.md) and [results/CHECKS.md](results/CHECKS.md).
