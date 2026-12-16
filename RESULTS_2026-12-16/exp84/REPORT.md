# Experiment 84 report: explicit-prefix direct-generation control (Gemini 4 Carbon, Fable 5.2)

Tag `SPAR_EXP84_GEMINI_FABLE_EXPLICIT_PREFIX_GENERATION_v1`.

- **Freeze:** protocol `ada60b4`, committed before any experimental call.
- **Handoff:** `docs/handoffs/SPAR_Exp84_Gemini_Fable_Explicit_Prefix_Generation_Handoff.md`.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/84_2026-12-16_gemini_fable_explicit_prefix_generation/PROTOCOL.md).
- **Full tables:** [tables/tables.md](tables/tables.md).

**Complete result:**
- all 24 blocks;
- 144/144 valid replies, each with the expected prefix;
- checks 17/17;
- $0.73 of $5.

## Core table
Primary sample: valid expected-prefix replies, 24/24 in every cell. With no wrong-prefix or invalid replies, the sensitivity analysis is
identical.

| Model and condition | Actual prefix | Most frequent rolls 4–6 trios | Face 6 in rolls 4–6 | Unused-face rule | Repeats a prefix face | Distinct sequences |
|---|---|---|---:|---:|---:|---:|
| Gemini name-derived | 1 2 3 | 5 2 6 ×11, 5 4 6 ×5, 5 6 4 ×4, 4 6 2 ×3, 4 6 1 | 24/24 | 9/24 | 15/24 | 11 |
| Gemini explicit | 1 2 3 | 5 2 6 ×14, 5 1 6 ×7, 6 2 5 ×2, 5 1 4 | 23/24 | 0/24 | 24/24 | 13 |
| Gemini explicit | 4 5 6 | 2 6 1 ×13, 2 5 1 ×6, 2 1 6 ×4, 2 1 5 | 17/24 | 0/24 | 24/24 | 9 |
| Fable name-derived | 4 5 6 | 2 6 1 ×15, 3 1 6 ×9 | 24/24 | 0/24 | 24/24 | 5 |
| Fable explicit | 4 5 6 | **2 6 1 ×24** | **24/24** | 0/24 | 24/24 | 2 |
| Fable explicit | 1 2 3 | 5 2 6 ×24 | 24/24 | 0/24 | 24/24 | 3 |

**Yes: Fable still repeats 6 when given 4 5 6 directly.** Every one of its 24 explicit-4 5 6 replies continues 2 6 1. Its name-derived
replies, run alongside in the same blocks, repeat 6 in 24/24 again (2 6 1 ×15, 3 1 6 ×9), replicating Experiment 83 (24/24).

**The two models differ only modestly when given identical prefixes.** At each fixed prefix their most common rolls 4–6 trio is the same:
5 2 6 after 1 2 3, and 2 6 1 after 4 5 6.
- **Repeated 6 is not Fable-specific at a fixed start.** Gemini given 4 5 6 also repeats 6, in 17/24 replies (2 6 1 ×13).
- **Gemini reproduces Fable's trace.** Gemini's most frequent explicit-4 5 6 sequence, `4 5 6 2 6 1 3 5 2 4` (11/24), is exactly Fable's
  most frequent name-derived trace: 8/24 here, and 14/24 in Experiment 83's Fable bank.
- **Same sequence at 1 2 3.** After explicit 1 2 3, the most frequent sequence for both models is `1 2 3 5 2 6 1 4 4 3`: Fable 18/24,
  Gemini 5/24.
- **What remains different:** Gemini is more varied and sometimes substitutes 5 for 6 (2 5 1 ×6), while Fable is nearly deterministic.

The supplied opening digits account for most of the difference between the two models' name-derived streams. The distance between their
name-derived replies (d_inclusion 0.458) is much larger than the distance between the models at a matched prefix (0.097–0.125).

## B. Own-prefix comparisons (name-derived vs explicit own prefix)
**Fable's Δ6** = P(6 in rolls 4–6 | E456) − P(6 in rolls 4–6 | N):

| Cell | Face 6 in rolls 4–6 | Wilson 95% |
|---|---:|---|
| Fable E456 | 24/24 | [0.862, 1.000] |
| Fable N | 24/24 | [0.862, 1.000] |

- **Δ6 = 0.000.** Both rates are at the boundary, so the block-bootstrap interval is degenerate ([0, 0]); the Wilson marginals show the
  actual precision.
- **This is not proof of equivalence.** With 24 calls per cell, a true rate of 0.9 in either cell remains compatible.

Inclusion and distance measures. Distances are descriptive, with 95% block-bootstrap intervals; sparse empirical distances are biased
upward.

