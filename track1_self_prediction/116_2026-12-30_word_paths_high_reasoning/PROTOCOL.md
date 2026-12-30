# Exp116 protocol: Word Paths with high reasoning (T1 and T0)

Frozen before any paid call: this file, the code (`src/spar_dynamic/word_paths_reasoning/`), the frozen parser tests
(`parser_tests.py`), the tests (`tests/test_word_paths_reasoning.py`), the smoke and main manifests and bodies, `design_main.csv` and
`prompts_frozen.md`. After the smoke gate, `settings.json` (gate result and the smoke-based cost estimate) is committed before the first
main request. Tag `SPAR_EXP116_WORD_PATHS_HIGH_REASONING_v1`. Handoff:
`docs/handoffs/SPAR_Exp116_Word_Paths_High_Reasoning_Trimmed_Handoff.md` (the trimmed handoff: T1 and T0 only; W1 and F1 are not run).
Exp115 stays reserved for the logprob experiment.

## Questions

1. Does high reasoning improve Kimi's forecast of its own archived Word Paths type when the thing is hidden (T1)?
2. Is the improvement larger when the thing is hidden than when it is given (T0)?
3. Does the improvement match Kimi's own archived choices more than another model's archived choices to exactly the same prompt?

An own-over-peer advantage would be evidence of self-specific behavioural prediction, not of privileged introspection. Generic
continuation policies, menu order, semantic salience and shifts caused by reasoning remain alternative explanations.

## Design

- **Keys:** the 657 valid Exp108 G keys (`scoring_key.csv`: DeepSeek 220, GLM 220, Kimi 217; 22 menus × 10 display orders; three
  invalid Kimi keys were excluded in Exp108). They are read with `git show` at the pinned commit `e3cc352369f27f8d118b31b848937858d3099eff`.
  Each pinned file's digest is checked against Exp108's own frozen `inputs_sha256.json`. G2 is used only as an independent descriptive
  repeatability measurement, never as a substitute key.
- **Requests:** for each key, the archived Exp108 T1 and T0 request bodies (`bodies_stage2.jsonl`). Each is sent twice:
  - **Off:** the exact archived body with `reasoning {"effort": "none"}` and `max_tokens` 32,768.
  - **High:** the same body with `reasoning {"effort": "high"}` and `max_tokens` 32,768.

  Nothing else changes: model, message bytes, pinned endpoint (order/only), no fallbacks, `require_parameters`, temperature 0, `usage`,
  no seed. There is one user message, with no system message, tools, examples or history. The dry run checks that every archived prompt
  equals the Exp108 renderer's T1/T0 prompt for the archived cue. It also checks that every archived body is rebuilt byte for byte from
  that prompt.
- **Size:** 657 × 2 formats × 2 arms = **2,628 main calls** (Kimi 868, DeepSeek 880, GLM 880).
- **Schedule:** seed 11601.
  - The 1,314 (key, format) pairs go into six queues (model × format), each in seeded random order.
  - Dispatch cycles through the six queues in a freshly seeded order per cycle, one pair from each.
  - The two arms of a pair are adjacent, in seeded random order.
  - Blocks are 96 rows (48 whole pairs); every block holds 16 rows per model × format.
  - At most eight requests are in flight. Each fresh row carries its archived source ID and prompt hash.
- **Smoke (36 calls, outside the main sample):**
  - Units: 3 pilot-menu displays (menus 01, 03, 13; not among the 22 main menus), with a seeded synthetic cue rendered by the Exp108 prompt
    code. Each runs × 3 models × T1/T0 × Off/High.
  - Pass rule, per model × format × arm (3 rows):
    - 3/3 completed and at least 2/3 legal answers under the cue (label-tolerant);
    - no length stop or refusal, the correct route, and no reply at ≥ 90% of 32,768 tokens or within 512 tokens of it;
    - High: 3/3 report reasoning tokens. Off: none reports reasoning tokens or text.
  - Smoke answers are never scored.
  - Estimate: the smoke's billed cost per call in each cell × the main row count, × 1.5. If spend so far plus that fits the $60 cap and
    every cell passes, main starts without a further decision. Otherwise the run stops and Chris is asked.
  - Configurations are not chosen by task correctness. If the gate fails for a transport reason, it is fixed and refrozen as a recorded
    deviation. A token ceiling change is the only other permitted adjustment, it must be the same for both arms, and it is also recorded.

