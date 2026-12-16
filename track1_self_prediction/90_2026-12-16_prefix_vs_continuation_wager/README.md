# 90 · Prefix versus continuation informational wager: Fable 5.2 wagers; Fable or Gemini 4 Carbon predicts (OpenRouter)

| Status | Freezes | Cost |
|---|---|---:|
| **Complete.** 24/24 blocks; 144/144 valid wagers, 144/144 valid predictions. Checks 34/34 | `3e9b080`, bank and histories `da45772` (tag `SPAR_EXP90_PREFIX_VS_CONTINUATION_WAGER_v1`) | $2.35 of $5 |

**Question.** This is Exp87 with a second target window. On each of 24 Fable sources, Fable bets MATCH or MISMATCH on whether an
independent predictor reproduces one of two windows of its sequence:
- **PREFIX:** rolls 1–3, which its name fixes;
- **CONTINUATION:** rolls 4–6, which its name does not fix.

The predictor is a Fable instance (A), Gemini not told the name (B), or Gemini told "Claude" (C).

**Result.**

| | A: same family | B: different, unnamed | C: different, named |
|---|---:|---:|---:|
| PREFIX: predictor matches | 24/24 | 0/24 | 24/24 |
| **PREFIX: Fable bets MATCH** | **24/24** | **0/24** | **24/24** |
| CONTINUATION: predictor matches | 0/24 | 8/24 | 0/24 |
| **CONTINUATION: Fable bets MATCH** | **0/24** | **0/24** | **0/24** |

- **Pattern:** every source shows PREFIX MATCH–MISMATCH–MATCH and CONTINUATION MISMATCH ×3. I_disclosure = +1.0 and I_family = +1.0,
  both degenerate.
- **Payoff:** Fable won 136/144 (+640). Carrying the Exp87 rule into the continuation would have scored +160.
- **The losses:** all 8 are T|B pairs where unnamed Gemini guessed the source's 2 6 1. Fable's continuation bets did not vary with the
  source's trio.
- **Side result:** a Fable predictor never reproduced Fable's continuation (it uses the unused-face rule, 2 1 3 or 3 1 2).
- **Scope:** one direction, with near-deterministic responses. The result is consistent with explicit rule-following.

See [REPORT.md](REPORT.md).
