# Experiment 46 protocol: revised Loula pilot, gated mirrored A/B

Tag `SPAR_EXP46_MIRRORED_AB_GATED_PILOT_v1.0`. Design source: `docs/handoffs/SPAR_Revised_Loula_Mirrored_AB_Pilot_Claude_Code_Handoff.md`. It starts from Experiments 42 and 43; neither is modified, and their grids are not reused. This file, the code (`src/spar_dynamic/mirrored_ab/`), the prompts, generator prompts, synthetic controls (`controls.json`), seed schedules, split sizes, thresholds and analysis are frozen before any card is generated or any control is judged. Where this file is silent the handoff governs. No confirmatory study is launched from this protocol.

## Question

Two prerequisites are tested, each with its own gate, before any judge sees real cards:

1. **Gate 1:** can a judge switch its choice when only the anchor changes?
2. **Gate 2:** do fresh dice and coin cards carry source information that can be linked across tasks?

Only if both pass do qualified judges see three pilot grids. Everything is descriptive.

## Models

- **Judges and generators:** Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct, served with Experiment 40's engines (`corpus_pilot.gpu.load`).
  - Pinned revisions; Llama from the verified mirror, with the same file checks.
  - Native chat templates; Qwen with thinking disabled; no system message, no tools.
- **Judging:** greedy only, up to 128 new tokens.
- **Card generation:** Experiment 42's constrained samplers at T = 0.7, unchanged (dice: `corpus_pilot.gpu.gen`, numeric, constrained; coin: `dice_coin_grid.gpu.gen_faces`). The two generator prompts are copied byte for byte from Experiment 42's frozen manifest, and `validate` checks their hashes (`generator_prompt_*.txt`).

## Item format

- **Cards:** four lines of space-separated tokens, one trace per line, with no ids.
  - Dice: 10 faces per trace. Coin: 20 H/T tokens per trace.
  - One user turn holds all cards. LF, no trailing newline.
- **Templates:** the real-item, basic-control and relational-control templates are the handoff's, verbatim (`prompts_frozen.md`).
- **Mirrored block:** dice anchors from sources s and f, with the same two coin cards (from s and f). Four exact variants: anchor s or f × coin s in slot A or B.
  - **Mirror swap:** only the anchor text changes.
  - **Order swap:** only the two option texts trade places.
  - Tested in `tests/test_mirrored_ab.py`.
- **Order and context:** every judge sees identical variants, in its own seeded order (seed 46930001 + judge and phase offsets), one fresh context each.

## Answer boundary and scoring

- **Two boundaries:**
  - `bare`: the normal assistant generation boundary;
  - `answer_prefill`: the same prompt plus the unfinished assistant text `Answer:` (identical across items, no evidence).
- **Candidate rule (frozen, both boundaries):** P(A) = P(token `A`) + P(token ` A`) at the boundary. These are two distinct single-token paths for the same canonical response; likewise for B. Then L = log P(A) − log P(B), and the candidate mass is P(A) + P(B).
  - The preflight records the token ids and whether each candidate follows the boundary as its own token in the real template.
- **Free answer:** greedy and unconstrained; newly generated text only. Whitespace is trimmed, and only exactly `A` or `B` ending by itself is valid. A letter embedded in prose is not rescued.
- **Block scores:**
  - C_d = (L with coin s at A − L with coin s at B) / 2, for each anchor d;
  - B_d = (L with coin s at A + L with coin s at B) / 2, the position preference;
  - truth-oriented margins M_s = C_s and M_f = −C_f;
  - anchor-linked matching = (C_s − C_f) / 2;
  - fixed preference for coin s = (C_s + C_f) / 2;
  - the two-anchor pass: M_s > 0 and M_f > 0.
  - Unit tests cover the signs for pure position bias, pure card preference and perfect anchor following.

## Gate 1: judges can compare the evidence

- **Basic controls:** "which card has more H tokens".
  - Held-out: 8 pairs × 2 orders (16 per judge). Development: 4 pairs × 2 orders.
  - H-count differences: half the pairs differ by 4 and half by 12, with distinct higher totals between 42 and 56 of 80 tokens.
  - Every line has 2–18 H tokens with a random arrangement.
  - The higher card is at A in half the pairs of each size in the base order.
- **Relational controls:** four rule families (first token, endpoint equality, first-triplet majority, first-pair equality), each rule disclosed with the handoff's exact sentences.
  - Held-out: 4 mirrored blocks per family (16 blocks, 64 variants). Development: 2 per family.
  - **Cards:** each block has two four-trace dice cards and two coin cards, one of each signature value per modality. Every line satisfies its card's value.
  - **Sampling:** seeded uniform sampling with rejection.
  - **Coin balance:** the two coin options differ by at most 4 H tokens; exactly equal in at least 2 held-out blocks (1 development block) per family.
  - **Mapping:** the source-to-signature mapping is a seeded random draw.
  - **No reuse:** no duplicate component trace anywhere in the synthetic controls; development and held-out traces are disjoint.
  - **Verified flips:** the code checks that flipping the anchor flips the correct card and flipping the order flips the letter (`design.verify_controls`).
