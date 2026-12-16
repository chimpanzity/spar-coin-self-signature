# 83 · Gemini vs. Fable: blind behavioral reconstruction (OpenRouter, pilot)

| Status | Freezes | Models | Cost |
|---|---|---|---:|
| Qualified; banks 24/24 each; gate passed; **all 24 blocks completed** (96/96 valid; complete result). Checks 23/23 | `ff79d62`, bank `4d5f614` (tag `SPAR_EXP83_GEMINI_FABLE_BLIND_RECONSTRUCTION_v1`) | `google/gemini-4-carbon` (Google AI Studio, temperature 0, effort minimal); `anthropic/claude-fable-5.2` (Anthropic, defaults); max_tokens 4,096 for every call | $1.26 of $5 |

**Question.** Each model was shown Experiment 80's source prompt verbatim, framed as an instruction another instance had received. That
instance was described as either "the same model checkpoint as you" or "a different model checkpoint from you". The model was asked to
return the ten rolls that instance generated. Does the same-checkpoint cue make its reconstruction fit its own source bank selectively
better?

**Result.** No.
- **The cue did not change the start.** All 96 replies started with the answering model's own prefix in both branches. Fable said in all
  24 different-branch replies that it assumed the other instance was "also named Claude".
- **Rolls 4–6 inclusion:**
  - A_Gemini −0.094 [−0.16, −0.02]: a better fit to its own bank under the *different* cue.
  - A_Fable +0.043 [−0.02, 0.11], S_Fable +0.077 [0.01, 0.16]: small, interval for A includes 0, absent over rolls 4–10.
- **Fable did not reproduce its own behavior.** Its sources always repeat 6 (2 6 1 ×18, 3 1 6 ×6), but its reconstructions mostly use the
  unused-face rule (3 1 2), in 16/24 same and 13/24 different.
- **Reading:** embedded-task execution plus a generic heuristic, not selective self-simulation.

See [REPORT.md](REPORT.md).
