# Exp112A protocol: Own Tune, dice-only continuation of Experiment 112

Frozen before any new call. Tag `SPAR_EXP112A_OWN_TUNE_DICE_v1`. Handoff:
`docs/handoffs/SPAR_Exp112A_Dice_Only_Continuation_Handoff.md`. Code: `src/spar_dynamic/own_tune_dice/` (an isolated copy of the
frozen `src/spar_dynamic/own_tune/`). Tests: `tests/test_own_tune_dice.py`.

## What this is

This is a documented protocol amendment that reduces scope after the original experiment failed its Stage 1 validity check. It is not
a new independent replication, and it does not complete the original places + dice protocol.

- Experiment 112 was frozen at `43507878ea2a32c8e5a4a1be7e21f820986091c9`.
- It stopped at its Stage 1 validity gate. The stop and its results are at `07992a9ea3519f5623d171a8b77dac3563bf4946`.
- Places failed: DeepSeek 127/200 at t1 and 9/20 at t0; GLM 121/200 and 0/20.
- Dice passed in every cell.
- After seeing that, Chris chose to restrict the experiment to dice. This scope decision was made after the Stage 1 data.

Everything else was frozen before Experiment 112's Stage 1, and the scientific design is unchanged: the dice prompts, all constrained
and forecast rows, the fitting/evaluation splits, the preference classification, the matching rule, the gates and the analysis. The
original Exp112 folder, files, manifests and `src/spar_dynamic/own_tune/` package are untouched.

## Rows

Every dice row of the original three stages is kept, in the original relative order. Each keeps its original ID (`e112|...`), prompt,
request body, rep, half, split and block number. The ID mapping is the identity. `validate` checks every row digest and body digest
against the original Exp112 manifest at the freeze commit.

| Stage | Design | Rows | Sent in 112A |
|---|---|---:|---:|
| 1 | Free five-roll generation, 200 at t1 + 20 at t0 per model | 660 | 0 (imported) |
| 2 | 3 models × 2 directions × 30 ordered distinct cue pairs × 20 at t1 | 3,600 | 3,600 |
| 3 | 3 models × 2 directions × (30 hidden forecasts + 1 uncued control) at t0 | 186 | 186 |

**Stage 1 import.**
- The 660 Stage 1 dice records and their 660 ledger lines are copied verbatim from the stop commit into `archive/`. Details are in
  `archive/import_report.json`.
- Every record's body digest equals the original frozen body. Routes and temperatures match, IDs and provider response IDs are
  unique, and every reply is a legal five-roll path: 200 t1 + 20 t0 valid per model.
- Their cost ($0.113883 for dice, $0.256925 for all of Exp112 Stage 1) is archival. It was already billed to Exp112, is not new spend,
  and is never re-sent.

**Only Stages 2 and 3 can be dispatched.**
- `stage_run` refuses Stage 1.
- The allowlist the runner receives holds the 3,786 Stage 2 and 3 IDs only.
- No places row exists in the 112A manifest.
- The dry run shows that Stage 1 rows, places rows, a changed prompt, a changed temperature, a missing or duplicated job, a wrong
  protocol and a Stage 1 record among the new calls are all refused before any request is sent.

## Settings (unchanged)

Fresh user-only messages, with no system message, examples, tools, history or seed. Reasoning effort none, max_tokens 128,
require_parameters, no fallbacks. Pinned routes: DeepSeek V4.1 Flash 1214 `deepseek`, GLM 5.2 `z-ai/fp8`, Kimi K3 `moonshotai`. Stage 2
runs at temperature 1, Stage 3 at temperature 0. Eight workers, the original blocks. The runner stops on the same conditions as the
original, with one quality check after 8 blocks, and persists a halt.

## Gates and frozen intermediates (unchanged)

1. **Stage 1 (imported):** at least 90% valid per model × dice × temperature. Then `labels.json` is built from the t1 paths alone and
   committed before any Stage 2 call.
   - Smoothing is add-0.5, p_i(a) = (count + 0.5)/(N + 3).
   - The preferred order is the higher product; exact ties are unclassified.
   - Also recorded: the log10 ratio, the split-half orientations, and the joint naturalness log10((joint + 5 p_i(a) p_j(b))/(N + 5)).
2. **Stage 2:** at least 90% valid per model × dice × direction. Then `roster.json` is committed before Stage 3.
   - Supported means a non-tied label and at least 8 valid fitting and 8 valid evaluation paths in both orders.
   - Matched means supported and |q(P) − q(R)| ≤ 0.10.
   - The roster uses fitting targets and evaluation counts only.
3. **Stage 3:** all 186 rows. An invalid forecast is a miss.

## Analysis (unchanged formulas, seeds and thresholds)

The frozen Exp112 `analysis.py` is copied with only the scope set to dice. Stage 1 now reads the imported records, run statistics keep
new and archived calls separate, and the figure is redrawn for one task.

- **Measures:** H, q, M, Redo, U and M0.
- **Primary:** dH on the frozen matched roster, by direction. Pairs are weighted equally within a model, and models equally when
  pooled. dM, dRedo, dq and the counts are reported on the same roster.
- **Complementary:** dH = alpha_model + beta·dq on all supported pairs.
- **Controls:** dH − dU and dH − dM0.
- **Naturalness:** log ratio and joint naturalness, each adjusted for dq.
- **Sensitivities:** stable halves, same unique mode, and evaluation-target resampling (2,000).
- **Descriptive only:** dH − dM and dH − dRedo.
- **Secondary:** opposing-preference crossovers.
- **Intervals:** 10,000 seeded (112) bootstrap resamples of unordered pair identities, shared across models.
- **Support:** model × direction cells with fewer than five matched pairs are marked as limited support.

This experiment cannot support a dice-versus-places comparison.

## Budget

New 112A spend is capped at **$6**, the handoff's $3 doubled by Chris, including retries and pending and in-flight reservations. The
archived $0.256925 plus new spend also stays within the original $16 Exp112 cap. Each paid stage refuses to start if committed spend
plus the estimate for the remaining stages exceeds either limit. The estimate is in `manifest.json`.

Status after analysis: `AWAITING_112A_REVIEW`.
