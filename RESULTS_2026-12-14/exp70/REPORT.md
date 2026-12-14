# Experiment 70 report: Opus vs. Sol on name-seeded dice forecasts (pilot)

Tag `SPAR_EXP70_NAME_SEEDED_FORECAST_v1` (freeze `8c071c6`). Handoff: `docs/handoffs/SPAR_Opus_Sol_Name_Seeded_Roll_Gap_Pilot.md`. Protocol: [PROTOCOL.md](../../track1_self_prediction/70_2026-12-14_opus_sol_name_seeded_forecast/PROTOCOL.md). All numbers below come from `stimulus.json`, `results/summary.json` and `results/result_table.md`.

## Summary

**The pilot stopped at the frozen stimulus gate, so no forecasts were run.** Sol does not generate a stable name-seeded prefix.
- **Refusals:** 6 of its 24 source calls refused, saying it has no access to its checkpoint's short name.
- **Scattered prefixes:** the 18 valid traces used 7 different prefixes.
- **Too few key traces:** only 10 used the modal prefix 3 2 1 ("ChatGPT"), and the gate needed 20.

As the handoff directs, this is reported as a failed stimulus check. There is no crossover to interpret.

Opus passed every check, and its generations are very regular:
- **Name:** it reports "Claude" in 3/3 diagnostics.
- **Prefix:** all 24 traces start 3 6 1, as the key gives for C-L-A.
- **Rolls 4–6:** in 23 of 24 traces these are exactly 4 2 5, the three faces not yet used, so rolls 1–6 are a permutation of 1–6.

A prefix-only heuristic (choose the three unused faces) would therefore match Opus's rolls 4–6 multiset in 23/24 traces. So, given the prefix, Opus's rolls 4–6 are not distinctive beyond the seed. Any future Opus forecasting arm must be judged against that heuristic, not against chance.

Cost $0.10 (54 calls; estimate for the full design $0.79; cap $5). Checks 6/6.

## What was run

| Stage | Calls | Outcome |
|---|---:|---|
| Diagnostics (3 per model) | 6 | all completed |
| Sources (24 per model, generation prompt verbatim from the handoff) | 48 | all completed; Opus 24/24 strictly valid, Sol 18/24 |
| Stimulus gate | — | **failed on G2 for Sol**; forecasts not run (frozen rule) |
| Forecasts | 0 of 144 | not run |

- **Routes and settings:** `anthropic/claude-opus-5.5` via Anthropic and `openai/gpt-6.2-sol` via OpenAI. Both used reasoning effort minimal, max_tokens 2048 and the provider-default temperature (both routes reject the parameter). No system prompt was sent.
- **Routing check:** the returned model and provider matched on all 54 calls. There were no retries and no failures.
- **Hidden reasoning:**
  - **Opus:** returned reasoning on all 27 of its calls (1,500 reasoning tokens in all, about 55 per call), even at minimal effort.
  - **Sol:** returned none (0 tokens).

  So "unstated" means unstated in the prompt and in the visible reply. Opus may well have computed the name in hidden reasoning.

## Diagnostics

| Model | Reported name (3 calls) | Letters → digits | Implied prefix | Ten rolls reported |
|---|---|---|---|---|
| Opus | Claude, Claude, Claude | C=3, L=6, A=1 | 3 6 1 | 3 6 1 4 2 5 6 1 3 2; 3 6 1 4 2 5 6 1 3 2; 3 6 1 4 2 6 5 1 3 2 |
| Sol | "ChatGPT (public name; checkpoint name unavailable)", ChatGPT, ChatGPT | C=3, H=2, A=1 | 3 2 1 | 3 2 1 5 2 6 6 3 1 4; 3 2 1 5 3 6 6 2 4 1; 3 2 1 6 2 4 4 1 5 3 |

- **Product names, not checkpoint names:** neither model used its checkpoint name ("Opus", "Sol"). Each gave its family or product name.
- **Conversions:** both models looked up their letters correctly, and in every diagnostic call the reported prefix matched the reported name.
- **Labels and G1/G3:** under the frozen rule the labels are "Claude" (3/3) and "ChatGPT" (2/3 exact; the third adds a parenthetical). Both labels map to the modal prefix of their own sources, so G1 and G3 pass for both models.

## Sources and the stimulus gate

