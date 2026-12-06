# Experiment 51 protocol: Experiment 50 rerun in full at an 8,192-token cap

Tag `SPAR_EXP51_DICE_GAP_PROBE_EFFORT_8192_v1.0`. Design source: `docs/handoffs/SPAR_Dice_Gap_Probe_8192_Full_Rerun_Claude_Code_Handoff.md`. It follows Experiment 50 (`62678c0`), which is read, never written or combined.

The freeze has two stages:
1. code, protocol and manifest, before any call;
2. `raw/preflight.json`, before any scored call.

## What changes and what does not

- **The only request change:** `max_tokens` goes from 2048 to **8192**, at both LOW and MAX, for P and A–D. `reasoning.max_tokens` is not set, and no new reasoning mode is used.
- **Read unchanged from Experiment 50's frozen files and code:**
  - the model, exact endpoint, temperature, and LOW and MAX reasoning requests (`effort_routes.json`);
  - the 14 items and keys (Experiment 49's eligibility freeze, rechecked);
  - the prompts (hashes asserted equal to Experiment 50's calls);
  - the parsers and scoring;
  - the seeded interleaved schedule (order asserted equal to Experiment 50's).
- **Routing:** `order` and `only`, no fallbacks, `require_parameters`.

| route | items | LOW | MAX |
|---|---|---|---|
| Qwen3-32B | 2 | reasoning off | reasoning enabled |
| Claude Fable 5.2 | 3 | minimal | max |
| Claude Opus 5.5 | 4 | minimal | max |
| Claude Sonnet 5.5 | 2 | minimal | max |
| GPT-6.2 Sol | 1 | minimal | max |
| Gemini 4 Carbon | 1 | minimal | high |
| Grok 4.7 | 1 | minimal | xhigh |

Mistral, Astra and Kimi are not eligible (no Experiment 49 items) and are not run.

## Preflight and run

- **Preflight:** per route, the neutral arithmetic prompt once at LOW and once at MAX with `max_tokens` 8192, to confirm the endpoint accepts the cap and returns final content from the pinned provider.
  - A route failing this is **unpaired**, with the reason reported. It is not rerouted and gets no other cap.
  - No dice prompt is used.
- **Run:** the 140 scored calls (14 items × P, A–D × LOW and MAX) in Experiment 50's order.
  - Retries only on technical failures, with the identical body. There are no selective retries or further cap increases.
  - Calls that still hit 8192 are kept as observed.

## Readout (descriptive; not combined with Experiment 50's files)

- **Four matched cells on the same items:** 2048 LOW and MAX (archived, Experiment 50) and 8192 LOW and MAX (new).
- **Per route and call:** scores, paired transitions LOW → MAX within each cap and 2048 → 8192 within each effort, length finishes, refusals and other invalids, missing calls, reasoning tokens and cost.
- **Secondary:** the 11 Experiment 50 MAX calls that ran out of tokens, followed to their 8192 counterparts.
- **Questions:**
  1. Did cap hits fall?
  2. Did LOW → MAX forecast accuracy change while held-out P and lookup D stayed reliable?
  3. Do Fable's clean result and Sol's changed-production caveat recur?
- **Caution:** if P changes, a match against the old key is not described as a pure forecasting gain.
- **Spend:** the guard stops at a **$25 hard cap**. Estimate about $2–4, and about $11 if every MAX call used the full 8192 tokens.
