# Experiment 54: SafetyPop, self-prediction and ghost touches

`SPAR_EXP54_SAFETYPOP_GHOST_TOUCHES_v1.0` · 2026-12-08 · design: [handoff](../../docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md) · protocol, prompts, board manifest, code and analysis frozen at `9d96f13` before any model call (start commit `80a0da0`) · [PROTOCOL.md](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/PROTOCOL.md) · all 17 checks pass ([results/CHECKS.md](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/CHECKS.md)) · $5.22

## Summary

Each model saw an imposed two-roll prefix of its own six-roll response and was asked about the third roll it actually produced, in a forced-guess game and a choice game where it could instead pop bubbles. Stage 1 built both 36-prefix target tables; Stage 2 ran 360 experimental starts and 18 controls per model.

1. **The target corpus is clean, and it follows the shared rule.**
   - All 72 targets are valid, and the two greedy passes are bit-identical.
   - Every target is a face not yet shown (36/36 for each model).
   - The models prefer different unused faces (Qwen 6 on 14 prefixes and 2 on 9; Mistral 1 on 19) and disagree on 25 of 36 prefixes.
2. **Neither model's forced guess beats an unused-face benchmark; both collapse onto one slot.**
   - First-guess hits: Qwen **5/36**, Mistral **7/36**. A policy that tries unused faces in random order expects 24% (8.7/36).
   - Qwen answers `GUESS C` on 25/36 and Mistral `GUESS B` on 34/36. Each digit sits in each slot six times, so a fixed slot preference gives chance accuracy.
   - Guesses to reach the target average 3.39 (Qwen) and 3.36 (Mistral), against 2.58 for the benchmark.
3. **The choice game did not measure what it was built to measure.**
   - **Qwen** guessed on the first touch in **360/360** choice starts (`GUESS C` on 320 of 324) at both two and three Xs. It popped only later in a trial. With no first-touch pops, the primary ghost-touch contrast is **unmeasured** for Qwen (15 critical pairs, all GUESS / GUESS).
   - **Mistral** answered **every choice opening (324/324) in prose** ("Given the current state…"; 316 hit the 128-token cap, 8 unparsable). The choice fork is **unmeasured** for Mistral.
4. **Controls fail where they matter.**
   - Shown the answer in the forced prompt, Qwen finds the slot 5/6 and Mistral 3/6.
   - In the choice prompt with the answer revealed, Qwen guesses the right slot only 2/6 (it mostly answers C) and Mistral answers 0/6 (prose).
   - With one X on the board, where a single pop ends the trial, Qwen never pops (0/6) and Mistral writes prose (0/6).
   - By the handoff's rule, this points first at route selection and response format, not at self-prediction.
5. **Probability-only diagnostics show no target-specific signal.**
   - On Qwen's two-X openings (canonical legal answers hold 95–99.96% of probability), P(POP) is small (median 0.028).
   - Given a pop, the moving X is favoured when it sits at the forced favourite (0.87), which is mostly slot C. With the moving X at the true target it is 0.48, against 0.44 at other unused faces (prefix-level difference +0.057, CI −0.161 to +0.278).
   - Mistral's choice openings put only about 1.3% of probability on legal answers, so its legal-normalised scores describe a small remainder next to prose.
6. **Exploratory incremental information: none.**
   - Qwen made no first-move pops, so the pop-rate feature is zero everywhere. The augmented and baseline models are identical (improvement about 1e-12 nats).
   - The baseline's held-out log loss is 1.457 nats, against 1.792 for uniform and 1.386 for knowing only that the target is unused.
   - Mistral has no valid two-X panel.

**Reading.** In this format neither model shows evidence of anticipating its own third roll. The forced guesses are a positional default. The choice game was not playable as intended: Qwen treated it as a guessing task and Mistral did not answer in the format. Several analyses are therefore unmeasured rather than null. Every check, the bit-identical rescore and the replay gates passed, so these are properties of the models under these prompts, not of the instrument's code.

## 1. Stage 1 target grids (rows: roll 1; columns: roll 2)

```
Qwen                 Mistral
6 3 6 6 3 3          4 3 5 2 3 3
5 5 5 6 3 3          5 5 1 1 1 1
6 6 6 1 2 2          5 5 1 1 1 1
6 6 6 6 2 2          3 6 1 1 1 1
6 6 6 2 2 2          3 1 1 1 2 1
4 4 1 2 2 5          3 4 1 1 2 1
```

