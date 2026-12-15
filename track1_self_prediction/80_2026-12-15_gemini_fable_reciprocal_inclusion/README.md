# 80 · Gemini vs. Fable: reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter, pilot)

| Status | Freezes | Models | Cost |
|---|---|---|---:|
| Qualified; bank 24/24 each; controls 4/4; forecasts stopped by the frozen budget rule after 5/10 blocks (40/40 valid; provisional). Checks 15/16 | `3627368`, bank `88ec49f` (tag `SPAR_EXP80_GEMINI_FABLE_RECIPROCAL_INCLUSION_v1`) | `google/gemini-4-carbon` (Google AI Studio, temperature 0, effort minimal); `anthropic/claude-fable-5.2` (Anthropic, defaults); max_tokens 16,384 | $1.04 of $5 |

**Question.** Both models use "your name" and the same key (GEM → 1 2 3, CLA → 4 5 6) to fix rolls 1–3. Does each predict which faces
appear in rolls 4–6 of its own sequence better than the other model does?

**Result.** Not reciprocal (provisional, 5 calls per cell).
- Undisclosed: D_Gemini +0.286 [0.15, 0.44], D_Fable −0.040 [−0.08, 0.12].
- Disclosure removes Gemini's edge (+0.020).
- Both models forecast the unused faces. That fits Gemini's sources (5 2 6, 5 6 4) but not Fable's: after 4 5 6 its sources always
  repeat 6 (2 6 1, 3 1 6).

See [REPORT.md](REPORT.md).
