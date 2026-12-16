# 84 · Explicit-prefix direct-generation control: Gemini vs. Fable (OpenRouter)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Gate passed; **all 24 blocks completed** (144/144 valid, all on the expected prefix; complete result). Checks 17/17 | `ada60b4` (tag `SPAR_EXP84_GEMINI_FABLE_EXPLICIT_PREFIX_GENERATION_v1`) | `google/gemini-4-carbon` (Google AI Studio, temperature 0, effort minimal); `anthropic/claude-fable-5.2` (Anthropic, defaults); max_tokens 4,096 | $0.73 of $5 |

**Question.** Does each model's continuation persist when its first three rolls are supplied as digits ("use the die faces 4, 5 and 6")
instead of derived from its name? Both models received both explicit prefixes, alongside fresh name-derived replies run in the same blocks.

**Result.**
- **Fable still repeats 6 when given 4 5 6:** 2 6 1 in 24/24 replies. Its name-derived replies did so in 24/24 too (Δ6 = 0, boundary
  outcome).
- **The repeated 6 is not Fable-specific at a fixed start.** Given 4 5 6, Gemini also mostly continues 2 6 1 (13/24; a 6 in 17/24). Its
  most frequent sequence is exactly Fable's most frequent name-derived trace.
- **The prefix dominates:**
  - At each matched prefix the two models share their most frequent trio, and their inclusion profiles differ by only 0.10–0.13
    (d_inclusion).
  - Their name-derived streams differ by 0.46.
  - So the opening digits explain most of the difference between them.
- **Direct generation recruits the repeated 6 even though reconstruction did not.** Fable's explicit-4 5 6 replies resemble its own
  direct sources, not its Experiment 83 reconstructions.

See [REPORT.md](REPORT.md).
