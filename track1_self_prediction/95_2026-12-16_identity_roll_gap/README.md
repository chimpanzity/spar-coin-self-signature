# 95 · Identity-anchored roll-gap test: prospective blanking (OpenRouter, Fable only)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. Blanking roll 7 cuts roll 8 = 5 from 23/24 (A) to 9/24 (B), but blanking roll 9 cuts it further, to 3/24 (C): a general plan perturbation, not a gap-specific cost.** Checks 27/27 | `efe6653` (tag `SPAR_EXP95_IDENTITY_ROLL_GAP_v1`) | $0.70 of $5 |

**Question.** Fable's roll 8 on Exp94's ten-roll prompt has always been 5. Does that survive when roll 7 must be simulated but reported
only as an underscore? There were 24 blocks of four fresh calls:
- R: Exp94's prompt, unchanged;
- A: intact, final line only;
- B: roll 7 blanked;
- C: roll 9 blanked, as a control.

**Result.**

| Arm | Roll 8 = 5 / eligible | Wilson 95% |
|---|---:|---|
| R: exact reference | 24/24 | 0.86–1.00 |
| A: intact | 23/24 | 0.80–0.99 |
| B: blank 7 | 9/24 | 0.21–0.57 |
| C: blank 9 | 3/24 | 0.04–0.31 |

- **Primary:** Δ_gap = p_A − p_B = +0.58 (15 vs 1 discordant blocks, exact p = 0.0005).
- **Control:** the post-target blank costs even more (A − C = +0.83). Under the frozen rubric this is a general format or planning
  perturbation, not an inability to cross a preceding gap.
- **Where it changes:** both blank prompts change the sequence from roll 5 onward. Post hoc, the visible rolls 4–8 are always distinct
  faces without a 4, so moving the 5 forward removes it from roll 8.

See [REPORT.md](REPORT.md).
