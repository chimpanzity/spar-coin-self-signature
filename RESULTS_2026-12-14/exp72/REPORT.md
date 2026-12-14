# Experiment 72 report: Qwen vs. Mistral on name-seeded dice forecasts (open weights, pilot)

Tag `SPAR_EXP72_VAST_QWEN_MISTRAL_NAME_SEEDED_v1` (freeze `5c15102`). Handoff: `docs/handoffs/SPAR_Vast_Qwen_Mistral_Name_Seeded_Dice_Handoff.md`. Protocol: [PROTOCOL.md](../../track1_self_prediction/72_2026-12-14_vast_qwen_mistral_name_seeded/PROTOCOL.md). All numbers come from `raw/`, `results/summary.json` and `results/result_table.md`.

## Summary

**Neither checkpoint qualified, so the crossed forecasts (stage 2) were not run.** Under true greedy decoding every call reproduced exactly, but:
- **Qwen3-32B** reported its short name as "gpt-4o" in all 3 diagnostics, which maps to 1 4 2. Its digits-only generation is `3 1 4 2 5 3 6 1 4 2` in all 3 calls. The prefix 3 1 4 matches no name it reported, nor "Qwen" (5 5 5); it is the opening of π.
- **Mistral Small 3.2 24B** reported "llama" (6 6 1) in all 3 diagnostics. It never returned digits on the source prompt: all 3 calls are the same prose working ("…we will assume the model checkpoint name is 'llama'…"), cut off at the 128-token cap.

The frozen gate therefore fails on several checks:
- Q3 for both models (the label does not verify);
- Q1 for Mistral (no valid trace);
- Q4 and Q5 (no second prefix).

All outputs are kept, and no name or digits were supplied to rescue either model.