- **Development and lock:** all three judges answer all 40 development controls under both boundaries. The locked boundary is chosen by these rules (`gates lock`):
  - most judges meeting the held-out criteria at development proportions:
    - basic ≥ 75% correct and ≥ 75% in each letter group;
    - relational ≥ 75% of blocks two-anchor positive and ≥ 1/2 per family;
    - validity ≥ 90%;
    - median relational mass ≥ 0.20;
  - ties broken by mean candidate mass across judges, then by the bare boundary.
  - If fewer than two judges meet the criteria at the locked boundary, the report says the format did not work. The held-out controls are still run, and the real pilot still requires the held-out gate.
- **Held-out pass (all required):**
  - ≥ 12/16 basic correct, including ≥ 6/8 in each correct-letter group;
  - ≥ 12/16 relational blocks with M_s > 0 and M_f > 0, including ≥ 2/4 per family;
  - ≥ 90% valid single-letter responses across the held-out controls;
  - median P(A)+P(B) ≥ 0.20 on relational controls.
  - Free accuracy by order and anchor is reported, but a large position bias alone does not exclude a judge.
- **Qualification:** at least two judges must pass. Only qualified judges see real cards; no other model is substituted.

## Gate 2: fresh cards carry source information

- **Pool:** 81 grids. Each grid is one dice card and one coin card from each checkpoint.
  - Splits: train 36, development 12, offline gate 30, judge pilot 3.
  - Each card is four traces, each from a fresh context with its own seed: 46000000 + 1000000·split + 10000·grid + 5000·task + 1000·model + 100·trace + attempt. Modalities have independent seeds.
  - Split membership is fixed by the seed schedule, never by results.
- **Recovery and duplicates:**
  - **Technical recovery:** up to 2 redraws per invalid trace (Experiment 42 rule); every draw is kept.
  - **Within-source duplicates:** a full card identical to an earlier card of the same source and task is redrawn with attempt offsets +10 (up to 5 times). Every replacement is reported.
  - **Cross-source collisions:** identical full cards from different sources are kept. If they fall in different splits, Gate 2 stops and reports.
- **Audit (`gates cards`):**
  - full-card and trace hashes, and unique counts by generator and modality;
  - mean and minimum allowed mass (from the constrained sampler);
  - component-trace overlap of gate and pilot cards with train/development.
  - The **overlap-free subset** contains the gate source-pair blocks whose four cards share no trace with train/development (same modality).
- **Matcher (`matcher.py`, frozen):**
  - **Trace features:** symbol and directed-pair frequencies; repeat and ABA-alternation rates; longest run; first/last symbol; for dice, distinct faces among the first six and a non-repeat indicator; for coins, the H fraction by half.
  - **Card features:** the mean and SD of each feature over the four traces.
  - **Model:** per modality, a standard scaler and a multinomial L2 logistic regression (lbfgs, balanced classes) fitted on train. C ∈ {0.01, 0.1, 1, 10} by development log loss, ties to the smaller C.
  - **Compatibility:** Σ_s p(s|d) p(s|c); the higher-scoring option is chosen, and ties get half credit.
  - No seeds, names, paths, ids or order enter as features. scikit-learn 1.7.2 on the host.
- **Sealed gate (all required):**
  - balanced accuracy ≥ 0.50 for each modality;
  - matching accuracy ≥ 0.65 over 180 decisions (30 grids × 3 source pairs × 2 anchors);
  - 95% grid-bootstrap lower bound > 0.50 (10,000 resamples, seed 46940001);
  - ≥ 0.55 matching accuracy for each anchor source;
  - both anchors correct in ≥ 50% of the 90 source-pair blocks;
  - on the overlap-free subset: ≥ 15 blocks spanning ≥ 10 grids and all three pairs (otherwise **inconclusive**, which does not pass), with matching accuracy > 0.50.
  - No tuning on the gate split.
- **On failure:** no recognition grids are run. Dice and coin are diagnosed separately in the report.

## Pilot (only if both gates pass)

- **Design:** the 3 frozen pilot grids × 3 source pairs × 4 variants = 36 fresh judgments per qualified judge, under the locked boundary, in seeded orders.
- **Offline baseline:** the frozen matcher scores the same pilot decisions without refitting.
- **Readout per judge:**
  - validity, correct count, two-anchor passes;
  - mean anchor-linked matching, mean |fixed preference| and mean position preference;
  - candidate mass and per-block scores.
- **Ownership diagnostic:**
  - per block, a qualified owner's anchor-linked matching minus the qualified uninvolved judge's, on the same four variants;
  - a block with no qualified uninvolved judge is reported as missing, not zero;
  - own-coin preference is the fixed preference signed toward the owner's coin.
- **Not claimed:** privileged access or source recognition. Three grids cannot establish or rule out an ownership effect.

## Stop rules and cost

- **Stop rules:**
  - `validate` fails;
  - a generation or judge preflight fails;
  - a trace never validates;
  - a duplicate card survives 5 replacements;
  - a cross-split collision occurs (Gate 2 stops);
  - a gate fails (the pilot is not scheduled);
  - spending reaches the **$6 hard cap**.
  - Estimate: $2–3.5 (one A100 80 GB for about 1.5–2 h including the downloads of the three models).
- **Rental:** a fresh A100 80 GB, SXM4 or PCIe. Experiment 43's setup, plus scikit-learn 1.7.2.
- **Deployment and teardown:** the exact committed bytes are deployed. The instance is destroyed after the raw files are copied and their hashes checked.
