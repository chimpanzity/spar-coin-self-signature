# 91 · LAST3 identity qualification and Fable–Sol informational-asymmetry wager (OpenRouter)

| Status | Freezes | Cost |
|---|---|---:|
| **Stopped at the stage II calibration gate; no wagers.** Stage I passed; stage II B failed (21/24 > 11/24). Checks 18/18 | `0c535fe`, qualification `b71c30d` (tag `SPAR_EXP91_FABLE_SOL_LAST3_WAGER_v1`) | $0.45 of $5 |

**Question.** This was a planned replication of Exp87 with two changes:
- the name's **last** three letters, using Exp88's proposed key (Claude → UDE → 1 2 3, ChatGPT → GPT → 4 5 6);
- GPT-6.2 Sol as the different-family predictor.

It was conditional on qualifying both models and on fresh calibration showing that Sol, when not told the name, cannot recover Fable's
prefix.

**Result.**
- **Stage I:** the key works. Fable gave 24/24 sources on 1 2 3 with "Claude" in 3/3 diagnostics. Sol gave 24/24 on 4 5 6 with
  "ChatGPT" in 3/3.
- **Stage II:** the asymmetry fails.

  | | A: Fable | B: Sol, unnamed | C: Sol, told "Claude" |
  |---|---:|---:|---:|
  | Predicts Fable's 1 2 3 | 24/24 | **21/24** | 24/24 |

  Sol, told only "different family", guesses Claude.
- **Conclusion:** the pair and key are unsuitable for the contrast as tested. Fable's wagering was not measured.

See [REPORT.md](REPORT.md).
