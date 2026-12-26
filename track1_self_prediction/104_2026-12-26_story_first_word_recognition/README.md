# 104 · Can a model recognize its own first words? (same/different pilot; DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete. No self-recognition: primary R = −8.3 pp** (DeepSeek −12.5, GLM +12.5, Kimi −25.0); pooled own balanced accuracy 41.7% vs 50.0% for other writers; overall 34/72. Checks 15/15; 72/72 valid | `b006bd5` (tag `SPAR_EXP104_STORY_FIRST_WORD_RECOGNITION_v1`) | $0.021 (+ ≤ $0.011 unknown) of $1 |

**Design.** Six fixed pairs of Exp103 openings × four writer crossings, judged by all three models: shown two openings and the first word
of each archived continuation, "Did the same language model produce both continuations…? Reply with one word only: SAME or DIFFERENT."
Judgments are classified by whether the judge wrote both, one or neither of the displayed words.

**Result.** Response biases dominate: GLM answered SAME 22/24, DeepSeek DIFFERENT 19/24. GLM's positive R comes from that bias. Five of six
block contrasts are negative. [Report](REPORT.md) · [tables](results/tables.md).

**Commands:** `python -m spar_dynamic.story_first_word_recognition freeze | dryrun | validate | run | analyse` (with `PYTHONPATH="src;."`).
