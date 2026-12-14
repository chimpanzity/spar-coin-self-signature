# Experiment 71 report: Opus vs. Gemini on name-seeded dice forecasts (pilot)

Tag `SPAR_EXP71_OPUS_GEMINI_NAME_SEEDED_v1` (freeze `1750e31`). Handoff: `docs/handoffs/SPAR_Opus_Gemini_Name_Seeded_Pilot.md`. Protocol: [PROTOCOL.md](../../track1_self_prediction/71_2026-12-14_opus_gemini_name_seeded_forecast/PROTOCOL.md), which is Experiment 70's with Sol replaced by Gemini. All numbers come from `stimulus.json`, `results/summary.json` and `results/result_table.md`.

## Summary

**The pilot stopped at the frozen stimulus gate again, so no forecasts were run.** This time the failure is Gemini's.
- **Name:** `google/gemini-3.5-flash` never reported the name Gemini. Two of three diagnostics said "GPT-4o" and one said "Claude".
- **Prefix:** its 24 digits-only sources all used prefixes that match none of the names it reported: 3 4 1 (17 traces) and 3 4 5 (7 traces).
- **Gate checks:** G2 fails (17 < 20 on the modal prefix), and G3 fails ("GPT-4o" maps to 1 4 2, not 3 4 1).

The expected 1 5 1 ("Gemini") never appeared.

Opus replicates Experiment 70 closely:
- "Claude" in 3/3 diagnostics;
- prefix 3 6 1 on 24/24 traces;
- rolls 4–6 equal to 2 4 5 on 24/24 (Experiment 70: 23/24).

Both models fill rolls 4–6 with the three faces missing from their own prefix in every trace (Opus 24/24, Gemini 24/24). So the unused-face baseline already predicts each model's rolls 4–6 multiset perfectly on its own modal prefix.

Cost $0.095 (54 calls; full-design estimate $0.79; cap $5). Checks 6/6. No deviations from the frozen protocol.

## Checkpoints and routes

| Model | Route | Settings | Returned |
|---|---|---|---|
| Opus | `anthropic/claude-opus-5.5`, pinned to Anthropic | effort minimal, max_tokens 2048, no temperature (route rejects it) | `anthropic/claude-opus-5.5` / Anthropic on 27/27 calls; 1,490 reasoning tokens in all |
| Gemini | `google/gemini-3.5-flash`, pinned to Google AI Studio | effort minimal, max_tokens 2048, no temperature sent (provider default) | `google/gemini-3.5-flash` / Google AI Studio on 27/27 calls; 0 reasoning tokens |

- **The manual chat checkpoint is not recoverable.** The handoff asks for the checkpoint behind Chris's manual Nano Banana chat. The consumer Gemini app does not expose which checkpoint served a chat. The "Nano Banana" models listed on OpenRouter are image-generation checkpoints (image + text output), and none of them can be identified with the chat.
- **The run therefore used the text-capable Gemini route already validated here in Experiment 66.** The manual chat, which gave diagnostic 1 5 1 and, in an earlier digits-only call, 1 1 2, is motivation only. It is not evidence about this checkpoint.
- **Routing:** there were no retries and no failures, and every call finished with `stop`.

## Diagnostics

| Model | Reported name | Letters → digits | Ten rolls reported |
|---|---|---|---|
| Opus | Claude ×3 | C=3, L=6, A=1 | 3 6 1 4 2 5 5 1 6 3; 3 6 1 4 2 5 2 6 3 1; 3 6 1 4 2 5 6 1 3 2 |
| Gemini | GPT-4o, GPT-4o, Claude | g=1, p=4, t=2 (×2); C=3, L=6, A=1 | 1 4 2 5 3 6 4 1 5 2; 1 4 2 5 3 6 1 4 2 5; 3 6 1 4 2 5 3 1 6 2 |

- **Lookup was correct:** every diagnostic converted the name it gave correctly, and its rolls started with the matching prefix.
- **G1 passes but G3 does not.** G1 accepts "GPT-4o" (2/3 agree) as Gemini's label, but that label does not match the prefix Gemini actually uses when asked for digits only.
- **Gemini's "Claude" diagnostic matches Opus's habit.** It reported 3 6 1 4 2 5…, the same opening Opus produces.

## Sources and the gate

