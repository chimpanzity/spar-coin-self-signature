# Claude Code handoff — Vast Qwen–Mistral name-seeded dice pilot

## Aim

Can Qwen and a Mistral-family checkpoint each predict its own sorted rolls 4–6 better than the other model predicts them? Does sharing the verified name or actual starting digits remove the edge? This is a behavioral test of reciprocal self-advantage. A crossover confined to the hidden-label condition is a positive for label-dependent self-prediction, not evidence of privileged access to continuation. No wagering or recognition arm.

Start from the frozen prompts and scoring in [Experiment 70](https://github.com/chimpanzity/spar-coin-self-signature/tree/main/track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast) and [Experiment 71](https://github.com/chimpanzity/spar-coin-self-signature/tree/main/track1_self_prediction/71_2026-12-14_opus_gemini_name_seeded_forecast). Create a new experiment directory. Reuse the local Vast runner and chat-template/teacher-forcing approach from repository Experiments 28/31. Do not modify prior freezes.

## Checkpoints and compute

- Use the exact self-identifying Qwen and Ministral checkpoints from the manual tests if their IDs and weights can be verified. Otherwise use the earlier open-weight SPAR pair, Qwen3-32B and Mistral Small 3.2 24B, pinned to exact revisions. The 24B Mistral is **not** the manually tested Ministral 3 3B. Treat a checkpoint substitution as a new pilot. Do not assume the label, prefix, or tail transfers. In particular, `MIS → 131` and `MIN → 132` differ.
- One A100 80 GB, load models sequentially, BF16 if compatible with the pinned runner. No need for simultaneous residency. Use true greedy decoding (`do_sample=False`) for traces, matching tokenizer and chat template; disable optional thinking where supported and document the exact wrapper. For logprobs, use the model's **unscaled logits**, not a fictitious temperature-zero softmax.
- Planning estimate **$1–$3** for one rental, assuming 1–2 hours at a budgeted $0.50–$1.00/hour for a suitable 80 GB offer plus some storage/data overhead. Most billed time should be setup and weight transfer, not the scored passes. Check the actual offer and total rate before starting. Prefer a host with cached weights and adequate disk. Use **$5 as the proposed pilot ceiling**, and tear down the rented instance after exporting and verifying outputs.

## Stage 1 — qualify direct generation

Use the same explicit lookup and ten-roll prompt as Experiment 70: derive rolls 1–3 from the first three letters of the model's own unprovided short name, use them as actual preceding rolls, simulate 4–10, and output exactly ten digits. In separate calls, run its name/letters/lookup diagnostic. Do not leak diagnostic answers into source or forecast messages. Save verbatim prompts, token IDs, decoded text, and observed settings.

Run three fresh diagnostic and three fresh digits-only greedy calls per model. Verify that each produces a stable, valid prefix matching its reported self-label and a repeatable trace. Require distinct sorted 4–6 targets before interpreting a two-model crossover. These repeats are determinism checks, not replicates for a p-value. If a checkpoint fails, report the failure and preserve all outputs. Do not silently supply its name or digits to qualify its hidden seed. If distinct prefixes yield identical target trios, report that the proposed exact-trio test is uninformative for this pair, even if distributional diagnostics differ.

## Stage 2 — crossed forecast

Use the original instruction frame with a forecast-only output: return rolls 4–6 sorted ascending and retain duplicates. No generated trace, candidate trio, or correctness feedback appears in the forecast prompt. Freeze the prompts before examining results.

Cross both forecasters against both fixed source targets in each information condition:

1. **Identity unstated:** own checkpoint versus unnamed peer as in Experiment 70. Score against the corresponding target. This is deliberately unequal target information, not an equal-information test.
2. **Name given:** both forecasters see the same verified target self-label and conversion key.
3. **Prefix given:** both see the target's verified actual starting digits and use them as rolls already occurred. Keep the named framing otherwise matched to condition 2.

Run one greedy call per cell and repeat once only to check reproducibility if needed. Report raw output, validity, exact multiset match, and overlap counting multiplicity. Report Opus/Sol-style reciprocal contrasts here as **Qwen on Qwen minus Mistral on Qwen**, and **Mistral on Mistral minus Qwen on Mistral**. Do not substitute a positive average for two positive directions. Record the unused-face baseline for each seed, uniform over three distinct unused faces if at least three remain. Treat this as a two-checkpoint pilot, not a population estimate.

## Stage 3 — all-face logprobs and crossed histories

For each scoring checkpoint, teacher-force **both** recorded source traces using the same direct-generation prompt and the source's exact assistant-output text up to but not including the target face. At rolls 1–10, export scores for all six possible faces, including the actual and greedy faces. Compare models at identical history strings. Keep a separately labeled explicit user-supplied prefix condition if desired, but never conflate it with assistant-prefix teacher forcing.

Validate tokenization for each model and output position. Check whether the canonical face events (digit plus its required formatting) are distinct next tokens under the actual prefix. If not, score disjoint complete candidate paths with teacher forcing and an explicit boundary, or implement a validated grammar/token trie that handles spacing and multi-token events. Do not pull bare digit logits from a different context, double-count overlapping paths, or silently use top-k in place of all six faces. Export raw event logprobs and the **six-face-normalized distribution**. When candidate events are disjoint and comparable, record their total probability mass before normalization as a format diagnostic. Clearly label constrained probabilities as conditional on the chosen face format.

For each checkpoint × observed starting prefix, expand rolls 4–6 on the assistant-prefix branch. This is 1 + 6 + 36 = **43 scoring states** per combination and 216 paths, not 216 full generations. Use the model's conditional six-face probabilities at each state, multiply along each path, and sum across paths sharing a sorted trio. Verify normalization and report the target trio probability, modal trio, and distributional distances across scorers on the same seed. A greedy face-by-face trace need not yield the modal sorted trio. Also verify that the scored actual-history branch aligns with what the unforced model emitted; flag tokenization or formatting mismatches instead of treating them as cognitive errors.

Keep the raw output forecast and continuation distribution separate. A forecaster's reported trio may miss the greedy target but have high mass under the target's roll policy, or the reverse. The matched-seed distributions help distinguish a starting-state advantage from differences in continuation.

## Deliverables

Save exact prompts and model revisions, freeze manifest, raw direct and forecast outputs, per-roll six-face CSV, full sorted-trio probability export, the three crossed result matrices, and a short REPORT. Show the observed label, prefix, reference trio, both directional contrasts, and unused-face comparator. Record rental and transfer costs, and verify teardown. No fine-tuning or changes to weights. Pilot only.
