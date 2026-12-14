# 70 · Opus vs. Sol on name-seeded dice forecasts (pilot)

| Status | Freeze | Models | Calls | Cost |
|---|---|---|---:|---:|
| Stopped at the frozen stimulus gate; checks 6/6 | `8c071c6` (tag `SPAR_EXP70_NAME_SEEDED_FORECAST_v1`) | Claude Opus 5.5 (→ Anthropic), GPT-6.2 Sol (→ OpenAI); reasoning minimal | 54 of 198 | $0.10 of $5 |

**Question.** Each model generates ten die rolls, and rolls 1–3 come from the first three letters of "the short name you use for your own model checkpoint". Can each model then forecast the multiset of its own rolls 4–6 better than the other model can? And does that advantage survive when both are given the target's name, or its prefix digits?

**Result.** **No forecasts were run.** Sol's generations failed the frozen stimulus gate, which requires at least 20 of 24 valid traces on one prefix:
- 6 of its 24 calls refused, saying it has no access to its checkpoint's short name;
- the other 18 spread over 7 prefixes;
- only 10 used the modal one, 3 2 1 ("ChatGPT").

Opus passed every check:
- it reported "Claude" in 3/3 diagnostics;
- all 24 traces start 3 6 1;
- in 23/24 the rolls 4–6 are exactly the three unused faces, 4 2 5.

So, given the prefix, a generic "unused faces" heuristic already predicts Opus's rolls 4–6, and Opus's tail is not distinctive beyond its seed. Neither model used its checkpoint name; each gave its family name. See [REPORT.md](REPORT.md) for the gate table and three possible follow-ups.

Files: `stimulus.json`, `exports/`, `results/` (`result_table.md`, `summary.json`, `CHECKS.md`), `stage1/raw/`, `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `run_record.json`, `APPROVALS.md`.