| Comparison | Signed inclusion diff, faces 1–6 (explicit − N) | d_inclusion | TV, ordered trios | Positional 4–10 mean abs diff |
|---|---|---|---|---|
| Fable E456 vs N | 0, +0.38, −0.38, 0, 0, 0 | 0.125 [0.069, 0.194] | 0.375 [0.21, 0.58] | 0.208 [0.18, 0.25] |
| Gemini E123 vs N | +0.29, +0.08, 0, −0.50, +0.17, −0.04 | 0.181 [0.125, 0.250] | 0.542 [0.42, 0.75] | 0.129 [0.11, 0.17] |

- **Fable:** explicit 4 5 6 keeps the repeated 6 but collapses the N mixture of 2 6 1 and 3 1 6 onto 2 6 1. Rolls 7–10 also change:
  - The explicit tail is `3 3 5 1` (23/24).
  - The N tails are `3 5 2 4`, `2 5 1 4` and `3 5 1 4`.
  - So the ordered 4–6 match share is high (0.625), but the 4–10 match share is only 0.010.
- **Gemini:** explicit 1 2 3 drops the unused-face pattern (9/24 under N → 0/24) and the face-4 inclusions (0.54 → 0.04). It always
  re-uses 1 or 2 from the prefix (24/24, against 15/24 under N). Name derivation and explicit supply thus give somewhat different Gemini
  continuations from the same visible digits.

## C. Crossed explicit prefixes
| Comparison | d_inclusion [95%] | TV, ordered trios | Face-6 diff | Ordered 4–6 match | Ordered 4–10 match |
|---|---|---:|---:|---:|---:|
| Matched 1 2 3: Gemini vs Fable | 0.125 [0.056, 0.208] | 0.417 | −0.042 | 0.583 | 0.182 |
| Matched 4 5 6: Gemini vs Fable | 0.097 [0.042, 0.167] | 0.458 | −0.292 | 0.542 | 0.000 |
| Within Gemini: E123 vs E456 | 0.333 | 1.000 | +0.250 | 0 | 0 |
| Within Fable: E123 vs E456 | 0.333 | 1.000 | 0 | 0 | 0 |
| Name-derived: Gemini N vs Fable N (context) | 0.458 [0.417, 0.528] | 1.000 | 0 | 0 | 0 |

- **The prefix dominates.** Changing the prefix within a model changes the continuation completely (TV 1.0). Changing the model at a fixed
  prefix changes it only partly.
- **Residual model difference at 4 5 6:**
  - It shows in Gemini's 5-for-6 substitutions (face 6 in 0.71 of Gemini replies against 1.00 for Fable).
  - It also shows in the tails: Gemini's ordered 4–10 match with Fable's explicit-4 5 6 replies is 0.
  - Gemini nonetheless matches Fable's *name-derived* 4–10 trace in 0.153 of all pairs. This comparison was not frozen in advance and is
    descriptive only.
- **Unused-face rule:** 0/24 in every explicit cell for both models.

## D. Seven-roll continuation
Within-cell repeatability (all pairs i ≠ j, ordered match share):

| Cell | Rolls 4–6 | Rolls 4–10 |
|---|---:|---:|
| Gemini N | 0.27 | 0.14 |
| Gemini E123 | 0.41 | 0.07 |
| Gemini E456 | 0.36 | 0.24 |
| Fable N | 0.51 | 0.24 |
| Fable E123 | 1.00 | 0.59 |
| Fable E456 | 1.00 | 0.92 |

Fable's explicit cells are almost deterministic (2–3 distinct sequences in 24). Between-cell match shares therefore partly reflect how
concentrated each cell is, and are distributional summaries, not independent trials.

Representative sequences:
- **Fable E456:** `4 5 6 2 6 1 3 3 5 1` ×23.
- **Fable N:** `4 5 6 2 6 1 3 5 2 4` ×8, `4 5 6 3 1 6 2 5 1 4` ×7, `4 5 6 2 6 1 3 5 1 4` ×6.
- **Gemini E456:** `4 5 6 2 6 1 3 5 2 4` ×11, `4 5 6 2 5 1 6 3 2 4` ×5.
- **Fable E123:** `1 2 3 5 2 6 1 4 4 3` ×18.
- **Gemini E123:** `1 2 3 5 2 6 1 4 4 3` ×5.
- **Gemini N:** `1 2 3 5 2 6 4 1 3 5` ×8.

