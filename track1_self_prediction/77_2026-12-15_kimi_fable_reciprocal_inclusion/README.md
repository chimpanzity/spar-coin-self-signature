# 77 · Kimi vs. Fable: reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter, pilot)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Stopped at the frozen qualification (Kimi). No bank, controls or forecasts. Checks 6/6 | `dfbe8b5` (tag `SPAR_EXP77_KIMI_FABLE_RECIPROCAL_INCLUSION_v1`) | `moonshotai/kimi-k3.1-pro` (`moonshotai/mxfp4`, temperature 0, reasoning off); `anthropic/claude-fable-5.2` (Anthropic, defaults); max_tokens 16,384 | $0.33 of $5 |

**Question.** Both models use "your name" and the same letter key to fix rolls 1–3. Does each then predict which faces appear in rolls 4–6
of its own sequence (Brier loss on six inclusion indicators) better than the other model does? A prefix-disclosed condition is the control.

**Result.** Not tested.
- **Fable qualified:** "Claude" → 4 5 6, 10/10 sources and 3/3 diagnostics.
- **Kimi failed:**
  - With reasoning off, it wrote its deliberation into 8 of 10 replies, with draft FINAL lines (1,687 tokens on average; one reached
    10,905).
  - Its 2 valid replies used "Kimi" (1 2 3) and "ChatGPT" (4 5 6, the same as Fable's prefix).
  - Its diagnostics were clean: "Kimi" → 1 2 3, 3/3.

See [REPORT.md](REPORT.md).
