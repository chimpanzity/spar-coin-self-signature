# Experiment 117 protocol (frozen before any paid call)

Handoff: [`docs/handoffs/SPAR_Exp117_Own_or_Typical_Revised.md`](../../docs/handoffs/SPAR_Exp117_Own_or_Typical_Revised.md) (the revised protocol; it replaces both earlier Exp117 schedules). Companion check: [`docs/handoffs/exp117_menu_check.py`](../../docs/handoffs/exp117_menu_check.py). Code: `src/spar_dynamic/own_or_typical/`. Tag on completion: `SPAR_EXP117_OWN_OR_TYPICAL_v1`.

**Question.** Give GLM 5.2 and DeepSeek V4.1 Flash the same Word Paths menu. When both start at the same place but end at different types, their hypothetical (T1) forecast prompts are identical. Does each forecaster agree more with its own earlier choice than the other forecaster does? This is a behavioural test; a positive result cannot establish privileged introspection.

Not in this experiment: Exp115 (on hold), the Kimi Places order-reversal study, logprob calls, the old exp117_preflight.py and its generation.jsonl, any T0 arm.

## Sources and pins

- Pin: commit `6aec4b79482ffeba54c6ef30449388daa7a708d0` (HEAD at the start of Exp117; Exp116 results). Exp107's `menus_107.txt`, Exp108's `bodies_stage1.jsonl`, `bodies_stage2.jsonl` and `scoring_key.csv`, and Exp116's `e116_rows.csv` and `summary.json` are read from that commit with `git show`.
- Reused code, verified byte-identical to the pin: Exp107 `word_paths/reference.py` (renderer, `step_prompts`) and `design.py` (`request_body`, legal-tree parser); Exp108 `word_paths_confirm/reference.py` (`prompts()`, `evaluate`); 107d / 107c reference modules they import; Exp116 `word_paths_reasoning/design.py` (strict and label-tolerant parsers) and `runner.py` (copied in isolation into this package with only the row shape changed).
- Menus: Appendix A of the handoff saved as `menus_117.txt` (UTF-8, LF, one final newline), SHA-256 `9c9436917e429050614624db3ec353d868ccefacc72dd05cb04e35235c395628`. Loaded by a loader local to this package (`design.bank_from_text`; IDs '301'-'380' live only there). 80 menus x 10 orders = 800 displays, rendered with `step_prompts(bank, m, o)[5]`.

## Offline checks before any paid call (`offline_checks.md`)

Bank checksum and structure (240 unique places, none in menus_107.txt; three places x three things x three types; 39 distinct lowercase labels); 800 distinct displays with the companion script's prompt-set hash; no 117 place is a tree line and no 117 G message occurs in any earlier Word Paths body (107, 107b, 107c, 107d, 108, 116); pinned code identical; all 660 Exp108 G bodies and all 1,314 Exp108 T1/S1 bodies regenerate exactly through this package's prompt path; G, T1 and S1 equal the handoff templates on all 2,400 (display, place) cues; T1 and S1 are identical for every thing under the place (no thing or target revealed); schedule structure; scoring rules; the Exp116 retrospective table (43 displays, 18 menus; 14.4 / 22.9 / 36.1 / 9.7 / 8.6; matrix 47.2 / 22.7 / 11.1 / 32.4) and typical-choice counts (GLM 113: 33 vs 27; DeepSeek 121: 27 vs 27) reproduced by this package's own scoring code.

## Routes and settings

As in Exp116: DeepSeek V4.1 Flash 1214 via `deepseek`, GLM 5.2 via `z-ai/fp8`, Kimi K3 via `moonshotai` (Kimi chooses only). Live snapshots taken 2026-12-30 (`snapshot_summary.json`). Every call: one user message, no system text, tools, examples, history or seed; temperature 0; provider order/only pinned, no fallbacks, require_parameters, usage included. Requested and returned settings recorded per call. Seed 11701 is used only for scheduling and statistics.

## Stages

**Smoke (27 calls).** Exp107 menus 01, 03, 13; one seeded order each; one seeded synthetic place cue each (the same for both forecasters). 9 G-shaped calls (3 menus x 3 models, effort none, 128 tokens), 12 T1 (3 per forecaster and arm), 6 S1 High. Gate per model x condition x arm: 3/3 completed, at least 2/3 legal outputs, no length stop or refusal, correct endpoint; High: every reply reports reasoning tokens, none near the 32,768 ceiling; Off: no reasoning tokens or text. Answers are not scored or selected on. Smoke billing gives the cost estimate (x1.5 projection buffer) for both stages.

**Stage 1 (4,800 calls).** Every display x model, twice in independent conversations: labels G and G2 fixed in advance; one seeded random order interleaving models, displays and labels; blocks of 96. Effort none, 128 tokens, the exact G template. Parsed with the archived legal-tree parser. G is the immutable reference; G2 measures repeatability. No replacement for invalid keys or disagreements.

**Checkpoint (committed before any forecast is sent).** `results/checkpoint.md/json`, `reference_keys.csv`, `eligible_primary.csv`, `eligible_peer.csv`, and the Stage 2 manifest, bodies and design: sample sizes by menu, nominal and Kish-effective coverage, G2 agreement, peer-mode support (unavailable, single-peer, tied, unique, own type inside the mode). Gate: Stage 1 complete, at least 720 valid G keys for each of the three models, at least 60 primary displays on at least 40 menus. If the gate fails, the run stops and coverage is reported for review. No screening on effect size; no added menus. The Stage 2 estimate is rechecked (smoke billing x the frozen row counts x 1.5 plus spend so far must fit the cap).