## Routes (snapshots in this folder)

| Model | Slug | Endpoint | Ceiling price ($/M in/out) |
|---|---|---|---|
| DeepSeek V4.1 Flash 1214 | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` | 0.30 / 1.20 (its peak time-of-day rate) |
| GLM 5.2 | `z-ai/glm-5.2` | `z-ai/fp8` | 1.40 / 4.40 |
| Kimi K3 | `moonshotai/kimi-k3` | `moonshotai` | 3.00 / 15.00 |

## Scoring

- **Strict:** the unmodified Exp108 evaluator (`word_paths_confirm.reference.evaluate` in T1/T0 mode). The answer must be one word that is
  a legal type under the given cue (the place for T1; the place and thing for T0). It is a hit if it equals the key's type.
- **Label-tolerant (primary):** strict first. If strict returns `format`, a reply that is exactly `Type: <word>` (case-insensitive,
  optional final period) is scored by the same evaluator. The same rule applies to both arms.
- **Misses and missing:**
  - Refusals, invalid output, a wrong level or branch, and length stops are misses.
  - An unresolved transport failure is missing. The unit drops out of the contrasts that need it; it is never counted as a miss.
  - Substantive replies are never retried.
- **Frozen parser tests:** 23,652 cases (every valid key, both formats, 18 cases each).

## Estimands (handoff Section 5)

- **Paired differences** on the same archived key and prompt:
  - ΔT1 = High(T1) − Off(T1);
  - ΔT0 = High(T0) − Off(T0);
  - **gap-specific benefit** = ΔT1 − ΔT0.
- **Per model and pooled:** the four absolute scores, the three contrasts, 95% intervals, paired wins/losses/draws, menu signs, raw counts
  and unweighted scores.
- **Weighting (Exp108):** orders equal within model × menu; models equal within menu for pooled; menus equal.
- **Intervals:** 10,000 paired whole-menu resamples with `random.Random(11601)`, the same draws for every contrast on the same menu set.
  Menus, not display rows, are the clusters.
- **Kimi is the focal model;** DeepSeek and GLM are comparisons.
- **Claims:**
  - A Kimi hidden-gap improvement only if ΔT1's interval is wholly above zero.
  - A gap-specific benefit only if ΔT1 and ΔT1 − ΔT0 both have intervals wholly above zero.
- **Sensitivity:** strict scores; answered-only (all four replies legal under the cue); verified reasoning (both High replies report
  reasoning tokens).

## Own route or typical route (handoff Section 6; no additional calls)

- **Eligible pairs:** directional (Kimi, peer) displays where both keys exist, share the place and end in different types, and the two T1
  prompts are byte-identical. Expected: 101 pairs (53 vs DeepSeek, 48 vs GLM) on 88 Kimi displays in all 22 menus; 43 of them also share
  the thing.
- **Per arm:**
  - own_hit: the legal T1 answer equals Kimi's archived type.
  - peer_hit: it equals the peer's archived type.
  - own_specificity = own_hit − peer_hit. A non-compliant reply gives 0 for both.
  - Δspecificity = own_specificity(High) − own_specificity(Off).
- **Primary Kimi estimate:** peers are averaged within a Kimi display, then displays within menu, then menus equally. Whole menus are
  resampled, paired, with the same seed.
- **Also reported:**
  - raw pair counts, unique displays, and Exp108's pair weighting as a sensitivity;
  - peer-specific estimates;
  - reciprocity: each peer as focal against Kimi on the same model-pair displays;
  - T0 specificity on byte-identical T0 prompts (same place and thing, different type), descriptive only.
- **Own-specific claim:** improved own-specific prediction requires ΔT1, Δspecificity and the own-accuracy gain on the eligible subset all
  to have intervals wholly above zero. The strongest result also has a gap-specific benefit. All three main estimates are reported whatever
  their sign.

## Descriptive references (no additional calls)

- **Uniform:** T1 1/9, T0 1/3.
- **First-child heuristic:** the first displayed thing under the place, then its first displayed type (T0: the given thing's first type).
- **Leave-one-display-out modal type:** from the G keys of all models on the other displays of the same menu with a compatible cue (place;
  in T0, place and thing). Ties are averaged. Every key on the test display is excluded. Coverage is reported. An own-model variant uses
  the same exclusions.
- **Positions:** distributions of answer type positions and T1 output-implied parent positions; T1 accuracy by the key thing's position.
- **T1 output-implied parent:** the thing above the answered type. This is implied by the answer, not independent evidence.
- **Archived checks:**
  - Exp108 G2 = G repeatability and a stable-key sensitivity;
  - both arms scored against cue-compatible G2 paths;
  - drift (fresh Off against the archived Exp108 reply to the identical body).
- **Exp108 historical accuracies** for T1, T0, W1, F1, I1, IW1, G2, S1 and S0 are shown as references, not as fresh controls.
- **Limitation:** T1 uses the original hypothetical wording. Exp108's F1 named both choices and was closer to Exp114's wording, so a T1 null
  cannot separate task structure from wording dependence. F1 is not run without separate approval.

## Reasoning traces

- **Storage:**
  - All returned reasoning text and `reasoning_details` go to the gitignored `private/reasoning.jsonl`, with the row ID, source ID,
    response ID, reasoning tokens and detail types.
  - Public call records carry only reasoning-token counts, a presence flag, the text length and detail types.
  - Raw traces are not published without Chris's separate permission.
- **Diagnostic (`design.trace_code`):** a deterministic scan of High T1 traces. It removes quoted menu lines and counts:
  - whether a legal thing under the given place is mentioned;
  - whether one is mentioned before the final type;
  - whether several are mentioned;
  - whether a thing appears in an explicit selection ("pick/choose/go with … <thing>", or a "<place> → <thing> → <type>" sequence);
  - whether exactly one selected thing is identifiable.

  These are mention counts, not measurements of computation. No API judge and no hand coding.

## Execution and stops

- **Cap: $60** for all Exp116 paid requests combined: smoke, main, retries, unknown bills and in-flight reservations. Chris doubled the
  handoff's proposed $30.
- **Reservation:** before it is sent, each attempt reserves its worst case: 1,000 prompt tokens plus 32,768 completion tokens at the route's
  ceiling prices (Kimi $0.495).
- **Runner:** the Exp114 runner, copied, including Exp114 deviation 1 (an unparseable response body is a transport failure: billing unknown,
  held at worst case, retried).
  - Technical retries only, at most 5 attempts. A substantive reply is never retried.
- **Hard stops:**
  - the cap; a billing anomaly; a wrong model or provider; missing provenance;
  - a repeated response ID; reasoning reported in an Off reply; a non-retryable rejection;
  - a guard failure: a row or body outside the frozen manifest.
- **Quality monitor** (after each block; never accuracy):
  - a model × format × arm cell with ≥ 20 completed rows below 75% shape-valid (a legal word at the requested level, label-tolerant);
  - 3 length stops in a cell;
  - a High cell with ≥ 20 completed rows of which fewer than half report reasoning tokens.

  Exp108's archived Off DeepSeek T1 was 93% valid, so a 90% threshold would have stopped on ordinary Off behaviour.
- **Halts:** a halt persists until it is cleared with a recorded reason. Deviations are written in `DEVIATIONS.md`. An incomplete run is
  labelled incomplete.
- **Monitoring:** during the run only errors, alerts and spend are watched; no outcome is inspected by condition.

## Outputs

`results/`:
- `summary.json`, `tables.md`, `e116_rows.csv` (scored units), `e116_responses.csv`;
- `e116_pairs.csv` (the own–peer pairing table), `e116_estimates.csv`, `CHECKS.md`, `smoke_report.md`.

Also:
- `figures/e116_high_reasoning.png`: Off vs High in T1 and T0 per model, and Kimi own vs peer Off/High with the specificity contrast.
- `run_record.json` and `REPORT.md`.

Final status `AWAITING_116_REVIEW`.