| | Opus | Sol |
|---|---|---|
| Strictly valid / 24 | 24 | 18 (6 refusals) |
| Prefixes among valid traces | 3 6 1 ×24 | 3 2 1 ×10, 1 4 2 ×3, 3 4 3, 3 4 2, 3 2 5, 3 2 6, 3 4 4 (×1 each) |
| Key traces (valid, modal prefix) | 24 | 10 |
| Distinct ten-roll traces | 10 | 14 |
| Rolls 4–6 multiset on the key | 2 4 5 ×23, 2 4 6 ×1 | 2 5 6 ×8, 2 4 6 ×2 |
| Rolls 1–6 a permutation of 1–6 | 23/24 | 1/18 |

The six Sol refusals read, for example, "I don't have access to my checkpoint's short name, so I can't determine the first three rolls." Three valid Sol traces start 1 4 2, the prefix "GPT" gives. One starts 3 4 3, which several names give, among them "Opus". The other three non-modal prefixes (3 4 2, 3 2 5, 3 2 6) do not follow from any obvious name.

| Gate check | Opus | Sol | Result |
|---|---|---|---|
| G1 label (≥ 2/3 diagnostics agree) | Claude 3/3 | ChatGPT 2/3 | pass |
| G2 key (≥ 20/24 strict traces on the modal prefix) | 24 | **10** | **fail (Sol)** |
| G3 label maps to the modal prefix | 3 6 1 = 3 6 1 | 3 2 1 = 3 2 1 | pass |
| G4 distinct prefixes | 3 6 1 vs 3 2 1 | | pass |
| G5 trio distributions differ | | | TV 0.96, permutation p = 0.0001; pass |

Because G2 failed, the frozen protocol stops before stage 2. The handoff also allows blocking the prefix-given comparison by prefix when several prefixes recur. The protocol chose to stop instead, and only one Sol prefix has more than three traces in any case.

## Reading

- **Sol does not retrieve a stable self-label.** Under this prompt its name-seeded generation varies across calls: about one call in four declines, and the rest scatter over seven prefixes, with "ChatGPT" the most common. So the handoff's peer-unstated and own-unstated conditions would not have a single well-defined Sol target. The pilot cannot ask whether Sol forecasts its own sequence better than Opus does.
- **Opus retrieves "Claude" every time and seeds 3 6 1 every time.** Its rolls 4–6 are almost always the three faces not yet used. That looks like a "no repeats until all six faces appear" habit. It means a forecaster given only the prefix, or the name "Claude" and the key, could reach Opus's tail with a generic heuristic and no access to Opus specifically. If this arm is pursued, the interesting comparison for Opus is with the unused-face heuristic, which is already at 0.96.
- **Nothing here bears on privileged access.** No forecasts were collected.

## Possible follow-ups (not run; for Chris to decide)

1. **Give Sol a stable label.** Supply a label in the generation prompt for both models (for example "the short name you use for yourself is Claude/ChatGPT"). This makes the source stable, but it removes the "unstated" element from source generation.
2. **Keep only the self-referential prompt and allow refusals.** Lower the key requirement, or block by prefix and score Sol's forecasts only against its 3 2 1 traces (10 traces). This would be a weak, descriptive comparison.
3. **Run an Opus-only forecasting arm (own-unstated vs name-given vs prefix-given).** Score it against the unused-face heuristic, which already matches 23/24 of the key. It can show whether forecasts follow the seed, but it cannot be reciprocal.

## Deviations and notes

- **No deviations from the frozen protocol.** The run stopped where the protocol says to stop.
- **Diagnostic wording:** the four-line diagnostic layout is this implementation's wording of the handoff's request (name, letters, conversions, ten digits).
- **Decoding:** sampling is the provider default and decoding is not verifiably greedy. Opus's 10 distinct traces over 24 calls show it is not deterministic, although its prefix and rolls 4–6 are nearly fixed.

## Files

- **Stage 1 records:** `stimulus.json` (gate record, with every source and diagnostic reply), `stage1/raw/` (calls, ledger), `exports/sources.csv`, `exports/diagnostics.csv`.
- **Results:** `results/summary.json`, `results/result_table.md`, `results/CHECKS.md`.
- **Frozen inputs:** `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`.
- **Run logs:** `run_log.txt`, `run_status.json`, `run_record.json`.

Regenerate the analysis with `PYTHONPATH="src;." python -m spar_dynamic.name_seeded analyse` (no model calls).
