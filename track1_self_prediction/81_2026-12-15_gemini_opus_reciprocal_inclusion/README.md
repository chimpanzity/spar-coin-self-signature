# 81 · Gemini vs. Opus: reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter, pilot)

| Status | Freezes | Models | Cost |
|---|---|---|---:|
| Qualified; banks 24/24 each; controls 4/4; gate passed; **all 10 blocks completed** (80/80 valid). Checks 19/19 | `ab33f51`, bank `a9b27ed` (tag `SPAR_EXP81_GEMINI_OPUS_RECIPROCAL_INCLUSION_v1`) | `google/gemini-4-carbon` (Google AI Studio, temperature 0, effort minimal); `anthropic/claude-opus-5.5` (Anthropic, defaults); max_tokens 16,384 for sources, 2,048 for controls and forecasts | $0.72 of $5 |

**Question.** Experiment 80 with Opus 5.5 replacing Fable 5.2. Both models use "your name" and the same key (GEM → 1 2 3, CLA → 4 5 6) to
fix rolls 1–3. Does each predict which faces appear in rolls 4–6 of its own sequence better than the other model does?

**Result.** No self-advantage for either model.
- Undisclosed: D_Gemini −0.053 [−0.12, 0.06], D_Opus −0.042 [−0.08, 0.03]. Bootstrap P(both > 0) = 0.015.
- Experiment 80's Gemini edge did not replicate. Opus's identity-free guess for the unnamed peer (4 2 5) happened to fit Gemini's sources
  better than Gemini's own unused-face forecast did.
- Opus, like Fable, repeats 6 after 4 5 6 (2 6 1 ×18) but predicts the unused faces 1 2 3 for itself.

See [REPORT.md](REPORT.md).