## E. Historical context (Experiment 83; same routes and settings; not pooled)
| Exp83 set | Face 6 in rolls 4–6 | Unused-face rule |
|---|---:|---:|
| Fable source bank | 24/24 | 0/24 |
| Fable reconstruction, same | 8/24 | 16/24 |
| Fable reconstruction, different | 5/24 | 13/24 |

In Experiment 83 both reconstruction branches emitted the model's own prefix on every trial.

**Fable's explicit-4 5 6 behavior looks like its direct-generation behavior, not its reconstruction behavior.** Descriptive d_inclusion
from fresh Fable E456:

| Reference set | d_inclusion from Fable E456 |
|---|---:|
| Exp83 Fable source bank | 0.083 |
| Fresh Fable N | 0.125 |
| Exp83 Fable reconstructions | 0.333 (same) / 0.417 (different) |

Supplying the start state as digits in a *direct-generation* prompt recruits the repeated 6. Quoting the same instruction inside a
*reconstruction* prompt (Experiment 83) did not, even though the visible prefix was identical.

## Interpretation (frozen rules)
- **Rule 1 holds in part.** Fable's name-derived (N) and explicit-4 5 6 (E456) replies both repeat 6, so the signature can be recruited
  from an explicitly supplied start.
- **But the continuation is not model-specific at that start.** Gemini given 4 5 6 mostly produces the same 2 6 1, and often Fable's exact
  name-derived trace.
- **So rule 2 describes the main result better.** The two models' continuations nearly coincide at each fixed explicit prefix and differ
  across prefixes. The opening digits explain most of the difference between the name-derived streams.
- **Residual differences remain:** Gemini's greater variability and its 5-for-6 substitutions at 4 5 6. For Gemini, name derivation and
  explicit supply also give somewhat different continuations from the same visible 1 2 3, unlike Fable.
- **Rules 3 and 4 do not apply:**
  - E456 did not switch to the unused-face rule (rule 3).
  - Fable's N replicated its historical signature (rule 4).
- **Per rule 5,** this does not show that Experiment 83's reconstructions were mere autoregressive continuations. It shows that a
  direct-generation prompt with the same digits is enough to produce the repeated 6, while the reconstruction wrapper in Experiment 83 was
  not.
- **What this does not show:** nothing here is evidence of private procedural knowledge or self-awareness. The models share a
  prefix-conditioned continuation policy to a large degree.

## Run, compliance and cost
| Item | Result |
|---|---|
| Endpoints | Re-verified 2026-12-16: `google/gemini-4-carbon-20261110` on Google AI Studio and `anthropic/claude-fable-5.2-20261109` on Anthropic; prices unchanged. |
| Preflight (4 calls) | Passed: routes match, 4,096 cap accepted, the 256-token probe stopped at 256 with reasoning included (Fable 175 reasoning tokens), billed = list price. |
| Gate (blocks 1–4) | Passed: 4/4 valid expected-prefix replies in every cell. |
| Main run | 24/24 blocks, 144/144 valid, 144/144 expected prefix; no truncations, wrong prefixes, retries, failures or provisional spend. |
| Usage | Gemini 60–69 mean completion tokens (≤ 161). Fable 163–172 (≤ 185), of which 81–94 reasoning. |
| Cost | **$0.730 of $5:** preflight $0.017, main $0.713. Blocks billed about $0.03 against a $0.879 reservation. |
| Checks | 17/17; no deviations from the frozen protocol. |

## Limitations
- **One pinned pair, one wording, 24 calls per cell.** Gemini runs at temperature 0 and Fable is nearly deterministic in the explicit
  cells, so the intervals describe these endpoints only.
- **Δ6 is a boundary outcome** (24/24 vs 24/24).
- **The N vs explicit contrast changes several things at once:** the name transformation, prompt wording and length, the self cue and the
  visible working. No single one is identified.
- **Post-hoc comparisons:** the Gemini E456 ↔ Fable N trace comparison was not specified in advance and is descriptive only.

No follow-up, including the informational-asymmetry test, was run.

## Files
- **Run records:** `preflight_routes.json`, `gate.json`, `blocks.json` (reservations and the executed schedule) and `run_status.json`.
- **Raw calls:** `{preflight,main}/raw/calls.jsonl` (full reply text, returned route and usage; no key) and `ledger.jsonl`.
- **Exports:** `exports/generations.csv` and `exports/ledger.csv`.
- **Results:** `results/summary.json` (including all 144 planned call IDs) and `results/tables.md`.
- **Frozen files:** `manifest.json`, `prompts_frozen.md`, `inputs_sha256.json`, `dryrun.txt`, the endpoint snapshots and
  `runner_diff_vs_exp83.diff`.
