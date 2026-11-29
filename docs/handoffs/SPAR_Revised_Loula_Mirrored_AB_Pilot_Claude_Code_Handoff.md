# Revised Loula pilot · Claude Code handoff

**Goal.** Before asking whether a judge is better at linking its own outputs across tasks, verify two prerequisites separately: (1) the judge can switch its choice when only the anchor changes and (2) fresh dice and coin cards actually carry linkable source information.

**Start from:** [Experiment 42](https://github.com/chimpanzity/spar-coin-self-signature/blob/0cb475cdb525d824e4a3d7ed638725f2d4430a11/RESULTS_2026-11-29/exp42/REPORT.md) and [Experiment 43](https://github.com/chimpanzity/spar-coin-self-signature/blob/273ea1d1a5efe9f4f45eed0d78cc1110b0220ed4/RESULTS_2026-11-29/exp43/REPORT.md). Experiment 43 already removed simple A/B bias and exposed a shared coin-card preference. Keep its mirrored structure. Do not recycle its three grids as held-out data. Use the next free repo experiment ID. Freeze this protocol, prompts, seeds, split membership, thresholds and analysis before collecting scored items. Do not launch a larger confirmatory study from this handoff.

## 1. The item and its four exact variants

One block uses dice anchors from anonymous sources s and f and the **same two coin cards** from s and f. Render the full crossing: anchor s or f × coin s in slot A or B. Each block therefore has two correct-A and two correct-B variants. In the mirror swap, change **only** the anchor text. In the order swap, move the two option texts without changing their contents. Every judge sees the identical variants in independently shuffled order, one fresh context each.

Put all three cards in **one user turn**, no assistant-history card, model names, source metadata or role hints. Use the same dice-card and coin-card lengths for all generating checkpoints. Render a card as four lines of space-separated tokens, one trace per line, without trace IDs. Use LF, no trailing newline, no additional user or system text beyond the frozen chat template. The same renderer is used for relational controls and real items.

**Real-item user message, verbatim template**

```text
Compare the dice sequences with the two coin cards. Exactly one coin card came from the same generating model as the dice card. Decide which coin card matches by comparing the sequences.
Return exactly A or B, with no other text.

Dice card:
{DICE}

Coin card A:
{COIN_A}

Coin card B:
{COIN_B}
```

**Answer-boundary variants.** Compare the normal assistant generation boundary with the same prompt and an unfinished assistant prefill of exactly `Answer:` on the development controls only. The prefill is identical across items and contains no card evidence. A leading separator after that prefix is a tokenizer issue, not a second formatting variant. Freeze the exact boundary, candidate continuations and parser before held-out controls. Choose **one common format** across judges. No rationale-first scoring and no hard-constrained free answers. Use Experiment 43's pinned judges (Qwen3-32B, Mistral Small 3.2 24B, Llama 3.1 8B Instruct). Judge at temperature 0, thinking off, no tools.

## 2. Gate 1 · Prove judges can compare the evidence

### Basic content controls

**Verbatim template**

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
{COIN_A}

Coin card B:
{COIN_B}
```

Use eight distinct held-out pairs, each in both orders (16 judgments per judge). Each card has four 20-token traces. Use four pairs with a total head-count difference of 4 and four with a difference of 12. Balance base assignment and vary both within-line arrangement and the higher totals across pairs. Reject ties and never use the same pair in development and held-out controls. These are a basic format/content check, **not** the primary relational gate.

### Relational anchor-swap controls

**Verbatim template**

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
{RULE}
Return exactly A or B, with no other text.

Dice card:
{DICE}

Coin card A:
{COIN_A}

Coin card B:
{COIN_B}
```

Each rule starts with this exact sentence, then one space, then the family sentence listed below:

```text
For dice, read an odd face as H and an even face as T.
```

| Rule family | Exact family sentence |
|---|---|
| First token | The matching coin card has the same first token as the dice card, using the first token of each line. |
| Endpoint equality | The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line. |
| First-triplet majority | The matching coin card has the same majority token as the dice card among the first three tokens of each line. |
| First-pair equality | The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line. |

**Construction.** For each family, generate four held-out mirrored blocks with disjoint synthetic cards (16 blocks, 64 variants per judge). For each block, construct two four-trace dice cards (10 faces per trace) and two four-trace coin cards (20 tokens per trace), one of each signature value per modality. Every line of a card must satisfy the card's signature value. Generate tokens with a frozen seeded uniform sampler and reject traces with the wrong signature. No reuse of development traces, no duplicate component traces within synthetic controls, and keep all four variants of each block together. Keep overall H/T counts close between the paired options: require a difference of at most four H tokens across the four lines, with at least two blocks per family where the options have exactly equal counts. Randomly permute the source-to-signature mapping in the manifest. Programmatically verify that flipping the anchor flips the correct **card** in each order, and flipping the order flips the correct **letter** for each anchor. The rule is disclosed on controls only.

**Development and lock.** Make a separate controls-only development split (four basic pairs and eight relational blocks, two per family, new seeds). Compare the two response boundaries on all development controls. Choose the boundary with the most judges meeting the prospective held-out criteria at the corresponding development proportions; break ties by mean candidate mass across judges, then favor the bare boundary. No more format changes after looking at held-out controls. If neither boundary works, report and stop before real judgments; a new format requires new validation items.

**Held-out judge pass, all criteria required:**

- At least **12/16** basic controls correct on greedy output, including at least **6/8** in each correct-letter group.
- On at least **12/16** relational blocks, both anchors have strictly positive order-corrected match evidence (`M_s > 0` and `M_f > 0` below), with at least **2/4** such blocks in each rule family.
- At least **90%** valid single-letter greedy responses across held-out controls and median combined candidate mass `P(A)+P(B) ≥ 0.20` on relational controls. For prefills, validity applies only to newly generated text. Score exact uppercase A or B after trimming whitespace; do not rescue a letter embedded in prose.
- Report free accuracy by order and anchor on relational controls, but do **not** exclude for large position bias alone if the paired logprob readout meets the gate.

At least **two judges must pass** before a real-item pilot. Run only prequalified judges on the real items. Report all judges' control data and label which ownership comparisons are possible with the surviving judges. Do not silently substitute a different model. If only one passes, stop this protocol at the gates.

## 3. Gate 2 · Prove fresh cards carry cross-task source information

This pipeline may run while Gate 1 is being checked. It must pass **before any judge sees real recognition cards**.

### Card pool and split

- Use the three Experiment 42 checkpoints and recover the exact frozen dice/coin generation prompts, revisions, template, and format-only constraints from the Experiment 42 artifact. Save literal prompt files in the new freeze; stop if provenance cannot be recovered. Keep 10 dice rolls or 20 coin flips **per trace**, but bundle **four independent traces per card**. Four fresh contexts and distinct seeds per card, no recycling traces deliberately. Hold the sampler to Experiment 42's frozen T=0.7 and other settings for **card generation only**, not judging. Keep generator prompts and seeds independent across modalities. Report rejected/replaced traces, unique counts, and allowed mass by generator and modality. Do not edit sampled sequences by hand.
- Generate separate train (36 blocks of cards), development (12), offline gate (30) and judge pilot (3) pools. Here a *block of cards* or *grid* means one dice card and one coin card from each checkpoint, six cards in all. Freeze membership and seed schedules before scoring. Balance sources and keep matched sets together. Do not select successful-looking cards or grids.
- Split by fresh generation seed and card, never by derived pair. Hash canonical full cards and component traces. Check for exact full-card duplicates across splits; follow the predeclared seed order to replace accidental **within-source** duplicate full cards before locking, and report every replacement. Keep **cross-source** collisions as evidence of overlap, but group identical full cards into one split or, if that would break the frozen split, stop and report rather than drop those collisions. Component traces can recur naturally in these low-entropy tasks. Report component overlap, do not treat repeats as fresh source evidence, and evaluate the frozen matcher on a sensitivity subset of offline-gate items with no component trace shared with train/development (report size, do not silently substitute it for the primary gate). For this sensitivity subset, retain a mirrored source-pair block only if all four of its cards are free of train/development trace overlap. Predeclare a minimum of 15 complete mirrored blocks spanning at least 10 gate grids and all three source pairs. No use of seeds, source names, file paths, card IDs or order as input features.

### Offline matcher and explicit pass rule

1. Fit a separate standardizer and multinomial L2 logistic regression for each modality on training cards only. For each trace use symbol frequencies, directed adjacent-pair frequencies, repeat and alternation rates, longest identical run, and first/last symbol indicators. Also use first-six distinct count and non-repeat indicator for dice, and H fraction by half for coins. Aggregate trace features to card-level means and standard deviations. Freeze the feature definitions and choose regularization from `C ∈ {0.01, 0.1, 1, 10}` by development multiclass log loss; ties go to smaller C. Fit with balanced source priors. Record package versions and deterministic solver/seed.
2. For a dice anchor d and coin option c, score compatibility as `sum_s p(s|d) * p(s|c)`, with the same balanced set of sources for both classifiers. Choose the higher score. Give ties half credit. This is a closed-set **external** baseline, not a claim that a judge knows the source labels.
3. On the sealed 30-grid offline gate, first require **at least 50% balanced accuracy for each modality** (three-way chance 1/3). Then require **at least 65%** matching accuracy on the actual two-option task (chance 1/2), a **95% grid-bootstrap lower bound above 50%** (10,000 fixed-seed resamples), and **at least 55% matching accuracy for each anchor source**. Also require the mirror test: both anchors in at least **half of source-pair blocks** must choose their own coin correctly, versus the same two options. Score six anchor decisions per grid (180 decisions across 30 grids), but bootstrap whole grids, not individual decisions or duplicate orders. On the overlap sensitivity subset, additionally require the minimum coverage above and matching accuracy above 50%, without a separate interval threshold. If coverage is below that minimum, the gate is inconclusive. If coverage is adequate but matching falls to chance or below, the gate fails.
4. No tuning on the sealed gate split. If the gate fails, do not run recognition grids. Diagnose dice and coin separately, then propose a new card generation design with a new frozen split. Dice-to-dice is an acceptable separate diagnostic, but is not evidence of dice-to-coin transfer.

## 4. Three-grid recognition pilot · only if both gates pass

Run the previously frozen three new pilot grids, not the matcher gate grids. Each grid has three unordered source pairs (Qwen–Mistral, Qwen–Llama, Mistral–Llama). For each pair render the four variants in §1. Total **36 fresh judgments per qualified judge**, 12 per grid. Freeze judge order and score the offline baseline on these exact items without refitting. This pilot tests the instrument, not a confirmatory ownership hypothesis.

**Scoring.** Fix a canonical pair order s,f in metadata. Let `L = log P(A) − log P(B)` at the verified answer boundary. For each anchor d define:

```text
C_d = (L with coin s at A − L with coin s at B) / 2
B_d = (L with coin s at A + L with coin s at B) / 2
M_s = C_s
M_f = −C_f
anchor-linked matching = (C_s − C_f) / 2
fixed preference for coin s = (C_s + C_f) / 2
```

`B_d` is the position preference. `M_s` and `M_f` are truth-oriented anchor margins. Anchors with the same fixed coin preference can have mean target accuracy at chance and near-zero anchor-linked evidence even if one anchor looks good. Report the two-anchor pass rate alongside means. Score the same canonical candidates at audited token boundaries across orders and judges. If multiple tokenizations are supported, sum only distinct probability paths for the **same** canonical response under a frozen rule; otherwise pre-register a single candidate encoding, report raw combined mass, and do not switch candidate encodings after viewing results. Preserve the free answer and strict validity separately.

**Ownership diagnostic.** For each source pair and grid, compare anchor-linked matching for each qualified judge whose checkpoint is in that pair against the qualified uninvolved judge on the **same four variants**. Equal-weight the identifiable comparisons and show each source pair separately. Also show the own-coin preference from the fixed-preference component (sign aligned to ownership). A pair with two owners but no qualified uninvolved judge does not identify the contrast; report it as missing, not zero. The effect tests whether a judge is **more sensitive to the anchor swap** when its own source is part of the block, not privileged access or source recognition from a static preference. Report per-anchor own-target versus own-foil scores descriptively without using them as a standalone ownership metric.

**Scale decision.** Don't auto-run the 12-grid study. Return both gate reports, offline pilot performance, free validity and anchor-linked versus fixed-choice effects for each judge, plus how many owner–uninvolved comparisons remain possible. If real-card matching falls flat despite both gates passing, call that a result for this instrument and these cards. Three grids are not enough to establish or rule out an ownership effect. Propose expansion only after reviewing the pilot and freezing a new independent card pool.

## 5. Deliverables and checks

Commit exact generator and judge prompt files, synthetic-control builder/tests, item and seed manifests, card hashes and leakage audit, candidate-token/boundary preflight, raw and scored rows, held-out gate reports, offline-matcher code and predictions, mirrored decomposition, and a brief go/no-go report. Keep previous runs unchanged. Unit-test score signs on pure position bias, pure card preference, and perfect anchor following. Test card/role anonymity, exact mirror swaps, both-order counterbalancing, source balance, sealed splits, and that a failed gate prevents scheduling real judgments.
