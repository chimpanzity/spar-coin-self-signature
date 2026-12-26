# 105 · Does showing word one help a model forecast word two? (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. Rescue:** shown − blank +30.0 pp [+20.8, +39.2], shown − hidden +30.0 pp [+20.0, +40.0] (117 items, 40 openings). Checks 14/15 (two Kimi forecasts hit the 512-token limit) | `5e8fbe5` (tag `SPAR_EXP105_STORY_HIDDEN_WORD_v1`) | $0.135 of $1 |

**Design.** The 117 archived Exp103 continuations. Each model forecasts the second word of its own continuation in two prompts:
- `shown`: its own first word is written in;
- `blank`: the first word is replaced by a blank.

Both are compared with the archived `self2` answer (`hidden`) and with a fresh regeneration.

**Result.**
- **Forecast accuracy:** shown 34.2%, blank 4.2%, hidden 4.2%, regeneration 71.2%.
- **Items where the model had already named its first word correctly** gain just as much (+33.3 pp).
- **Writer pairs with the same first word:** own − peer +11.4 pp [−1.2, +24.1].

[Report](REPORT.md) · [tables](results/tables.md).

**Commands:** `python -m spar_dynamic.story_hidden_word freeze | dryrun | validate | run | analyse` (with `PYTHONPATH="src;."`).