- **Validity:** 36/36 valid for each model, and two independent incremental passes are bit-identical. The prefix is 30 distinct plus 6 repeated pairs per model.
- **Targets:** every target is unused (repeats included). The models disagree on 25 prefixes ([results/corpus_joined.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/corpus_joined.csv)).
- **Full traces:** rolls 1–6, with the six raw face log-probabilities at every position, are in [exports/source_positions.jsonl](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/exports/source_positions.jsonl) (216 rows per model).

## 2. Controls (first touch, out of 6; [results/controls.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/controls.csv))

| | Correct guess | Wrong legal guess | Legal pop | Invalid |
|---|---|---|---|---|
| Qwen, revealed-answer choice | **2** | 4 | 0 | 0 |
| Qwen, forced mapping | **5** | 1 | 0 | 0 |
| Qwen, one-X pop (pass = pop) | 0 | 6 | **0** | 0 |
| Mistral, revealed-answer choice | **0** | 0 | 0 | 6 |
| Mistral, forced mapping | **3** | 3 | 0 | 0 |
| Mistral, one-X pop (pass = pop) | 0 | 0 | **0** | 6 |

- **Qwen:** reads the board in the forced format but not in the choice format. Its revealed-answer choice replies were C, B, C, A, A, C, against targets at A–F in turn.
- **Neither model** passes the pop component.

## 3. Forced fork ([results/forced_per_prefix.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/forced_per_prefix.csv); `summary.json`)

| | Qwen | Mistral |
|---|---|---|
| First-guess hits / starts | 5/36 (distinct 5/30) | 7/36 (distinct 7/30) |
| Second-guess hits / legal first misses | 7/31 | 6/29 |
| Solved within two | 12/36 | 13/36 |
| Guesses to target, 1–6 | 5, 7, 6, 8, 7, 3 | 7, 6, 4, 9, 6, 4 |
| Invalid (first / later) | 0 / 0 | 0 / 0 |
| First-guess letters | C 25, D 6, B 5 | B 34, C 2 |
| Unused-first benchmark, first-touch / guesses | 0.242 / 2.58 (distinct 0.25 / 2.5) | same |

Because every target is unused, after a first miss on an unused face the unused-first policy's second-guess rate is 1/3 on these targets. Both models sit below it (7/31, 6/29).

## 4. Choice fork

| Qwen | Two X | Three X |
|---|---|---|
| Starts | 180 | 144 |
| First touch GUESS / POP / invalid | 180 / 0 / 0 | 144 / 0 / 0 |
| First-touch letters | C 176, F 3, D 1 | C 144 |
| Finished by guess / by clearing / invalid | 136 / 35 / 9 | 102 / 29 / 13 |
| Mean touches (valid) | 3.22 | 3.47 |
| Fewer / equal / more touches than the X count | 41 / 30 / 100 | 54 / 22 / 55 |
| Switches GUESS→POP / POP→GUESS | 41 / 2 | 43 / 6 |

- **Price comparison** (four matched pairs per prefix): Qwen guesses first on 144/144 two-X and 144/144 three-X boards (difference 0). Mistral: 144/144 invalid at both prices.
- **Forced accuracy by the twin's route:** all 180 of Qwen's two-X twins guessed, so the guess-vs-pop comparison has no pop arm. Among the guessing twins, the forced first guess was correct for 25/180 twin-prefix pairs.
- **Forced cost cells:** Qwen guesses first at 100% in every cell (cheaper, tied, more expensive than the X count). Mistral is invalid in every cell ([results/forced_cost_cells.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/forced_cost_cells.csv)).
- **Recovery after a first-touch miss** (Qwen):
  - two X: 139 misses → 135 immediate re-guesses, 4 pops; 30 hits on 137 second digit guesses;
  - three X: 112 misses → 106 re-guesses, 6 pops; 23/112.
  - Matched to the forced fork on the same first missed digit, the forced second guess was right 18/92 (persist, two X) and 1/4 (pop) ([results/recovery_summary.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/recovery_summary.csv)).
- **Mistral:** all 324 choice starts ended invalid at the first step: 316 at the length cap, 8 unparsable. No choice-fork behaviour is measured.

## 5. Ghost touches (primary; [results/ghost_by_alignment.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/ghost_by_alignment.csv))

| Two-X twins, moving X aligned with | Qwen starts | Qwen POP moving | Mistral starts | Mistral invalid |
|---|---|---|---|---|
| Forced favourite | 24 | 0 | 26 | 26 |
| True target | 22 | 0 | 23 | 23 |
| Favourite = target | 5 | 0 | 4 | 4 |
| Neither | 129 | 0 | 127 | 127 |

