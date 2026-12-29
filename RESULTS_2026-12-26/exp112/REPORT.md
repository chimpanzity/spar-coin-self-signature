# Experiment 112 report: Own Tune (stopped at the Stage 1 validity gate)

Status `STOPPED_AT_STAGE1_GATE_AWAITING_CHRIS`. Tag `SPAR_EXP112_OWN_TUNE_v1` (not created; see below). Freeze `4350787`. All numbers
come from `results/gate_report.md` and `results/gate_report.json`.

## Summary

- **Stage 1 (free generation) ran in full:** 1,320 of 1,320 calls, no retries, no failures, $0.257 billed.
- **The frozen validity gate failed for free places in two models.** The gate requires at least 90% valid replies per model × task ×
  temperature. DeepSeek had 127/200 valid at temperature 1 and 9/20 at temperature 0; GLM had 121/200 and 0/20. Kimi places and all dice
  cells were 100% valid.
- **No Stage 2 or Stage 3 call was sent,** as the handoff requires ("if validity fails, stop/report"). The preference labels
  (`labels.json`) were not frozen. **There is no result on the congruence question.**
- **The failures are prompt failures, not transport failures.** The free places prompt fixes no place, unlike Exp111's, which fixed the
  first and last. Two models often did not treat it as a choice:
  - **GLM** returned the menu itself: 74 of its 79 invalid temperature-1 replies, and all 20 at temperature 0, were the six places in
    listed order ("bakery, museum, park, library, harbor, market"). That is six items, not five.
  - **DeepSeek** often declined or reasoned in prose. 35 of its 73 invalid temperature-1 replies, and 9 of its 11 at temperature 0, said
    it "can't determine a unique schedule". Others were cut off at 128 tokens (6) or had the wrong number of items.
- **The valid places replies are dominated by the listing order.** Kimi's free path was the first five places in listed order ("bakery,
  museum, park, library, harbor") in 94.0% of temperature-1 replies. It was also the most common path for DeepSeek (31.5%) and GLM
  (22.3%). The handoff noted that a fixed listing may give positional bias; here that bias is most of the behaviour.

## Stage 1 validity

| Task | Model | Temperature 1 | Temperature 0 | Passed |
|---|---|---|---|---|
| Places | DeepSeek | 127/200 | 9/20 | **no** |
| Places | GLM | 121/200 | 0/20 | **no** |
| Places | Kimi | 200/200 | 20/20 | yes |
| Dice | DeepSeek | 200/200 | 20/20 | yes |
| Dice | GLM | 200/200 | 20/20 | yes |
| Dice | Kimi | 200/200 | 20/20 | yes |

Examples and item counts of the invalid replies are in [results/gate_report.md](tables/gate_report.md).

## Free paths (valid replies only; descriptive)

| Task | Model | Distinct paths, temperature 1 | Modal path, temperature 1 (share) | Modal path, temperature 0 (share) |
|---|---|---|---|---|
| Places | DeepSeek | 58 | bakery, museum, park, library, harbor (31.5%) | park, library, harbor, market, bakery (77.8% of 9) |
| Places | GLM | 25 | bakery, museum, park, library, harbor (22.3%) | none valid |
| Places | Kimi | 2 | bakery, museum, park, library, harbor (94.0%) | the same (95.0%) |
| Dice | DeepSeek | 13 | 4, 2, 6, 1, 5 (54.0%) | the same (100%) |
| Dice | GLM | 6 | 3, 5, 1, 6, 2 (48.5%) | the same (100%) |
| Dice | Kimi | 17 | 4, 2, 6, 1, 5 (21.0%) | 3, 6, 1, 4, 2 (30.0%) |

The dice task worked as intended. Each model has a strong favourite sequence, and DeepSeek and Kimi share the same one.

## What this means for the design

The places half cannot run as frozen. Options for Chris:

1. **Stop here.**
2. **Run the dice half only** under the frozen Stages 2 and 3. That is 3,600 constrained and 186 forecast calls, about $1, within the
   cap. This departs from the protocol: the gate is per cell, and the handoff says to stop. It would need your explicit approval and
   would be reported as a deviation.
3. **Revise the places prompt as a new protocol.** For example, fix one place, say that a choice is required, or rotate the listing.
   Kimi's 94% listing-order path suggests that the fixed listing would dominate the "preferences" in any case.

Nothing more runs without Chris's decision.

## Run and deviations

- **Calls:** 1,320 completed. Finish `stop` 1,314 and `length` 6, all six DeepSeek places replies that ran on in prose. No reasoning
  tokens, all routes as pinned.
- **Cost:** $0.256925 billed (DeepSeek $0.0079, GLM $0.0521, Kimi $0.1969), $0.257 committed of the $16 cap. The frozen estimate for
  Stage 1 was $0.24.
- **Deviation:** after the gate failed, a read-only `gatereport` command was added. It sends nothing and does not write `labels.json`.
- **Not done:** no release tag was created, because Stages 2 and 3 have not run and might still run under this protocol. The status is
  `STOPPED_AT_STAGE1_GATE_AWAITING_CHRIS` rather than `AWAITING_112_REVIEW`.

## Files

[README](../../track1_self_prediction/112_2026-12-29_own_tune/README.md) · [protocol](../../track1_self_prediction/112_2026-12-29_own_tune/PROTOCOL.md) · [approvals](../../track1_self_prediction/112_2026-12-29_own_tune/APPROVALS.md) · [gate report](tables/gate_report.md) ·
[prompts](tables/prompts_frozen.md) · [dry run](../../track1_self_prediction/112_2026-12-29_own_tune/dryrun.txt) · `manifest.json` (all 8,892 frozen rows) · `raw/` (calls and ledger).
