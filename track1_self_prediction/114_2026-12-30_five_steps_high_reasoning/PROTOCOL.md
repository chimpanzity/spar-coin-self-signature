# Exp114 protocol: Five Steps with high reasoning (can deliberation close the Roll Gap?)

Frozen in two parts. Part A (this file, the code, parsers, tests and the smoke manifest) is frozen before any paid call. Part B
(`settings.json`, `manifest_main.json`) is frozen after the smoke gate and before the first main request. Tag
`SPAR_EXP114_FIVE_STEPS_HIGH_REASONING_v1`. Handoff: `docs/handoffs/SPAR_Exp114_Five_Steps_High_Reasoning_Final_Revised_Handoff.md`
(v2, label-tolerant scoring). Code: `src/spar_dynamic/five_steps_reasoning/`. Tests: `tests/test_five_steps_reasoning.py`.

## Question

Exp111 found that models repeat their own five-step sequences well (Redo) but predict their own step 4 poorly when step 3 is hidden.
Does giving the model high reasoning effort, with ample output budget, improve that one-item forecast? This tests available reasoning
effort. It is not a privileged-self-access test: an improvement could come from ordinary private continuation or simulation.

## Design

- **Questions:** the 771 archived Exp111 forward Hidden request bodies (`bodies_stage2.jsonl` at `95a4bd6`, SHA-256 `80612b94…`): 100
  dice and 157 places contexts × 3 models. These are all 36 ordered endpoint pairs per task, including identical endpoints. Step 2 is
  disclosed, step 3 hidden, and step 4 is the target.
- **Arms:** Off = the exact archived body with `reasoning {"effort": "none"}`. High = the same body with `reasoning {"effort": "high"}`.
  Both arms use the same `max_tokens` L within a model. Nothing else changes: model, message bytes, pinned endpoint (order/only), no
  fallbacks, `require_parameters`, temperature 0, `usage`, and no seed. There is no `reasoning.max_tokens`, no system message, no
  instruction to think, and no format forcing. Both arms are collected fresh and interleaved: each (context, model) pair has its two arms
  adjacent, in random order, in the same seeded block of 96.
- **Order:** dice first (600 rows), then places (942). Places starts only after every dice row is complete.
- **Ground truth:** the 4,283 valid archived Exp111 Stage 1 paths (reasoning off, temperature 1): 2,160 dice and 2,123 places. No new
  generation. Each forecast is scored against every valid path of that model with the same endpoints and step-2 cue.
