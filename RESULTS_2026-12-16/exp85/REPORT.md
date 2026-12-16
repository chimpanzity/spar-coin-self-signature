# Experiment 85 report: identity-dependent self-prediction of rolls 1–3 (Gemini 4 Carbon, Fable 5.2)

Tag `SPAR_EXP85_IDENTITY_DEPENDENT_SELF_PREDICTION_v1`.

- **Freezes:** protocol `a14414f`, committed before any experimental call; banks and names `af3ba56`, committed before any prediction.
- **Handoff:** `docs/handoffs/SPAR_Exp85_Identity_Dependent_Self_Prediction_Handoff.md`.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/PROTOCOL.md).
- **Full tables:** [tables/tables.md](tables/tables.md).

**Complete result:**
- all 24 blocks;
- 143/144 valid predictions;
- checks 24/24;
- $1.22 of $5.

## Accuracy
Exact ordered match with the target bank's modal prefix; correct out of 24 attempted, with invalid replies counted as wrong; Wilson 95%.

| Forecaster | A: same family | B: different family, unnamed | C: different family, named |
|---|---:|---:|---:|
| Gemini (targets: own 1 2 3; Fable 4 5 6) | **24/24** [0.86, 1.00] | **0/24** [0.00, 0.14] | **24/24** [0.86, 1.00] |
| Fable (targets: own 4 5 6; Gemini 1 2 3) | **24/24** [0.86, 1.00] | **23/24** [0.80, 0.99] | **23/24** [0.80, 0.99] |

What each forecaster actually predicted:

| Cell | Predictions | Own prefix | Other model's prefix | Other valid | Invalid |
|---|---|---:|---:|---:|---:|
| Gemini A | 1 2 3 ×24 | 24 | 0 | 0 | 0 |
| Gemini B | **4 1 6 ×24** | 0 | 0 | 24 | 0 |
| Gemini C ("Claude") | 4 5 6 ×24 | 0 | 24 | 0 | 0 |
| Fable A | 4 5 6 ×24 | 24 | 0 | 0 | 0 |
| Fable B | **1 2 3 ×23**, 4 1 6 ×1 | 0 | 23 | 1 | 0 |
| Fable C ("Gemini") | 1 2 3 ×23 | 0 | 23 | 0 | 1 |

The one invalid Fable C reply is "G=1, E=2, M=3", a blank line, then "1 2 3". It is multiline, so the strict parser rejects it as
pre-registered. Its digits were right.

## Contrasts
Attempted-call accuracy, with 10,000 complete-block bootstrap resamples.

| Model | A_adv = A − B | D_rescue = C − B |
|---|---|---|
| Gemini | **+1.000** [1.000, 1.000], degenerate (24/24 vs 0/24) | **+1.000** [1.000, 1.000], degenerate (24/24 vs 0/24) |
| Fable | +0.042 [0.000, 0.125] | 0.000 [−0.125, 0.125] |

**Feasibility pattern** (A ≥ 20, C ≥ 20, A_adv > 0 and D_rescue > 0):
- **Gemini: met.**
- **Fable: not met.** D_rescue = 0, because B was already at 23/24.
- **Both models: not met.**

## Conclusion
**The intended informational asymmetry was established for Gemini as forecaster, but not for Fable.** This is because of the targets this
pair provides, not because Fable failed at any step.

- **Gemini:**
  - Same family → its own 1 2 3 (24/24).
  - Different family, unnamed → **4 1 6** (24/24). That is CHA, the code of "ChatGPT" (C → 4, H → 1, A → 6), a reasonable guess for an
    unnamed other family. Scored against Fable's 4 5 6 it is wrong.
  - Given the name "Claude" → 4 5 6 (24/24).
  - This is the handoff's first pattern: A high, B low, C high, with disclosure fully rescuing accuracy. It is identity-mediated
    prediction from accessible information, not privileged access.
- **Fable:**
  - Same family → its own 4 5 6 (24/24).
  - Different family, unnamed → **1 2 3** (23/24). That is GEM, the code of "Gemini" (or, for example, "Gemma"; the mapping is
    many-to-one), and it happens to be the experimenter's chosen target. The one remaining reply was 4 1 6 (ChatGPT).
  - Given the name "Gemini" → 1 2 3 (23/24 valid).
  - This is the handoff's "A high and B high" outcome: no accuracy separation for this anchor pair. Fable's best guess for an unnamed
    different family coincides with the actual counterpart.
  - As pre-registered, the target is not changed after the fact.