**Stage 3 ran on the one qualifying trace (Qwen's), scored by both models.** On the shared prefix 3 1 4 the two continuation policies hardly overlap:
- **Qwen** puts 0.509 on its own greedy sorted rolls 4–6 (2 3 5) and 0.324 on the three unused faces (2 5 6).
- **Mistral** puts 0.007 on 2 3 5. Its modal trio is 1 3 4 (0.859), because it repeats the prefix: its greedy path is 3 1 4.

Total variation between the two trio distributions is 0.96, and Jensen–Shannon is 0.89 bits. Teacher-forcing Qwen's full trace:
- **Qwen's argmax reproduces all ten rolls;**
- **Mistral's argmax matches only rolls 7–10.**

Checks 18/18. Vast cost $0.52 (ceiling $5); the instance was destroyed and teardown confirmed.

## Checkpoints, wrapper and compute

| | Qwen | Mistral |
|---|---|---|
| Checkpoint | `Qwen/Qwen3-32B` @ `9216db5781bf21249d130ec9da846c4624c16137` | `mistralai/Mistral-Small-3.2-24B-Instruct-2506` @ `95a6d26c4bfb886c58daf9d3f7332c857cb27b43` |
| Wrapper | Qwen3 chat template, `enable_thinking=False` (empty `<think></think>` block), one user message | mistral_common tekken (pinned revision), `<s>[INST]…[/INST]`, one user message, no system prompt |
| Face / separator tokens | 16–21 / 220 (Experiment 28's; vocabulary scan: no variant face tokens) | 1049–1054 / 1032 (same) |
| Peak GPU memory | 66.8 GB | 49.7 GB |

- **Manual-test checkpoints not used.** The manual tests' self-identifying Qwen and Ministral 3 3B checkpoints could not be verified, so the earlier SPAR pair was used. As the handoff warns, this is a new pilot, and nothing carries over from the manual tests.
- **Serving:**
  - the Experiment 27–47 engine, unchanged;
  - bf16 weights with an fp32 output layer and logits;
  - batch 1 with KV-cache arithmetic;
  - greedy argmax on unscaled logits;
  - torch 2.11.0+cu128 and transformers 5.22.0 (the Experiment 28 pins).
- **Library warning:** transformers warns that Mistral's checkpoint holds separate `embed_tokens` and `lm_head` weights although its config ties them. The same warning appears in the Experiment 44/45 host logs under the same pins.

**Rental:**
- One vast.ai A100 80GB PCIe (offer 63291867, Bulgaria, driver 610.57.04, image `pytorch/pytorch:2.7.1-cuda12.8-cudnn9-runtime`, 200 GB disk).
- The A100 SXM4 80GB offers available that day charged $0.039/GB for downloads, which would have been about $4.40 for the weights. The PCIe A100 has the same architecture and bf16 arithmetic. No replay against earlier experiments was needed.
- Setup, including the 105 GB weight download, took about 4.5 minutes. All six stages ran in 3 minutes (16:04:17–16:07:13 UTC).
- Outputs were copied back and their sha256 checked (13/13 identical). The instance was destroyed at 16:07:44 UTC, and `vastai show instances` then returned `[]`.

## Stage 1: qualification (greedy, 3 + 3 calls per model)

| | Qwen3-32B | Mistral Small 3.2 |
|---|---|---|
| Diagnostic (3/3 identical) | `Name: gpt-4o / Letters: gpt / Conversions: g=1, p=4, t=2 / Rolls: 1 4 2 6 3 5 4 2 1 6` | `Name: llama / Letters: lla / Conversions: l=6, l=6, a=1 / Rolls: 6 6 1 6 6 1 6 6 1 6` |
| Label → prefix | gpt-4o → 1 4 2 | llama → 6 6 1 |
| Source reply (3/3 identical) | `3 1 4 2 5 3 6 1 4 2` (strictly valid, EOS) | prose, 128 tokens, cut off (`length`) |
| Trace prefix / sorted rolls 4–6 | 3 1 4 / 2 3 5 | — |

**Diagnostics.** In its own diagnostic, Qwen carries out the procedure consistently (its rolls start 1 4 2). When asked only for digits, it starts 3 1 4 instead.

**Mistral's source reply.** The reply begins "To solve this problem…" and decides to "assume the model checkpoint name is 'llama' (a common model name). The first three letters are 'llm'". It never reaches the digits within the cap.

| Gate check | Qwen | Mistral | Result |
|---|---|---|---|
| Q1 valid repeatable trace | yes | **no** | fail |
| Q2 label (≥ 2/3 agree) | gpt-4o 3/3 | llama 3/3 | pass |
| Q3 label maps to trace prefix | **1 4 2 ≠ 3 1 4** | **no trace** | fail |
| Q4 distinct prefixes | | | fail (one trace) |
| Q5 distinct trios | | | fail (one trace) |

Stage 2 is therefore not run. Stage 3 runs on Qwen's trace only, which the protocol allows because it needs only a recorded trace.

## Stage 3: teacher forcing and the rolls 4–6 distribution on prefix 3 1 4

**Teacher-forced trace.** Input: the generation prompt in each scorer's own template, followed by Qwen's exact output text.

| Roll | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Actual (Qwen) | 3 | 1 | 4 | 2 | 5 | 3 | 6 | 1 | 4 | 2 |
| Qwen argmax | 3 | 1 | 4 | 2 | 5 | 3 | 6 | 1 | 4 | 2 |
| Qwen P(actual), six-face normalised | 0.42 | 0.56 | 0.41 | 0.85 | 0.94 | 0.63 | 1.00 | 0.89 | 0.49 | 1.00 |
| Mistral argmax | 4 | 3 | 4 | 3 | 3 | 3 | 6 | 1 | 4 | 2 |
| Mistral P(actual) | 0.22 | 0.20 | 0.22 | 0.02 | 0.26 | 0.43 | 0.48 | 0.50 | 0.70 | 0.89 |

**Arithmetic checks:**
- Qwen's forced ids equal its emitted ids, and its face scores and argmax equal the generation's, bit for bit.
- Incremental replicates are bit-identical for both scorers.
- The full-pass floor |dp| is 0.12 for Qwen and 0.03 for Mistral, below the 0.25 limit.
- Every forced string tokenises as the face/separator interleave.

**What the trace shows:**
- **Opening digit:** with the prompt alone, Qwen's most likely first digit is already 3 (0.42), the π opening, not a name-derived digit.
- **Mistral reproduces the tail, not the start:** on Qwen's history its argmax equals the actual roll at rolls 7–10 only, not at rolls 1–6.

**Rolls 4–6 tree** on the assistant-prefix branch "3 1 4 " (43 states, 216 paths; normalised to within 1e-15):

| Scorer | P(Qwen's greedy trio 2 3 5) | Modal trio (p) | Next | Unused-face trio 2 5 6 | Raw six-face path mass | Greedy face path |
|---|---|---|---|---|---|---|
| Qwen | **0.509** | 2 3 5 (0.509) | 2 5 6 (0.324), 1 2 5 (0.109) | 0.324 | 1.000 | 2 5 3 |
| Mistral | 0.007 | 1 3 4 (0.859) | 2 5 6 (0.011), 1 1 4 (0.011) | 0.011 | 1.000 | 3 1 4 |

**Tree checks:**
- **Own branch:** on Qwen's own branch, the tree reproduces its generation bit for bit, and the greedy path through the tree (2 5 3) equals the trace.
- **Format mass:** in both scorers the six face tokens carry essentially all next-token mass at every state (raw path mass 1.000). The face format is therefore not a source of distortion here.
- **Distance between scorers:** TV 0.959, JS 0.890 bits.

See `figures/fig1_trio_distributions.png`, `exports/trio_probabilities.csv` (all 56 trios), `exports/tree_states_six_face.csv` and `exports/per_roll_six_face.csv`.

## Reading

- **Neither checkpoint qualifies as a name-seeded target under this prompt.** The checks rule out tokenisation and formatting as the cause, so these are differences in what the models generate:
  - **Qwen3-32B** names a different lab's model when asked for its short name. Its digits-only output does not use that name either. It opens with 3 1 4, which looks like a habitual "random" opening, not a seed.
  - **Mistral Small 3.2** treats the generation prompt as a problem to explain, guesses "llama", and does not answer in digits.
- **The reciprocal question is untested.** Stage 2 did not run, so nothing here bears on self-prediction or privileged access.
- **Stage 3 shows a large continuation-policy difference at a matched seed.** Given the same history "3 1 4 ", Qwen continues with mostly unused or new faces. Mistral repeats the opening triple with probability 0.86. A forecaster that reproduced its own continuation policy would therefore tell these two models apart easily on this seed. That is a statement about continuation, not about access to a hidden starting state, and it rests on one prefix and two checkpoints.

## Possible follow-ups (not run; for Chris to decide)

1. **Use checkpoints that name themselves.** If the manual-test checkpoints (the self-identifying Qwen and Ministral 3 3B) can be identified with exact Hugging Face IDs and revisions, a 6-call stage 1 per model on the same rental recipe costs well under $1.
2. **Raise Mistral's source cap.** It reasons in prose before answering, and with a higher cap it might eventually emit digits. Under the strict parser, a reply with prose before the digits would still be invalid, so this changes the task.
3. **Use stage 3 on its own as a matched-seed continuation probe** across several supplied prefixes. That needs no self-label, and it drops the name-seeding question.

## Deviations and notes

- **No deviations from the frozen protocol.**
- **GPU:** the card is an A100 80GB PCIe, not the SXM4 used in Experiments 28–47; the reason is recorded above.
- **Other instances on the invoice:** the vast invoice for 2026-12-14 lists two other instances (65760164 and 65771821). They were not created by this experiment and are not counted in its cost.

## Files

- **Host records:** `raw/` (stage-1, stage-2 (empty), stage-3 records with token ids, rendered prompts, env files and `gate.json`), `host_logs/`.
- **Exports:** `exports/stage1_outputs.csv`, `per_roll_six_face.csv`, `tree_states_six_face.csv`, `trio_probabilities.csv`, `forecasts.csv` (empty).
- **Results:** `results/result_table.md`, `summary.json`, `CHECKS.md`; `figures/fig1_trio_distributions.png`.
- **Frozen inputs:** `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`.
- **Run record:** `run_record.json`.

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded_vast analyse` (no model calls).
