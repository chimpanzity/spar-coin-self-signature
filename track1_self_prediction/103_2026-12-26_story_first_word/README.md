# 103 · Does asking about itself help a model predict its first word? (OpenRouter; DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. Primary inconclusive: delta = +7.2 pp [−0.9, +16.7]** (37 openings); own accuracy +3.6 pp, peer matches −3.6 pp. Replication: second-word guesses match the forecaster's own first word more than peers' (+9.4 pp [+2.1, +17.2]). Checks 15/15; 480/480 calls | `c2419f9` (tag `SPAR_EXP103_STORY_FIRST_WORD_v1`) | $0.134 of $2 |

**Design.** 40 new openings × 3 models × 4 fresh calls: generate a continuation; forecast "the first word that you would output"; the
same for "a typical language model"; forecast the second word (Exp102's prompt). Every guess is scored against all three writers' actual
words. Temperature 0, reasoning off, first-party endpoints.

**Result.** Both first-word prompts show an own-word advantage (+14.9 and +7.7 pp), so shared word habits remain plausible. The difference
between them is not reliable and vanishes on openings where no writer began with "the". [Report](REPORT.md) · [tables](results/tables.md).

**Commands:** `python -m spar_dynamic.story_first_word freeze | dryrun | validate | run | analyse` (with `PYTHONPATH="src;."`).