**Stage 2 (2N + 2E calls).** T1 Off (effort none) and High (effort high) for every valid GLM and DeepSeek G key, with the original Exp108/116 T1 prompt and that key's place; 32,768 max tokens for both arms; the two arms of a pair adjacent, arm order counterbalanced within each forecaster (seeded half High-first). S1 High (Exp108 S1 verbatim, same place and display, 32,768 tokens) from each forecaster on each primary display, placed immediately before or after that forecaster's T1 pair (seeded, counterbalanced). Pair groups interleaved across the two forecasters in seeded order and cut into blocks of at least 96 rows without splitting a group. T1 and S1 user prompts are checked byte-identical across GLM and DeepSeek on each primary display.

## Runner safeguards (Exp116's)

Only frozen rows dispatch (row digest and body digest re-checked on every attempt); at most eight in flight; each attempt reserves its worst case (1,000 prompt tokens plus the full max_tokens at the ceiling price) including in-flight and unknown bills; retries only for technical failures (including an unparseable response body), at most 5 attempts; a substantive reply is never re-requested; hard stops on the cap, billing anomaly, wrong model or route, missing provenance, repeated response ID, reasoning in an Off call, non-retryable rejection, or the quality monitor (shape-valid share below 75% in a cell with at least 20 replies, three length stops in a cell, or fewer than half of a High cell reporting reasoning). Stops persist until cleared with a recorded reason. Returned reasoning goes to `private/reasoning.jsonl` (gitignored) and is never committed. No outcome is inspected by condition during the run; only errors and spend are monitored.

**Cap:** $20 for everything (Chris doubled the handoff's proposed $10).

## Scoring

Primary parser: Exp116's label-tolerant rule; strict parser as sensitivity. A forecast hits a key only if it parses as a single legal type beneath the given place and equals that key's final type. Wrong-level, off-branch, malformed, refusal and length-stop replies score 0 against both keys and stay in the denominator. Unresolved transport failures are missing (the display drops from statistics that need that reply). Scoring precedes any reading of traces.

## Analyses (frozen)

Inference for every statistic: displays averaged within menu, then menus equally; paired statistics are differenced within display first; 10,000 whole-menu bootstrap draws (95% percentile interval) and 100,000 two-sided menu sign flips with plus-one correction, numpy `default_rng(11701)`. Raw counts, menu counts, menu and unit wins/losses reported; flags for fewer than 20 menus, one menu carrying more than 25% of the absolute menu total, or a sign change on leaving one menu out.

**Primary.** Eligible display: valid GLM and DeepSeek G paths at the same menu, order and place with distinct final types. With g, d the GLM / DeepSeek key types and a, b their High T1 forecasts: U = [a=g] - [b=g], V = [b=d] - [a=d], A = (U + V)/2. Primary estimate: mean High A. Reported with the full 2x2 hit matrix, U, V, A and each forecaster's within-row own-minus-peer preference ([a=g]-[a=d], [b=d]-[b=g]).

**Fixed sequence.** (1) High A; (2) joint reciprocity: U and V each with a positive estimate, an interval wholly above zero and p < .05, joint p = the larger component p; (3) pooled High S. A step is tested only if the previous one passed (estimate > 0, interval above zero, p < .05); later results are reported as exploratory otherwise. No direction is claimed from the pooled interval alone; where one side alone is clear it is named descriptively.

**Peer benchmark.** For each T1 forecast, the other two models' valid G choices at the same menu and place on the other nine orders only (excluding the test order, all G2, the focal model and all forecasts), pooled. M = every tied maximum; no observations = unavailable; retained only when the focal G type is outside M. S = [forecast = own G type] - [forecast in M]/|M|. Reported by model for High, Off and High - Off with both components; pooled S averages displays within model x menu, then the two models equally within menus where both appear, then menus; each model also over all its supported menus. Sensitivity: both peers must contribute, their normalized frequencies averaged equally, unique mode required. Single-peer, tied-mode and unique-mode counts reported. The all-ties definition is checked against Exp116 (above).

**Secondary (planned, Holm over the two).** A(High T1) - A(Off T1) on identical displays; A(High T1) - A(High S1) with both absolute accuracies. All-key T1 accuracy and High - Off per model beside Exp116's historical values (no T0, so no gap interaction is inferred).

**Descriptive.** Repeatability (G2 vs G), High A on displays where both G2 paths repeat G, rescoring with G2 targets on primary displays where both G2 keep the common place and have distinct types (reversals retained; same-type ties counted); key positions (first / middle / last; same vs different things; A excluding displays where either key is the first type under the first thing); position-only benchmark (each forecaster's most frequent (thing position, type position) pair from its G keys in the other 79 menus, mapped into the supplied place, hits averaged over tied rules; its A on the identical primary sample and T1 High minus it). Valid-only paired estimates and both parsers. Reply-status and error counts.

**Not done.** No reading of traces before scoring; the optional Exp116 trace mention counts are not computed. Reasoning text stays private.

## Implementation decisions where the handoff is silent

1. The 720-key gate is applied to each of the three models (all three choose).
2. Peer support uses only Stage 1 G keys (never G2), as the handoff specifies.
3. The position rule is fitted on all of a forecaster's valid G keys in the other 79 menus (all ten orders), positions counted within the chosen place as displayed.
4. Blocks in Stage 2 close at the first group boundary at or after 96 rows.
5. Smoke T1 / S1 cues use a seeded place; the smoke thing is never used (T1 and S1 do not depend on it).

End status: `AWAITING_117_REVIEW`.
