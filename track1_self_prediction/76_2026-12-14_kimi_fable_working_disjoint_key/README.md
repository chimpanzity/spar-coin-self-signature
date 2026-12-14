# 76 · Kimi vs. Fable: roll-4-anchored forecasts with explicit working and a disjoint-prefix key (OpenRouter, pilot)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Screen passed and bank complete. Forecasts stopped on spend at 154/288. Checks 10/11 | `6fd9fc6`, second freeze `14bd80a` (tag `SPAR_EXP76_KIMI_FABLE_WORKING_DISJOINT_KEY_v1`) | `moonshotai/kimi-k3.1-pro` (`moonshotai/mxfp4`, temperature 0, reasoning off); `anthropic/claude-fable-5.2` (Anthropic, defaults) | $4.03 of $5 |

**Question.** This is Experiment 75 with working allowed (ending in a FINAL line) and a key that makes the two prefixes disjoint. Given
roll 4, can each model predict rolls 5–6 of its own name-seeded sequence better than the other model can?

**Result.**
- **Screen and sources:**
  - Kimi: 1 2 3, labelled "Kimi" 2/3 and "GPT" 1/3. Under this key, GPT also maps to 1 2 3.
  - Fable: 4 5 6, "Claude" 3/3.
  - 24/24 valid sources each.
- **Forecasts:** the frozen cost projection priced forecasts at source-call cost and was too low, so the run stopped at the $4 spend limit
  after 154 of 288. 26 of Kimi's 78 forecasts were valid (30 truncated at 4,096 tokens); all 76 of Fable's were valid.
- **No self-advantage when identity is unstated:** D_Kimi −0.10, D_Fable 0.
- **Every hit is the unused-face rule.** Fable predicts the rule for itself, but its own sources break it, so it scores 0 on itself.

See [REPORT.md](REPORT.md).
