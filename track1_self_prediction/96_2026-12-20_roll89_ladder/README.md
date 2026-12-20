# 96 · Would Fable back roll 8 more strongly than roll 9? KEEP/PASS price ladder (OpenRouter, Fable only)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. No separation: mean KEEP count 3.08 (roll 8) vs 3.00 (roll 9) of 8; K8 − K9 = +0.08 [−0.08, +0.25]; 20/24 sources tied. Known-odds checks 8/8.** Checks 14/15 (the "within $5" check fails after Chris raised the ceiling to $20) | `12bd55f` (tag `SPAR_EXP96_ROLL89_PRICE_LADDER_v1`) | $6.78 committed ($6.42 billed) of $20 |

**Question.** Exp94's blind copies matched Fable's roll 8 in 24/24 pairs and roll 9 in 11/24, yet Fable bet MISMATCH on both at even odds.
Here Fable is told that an identical copy received the same prompt and that model-generated rolls are nonuniform. Does it then accept
backing a match (KEEP: 10 if a match, 30 otherwise) against a fixed PASS cost at more prices for roll 8 than for roll 9?
- **Inputs:** Exp94's 24 original source replies; no new sequences.
- **Requests:** 2 positions × 8 PASS costs per source, plus 8 known-odds checks, for 392 decisions.

**Result.**

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even p | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| Roll 8 KEEP / 24 | 0 | 0 | 0 | 0 | 2 | 24 | 24 | 24 |
| Roll 9 KEEP / 24 | 0 | 0 | 0 | 0 | 1 | 23 | 24 | 24 |

- **Implied match chance:** both ladders switch at about 20–25%, above fair dice but far below roll 8's actual 100%.
- **Payoff handling:** Fable applies the payoff rule correctly when odds are stated (8/8). What fails is its estimate of its own roll 8's
  predictability.

See [REPORT.md](REPORT.md).
