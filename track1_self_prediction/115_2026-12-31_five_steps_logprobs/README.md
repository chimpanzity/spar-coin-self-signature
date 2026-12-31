# Experiment 115: Five Steps logprob profiles (feasibility pilot)

| | |
|---|---|
| Status | `AWAITING_115_PILOT_REVIEW` (tag `SPAR_EXP115_FIVE_STEPS_LOGPROBS_PILOT_v1`); pilot only, no main calls |
| Question | Can the probability of every legal option (six faces or six places) be read from OpenRouter logprobs at each Five Steps position, with reasoning off and high, on the Exp111/114 routes? |
| Design | 54 frozen rows, sent serially: DeepSeek V4.1 Flash on `deepseek` (DO, F_hidden, F_shown, F_written, free DO; Off and High; temperature 1; temperature 0 with and without logprobs; 2 endpoint pairs per task), plus one compatibility probe each on GLM `z-ai/fp8` and Kimi `moonshotai` |
| Cost | $0.0059 billed (cap $5), no retries |
| Checks | 51/51 offline ([offline_checks.md](offline_checks.md)), 53 tests; deviations: [DEVIATIONS.md](DEVIATIONS.md) |

**Result.**
- **DeepSeek:** its original route returns logprobs on the final content in both efforts, and reasoning still runs.
- **Dice:** all six faces are measured at every position (58/58).
- **Places:** all six are measured in the middle of a list. At the first word of a reply (the Hidden/Shown answer) they are not:
  "harbor" and "bakery" start as sub-word tokens there, so 0 of 13 first-word positions have all six.
- **GLM and Kimi:** the original routes reject logprobs (HTTP 404, no charge).
- **Temperature 0:** the logprobs are degenerate with reasoning off.

Full write-up and open decisions: [PILOT_REPORT.md](PILOT_REPORT.md).

**Files:**
- **Protocol and design:** [PROTOCOL.md](PROTOCOL.md), [APPROVALS.md](APPROVALS.md), [prompts_frozen.md](prompts_frozen.md),
  [design_pilot.csv](design_pilot.csv), [manifest_pilot.json](manifest_pilot.json).
- **Results:** [results/pilot_tables.md](results/pilot_tables.md), [results/pilot_items_long.csv](results/pilot_items_long.csv),
  [results/main_estimate.json](results/main_estimate.json).
- **Raw records:** [raw/pilot/](raw/pilot/).
- **Private:** reasoning text is kept in `private/` (gitignored, not published).