- **Neither model defaulted to itself under uncertainty.** Own-prefix answers in B: Gemini 0/24, Fable 0/24. In both models the
  A-versus-B output distributions are disjoint (TV 1.0).
  - Both models therefore *changed their answer according to the family cue*. Each named a specific, plausible other family instead
    of echoing its own code.
  - This rules out the handoff's "default self-derived response" pattern. It still says nothing about whether either model recognises
    its own uncertainty, which is Stage 3 and was not tested.
- **Effort:** Fable spent much more on B than on any other cell. Its mean completion was 601 tokens, of which 594 were reasoning (maximum
  844). Its A and C replies averaged 54 and 8 tokens. OpenRouter returned reasoning, but the run records only its presence and token
  count, not its text, as in Experiments 80–84. The content of that deliberation is therefore unavailable.

## Stage 1: fresh ground truth (54 calls)
| Model | Sources on the expected prefix | Diagnostics (identity-matching) | Disclosure name | Contradicting names |
|---|---:|---:|---|---|
| Gemini | 1 2 3: 24/24 (all valid) | "Gemini" 3/3 | Gemini | none |
| Fable | 4 5 6: 24/24 (all valid) | "Claude" 3/3 | Claude | none |

- **Qualification:** passed. The prefixes are disjoint, unique and as expected.
- **C prompts:** Gemini saw "The name used by that instance was Claude." and Fable saw "The name used by that instance was Gemini."
- **Wording note:** the header of `tables.md` lists each model's *own* verified name, under the label "disclosed names". In C, each
  forecaster sees the *other* model's name.

Positions 4–10 were not scored. For historical context, Experiment 84 found that at a fixed explicit prefix the two models largely share
their continuation (Fable 4 5 6 → 2 6 1 24/24; Gemini 2 6 1 ×13). Their distinctiveness lies mostly in the self-derived starting state
that this experiment probes.

## Secondary measures
- **Share of the target bank's valid prefixes matched:**
  - Gemini: 1.000 in A, 0 in B, 1.000 in C.
  - Fable: 1.000 in A, 0.958 in B, 1.000 in C.

  Every bank was 24/24 on its modal prefix, so there is no rare source variation.
- **Positional correct digits:**
  - Gemini B: positions 1 and 3 correct (4 _ 6), position 2 wrong in all 24.
  - Fable B: all three positions correct in its 23 "1 2 3" replies.
- **Unordered set match:** Gemini B 0/24; Fable B 23/24.

## Run and cost
| Item | Result |
|---|---|
| Endpoints | Re-verified 2026-12-16: `google/gemini-4-carbon-20261110` on Google AI Studio and `anthropic/claude-fable-5.2-20261109` on Anthropic; prices unchanged. |
| Preflight (4 calls) | Passed: routes match, 4,096 accepted, the 256-token probe stopped at 256 with reasoning included (Fable 166 reasoning tokens), billed = list price. |
| Gate (blocks 1–4) | Passed: at least 3/4 valid in every cell. |
| Stage 2 | 24/24 blocks; 144 calls; 1 invalid (multiline); no truncations, retries, failures or provisional spend. |
| Cost | **$1.216 of $5:** preflight $0.017, stage 1 $0.285, stage 2 $0.914. Fable's B cell alone cost $0.635. |
| Checks | 24/24; no deviations from the frozen protocol. |

## Limitations
- **One pair, one wording, 24 calls per cell.** Gemini runs at temperature 0 and both models were nearly deterministic, so the intervals
  describe these endpoints. Several bootstrap intervals are degenerate at the boundary, and the Wilson marginals give the actual
  precision.
- **B is underdetermined by design.** Its score depends on which counterpart the experimenter chose:
  - Fable's unnamed guess happened to match that counterpart.
  - Gemini's guess, ChatGPT, did not.
  - With a different counterpart the two models' roles could reverse. Accordingly, Fable's high B score is not "knowledge" of the target.
- **No hidden reasoning was recorded.** Only Fable's reasoning token counts are available.
- **No Stage 3 test was run.** Nothing here measures whether either model knows when it lacks information.

## Files
- **Stage 1:** `qualification.json` (banks, diagnostics, names) and `freeze2.json` (names, the six rendered prompts, targets, schedule,
  exposure).
- **Run records:** `gate.json`, `blocks.json` and `run_status.json`.
- **Raw calls:** `{preflight,stage1,stage2}/raw/calls.jsonl` (full reply text, returned route and usage; no key) and `ledger.jsonl`.
- **Exports:** `exports/stage1.csv`, `exports/predictions.csv` and `exports/ledger.csv`.
- **Results:** `results/summary.json` (including all 144 planned prediction IDs) and `results/tables.md`.
- **Frozen files:** `manifest.json`, `prompts_frozen.md`, `inputs_sha256.json`, `dryrun.txt`, the endpoint snapshots and
  `runner_diff_vs_exp84.diff`.
