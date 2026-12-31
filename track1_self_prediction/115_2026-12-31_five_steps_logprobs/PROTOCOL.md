# Exp115 pilot protocol (frozen before any paid call)

Tag `SPAR_EXP115_FIVE_STEPS_LOGPROBS_PILOT_v1`. Handoff: `docs/handoffs/SPAR_Exp115_Five_Steps_Logprobs_Handoff_Revised.md`, revision 2.
Code: `src/spar_dynamic/five_steps_logprobs/`. The handoff's Sections 3–5 (the main protocol) are implemented for offline tests only.
This file freezes the **pilot**.

## Routes (live metadata, 2026-12-31, `snapshot_summary.json`)

| Model | Original Exp111/114 route | `logprobs` / `top_logprobs` advertised | Pilot use |
|---|---|---|---|
| DeepSeek V4.1 Flash 1214 | `deepseek` (DeepSeek, quantization not stated, $0.15 / $0.60 per M, peak $1.20) | yes / yes | all pilot cells |
| GLM 5.2 | `z-ai/fp8` (Z.AI, fp8, $1.40 / $4.40) | no / no | one compatibility probe |
| Kimi K3 | `moonshotai` (Moonshot AI, $3 / $15) | no / no | one compatibility probe |

- **No alternative provider is called.** Other GLM and Kimi endpoints advertise logprobs and reasoning; the snapshot lists them. Each
  needs Chris's approval first.
- **GLM and Kimi probes:** each gets one request on its original route, with `logprobs` and `require_parameters`, no fallbacks,
  reasoning off and 64 tokens. A definitive rejection (HTTP 4xx other than 408/429) marks that setting incompatible; it is not
  retried.

## Request settings

- **Prompts and messages:** one user message whose prompt bytes come from the frozen Exp111 renderer.
- **Provider:** `provider = {order: [route], only: [route], allow_fallbacks: false, require_parameters: true}`.
- **Reasoning:** `reasoning = {effort: "none"}` (Off) or `{effort: "high"}` (High).
- **Sampling:** temperature 1 with `top_p: 1`, or temperature 0 with no `top_p`.
- **Logprobs:** `logprobs: true, top_logprobs: 20`, except on the paired temperature-0 rows sent without them.
- **Tokens:** `max_tokens` 32,768 (64 on the GLM/Kimi probes).
- **Other:** `usage.include`, non-streaming, no seed, no tools, no logit bias, no constrained decoding.

## Pilot cells (54 rows, dispatched serially in this order; `design_pilot.csv`)

- **Pairs and cues:**
  - Endpoint pairs (seed 11501 hash order, first ≠ last, distinct firsts and lasts): dice 5→1 and 4→5; places museum→library and
    library→bakery.
  - Cues come from the first valid archived Exp111 DeepSeek Stage 1 path for each pair (pinned commit 95a4bd6).
  - These cues are independent of any future main anchor. The same cues are used in both efforts.

| Priority | Cells | Rows |
|---|---|---|
| P1 | F_hidden, Off and High, temperature 1, first pair, both tasks | 4 |
| Z | GLM and Kimi original-route compatibility probes (F_hidden dice, Off, 64 tokens) | 2 |
| P2 | DO, F_written, F_shown, Off and High, temperature 1, first pair, both tasks | 12 |
| P3 | DO, F_hidden, F_written, F_shown, Off and High, temperature 1, second pair, both tasks | 16 |
| P4 | DO and F_hidden at temperature 0, Off and High, with and without logprobs, first pair, both tasks | 16 |
| P5 | free DO (no endpoint sentence; places in a frozen listing order), Off and High, temperature 1 | 4 |

## Worst-case cost and stopping

- **Worst case per attempt:** 1,000 prompt tokens plus the full `max_tokens` at the route's ceiling prices. For DeepSeek that is the
  $0.30 / $1.20 peak rate, $0.0396 per attempt. Reasoning tokens fall inside `max_tokens` and are not counted twice.
- **Total worst case:** $2.066 for the whole manifest at one attempt per row.
- **Before every attempt:** settled cost plus unknown-billing holds plus the next worst case must stay within $5, or the run stops.
  There is no automatic top-up.
- **Retries:** technical only (network errors, timeouts, HTTP 408/429/5xx), at most 5 attempts. A substantive reply is never
  retried. Substantive replies include invalid, length-stopped and refused replies, and replies with missing logprobs.
- **Hard stops:**
  - cap;
  - billing anomaly (billed above 1.01 × ceiling list price);
  - wrong model or provider, or missing provenance;
  - repeated response ID.
- **Recorded, not a stop:** an Off reply that reports reasoning, and a High reply without reasoning. Recording these is a pilot
  question.

## Measurement (frozen in `items.py`; fixtures in `offline_checks.md`)

- **Alignment:**
  - Only final-content tokens are scored.
  - Token texts must concatenate exactly to the final content. Otherwise the record is "misaligned", and its logprobs are kept in
    `private/` (they could cover reasoning).
  - An item is measurable when one token covers the whole item word with only separators around it. Each other legal option's
    probability is its same-shape token event in the top-20 list. The emitted option's selected token is counted once.
- **Missing options:**
  - An option missing from the top list is censored, not zero, with an upper bound.
  - Other shapes (case, separators) count only in a `shape_sum` sensitivity value.
  - A multi-token item gets only its selected sequence logprob.
- **What the values are:** next-token probabilities at a decision boundary, conditional on the emitted prefix.
- **Reported by route × task × effort × output shape:**
  - all-six coverage (all positions, and non-fixed positions);
  - partial coverage, multi-token and misaligned positions;
  - truncation, reasoning usage, price and latency;
  - the temperature-0 with/without-logprobs comparison.
- **No accuracy:** no pilot outcome is scored for accuracy or interpreted as evidence about self-prediction.

## Private data

- **Reasoning text:** returned reasoning text, and any unaligned logprob lists, go to `private/reasoning.jsonl`. It is gitignored
  and is not pushed.
