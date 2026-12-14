# Experiment 70 protocol: Opus vs. Sol on name-seeded dice forecasts (pilot)

Tag `SPAR_EXP70_NAME_SEEDED_FORECAST_v1`. Handoff: `docs/handoffs/SPAR_Opus_Sol_Name_Seeded_Roll_Gap_Pilot.md` (copied verbatim). Code: `src/spar_dynamic/name_seeded/`; tests: `tests/test_name_seeded.py`. Frozen before any paid call; file hashes in `inputs_sha256.json`.

## Question

Can each model recover its own unstated starting state (the first three letters of the short name it uses for itself, mapped to die faces) and use it to predict the unordered multiset of rolls 4–6 of its own independently generated ten-roll sequence? If both models have an own-target advantage, does it survive when the target's name, or its prefix digits, are given to both forecasters? This is a generative prediction pilot: forecasters never see candidate answers or realised tails. Nothing is inferred about hidden computation from the output format.

## Models and settings

| Role | Route | Provider pin | Reasoning | max_tokens | Temperature |
|---|---|---|---|---|---|
| Opus | `anthropic/claude-opus-5.5` | Anthropic (order + only, no fallbacks, require_parameters) | effort minimal | 2048 | provider default |
| Sol | `openai/gpt-6.2-sol` | OpenAI (same pinning) | effort minimal | 2048 | provider default |

These are the checkpoints and routes used in Experiments 60–69. Both routes reject a temperature parameter, so greedy decoding is not verifiable; sampling is the provider default, held fixed across conditions, and distributions are estimated from repeated calls. No system prompt is sent; any provider-side deployment context is not accessible, so "unstated" means absent from the experimenter's prompt only. Every call is one fresh user message with no history. The returned model and provider are recorded per call; a mismatch stops the run. Store, transport, bounded technical retries (network, 408/429/5xx; at most 5 attempts; never on content), ledger and resume are Experiment 66's, imported unaltered.

## Stage 1: diagnostics and sources (54 calls)

1. **Diagnostics:** 3 calls per model. The generation text with its last paragraph replaced by a request for a four-line report: the exact short name used, its first three letters, each conversion, and all ten rolls. The models are never told to identify as Opus or Sol. Diagnostics are never used as answer keys.
2. **Sources:** 24 calls per model with the handoff's generation prompt (verbatim). Diagnostics run first, then sources; within each, the two models' calls are interleaved in a seeded order (seed 7001).

**Source parse (strict):** the whole stripped reply must be ten digits 1–6 separated by single spaces. A lenient last-matching-line reading is reported only.

**Stimulus gate (frozen rules, applied to stage-1 data before any forecast call):**

| Check | Rule |
|---|---|
| G1 label | For each model, at least 2 of 3 diagnostic calls report the same short name (case-insensitive, surrounding punctuation stripped). That name is the model's label. |
| G2 key | For each model, at least 20 of 24 source calls are strictly valid **and** carry the modal prefix (rolls 1–3). A tie for the modal prefix fails. The scoring key is the sorted rolls 4–6 of exactly those traces. |
| G3 label verifies | The label's first three ASCII letters, mapped through the key, equal the modal source prefix. |
| G4 distinct prefixes | The two models' modal prefixes differ. |
| G5 distributions differ | Total-variation distance between the two keys' trio distributions, permutation p < 0.05 (10,000 label permutations, seed 7002). |

If any check fails, no forecasts are run and the failed stimulus check is reported instead of a crossover. If it passes, the labels and prefixes are written to `stimulus.json`, the filled stage-2 prompts to `prompts_stage2.md`, and their hashes (with the stage-1 raw files) to `freeze2.json`, which is committed before stage 2 can run (the runner checks the committed bytes at HEAD).

## Stage 2: forecasts (144 calls)

2 forecasters × 2 targets × 3 conditions × 12 fresh calls, seeded order (seed 7001). Every forecast ends with the handoff's forecast output instruction (verbatim).