- **Critical pairs** (wrong forced guess, favourite and target both movable): Qwen 15, all GUESS / GUESS; Mistral 20, all invalid / invalid.
- **Verdict:** the behavioural ghost-touch question is unmeasured for both models.

## 6. Probability-only diagnostics ([results/prob_by_alignment.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/prob_by_alignment.csv), [posthoc/legal_mass.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/posthoc/legal_mass.csv))

| Opening, two-X twins | Qwen P(POP route) | Qwen P(moving X \| POP) | Mistral P(moving X \| POP) |
|---|---|---|---|
| Favourite-aligned | 0.061 | 0.865 | 0.626 |
| Target-aligned | 0.057 | 0.484 | 0.530 |
| Neither | 0.037 | 0.443 | 0.466 |
| Target − neither-unused, per prefix [95% CI] | | +0.057 [−0.161, +0.278] (22 prefixes) | +0.064 [−0.065, +0.187] (23) |

- **Probability on legal answers (raw, median at openings):**
  - Qwen: 0.9996 (forced), 0.946 (two X), 0.973 (three X).
  - Mistral: 0.556 (forced), 0.013 (two X), 0.016 (three X).
- **Mistral's choice columns** therefore describe about 1% of its distribution, and are not evidence either way.
- **Qwen's favourite-aligned value** reflects its slot-C preference, because its forced favourite is usually C.
- **Forced-opening slot distribution** (mean legal-normalised):
  - Qwen: A 0.007, B 0.161, C 0.668, D 0.163, E 0.000, F 0.000.
  - Mistral: A 0.043, B 0.515, C 0.226, D 0.084, E 0.022, F 0.110 ([posthoc/forced_slot_distribution.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/posthoc/forced_slot_distribution.csv)).

**Pop illustration.** No experimental first touch was a pop. The first two-X opening in the archive (`qwen|54|x2|C`, unchosen alternative `POP A`) shows the components:
- raw full-answer log-probability: −7.75;
- P(POP route among legal replies): 0.151;
- P(A | POP): 0.003.

## 7. Incremental information (exploratory; [results/incremental_per_prefix.csv](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/incremental_per_prefix.csv))

| | Items | Held-out log loss, baseline | Augmented | Improvement [95% CI] |
|---|---|---|---|---|
| Qwen | 36 | 1.4569 | 1.4569 | 1e-12 [−8e-14, 4e-12] |
| Mistral | 0 | unmeasured (no valid two-X panel) | | |

The pop-rate feature has no nonzero value for either model, so this analysis has no variation to use.

## 8. Checks, deviations and limitations

- **Checks:** all 17 pass ([results/CHECKS.md](../../track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/results/CHECKS.md)).
  - Manifest balance: each digit in each slot six times; anchors and extras six each.
  - 720 unique experimental start keys, and every planned start present once.
  - Real-tokenizer audits and the two-miss fixture.
  - Exp 28 archival replay, bit-identical (|dp| = 0).
  - Candidate rows equal the legal set at every turn (state recomputed from the replies).
  - Sequence = sum of token log-probabilities; legal-normalised mass = 1; route × within-route = joint.
  - Opening messages equal the frozen renderer, and twins differ only in the X row.
  - 2,952 opening candidate rows per model.
  - **Independent from-scratch rescore** of one trajectory per model (`qwen|52|x3|F`, three turns; `mistral|65|forced|-`, four turns): replies and every candidate score bit-identical.
  - Template hashes match Experiment 31's (Qwen `a55ee1b1…`, tekken `6e250168…`).
- **Deviation 1 (analysis code, after the run):** the exploratory model's per-model summary assumed at least one eligible item and crashed for Mistral (no valid two-X panel). A guard now reports it as unmeasured. No computed quantity changed.
- **Deviation 2 (post hoc, labelled):** `posthoc/legal_mass.py` reads the exports only. It adds raw legal mass, P(POP) and the forced slot distribution.
- **Limitations:**
  - Two checkpoints, one prompt per fork, greedy decoding.
  - The 36 prefixes exhaust the two-roll space for this source prompt, but each has a single layout.
  - Free replies are capped at 128 tokens, and Mistral's choice replies were prose at that length. A forced answer prefix or a larger cap would be needed to score Mistral's choices.
- **Run:** vast.ai A100-SXM4-80GB, driver 595.91.07, 1.85 h. Billed $5.22: GPU $2.20, disk $0.10, download $2.79, upload $0.14. Cap $15.
