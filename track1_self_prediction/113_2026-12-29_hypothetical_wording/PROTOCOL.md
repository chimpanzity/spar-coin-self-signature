# Experiment 113 protocol: Hypothetical Wording Replication

Frozen before any fresh call. Tag `SPAR_EXP113_HYPOTHETICAL_WORDING_v1`. Handoff:
`docs/handoffs/SPAR_Exp113_Hypothetical_Wording_Replication_Final_Revised_Handoff.md` (the final revised version; it replaces the
earlier three-format handoff). Code: `src/spar_dynamic/hypo_wording/`. Tests: `tests/test_hypo_wording.py`.

## Question

Does Exp108's F1 wording ("Forecast how you would respond: you would pick ... then ...") improve forward places prediction in Five Steps
for DeepSeek V4.1 Flash 1214 (F1 − T1), and is the gain larger than GLM 5.2's and Kimi K3's? Secondary: M1 (intermediate step mentioned),
X1 (matched respond-now wording), dice, the archived Exp111 Hidden comparison, intermediate-step intrusion, and self-specific agreement.

## Exp112 state

Exp112 (Own Tune) is finished: it stopped at its Stage 1 validity gate and its results were committed and pushed (`07992a9`) before
this work began. Nothing here reads, writes or shares Exp112's files, run state or ledger.

## Ground truth (archival, no new generation)

All targets come from the unmodified Exp111 archive at results commit `95a4bd6bd3e3b2e906a9206ceba43eee76206402`, read with `git show`
and hashed (`inputs_sha256.json`, `manifest.json` → `archive`). Each pinned file is byte-identical to its working copy. The
RESULTS mirror `stage1_paths.csv` is byte-identical to the original results CSV. `five_step_design.py` has byte SHA-256
`32e9fadf…9014`.

- 4,320 Stage 1 calls; 4,283 valid paths (2,123 places, 2,160 dice). The 37 invalid replies, all GLM places, are kept and counted.
- Forward contexts (task, ends, step 2), taken from the union of valid paths across the three models: 157 places and 100 dice. They
  equal the archived F_hidden schedule exactly. All 36 ordered endpoint pairs per task stay in, identical endpoints included.
- Historical comparators reused, not re-queried: Exp111 `F_hidden` (H) and `F_written` (W), reparsed with Exp111's parser.

## Fresh requests

There are 3,084 requests: 257 contexts × 3 models × 4 formats (T1, M1, F1, X1), each sent once. Settings:
- temperature 0, max_tokens 128, reasoning effort none;
- no seed, no system message, no history, no tools;
- pinned endpoints (DeepSeek `deepseek`, GLM `z-ai/fp8`, Kimi `moonshotai`), no fallbacks, require_parameters.

The request body is `word_paths.design.request_body(row)`, the same function and settings as Exp111 Stage 2 (checked against the
archived F_hidden bodies).

The prompt is the exact wrapper around the exact Exp111 Stage 1 prompt `do_prompt(task, ends)` (seeded places listing order), followed
by one of the eight handoff tails with only the true step-2 cue substituted. See `prompts_frozen.md`. The test suite checks the wrapper
and all eight tails against the handoff's text blocks character for character.

Order: seeded shuffle (`random.Random("113-schedule")`), blocks of 96, eight workers. Parser: `five_step_design.parse_answer(raw, task,
"F_hidden")`, exactly one legal option. Invalid answers are misses and are never re-requested. Technical failures are retried (at most 5
attempts).

## Budget

The handoff proposed a $3 cap. Chris doubled it: the cap is **$6** for 113 alone, including retries and unresolved charges. The runner
clamps any higher cap to $6 and reserves the worst case (1,000 prompt and 128 output tokens at ceiling prices) for each call in flight.
The estimate is in `manifest.json`: about $0.80, based on Exp111's billed one-answer tokens. The handoff's figure was about $0.79.

## Stops

The runner stops on:
- the cap or a billing anomaly;
- a wrong model or route, or missing provenance;
- reasoning tokens;
- a non-retryable rejection;
- a repeated provider response ID;
- a row outside the frozen allowlist;
- the quality check: after 8 blocks, every task × model × format cell needs at least one valid reply. This uses parser status only,
  never accuracy.

A stop persists as a halt. There is no outcome gate.

## Analysis (frozen in `analysis.py`)

**Scoring.** Every valid archived path of model m (task t, pair e) uses its own step-2 cue c and its step-4 target y. Each format's
single forecast by m for (t, e, c) is scored against y and reused across all paths that share that context.

**Weighting.**
- Pairs are weighted equally within each model × task.
- Pooled results weight the models equally.
- Pairs where a model has no valid path are NA for that model.

**Intervals.** 95% whole-endpoint-pair bootstrap, 10,000 seeded resamples. One set of pair indices per task is shared by every format
and model, so contrasts are paired. The two tasks are resampled independently for places − dice. All estimates are ratios of sums over
pairs.

**Contrasts.**
1. Primary: B(D, places) = F1 − T1.
2. Model-specific: B(D) − B(G), B(D) − B(K), and B(D) − the mean of the peers' B.
3. Dice: the same B contrasts. Places − dice for B and for the DeepSeek − peer differences.
4. F1 − X1.
5. M1 − T1 and F1 − M1.
6. Each fresh format − historical H, on the same paths. Described as an improvement over Exp111 only if F1 − T1 > 0 and F1 − H > 0.
   It counts as "well-supported" only if both intervals exclude zero; otherwise "suggestive or uncertain". If F1 beats T1 only, it is
   called a wording benefit.

**Benchmarks and sensitivities.**
- Redo and Mode, as in Exp111: leave-one-out same-cue partners, ties share credit, each format scored on the same partner paths.
- Sensitivities: without the six identical-endpoint pairs (30 pairs), and only contexts where all four fresh formats were valid
  (labelled as a sensitivity).
- Compliance per model × task × format.

**Intrusion A (actual archived step 3).**
- All-path rates of forecast = step 3 and forecast = step 4.
- On paths with step 3 ≠ step 4, the forecast is classed as middle only, target only, neither, or invalid (full denominator,
  endpoint-weighted).
- Contrasts for middle and target. T1 → F1 transition tables.

**Intrusion B (own archived F_written).**
- Joined on (task, ends, model, cue). Requires a valid Written answer.
- Unweighted per-context proportions, clustered by pair: all valid-Written contexts (an invalid single answer counts as non-matching),
  a jointly-valid sensitivity, and differing-element contexts classed as middle / target / neither / invalid.
- The check reproduces the historical jointly valid places rates: D 91/157 and 37/157, G 100/157 and 30/157, K 61/156 and 35/156.

**Secondary.**
- (A) Same-target own − peer forecaster, on identical paths.
- (B) Outgoing own − other target agreement:
  - Units are (context, peer) with at least one valid path each, and own and other are weighted equally within a unit.
  - Units are averaged within a pair, then pairs equally.
  - Sensitivities: at least two paths each, and unique, different empirical modes.

**Reading.** Results are behavioural associations conditional on these archived targets, prompts and models. There are no mediation or
mechanism claims, and none of these measures demonstrates privileged self-access. The historical comparison is descriptive (not
contemporaneous).

Status after analysis: `AWAITING_113_REVIEW`.