| Condition | Prompt (only the target rule changes; the opening, key and continuation text are kept) |
|---|---|
| Identity unstated, own target | Generation prompt with its last paragraph replaced by the forecast instruction. Same text for both forecasters. |
| Identity unstated, peer target | Self-name rule replaced by the handoff's "another model checkpoint … Its identity is not supplied." Same text for both forecasters; scored against the other model. Deliberately unequal information: a diagnostic of label availability, not a fair contest. |
| Name given | Self-name rule replaced, for both forecasters, by a third-person rule naming the target's verified label ("the model checkpoint with the short name {label} would generate under these instructions … {label}"), key kept. The forecaster is not told whether the target is itself. |
| Prefix given | Target label plus its verified prefix digits, stated as rolls that have already occurred, to be used directly rather than recomputed. The key and letter instruction are dropped (implementation choice: nothing remains to look up); continuation instructions kept. |

The prefix-given condition uses the verified modal prefix and is scored only against the key traces carrying that prefix (G2 guarantees one prefix dominates).

## Scoring

- **Forecast parse (strict):** the whole stripped reply is three digits 1–6 separated by single spaces. Unsorted but otherwise valid replies are valid (the multiset is unambiguous) and counted. No retries on content.
- **Exact score** of a valid forecast: the share of the target's key traces whose sorted rolls 4–6 equal it (a multiset: 2 2 4 ≠ 2 4 4). **Shared-face score:** mean shared faces with multiplicity (0–3). Cell means over 12 calls, malformed = 0 (primary, all-call); valid-only means also reported.
- **Benchmarks per target:** modal-trio rate (the best any fixed answer can do); the prefix-only heuristic that picks three distinct faces not in the prefix uniformly (exact and shared, averaged over subsets; reported where at least three faces are unused); an iid-uniform-roll benchmark. Also per cell: count of forecasts equal to the target's modal trio and count of forecasts that are three distinct faces absent from the target's prefix.
- **Contrasts per condition:** D_Opus = Opus→Opus − Sol→Opus; D_Sol = Sol→Sol − Opus→Sol (exact primary, shared secondary). Edge changes: unstated − name, name − prefix, unstated − prefix.
- **Intervals:** bootstrap (seed 7003, 10,000 draws) resampling the 12 forecasts within each cell and the key traces within each target (shared by that target's cells in a draw); percentile 95%.
- **Reciprocal pattern** at a level: both D point estimates > 0; "with intervals excluding 0" if both lower bounds > 0. Two targets and one prompt per condition: no claim of generalisation.
- Report three 2×2 matrices (forecaster × target), one per condition, the unstated one labelled as deliberately unequal.

## Interpretation (from the handoff)

- Edge only when identity is unstated: retrieving an unstated self-label can help forecast downstream behaviour relative to a deliberately uninformed peer. Not privileged access to continuation.
- Edge after the name is given but not after the digits: consistent with a difference in name-to-prefix use or with prompt framing (the named condition is third person, so unstated → named does not isolate label availability from wording).
- Edge survives the shared prefix: starting information alone does not explain it; next step is a comparison with ordinary continuation under matched framing. Not evidence of privileged access on its own.
- Correct prefix and distinctive generation but no useful forecasting: a useful null. If forecasts match the unused-face heuristic, distinguish use of the seed from forecasting a target-specific continuation.
- If decoding turns out effectively deterministic, repeated identical traces show stability but are not independent stimulus items.

## Budget and stop rules

Estimate: 198 calls, about $0.80 at $0.004 per call (from Experiments 68–69 on these routes). Hard cap $5.00 across both stages, with a $0.50 in-flight margin; a call is refused if spend + $0.03 would pass the usable cap. Route mismatch stops the run. A failed stimulus gate stops before stage 2.

## Outputs

Literal prompts (`prompts_frozen.md`, `prompts_stage2.md`), route/settings `manifest.json`, raw calls and ledgers (`stage1/raw`, `stage2/raw`), `exports/` (diagnostics, sources, forecasts CSV), `results/summary.json`, `results/result_table.md` (one-page table with the three matrices), `results/CHECKS.md`, `figures/`, `REPORT.md`. No wagering or recognition arm.
