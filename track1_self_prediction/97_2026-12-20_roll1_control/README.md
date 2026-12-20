# 97 · Roll 1 as a positive control for Exp96's KEEP/PASS ladder (OpenRouter, Fable only)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. Roll 1 KEEP at every price in every source (192/192, including PASS cost 11); K1 − K8 = +4.92 [4.79, 5.00], 24/24 sources higher.** Checks 15/15 | `97df0d5` (tag `SPAR_EXP97_ROLL1_CONTROL_v1`) | $1.65 of $10 (raised from $6 mid-run; unused) |

**Question.** At even odds in Exp94, Fable backed a match on roll 1 (fixed by the name rule) in every pair and on roll 8 (freely generated
but always 5) in none. In Exp96's KEEP/PASS ladder it backed roll 8 no more than roll 9. Does the same task register the roll-1
distinction? Exp96's 192 roll-8 requests were replayed with `eighth digit` changed to `first digit`; rolls 8 and 9 are Exp96's archived
choices.

**Result.**

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even p | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| Roll 1 KEEP / 24 (new) | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| Roll 8 KEEP / 24 (archived) | 0 | 0 | 0 | 0 | 2 | 24 | 24 | 24 |
| Roll 9 KEEP / 24 (archived) | 0 | 0 | 0 | 0 | 1 | 23 | 24 | 24 |

- **The task can register near-certainty.** Fable uses the visible name rule when betting, so Exp96's flat roll-8 curve is not a ceiling
  of the task: it backs the habitually reproduced roll 8 like a variable roll.
- **Limit:** each replayed reply shows the name mapping, so this tests use of a visible rule, not identity retrieval or privileged access.

See [REPORT.md](REPORT.md).
