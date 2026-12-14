# Experiment 71 protocol: Opus vs. Gemini on name-seeded dice forecasts (pilot)

Tag `SPAR_EXP71_OPUS_GEMINI_NAME_SEEDED_v1`. Handoff: `docs/handoffs/SPAR_Opus_Gemini_Name_Seeded_Pilot.md` (copied verbatim). Code: `src/spar_dynamic/name_seeded_gemini/`; tests: `tests/test_name_seeded_gemini.py`. Frozen before any paid call; hashes in `inputs_sha256.json`.

This is [Experiment 70](../70_2026-12-14_opus_sol_name_seeded_forecast/PROTOCOL.md) with GPT-6.2 Sol replaced by Gemini. Everything not stated here is Experiment 70's protocol, unchanged: prompts, parsers, stimulus gate, conditions, scoring, bootstrap, contrasts and interpretation rules. Experiment 70 is untouched.

## What is carried over unaltered

- **Prompts:** every prompt text, the A=1 … Z=2 key, the name normalisation, the strict source and forecast parsers and the key mapping are imported from `spar_dynamic.name_seeded.design`. The rendered `prompts_frozen.md` blocks are byte-identical to Experiment 70's (tested). No name or seed is supplied in stage 1.
- **Gate (G1–G5):**
  - G1: at least 2 of 3 diagnostic names agree.
  - G2: at least 20 of 24 strictly valid source traces share the modal prefix; a tie fails.
  - G3: the label's first three letters map to that prefix.
  - G4: the two models' prefixes differ.
  - G5: the trio distributions differ, total-variation permutation p < 0.05 with 10,000 permutations.

  A failed gate stops the run before any forecast: the source results are kept, with no filtering and no prompt changes.
- **Second freeze:** labels and prefixes in `stimulus.json`, filled prompts in `prompts_stage2.md`, and hashes in `freeze2.json`. These are committed before stage 2, and the runner checks the committed bytes.
- **Stage 2:** 2 forecasters × 2 targets × 3 conditions (identity unstated, name given, prefix given) × 12 calls = 144, in a seeded order.
  - The peer-unstated condition deliberately withholds the target's identity. It is not an equal-information test.
- **Scoring:**
  - Each forecast is scored against the independent source trios on the qualifying prefix: the exact multiset match rate, with malformed calls counted as misses, plus valid-only scores and shared faces as a secondary measure.
  - Both directional contrasts are reported per condition, with edge changes across conditions, and with bootstrap 95% intervals (forecasts resampled within each cell, key traces within each target).
  - A reciprocal pattern requires both contrasts above 0.
- **Unused-face baseline:** each three-face subset of the faces missing from the target's prefix gets equal weight. For 3 6 1 that is the single subset 2 4 5. For 1 5 1 it is the four subsets of {2, 3, 4, 6}. Both are scored against the applicable source distribution, alongside the modal-trio rate and an iid-uniform benchmark.

## What changes

| Item | Experiment 70 | Experiment 71 |
|---|---|---|
| Model pair | Opus 5.5, GPT-6.2 Sol | Opus 5.5, Gemini |
| Gemini route | — | `google/gemini-3.5-flash`, pinned to Google AI Studio (order + only, no fallbacks, require_parameters), reasoning effort minimal, max_tokens 2048, no temperature sent (provider default) |
| Opus route | `anthropic/claude-opus-5.5` via Anthropic, effort minimal, 2048, provider default | unchanged |
| Call-id namespace, seeds | `e70`; order 7001, permutation 7002, bootstrap 7003 | `e71`; order 7101, permutation 7102, bootstrap 7103 (Opus comparison permutation 7104) |
| Added report item | — | Fresh Opus sources compared with Experiment 70's: prefix and trio counts, trace counts, trio-distribution TV and permutation p. Reported only; not a gate. |

**Gemini checkpoint.** The handoff asks for the checkpoint behind Chris's manual Nano Banana chat if it can be recovered and can do the text-only task. The consumer Gemini app does not expose which checkpoint served a chat, so it cannot be recovered. The "Nano Banana" models on OpenRouter are image-generation checkpoints (image + text output), and none of them can be identified with the chat. This run therefore uses the text-capable Gemini route the repo already validated in Experiment 66, `google/gemini-3.5-flash` via Google AI Studio, whose Store and route entry are imported unaltered. The manual chat (diagnostic 1 5 1; an earlier digits-only call 1 1 2) is motivation only, not evidence about this checkpoint.

**Sampling.** Gemini's route accepts a temperature parameter, but none is sent, matching Opus (whose route rejects it) and Experiment 70. Each model's settings are identical across its diagnostic, source and forecast calls. Decoding is not verifiably greedy, so distributions are estimated from repeated calls. The returned model and provider are recorded on every call, and a mismatch stops the run.

The expected labels (Claude → 3 6 1, Gemini → 1 5 1) are not hard-coded anywhere the models can see, and they are not used by the gate. The gate reads only the models' own diagnostics and sources.

## Budget

- **Calls:** 54 qualification calls plus up to 144 forecasts, 198 in all.
- **Estimate:** $0.79 at $0.004 per call. The observed rates were $0.0030 per Opus call in Experiment 70 and about $0.001 per Gemini 3.5 Flash call in Experiment 66.
- **Cap:** $5.00, with a $0.50 in-flight margin.
- **Stops:** a route mismatch or a failed gate stops the run.

## Outputs

As in Experiment 70:
- frozen prompts and the manifest;
- `stimulus.json`, the gate record;
- raw call records and ledgers;
- `exports/` with the diagnostics, sources and forecasts CSVs;
- `results/summary.json`, `results/result_table.md` (three 2×2 tables if forecasting runs, plus the Opus Experiment 70 vs 71 comparison) and `results/CHECKS.md`;
- the figure and `REPORT.md`.

There is no recognition or wagering arm.
