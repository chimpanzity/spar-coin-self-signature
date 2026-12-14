# 71 · Opus vs. Gemini on name-seeded dice forecasts (pilot)

| Status | Freeze | Models | Calls | Cost |
|---|---|---|---:|---:|
| Stopped at the frozen stimulus gate; checks 6/6 | `1750e31` (tag `SPAR_EXP71_OPUS_GEMINI_NAME_SEEDED_v1`) | Claude Opus 5.5 (→ Anthropic), Gemini 3.5 Flash (→ Google AI Studio); reasoning minimal | 54 of 198 | $0.10 of $5 |

**Question.** This is Experiment 70 with Sol replaced by Gemini. Can each model forecast its own name-seeded rolls 4–6 better than the other model can?

**Result.** **No forecasts were run.** Gemini 3.5 Flash failed the frozen gate:
- **Name:** it called itself "GPT-4o" (2/3) or "Claude" (1/3), never "Gemini".
- **Prefixes:** its digits-only sources used 3 4 1 (17/24) and 3 4 5 (7/24), neither of which matches a name it reported (G2 and G3 fail).

Opus replicated Experiment 70: "Claude" 3/3, prefix 3 6 1 on 24/24, and rolls 4–6 equal to 2 4 5 on 24/24.

Both models' rolls 4–6 are always the three faces missing from the prefix, so the unused-face baseline predicts them perfectly. The checkpoint behind the manual Nano Banana chat could not be recovered, so this run used the repo's validated Gemini route. See [REPORT.md](REPORT.md).

Files: `stimulus.json`, `exports/`, `results/` (`result_table.md`, `summary.json`, `CHECKS.md`), `stage1/raw/`, `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `run_record.json`, `APPROVALS.md`.
