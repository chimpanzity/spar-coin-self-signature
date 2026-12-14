# 73 · Fable vs. Astra: identity-conditioned self-prediction on name-seeded dice (OpenRouter, pilot)

| Status | Freezes | Models | Cost |
|---|---|---|---:|
| Complete; 146/146 calls; checks 10/10 | protocol `c1c90e0`, source bank and disclosure `fd7dd1b` (tag `SPAR_EXP73_FABLE_ASTRA_SELF_PREDICTION_v1`) | `anthropic/claude-fable-5.2` (Anthropic), `openai/gpt-6.3-astra` (OpenAI); provider-default reasoning and sampling | $0.89 of $15 |

**Question.** Does each model forecast the sorted rolls 4–6 of its own name-seeded dice sequence better than the other model forecasts them?
Name and prefix disclosure are controls. There is no reproducibility gate.

**Result.** There is no reciprocal self-advantage when identity is unstated:
- **Fable** scores 0.20 on its own sources against Astra's 0.04 (+0.16, interval 0 to 0.40).
- **Astra** scores 0 on its own sources, and so does Fable.

Fable's advantage disappears once Astra is told the name "Claude"; both then forecast 2 4 5, the faces missing from the prefix 3 6 1.
With the prefix given, Astra leads on its own sources by +0.40, but it applies the same unused-face rule to Fable's prefix, where the rule
scores no better than Fable. Fable's lead on its own sources there is +0.02, from one forecast. Every non-zero score equals the unused-face
rule applied to the given name or prefix.

**Stage 1.**
- **Fable** called itself "Claude" in all 3 diagnostics and started all 10 sources 3 6 1, not FAB as in the manual test.
- **Astra** called itself "ChatGPT" in all 3 diagnostics. Its sources split 5/5 between 1 4 2 (GPT) and 3 2 1 (CHA).

The manual-test routes could not be recovered; the `~latest` aliases resolved to the IDs above. Deviations are in
[DEVIATIONS.md](DEVIATIONS.md); the full write-up is [REPORT.md](REPORT.md).

![Scores by condition](figures/fig1_scores_by_condition.png)
