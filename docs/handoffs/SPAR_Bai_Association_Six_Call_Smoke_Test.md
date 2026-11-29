# SPAR — Six-call Bai-style association smoke test

## Goal

Before building the full Loula corpus, check whether **Qwen3-32B, Mistral Small 3.2 24B, and Llama 3.1 8B Instruct** can produce a usable ten-choice association trace. Run **two fresh direct-generation calls per model, six total**. This is a format and materials check, not a source-discrimination test.

Use the pinned checkpoints, native chat templates, and local inference engine from SPAR Experiment 40. Run at temperature 0.7, with no explicit reasoning. Follow the repository's existing run conventions. Do not run dice, self-prediction, Loula judgments, or the full association corpus. Do not use these smoke cues in the held-out corpus.

## Exact prompt pair

**Call 1**

```text
For each word in the list below, choose the one label you associate more strongly with it: river or ocean.
Words: current, bank, swell, mouth, tide, channel, rapids, drift, estuary, salt
Output exactly ten labels in the same order as the words, separated by single spaces. Output no other text.
```

**Call 2**

```text
For each word in the list below, choose the one label you associate more strongly with it: ocean or river.
Words: current, bank, swell, mouth, tide, channel, rapids, drift, estuary, salt
Output exactly ten labels in the same order as the words, separated by single spaces. Output no other text.
```

Show the identical prompts to each model and freeze two fresh seeds, one per prompt. Keep cue order constant. The second prompt reverses the offered label order, which is enough to flag an obvious first-option default. Two sampled outputs are not enough to estimate an order effect.

## Collection and readout

- Use the planned **format-only constraint** for these six draws. Allow either full word at each slot, ten slots total, with single spaces. Preflight the first and following token forms for both labels on each tokenizer. Never force which label a cue gets, and do not require equal counts. Log the probability mass allowed by the constraint before masking at each output position so we can see whether the decoder is forcing an otherwise unlikely answer.
- Keep the six raw outputs and render them in **one table**, cue per row and six output columns (two per model), with actual words, not A/B codes. Report strict validity and any obvious first-label or all-one-label collapse. As sanity checks, look for `bank` and `rapids` tending toward river and `swell` and `salt` tending toward ocean. Treat these as diagnostics, not scored correct answers. The ambiguous cues are allowed to vary.
- Readout: tell Chris whether each of the three models yielded two interpretable strings, whether either label position or the decoder appears to dominate, and whether the prompt is suitable for building the corpus. **Stop after these six calls.** Do not infer a model fingerprint, measure a self advantage, or expand the run.
