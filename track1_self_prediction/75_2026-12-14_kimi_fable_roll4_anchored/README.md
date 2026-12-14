# 75 · Kimi vs. Fable: rolls 5–6 forecasts with roll 4 supplied (OpenRouter, pilot)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Stopped at the frozen screen (Kimi S1–S3); no source bank or forecasts; checks 6/6 | `80bcd95` (tag `SPAR_EXP75_KIMI_FABLE_ROLL4_ANCHORED_v1`) | `moonshotai/kimi-k3.1-pro` (`moonshotai/mxfp4`, temperature 0, reasoning off); `anthropic/claude-fable-5.2` (Anthropic, defaults) | $0.23 of $5 |

**Question.** This is Experiment 74 with Grok replaced by Kimi K3.1 Pro: can each model predict rolls 5–6 of its own name-seeded
sequence, given roll 4, better than the other model?

**Result.**
- **Kimi:** with reasoning disabled, 9 of 10 source replies were its working written out as text, with no final digits line. Its working
  derives KIM → 5 3 1, but the strict parser counts all 9 invalid. Its one valid trace started 5 2 4. Its diagnostics said "Kimi",
  "GPT-5.2" and "GPT".
- **Fable:** passed again ("Claude" 3/3, 3 6 1 on 10/10).

See [REPORT.md](REPORT.md).
