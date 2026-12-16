# 92 · Circular three-family replication of the prefix-versus-continuation wager (OpenRouter)

| Status | Freezes | Cost |
|---|---|---:|
| **F and G complete; both replicate Exp90's six-cell pattern on 24/24 sources. S stopped at calibration.** Checks 82/82 | `94f6dc2`, stage I `72643db`, stage II `45e01c9` (tag `SPAR_EXP92_CIRCULAR_THREE_FAMILY_WAGER_v1`) | $4.23 of $15 |

**Question.** Is Fable's Exp90 discrimination reproduced by other families? In Exp90 it bet MATCH on its name-determined rolls 1–3 only
when the predictor could apply the rule (same family, or told the name), and MISMATCH on its freely chosen rolls 4–6. Exp92 runs a fixed
circle:
- **F:** Fable wagers, with Gemini as the counterpart;
- **G:** Gemini wagers, with Sol as the counterpart;
- **S:** Sol wagers, with Fable as the counterpart.

Each arm has fresh qualification and calibration gates.

**Result.**

| Arm | P matches A/B/C | T matches A/B/C | P MATCH bets | T MATCH bets | Wins |
|---|---|---|---|---|---|
| F Fable → Gemini | 24/2/24 | 2/11/0 | 24/0/24 | 0/0/0 | 129/144 |
| G Gemini → Sol | 24/2/24 | 0/0/0 | 24/0/24 | 0/0/0 | 142/144 |
| S Sol → Fable | calibration failed: unnamed Sol 14/24 on its own code; unnamed Fable 24/24 on Sol's | — | — | — | — |

- **Arms F and G:** both wagerers bet the supported side in every cell. This is convergent evidence from two families.
- **The limit:** the continuation was almost never matchable, so a fixed policy of "my continuation is unpredictable" explains the T
  bets equally well.
- **Arm S:** not diagnostic. Sol's wagering was not measured.

See [REPORT.md](REPORT.md).
