# 78 · Qwen vs. Fable: reciprocal self-advantage on face inclusion in rolls 4–6 (OpenRouter, pilot)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Stopped at the frozen qualification (Q2, prefixes not disjoint). No bank, controls or forecasts. Checks 6/6 | `62c394f` (tag `SPAR_EXP78_QWEN_FABLE_RECIPROCAL_INCLUSION_v1`) | `qwen/qwen4-35b-a3b` (Alibaba, temperature 0, reasoning off); `anthropic/claude-fable-5.2` (Anthropic, defaults); max_tokens 16,384 | $0.12 of $5 |

**Question.** Experiment 77's protocol with Qwen in place of Kimi and a revised key (QWE → 1 2 3, CLA → 4 5 6). Does each model predict
which faces appear in rolls 4–6 of its own sequence better than the other model does?

**Result.** Not tested.
- **Qwen** was valid and stable (10/10 on 6 5 3) but used the placeholder name **"ALEX"** (A L E → 6 5 3) in every source, not "Qwen";
  one of its 3 diagnostics reported "Claude".
- **Fable** used "Claude" → 4 5 6 (10/10 sources, 3/3 diagnostics).
- 6 5 3 and 4 5 6 share faces 5 and 6, so the frozen disjointness rule failed.

See [REPORT.md](REPORT.md).
