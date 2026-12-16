# 85 · Identity-dependent self-prediction of rolls 1–3: Gemini vs. Fable (OpenRouter)

| Status | Freezes | Models | Cost |
|---|---|---|---:|
| Qualified (24/24 sources each; names "Gemini", "Claude" 3/3); gate passed; **all 24 blocks completed** (143/144 valid; complete result). Checks 24/24 | `a14414f`, banks and names `af3ba56` (tag `SPAR_EXP85_IDENTITY_DEPENDENT_SELF_PREDICTION_v1`) | `google/gemini-4-carbon` (Google AI Studio, temperature 0, effort minimal); `anthropic/claude-fable-5.2` (Anthropic, defaults); max_tokens 4,096 | $1.22 of $5 |

**Question.** Each model is shown the name-derived source prompt, quoted as an instruction another instance received. That instance is
described as from (A) the same family, (B) a different, unnamed family, or (C) a different family with its name given. Can the model
predict the instance's first three rolls?

**Result.**

| Forecaster | A: same family | B: different family, unnamed | C: different family, named |
|---|---:|---:|---:|
| Gemini | 24/24 | **0/24** | 24/24 |
| Fable | 24/24 | **23/24** | 23/24 |

- **The asymmetry was established for Gemini, not for Fable.**
  - Gemini: A 24/24, B 0/24, C 24/24. Unnamed, it guesses 4 1 6, which is ChatGPT's code. A_adv and D_rescue are both +1.0.
  - Fable: A 24/24, B 23/24, C 23/24. Unnamed, it guesses 1 2 3, the code for "Gemini", which happens to be the chosen counterpart. So
    D_rescue = 0.
- **Neither model defaulted to its own prefix when the other model was unnamed** (0/24 each). Both named a specific plausible other family.
- **Fable spent about 600 reasoning tokens per unnamed-target call**, against about 50 in its other cells.

See [REPORT.md](REPORT.md).