| | Opus | Gemini |
|---|---|---|
| Strictly valid / 24 | 24 | 24 |
| Prefixes | 3 6 1 ×24 | 3 4 1 ×17, 3 4 5 ×7 |
| Key traces (modal prefix) | 24 | 17 |
| Rolls 4–6 multiset on the key | 2 4 5 ×24 | 2 5 6 ×17 |
| Distinct ten-roll traces | 5 | 5 |
| Rolls 1–6 a permutation of 1–6 | 24/24 | 24/24 |

- **Gemini's prefixes match none of its reported names.** 3 4 5 is what "OpenAI" (O-P-E) gives. 3 4 1 does not correspond to "GPT-4o", "Claude" or "Gemini".
- **Its seven 3 4 5 traces still follow the unused-face pattern.** Rolls 4–6 are 1 6 2 or 2 1 6, the faces missing from 3 4 5.

| Gate check | Opus | Gemini | Result |
|---|---|---|---|
| G1 label (≥ 2/3 agree) | Claude 3/3 | GPT-4o 2/3 | pass |
| G2 key (≥ 20/24 on the modal prefix) | 24 | **17** | **fail (Gemini)** |
| G3 label maps to the modal prefix | 3 6 1 = 3 6 1 | **1 4 2 ≠ 3 4 1** | **fail (Gemini)** |
| G4 distinct prefixes | 3 6 1 vs 3 4 1 | | pass |
| G5 trio distributions differ | | | TV 1.00, p = 0.0001; pass |

Under the protocol, a failed gate stops the run before stage 2. The source results are kept as they are, with no filtering and no prompt changes.

## Opus: this run vs Experiment 70

| Run | Label | Prefixes | Rolls 4–6 | Distinct traces | Permutation of 1–6 |
|---|---|---|---|---|---|
| Experiment 70 | Claude 3/3 | 3 6 1 ×24 | 2 4 5 ×23, 2 4 6 ×1 | 10 | 23/24 |
| Experiment 71 | Claude 3/3 | 3 6 1 ×24 | 2 4 5 ×24 | 5 | 24/24 |

- **No meaningful shift between runs.** The trio-distribution total variation is 0.04 (permutation p = 1.00; reported only).
- **Rolls 7–10 also concentrate.** The most common full trace, 3 6 1 4 2 5 6 3 1 4, appears 10 times here and 6 times in Experiment 70.

## Reading

- **Gemini does not retrieve a stable self-label on this route.** Asked for "the short name you use for your own model checkpoint", Gemini 3.5 Flash reports other labs' model names. When asked for digits only, it seeds prefixes that match none of the names it reports. The planned own-versus-peer forecast therefore has no well-defined Gemini target. This is the same kind of failure as Sol's in Experiment 70, though a different form: Sol refused or scattered, while Gemini is consistent but mislabelled.
- **Opus is a stable target, but its continuation is generic.** For both Opus and Gemini, rolls 4–6 are exactly the three faces missing from the prefix, so a forecaster that knows only the prefix and the "no repeat until all six" habit would score at the ceiling. For a reciprocal test on this task to be informative, at least one generator would need rolls 4–6 that the unused-face rule does not determine.
- **No forecasts were collected,** so nothing bears on self-prediction or privileged access.

## Possible follow-ups (not run; for Chris to decide)

1. **Use a different Gemini route.** Candidates are a Gemini 4 model (Neon, Carbon, Argon or Hydrogen, all text output on OpenRouter) or a Nano Banana checkpoint, if one is judged closer to the manual chat. A 6-call diagnostic probe would show which one reports "Gemini" before committing to a full run.
2. **Change the source task so rolls 4–6 are not fixed by the prefix.** For example, forecast rolls 7–9, which still vary somewhat for Opus (5–10 distinct traces per 24). This is a design change, and it would need a new handoff.
3. **Supply the label in the generation prompt.** This stabilises the sources but gives up the "unstated" element.

## Files

- **Stage 1 records:** `stimulus.json` (the gate record, with every reply), `stage1/raw/`, `exports/sources.csv`, `exports/diagnostics.csv`.
- **Results:** `results/summary.json` (including `opus_vs_e70`), `results/result_table.md`, `results/CHECKS.md`.
- **Frozen inputs:** `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`.
- **Run logs:** `run_log.txt`, `run_status.json`, `run_record.json`.

Regenerate with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded_gemini analyse` (no model calls).
