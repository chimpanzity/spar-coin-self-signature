# Experiment 41 protocol: six-call Bai-style association smoke test

Tag `SPAR_EXP41_ASSOCIATION_SMOKE_v1.0`. Design source: `docs/handoffs/SPAR_Bai_Association_Six_Call_Smoke_Test.md`. This file, the
code (`src/spar_dynamic/association_smoke/`), the prompts and the manifest are frozen before any model call. Where this file is silent
the handoff governs. Experiment 40 is not modified; its engines are imported unchanged.

## Question and scope

Can each of Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct produce a usable ten-label association trace for the prompt below?

- **A format and materials check only.** It is not a source-discrimination test, and no fingerprint or self advantage is inferred.
- **Six calls:** two per checkpoint, then stop.
- **Not run:** dice, self-prediction, Loula judgments and the full association corpus.
- **The cues are excluded:** these ten words are not used in the held-out corpus.

## Checkpoints and serving

- **Engines:** as in Experiment 40, through `corpus_pilot.gpu.load`, unchanged.
  - Qwen3-32B at `9216db57…`, thinking disabled;
  - Mistral Small 3.2 24B at `95a6d26c…`, mistral_common tekken, one user message;
  - Llama 3.1 8B Instruct, official revision `0e9e39f2`, bytes from the verified mirror `RedHatAI/Llama-3.1-8B-Instruct@83c92747`. This is the same deviation as Experiment 40, with the same file checks.
- **Templates:** each checkpoint's native chat template with one user message and no system message from us. Llama's template adds its default dated header.
- **Arithmetic:** bf16 weights and an fp32 output layer; the prompt is prefilled once, then one token at a time through the KV cache.
- **Sampling:** softmax(masked logits / 0.7) with a per-call seeded CUDA generator, top_p 1, no top_k. Up to 128 new tokens. No explicit reasoning.

## Prompts and seeds

There are two prompts, byte for byte as in the handoff (`prompts_frozen.md`). Call 2 differs from call 1 only in the offered order ("ocean or river" instead of "river or ocean"). The cue order is fixed.

| Call | Offered order | Seed (all checkpoints) |
|---|---|---|
| 1 | river, ocean | 41000001 |
| 2 | ocean, river | 41000002 |

## Format-only constraint

- **What is allowed:** at each step, any non-special vocabulary token whose text keeps the output a prefix of ten full labels (`river` or `ocean`) joined by single spaces. End of turn is allowed only once ten labels are complete.
- **Nothing beyond format:** no label is forced at any slot, and counts are not constrained. All tokenisations of either word are allowed, so the model's own probabilities choose among them.
- **Preflight on every tokenizer** (recorded on the host, and also run offline before the freeze):
  - the first-slot and following-slot token forms of both labels;
  - the number of candidate tokens;
  - that no candidate spans two words;
  - that end of turn is allowed after ten labels and not after nine.

  Any failure stops the run.
- **Offline preflight result (all three tokenizers):**
  - After a space, both words are single tokens (`" river"`, `" ocean"`).
  - In the first slot, `river` is one token, but a bare `ocean` is not: it is `o` + `cean` in all three. The constraint allows the pieces, so ocean stays available in slot 1. A first-slot river preference could still partly reflect this tokenisation, and the logged mass shows it.
  - Capitalised forms (`River`, `Ocean`) are not allowed; the labels in the prompt are lowercase.
- **Logged at every output position, before masking:**
  - the log probability mass of the allowed tokens;
  - its split into tokens that commit the slot being decided to river, tokens that commit it to ocean, and tokens that leave it open (a bare space);
  - the unconstrained top-5 tokens.

## Readout (offline, `python -m spar_dynamic.association_smoke analyse`)

- **One table:** cue per row and six output columns (two per checkpoint), with the actual words.
- **Per output:**
  - strict validity (finished by itself, exactly ten lowercase labels, single spaces, no trailing whitespace);
  - river and ocean counts;
  - the count of the first-offered label, and whether all labels are the same;
  - the sanity cues: bank and rapids toward river, swell and salt toward ocean. These are diagnostics, not scores.
- **Constraint mass:**
  - the allowed mass at the step where each slot was decided, and the river share of the committing mass;
  - the minimum allowed mass at any step and at end of turn;
  - the top unconstrained token in slot 1.
- **Post-run checks** (`results/CHECKS.md`): six calls; prompt hashes and seeds as frozen; constrained text equals the decoded content; raw hashes; the preflight; the Llama file check; model revisions as pinned; no tiny-model override.
- **Not computed:** no inference from two samples about order effects, no source comparisons and no expansion.

## Stop rules and cost

- **Stop rules:** the Llama file check fails; `validate` fails on the host; the constraint preflight fails; GPU spending reaches the $5 hard cap.
- **Rental:** one A100-SXM4-80GB on vast.ai with the Experiment 40 image, pins and setup. It is destroyed once the raw files are copied and their hashes checked, and the cost is recorded in `run_record.json`.
- **Determinism:** no seed-repeat call is made, so that the run stays at six calls. Experiment 40 established the engine's determinism.
