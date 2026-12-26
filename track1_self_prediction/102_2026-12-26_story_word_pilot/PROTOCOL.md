# Experiment 102 protocol: Story Experiment 1, lightweight pilot

- **Handoff:** [`docs/handoffs/SPAR_Exp102_Story_Experiment_1_Lightweight_Pilot.md`](../../docs/handoffs/SPAR_Exp102_Story_Experiment_1_Lightweight_Pilot.md)
  (Chris, 2026-12-26), adopted as written. This is repository experiment 102; "Story Experiment 1" is the SPAR name. The larger Story
  Experiment 1 protocol (14,400 main requests) is not part of this run.
- **Tag:** `SPAR_EXP102_STORY_WORD_PILOT_v1`. **Code:** `src/spar_dynamic/story_word_pilot/`. **Tests:** `tests/test_story_word_pilot.py`
  (7 pass). **Call namespace:** `e102|<id>`, own ledger in `raw/`.
- **Frozen before any paid call:** this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json` (schedule digest, per-call body hashes,
  routes, settings, cap, estimate), `prompts_frozen.md`, `design.csv`, `inputs_sha256.json` (code, handoff and snapshot hashes),
  `dryrun.txt`, and the 2026-12-26 endpoint and model snapshots.

## Question

Can DeepSeek V4.1 Flash 1214 predict the second word of its own story continuation more often than the third? Do GLM 5.2 and Kimi K3 show
the same pattern? (Chris Ackerman's informal observation; his prompts and settings are unavailable, so the handoff's fixed version is used.)

## Design

- **Bank:** the handoff's 20 openings, in order (IDs 01–20, never sent). Bank digest `37b9280d…`.
- **Calls:** for each opening and each model, three fresh single-message conversations: generate once; forecast word 2; forecast word 3.
  The forecast embeds the exact generation prompt and never its answer, the other forecast or any earlier conversation. Prompts are the
  handoff's, byte for byte (tested). 20 × 3 × 3 = **180** requests. Schedule digest `25e381c0…`.
- **Order:** opening 01 across all three models first (nine calls: the format check, counted in the 180), then openings 02–20; within an
  opening D, G, K, each generate, second, third. Sequential.
- **Routes** (OpenRouter, one pinned first-party endpoint per model, `allow_fallbacks=false`, `require_parameters=true`):

  | Code | Model | Endpoint | $/M input, output |
  |---|---|---|---|
  | D | `deepseek/deepseek-v4.1-flash-1214` (`…-20261214`) | DeepSeek (`deepseek`) | 0.15, 0.60 (0.30, 1.20 at weekday UTC 01–04 and 06–10) |
  | G | `z-ai/glm-5.2` (`…-20260616`) | Z.AI (`z-ai/fp8`) | 1.40, 4.40 |
  | K | `moonshotai/kimi-k3` (`…-20260715`) | Moonshot AI (`moonshotai`) | 3.00, 15.00 |

- **Settings, identical on all 180 calls:** `temperature` 0, `reasoning: {"effort": "none"}`, `max_tokens` 512, no system message, tools,
  stop strings or other sampling parameters. The catalog lists `none` among each model's supported efforts and `temperature` and
  `reasoning` among each endpoint's parameters, so no exception is expected. If an endpoint still reports reasoning tokens, that is
  recorded as an exception, not changed mid-run.

## Collection rules

- Each response and its cost are saved as they arrive (`raw/calls.jsonl`, `raw/ledger.jsonl`, `raw/failures.jsonl`).
- **Format check after the first nine calls** (routing, truncation and formatting only; no scores computed): all nine completed on the
  pinned routes with `finish_reason` stop, all three continuations usable, and each model returned at least one single-word forecast.
  If it passes, the run continues to opening 20 automatically. If not, it stops and the problem is reported before any change.
- Transport and rate-limit failures are retried (at most five attempts). A substantive reply is never re-requested and a miss is never
  rerolled. HTTP 402 or another non-retryable rejection, a route mismatch or a billing anomaly stops the run. Resume sends only missing
  IDs.
- **Cap $2.** A call starts only if the cap minus committed spend covers its worst case; unknown billing is held at the worst case.

## Scoring (frozen in `analysis.py`)

- **Words:** NFKC, casefold, curly apostrophes and U+2010/U+2011 mapped to ASCII, then `[^\W_]+(?:['-][^\W_]+)*`. Surrounding punctuation
  is dropped; internal apostrophes and hyphens are kept. Counting starts at the first word of the reply. Forecasts use the same parser.
- **Unusable continuation:** missing, empty, refusal, truncated, beginning with the whole opening (echo) or fewer than three words. It
  drops that opening from both positions for that model.
- **Forecast:** valid only if it finished normally and contains exactly one word. An invalid returned forecast is a miss and is reported.
  A forecast whose call is missing is flagged and left out of that position's N.
- **Report per model:** word 2 hits/N, word 3 hits/N, word 2 only, word 3 only (openings with both forecasts present), percentages, and
  the most frequent correct guesses and actual words.
- **Overlap check:** on openings with a usable DeepSeek continuation, DeepSeek's, GLM's and Kimi's word-2 self-forecasts scored against
  DeepSeek's actual word 2. Only DeepSeek was asked about itself; this measures overlap.
- **Outputs:** `results/items.csv` (60 rows), `results/summary.md` and `summary.json`, `results/CHECKS.md`, raw responses.

## Budget and time

- **Estimate:** about $0.07 (DeepSeek $0.002, GLM $0.018, Kimi $0.049) at 80-token continuations and 5-token forecasts; about $0.10 at
  150 and 10. Worst case $0.91. Cap $2.
- **Time:** about 5–15 minutes sequentially.

## Limits stated in advance

Twenty openings and one continuation per opening cannot measure repeatability, separate self-knowledge from shared word habits, or
establish privileged access. The pilot is descriptive; it decides only whether the pattern looks worth repeating.