- **Routes:**

  | Model | Slug | Endpoint | Ceiling price ($/M in/out) |
  |---|---|---|---|
  | DeepSeek V4.1 Flash 1214 | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` | 0.30/1.20, its peak rate |
  | GLM 5.2 | `z-ai/glm-5.2` | `z-ai/fp8` | 1.40/4.40 |
  | Kimi K3 | `moonshotai/kimi-k3` | `moonshotai` | 3/15 |

  The 2026-12-30 snapshots list maximum completions of 393,216, 131,072 and 943,718 tokens, with `reasoning`, `temperature` and
  `max_tokens` supported.

## Parsers (frozen; the same for both arms, all models and both tasks)

- **Strict:** the unmodified Exp111 F_hidden parser (`five_step_design.parse_answer`), exactly one legal option.
- **Label-tolerant (primary):** strict first. If strict rejects, the whole visible content, with outer whitespace stripped, must fully
  match `Roll\s+4\s*:\s*([1-6])` (dice) or `Period\s+4\s*:\s*(bakery|museum|park|library|harbor|market)` (places), case-insensitive.
- **Never accepted:** prose, several options, wrong step numbers, a listing of step 3, several labels, refusals or length stops.
- **Shared conditions:** both parsers run only on `finish_reason = stop`, non-refused, non-empty final content. Reasoning text is never
  parsed.
- **Recorded per reply:** strict and tolerant status and answer, and whether the label was the only rescue.
- **Archive reparse:** reparsing the archive reproduces the published strict figures (dice Hidden 21.1%, places 28.8%, Redo 71.7%/55.9%).
  Nine Kimi forward-dice and one Kimi places Hidden replies are rescued by the label rule. Under the tolerant parser, archival dice Hidden
  is 21.4%.

## Smoke test (engineering gate, not scored)

- **Contexts:** 6 dice and 6 places contexts in seeded hash order (seed 114), with distinct endpoint pairs and distinct cue values.
  They are listed in `manifest_smoke1.json` and were chosen without reference to answers.
- **Calls:** both arms × 3 models at L = 32,768, 72 calls with `e114|smoke1-…` IDs. These are never used as main outcomes.
- **Pass per model × task × arm:**
  - 6/6 completed;
  - 6/6 usable under the label-tolerant parser;
  - no length stop;
  - the correct returned provider;
  - no reply at ≥ 90% of L or within 512 tokens of it;
  - High: 6/6 report reasoning tokens;
  - Off: no reasoning tokens or text.
- **Eligibility:** a model × task cell enters the main study only if both arms pass.
- **Escalation:** for a model with length or near-cap problems, one escalation round (`smoke2`, L = 65,536) repeats the same contexts
  for that model; its L applies to both arms. A model that still fails, rejects settings, or cannot show reasoning is reported, not
  replaced.
- **Further approval needed:** any bounded-reasoning alternative is a separate arm and needs Chris's approval.

## Main run and failure handling

- **Requests:** each row is sent once. Transport failures are retried under the ledger's unknown-billing rules. Wrong, malformed,
  refused or length-stopped answers are never regenerated.
- **Hard stops:**
  - the $60 cap (worst-case reservation of 1,000 prompt tokens plus L output tokens at ceiling prices, per attempt in flight);
  - a billing anomaly;
  - wrong route or model;
  - missing provenance;
  - a replayed response ID;
  - a non-retryable rejection;
  - any reported reasoning in the Off arm.
- **Quality pauses** (checked after each block; never on accuracy):
  - a model × task × arm cell with ≥ 20 completed rows below 90% label-tolerant valid;
  - 3 length stops in a cell (each length stop is logged as an alert);
  - a High cell with ≥ 20 completed rows of which fewer than half report reasoning tokens.
- **Private reasoning text:** returned reasoning text is written only to `private/reasoning.jsonl`, which is gitignored and never
  committed or pushed. Public raw records carry only `reasoning_present`, `reasoning_chars`, token counts and detail types.
- **Dice report before places:** the dice result is written up and committed before places starts. Chris authorized running the full
  study without stopping for approval, so places follows directly after the dice report is committed.

## Analysis (pinned Exp111 scorer; paired)

- **Scorer:** `five_step_design.score`, `pair_values` and `interval`, unchanged. Each arm's answers replace the F_hidden predictions.
  Archived Written answers and all Stage 1 paths are unchanged.
- **Weighting:** models are weighted equally within an endpoint pair, and pairs equally.
- **Differences:** High − Off is a paired difference within pairs, with 10,000 whole-endpoint-pair resamples (seed 111).
- **Primary:** High − fresh Off, label-tolerant, intended-treatment, separately for dice (the main result) and places, pooled over
  complete eligible model cells and by model.
  - Refusals, malformed or empty finals and length stops count as misses.
  - Transport failures and unqueried rows are absent.
  - A pooled result with fewer than three models is labelled as such.
- **Secondary and diagnostic:**
  - **Strict:** the same contrast under the strict parser, with rescued-label counts.
  - **Gap:** Redo − High and Redo − Off on the same-cue-partner support.
  - **Archival comparisons:** fresh Off − archival Off, paired, tolerant with tolerant and strict with strict. Archival Written is
    shown descriptively.
  - **Intrusion:** on paths whose real steps 3 and 4 differ, the shares of forecasts that are middle-only, target-only, other or
    invalid, High − Off paired. A separate unweighted diagnostic compares forecasts with the middle and target of the archived Written
    replies.
  - **Answered-only:** contexts where both arms gave a valid final.
  - **Verified-reasoning subset:** High rows that report reasoning tokens.
  - **Quality:** valid rates, statuses, length, reasoning tokens, ceiling use, latency and cost.
- **Trace coding:** up to 20 available High traces per model × task (seed-114 hash order, blind to correctness), coded by the frozen
  rule-based `design.code_trace`:
  - enumerated: commits to one step-3 value and mentions step 4;
  - jumped: discusses step 4 with no step-3 commitment;
  - other.

  Only aggregate counts are published. The codes are descriptive and are not a measurement of inner computation.

## Interpretation limits

The ground-truth paths come from reasoning-off generation, so this measures prediction of ordinary off-policy behavior with extra
reasoning available. High reasoning may also change what the model would generate. Every model predicts itself, so there is no
self-versus-other comparison. No logprobs are used; that question is reserved for Exp115.

## Budget

The cap is **$60** for all Exp114 paid requests combined, including in-flight reservations. Main cost is estimated from actual smoke
usage per model × task × arm, with a 1.5× margin, and recorded in `settings.json` before the main freeze. If the estimate does not fit,
full dice cells take priority.

Status after analysis: `AWAITING_114_REVIEW`.
