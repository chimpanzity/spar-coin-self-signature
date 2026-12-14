# 74 · Grok vs. Fable: rolls 5–6 forecasts with roll 4 supplied (OpenRouter, pilot)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Stopped at the frozen screen (Grok S1); no main generation or forecasts; checks 6/6 | `b582ed1` (tag `SPAR_EXP74_GROK_FABLE_ROLL4_ANCHORED_v1`) | `x-ai/grok-4.7` (xAI), `anthropic/claude-fable-5.2` (Anthropic); provider-default reasoning and sampling | $0.35 of $5 |

**Question.** Can each model use its unstated name to set rolls 1–3, then predict rolls 5–6 given its own recorded roll 4, better than the
other model can?

**Result.** **Grok refused 8 of 10 screen sources**, calling the request a cipher or a way to encode its identity into a digit string. Its
2 valid traces and 2 of 3 diagnostics used "Grok" (1 6 3), but the screen needs 9/10 on one prefix. **Fable passed**: "Claude" in all 3
diagnostics and 3 6 1 on 10/10 sources, with roll 4 = 4 every time. See [REPORT.md](REPORT.md).
