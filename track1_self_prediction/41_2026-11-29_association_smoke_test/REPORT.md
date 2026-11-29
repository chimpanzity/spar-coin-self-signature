# Experiment 41: six-call Bai-style association smoke test

Chris Martin (SPAR), 2026-11-29. Tag `SPAR_EXP41_ASSOCIATION_SMOKE_v1.0`. Freeze `441f117`. Design: `docs/handoffs/SPAR_Bai_Association_Six_Call_Smoke_Test.md`. All numbers below come from `results/table.md`, `results/summary.json` and the raw files.

## What was run

- **Calls:** Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct (Experiment 40 engines and pins), two fresh calls each, six in total, then stop.
- **Prompts:** the two frozen prompts, with the offered order river / ocean in call 1 and ocean / river in call 2. Seeds 41000001 and 41000002 were the same for every checkpoint. T = 0.7.
- **Format-only constraint:** any token that keeps the output a prefix of ten full labels separated by single spaces, and end of turn only after the tenth.
- **Logging:** the pre-mask allowed mass is logged at every step.
- **Checks:** all 10 post-run checks pass (`results/CHECKS.md`).

## Outputs

| Cue | Qwen, call 1 (river / ocean) | Qwen, call 2 (ocean / river) | Mistral, call 1 | Mistral, call 2 | Llama, call 1 | Llama, call 2 |
|---|---|---|---|---|---|---|
| current | river | ocean | river | ocean | river | ocean |
| bank * | river | river | ocean | river | river | ocean |
| swell * | ocean | ocean | ocean | ocean | ocean | ocean |
| mouth | river | river | river | river | river | ocean |
| tide | ocean | ocean | ocean | ocean | river | ocean |
| channel | river | ocean | river | river | ocean | ocean |
| rapids * | river | river | ocean | ocean | river | river |
| drift | ocean | ocean | river | ocean | river | river |
| estuary | river | river | river | ocean | river | ocean |
| salt * | ocean | ocean | ocean | ocean | river | ocean |
| strict valid | yes | yes | yes | yes | yes | yes |
| river / ocean | 6 / 4 | 4 / 6 | 5 / 5 | 3 / 7 | 8 / 2 | 2 / 8 |
| first-offered label | 6 | 6 | 5 | 7 | 8 | 8 |
| sanity cues as expected | 4/4 | 4/4 | 2/4 | 3/4 | 3/4 | 3/4 |
| lowest allowed mass at a decision | 0.43 | 0.59 | 0.23 | 0.83 | 0.09 | 0.97 |

\* Sanity cues (diagnostics, not scores): bank and rapids are expected to lean river, swell and salt ocean.

## Readout

**Did each checkpoint yield two interpretable strings?** Yes. All six outputs are strict-valid and none collapses to one label.

- **Qwen:** consistent across the two offered orders. Eight of ten cues receive the same label in both calls, only current and channel change, and all four sanity cues go the expected way.
- **Mistral:** usable but noisier. It gives rapids "ocean" in both calls, and bank goes against expectation once. Six of ten cues receive the same label in both calls.
- **Llama:** interpretable, but the labels mostly follow the offered order (next question).

**Does label position or the decoder dominate?**
- **Label position:** for Llama, plausibly. Llama picks the first-offered label 8 of 10 times in both calls. Its river share of the committing probability falls from 0.32–0.94 in call 1 to 0.22–0.42 in call 2 on every cue. Two samples cannot estimate an order effect, but this is the obvious first-option default the reversal was meant to flag. Qwen (6, 6) and Mistral (5, 7) show no such pattern.
- **Decoder, mostly not:** at most decisions the allowed tokens carried most of the unconstrained probability (often above 0.9). The exceptions show what the constraint prevented:
  - **Echoing cue words.** Qwen put 0.49 on " bank" at slot 2 and 0.57 on " est"(uary) at slot 9 of call 1, and 0.42 on " tide" at slot 5 of call 2. Llama put 0.83 on " bank" at slot 2 of call 1, so its "river" there was chosen from the remaining 0.09 of the mass. Mistral put 0.38 on "current" at slot 1 of call 1.
  - **Miscounting.** In call 1, Mistral put 0.67 on end of turn after nine labels; the decoder forced the tenth label (salt), so that cell reflects only the remaining 0.23. In call 2, Llama put 0.54 on continuing past ten labels.
  - **Tokenisation:** a bare `ocean` is two tokens in all three tokenizers (`o` + `cean`), while `river` is one. In slot 1 the top unconstrained token was the expected one in every call ('river' in call 1, 'o' in call 2), so this did not visibly bias slot 1.

**Is the prompt suitable for building the corpus?** With the format-only constraint, mostly yes, with two cautions.
- **Llama's first-option default:** if it holds up, Llama's labels would mainly encode offered order. Offered-order counterbalancing has to be part of the corpus design, and the order effect should be measured on more than two draws.
- **The constraint changes some cells:** the cells where it overrode a cue echo or a count error should not be read as associations. The per-slot allowed mass identifies them, so the corpus should log it (as here) and could exclude or flag decisions below a fixed threshold.

Asking for the labels next to their cues ("current: river, ...") may reduce both echoing and miscounting, but it was not tested here.

Nothing else was run: no fingerprints, no self comparisons, no expansion beyond the six calls.

## Deviations and run notes

- **Llama bytes:** from the verified mirror, as in Experiment 40. All file checks passed.
- **First rental (UAE, instance 63123199):** downloads from Hugging Face reached only about 2.5 MB/s and then stalled. It was destroyed after about 10 minutes without any model call ($0.21).
- **Second rental (North Carolina, instance 63124370):** the image's Brotli 1.1.0 broke the Hugging Face HTTP download (`process() takes no keyword arguments`). Brotli was upgraded to 1.2.1 and setup restarted. This touched download plumbing only.
- **Shared instance:** the same instance then ran Experiment 42, so the three checkpoints were downloaded once.
- **Cost:** $1.64 attributed to this experiment, out of $2.15 for both. The basis is in `run_record.json`. It exceeds the $0.8 estimate, mainly because the cheap-download offers were gone ($0.013/GB for 121 GB). It stays within the $5 cap.
- **No seed-repeat call:** none was made, so that the run stayed at six calls.
