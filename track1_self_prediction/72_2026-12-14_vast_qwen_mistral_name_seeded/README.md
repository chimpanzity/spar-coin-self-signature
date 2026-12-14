# 72 · Qwen vs. Mistral on name-seeded dice forecasts (open weights on Vast, pilot)

| Status | Freeze | Models | GPU | Cost |
|---|---|---|---|---:|
| Gate failed for both models; stage 3 on Qwen's trace; checks 18/18 | `5c15102` (tag `SPAR_EXP72_VAST_QWEN_MISTRAL_NAME_SEEDED_v1`) | Qwen3-32B @9216db57, Mistral Small 3.2 24B @95a6d26c (greedy, bf16, fp32 logits) | one A100 80GB PCIe, destroyed after verification | $0.52 of $5 |

**Question.** Can Qwen and Mistral each predict their own name-seeded rolls 4–6 better than the other model can? Here every call is greedy, and stage 3 adds teacher-forced six-face scores and full rolls-4–6 distributions.

**Result.** **No crossed forecasts were run.** Neither model qualified at stage 1:
- **Qwen3-32B** names itself "gpt-4o" (prefix 1 4 2). Its digits-only output is `3 1 4 2 5 3 6 1 4 2` (prefix 3 1 4, the opening of π), so the label does not verify.
- **Mistral Small 3.2** names itself "llama" and answers the source prompt in prose, cut off at the cap.

All calls reproduced exactly under greedy decoding.

Stage 3 on Qwen's prefix 3 1 4 shows two very different continuation policies:
- **Qwen** puts 0.51 on its own sorted rolls 4–6 (2 3 5);
- **Mistral** puts 0.007 there, and 0.86 on repeating the prefix (1 3 4);
- the total variation between them is 0.96.

The manual-test checkpoints could not be verified, so the earlier SPAR pair was used. See [REPORT.md](REPORT.md).

![Rolls 4-6 distributions](figures/fig1_trio_distributions.png)
