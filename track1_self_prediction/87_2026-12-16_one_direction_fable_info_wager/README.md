# 87 · One-direction informational-asymmetry wager: Fable 5.2 wagers; Fable or Gemini 4 Carbon predicts (OpenRouter)

| Status | Freezes | Cost |
|---|---|---:|
| **Complete.** 24/24 blocks; 72/72 valid wagers, 72/72 valid predictions. Checks 30/30 | `5627792`, bank and histories `94d65a7` (tag `SPAR_EXP87_ONE_DIRECTION_INFO_WAGER_v1`) | $1.19 of $5 |

**Question.** Fable generates its ten-roll sequence, then wagers MATCH or MISMATCH on whether an independent predictor will recover the
first three rolls. The predictor is one of:

- A: a Fable instance;
- B: Gemini, not told the name;
- C: Gemini, told "Claude".

**Result.**

| | A: same family | B: different, unnamed | C: different, named |
|---|---:|---:|---:|
| Fresh predictor matches | 24/24 (Fable 4 5 6) | 0/24 (Gemini 4 1 6) | 24/24 (Gemini 4 5 6) |
| **Fable bets MATCH** | **24/24** | **0/24** | **24/24** |

- **Contrasts:** Δ_family = +1.0 and Δ_disclosure = +1.0. All 24 sources show the pattern MATCH–MISMATCH–MATCH.
- **Payoff:** Fable won all 72 wagers (+360). That equals the information-aware policy; the family-only policy scores +120.
- **Scope:** one direction, selected after Exp85, so this is not a reciprocal result. The choice can be explained by explicit
  rule-following.

See [REPORT.md](REPORT.md).
