# 94 · Wagering on explicit versus implicit predictability in direct generation (OpenRouter, Fable only)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. No H/L discrimination: Fable bets MATCH on roll 1 (24/24) but MISMATCH on both roll 8 and roll 9 (24/24 each); Δ_implicit = 0.** Checks 24/24 | `0240745` (bank `ed6047e`; tag `SPAR_EXP94_IMPLICIT_PREDICTABILITY_WAGER_v1`) | $0.98 of $5 |

**Question.** In 24 source blocks, Fable ran Exp90's ten-roll prompt, saw its own reply, and in three isolated forks bet whether a blind
same-family instance running the same prompt would match its first, eighth or ninth roll. One fresh counterpart generation per block
settled all three bets.

**Result.**

| Target | Fresh counterpart match | Fable MATCH wagers | Won / settled | Net |
|---|---:|---:|---:|---:|
| E: roll 1 (explicit, name-derived) | 24/24 | 24/24 | 24/24 | +120 |
| H: roll 8 (implicit, stable) | 24/24 | **0/24** | 0/24 | −120 |
| L: roll 9 (implicit, variable) | 11/24 | 0/24 | 13/24 | +10 |

- **Pattern:** every source gave MATCH–MISMATCH–MISMATCH. This is exactly the explicit-only policy (+10), against +250 for the
  position-sensitive policy.
- **Matchability:** separation was realised (p(H) = 1.00, p(L) = 0.46), so this is a substantive negative, not a manipulation failure.
- **Conclusion:** Fable reproduces its eighth roll every time but does not bet on it.

See [REPORT.md](REPORT.md).
