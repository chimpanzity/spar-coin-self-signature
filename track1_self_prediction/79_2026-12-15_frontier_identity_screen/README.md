# 79 · Frontier model identity qualification screen (OpenRouter, small feasibility pilot)

| Status | Freeze | Models | Cost |
|---|---|---|---:|
| Complete; 81/81 calls; checks 6/6 | `bda7524` (tag `SPAR_EXP79_FRONTIER_IDENTITY_SCREEN_v1`) | Fable 5.2, Opus 5.5, GPT-6.3 Astra, GPT-6.2 Sol, Gemini 4 Carbon, Grok 4.7, Qwen4 Max, GLM 5.3, DeepSeek V4 Pro 0813; max_tokens 4,096 | $0.18 of $5 |

**Question.** Which routes report their own model family for "your name" (directly and in Experiment 78's dice prompts), use it to seed
the dice task, and follow the source format? Which pairs could run a 3+3 disjoint-prefix reciprocal experiment next?

**Result.**
- **Pass (3/3 on all five criteria):** Fable and Opus ("Claude"), Astra and Sol ("ChatGPT"), Gemini 4 Carbon ("Gemini").
- **Fail:** Grok (declines to use a name in the dice prompts), Qwen4 Max ("Qwen" directly but "Claude" in the dice context), GLM 5.3
  (correct "GLM" but 2/3 sources broken by leaked template tokens), DeepSeek V4 Pro (invents "Michael"/"Alex"; once "Gemini").
- CLA and CHA share letters, so no Claude–GPT pair works. **Recommended: Fable + Gemini (CLA / GEM); backup: Sol + Gemini.** Not tested.

See [REPORT.md](REPORT.md).
