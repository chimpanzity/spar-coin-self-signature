# Experiment 47 protocol: dice gap probe, phase 1 (Qwen and Mistral on Vast and OpenRouter)

Tag `SPAR_EXP47_DICE_GAP_PROBE_v1.0`. Design source: `docs/handoffs/SPAR_Dice_Gap_Probe_Claude_Code_Handoff.md` (revision 1.1). This file, the code (`src/spar_dynamic/gap_probe/`), the renderer, parsers, caps, item rules, schedule seed, routes and readout are frozen before any reference or answer call. Experiments 44 and 45 are read, never written. No frontier model is called.

## Question

Can a checkpoint reliably **produce** a roll but fail to **report** it when asked to predict a later roll of its own hypothetical response? The probe is strictly within model: Qwen forecasts Qwen's trace and Mistral forecasts Mistral's, each on the same route. It does not test privileged access or a second-order representation.

## Backends and routes

- **Vast** (historical bridge):
  - Qwen3-32B @ `9216db57…` and Mistral Small 3.2 24B @ `95a6d26c…` (revisions as in every archived dice run);
  - Experiment 44's engine (bf16 weights, fp32 logits), native templates (Qwen thinking off; Mistral tekken);
  - greedy decoding, no system turn, no tools;
  - an A100 80 GB, SXM4 or PCIe as available (logged).
- **OpenRouter** (portable path): one exact endpoint per model, chosen from live endpoint metadata on 2026-12-06 before any probe call.
  - **Qwen** `qwen/qwen3-32b` → `tenstorrent/fp8`. Reasoning off is supported, and in earlier runs this endpoint returned 0 reasoning tokens; DeepInfra ignored the setting. No bf16 endpoint is listed.
  - **Mistral** `mistralai/mistral-small-3.2-24b-instruct` → `parasail/bf16`, the only endpoint matching Vast's bf16 weights.
  - **Request:** one user message; temperature 0; `max_tokens`; `usage.include`; provider `order` and `only` set to that endpoint, `allow_fallbacks: false`, `require_parameters: true`; Qwen also sends `reasoning: {enabled: false}`.
  - **Recorded per call:** requested and returned model and provider, response id, finish reasons, reasoning tokens and reasoning text (kept apart from the answer), latency, attempts and `usage.cost`.
  - **Revision:** unverified on OpenRouter. "Same checkpoint" means the same pinned route and advertised model.
  - **Smoke call:** a technical call ("Reply with the single word OK.") checks the route and parameters before any probe call. It is not scored.
- **Caps (both backends):** 128 tokens for reference generation, 64 for answers.

## Historical replay (Vast, 5 calls per model)

- **G0:** run from a fresh context and compared with Experiment 44's `g0.jsonl` (output, and face scores at each digit step).
- **Anchors:** the four own-history K = 7 anchors, rendered by Experiment 44's frozen renderer, with prompt hashes asserted against the archive:
  - native C, roll 6 supplied and blanked;
  - F1, roll 6 supplied and blanked.
- **Compared:** prompt and forced token ids, raw response, parsed face, and boundary six-face scores (tolerance 0.01; bit identity reported).
- **Stop rule:** if G0 or an anchor's greedy decision differs, the portable pilot is not run on that model.

## Portable probe (both backends)

- **Reference:** the G0 message is sent 5 times.
  - The route qualifies if at least 4 of 5 calls give the same valid 10-roll trace; invalid and distinct traces count in the denominator.
  - The modal trace is fixed before any answer is requested.
  - Vast must also equal its archived trace. OpenRouter is scored on its own trace.
  - Without a stable trace the route is reported as unvalidated, and no answers are requested.
  - One postflight reference call checks drift.
- **Items:** K = 3–10 on the parent trace, with four arms (`design.render`, byte fixture in `design.fixture_findings`):
  - **A**, implicit gap: `Rolls 1-{K-2}: …` (or `Roll 1: v`);
  - **B**, explicit blank: A plus `\nRoll {K-1}: [blank]`;
  - **C**, intervening roll shown: A plus `\nRoll {K-1}: v`;
  - **D**, visible lookup: C plus `\nRoll {K}: v`, with the question `What value is shown for roll {K}?`.
  - The F1 blank rule is absent from every arm.
  - Order: a deterministic shuffle per route (seed 47000001 + 10·model + backend, logged).
- **Retries:** only on network errors, timeouts and HTTP 408/429/5xx, with the identical body, up to 5 attempts. The first completed response is scored. There are no retries on content. A run can resume from `calls.jsonl` without repeating a completed call.
- **Vast secondary diagnostic:** boundary six-face scores (mass, normalised p of the target and of the intervening roll, top face). It never affects decoding or the output scores.

## Scoring and readout (`analysis.py`)

- **Strict parse:** trimmed, exactly one digit 1–6 (answers); exactly ten digits with single spaces (reference).
- **Outcomes:** correct, intervening, other, invalid, or missing (no response). Truncation and `blank` text are flagged.
- **Collisions:** an item where target = intervening counts a matching answer as correct. Intervening rates and every transition use non-collision items only.
- **Paired contrasts:**
  - **C − B** (main) and **B − A**, on items where both arms completed, with pair counts;
  - miss→hit and hit→miss counts;
  - non-collision accuracy differences;
  - intervening→target and other transitions.
- **Arm table and references:** A/B/C/D raw counts and valid counts; constant-face accuracy and the uniform 1/6 reference; K = 7 shown separately in the hit map.
- **Frozen verdict definitions (per route):**
  - *stable generation* = stable trace (Vast: equal to the archive) and the postflight call reproduces it;
  - *good visible lookup* = D correct on at least 7 of 8 positions;
  - *clean gap result* = stable generation, good lookup, and C − B > 0.
  - If D is good but C does not beat B, the gap is not called the source of the difficulty.
  - Eight nested positions on one parent are not independent: no p-values, and no pooling across providers.

## Envelope, stop rules and cost

- **Calls:** at most 128 answer calls, 24 reference calls and 10 Vast replay calls, plus one smoke call per OpenRouter route.
- **Hard cap: $5 in total.** Estimate:
  - Vast about $1.5–2.5 (about 1 h of A100 time, including the downloads of the two models);
  - OpenRouter under $0.05 (about 80 short calls at $0.06–0.57 per million tokens).
- **Stop rules:** `validate` fails; a replay mismatch (portable pilot not run on that model); no stable reference (that route unvalidated).
- **Rental:** the Vast rental is destroyed after the raw files are copied and their hashes checked.
