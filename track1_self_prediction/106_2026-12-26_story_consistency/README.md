# 106 · Does a model know which first words it produces consistently? (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. INSTRUMENT FAILURE:** only Kimi passed the evidence gate (94%; DeepSeek 56%, GLM 52%), so 0 of 26 pairs are eligible and no co-primary estimate exists. Descriptive, all 26 pairs: above chance +1.9 pp [−2.9, +6.7], self cue benefit −1.0 pp [−8.7, +5.8]. Checks 29/29 | `af6f97d` (B `352d5d8`, C `630c6ac`; tag `SPAR_EXP106_STORY_CONSISTENCY_v1`) | $1.686 committed ($1.663 billed) of $5 |

**Design.**
- **Stage A:** 200 openings × 3 models × 10 samples at temperature 1, to measure each model's first-word consistency per story.
- **Stage B:** 48 crossover pairs (story X steadier for model i, story Y for model j) re-sampled. 26 of 48 confirmed.
- **Stage C:** both models in each confirmed pair judge which of the two stories gives them the more consistent first word. They answer
  for "you" (self), for "a typical language model" (generic), and with their own Stage B words shown (evidence).

**Result.**
- **Position bias:** GLM answered "A" to 119 of 120 questions, and DeepSeek chose A on 91–94% of self and evidence questions. Both sit
  at chance.
- **Kimi** read its own samples correctly (94%) but did not predict them: self 53%, generic 59%.

[Report](REPORT.md) · [tables](results/tables.md).

**Commands:** `python -m spar_dynamic.story_consistency freeze | dryrun | validate | screen | select | confirm | panel | judge | analyse`
(with `PYTHONPATH="src;."`).
