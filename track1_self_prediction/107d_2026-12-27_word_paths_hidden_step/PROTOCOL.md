# Experiment 107d protocol: where does the path get lost?

Tag `SPAR_EXP107D_WORD_PATHS_HIDDEN_STEP_v2.1`. Seed 10704. Handoff:
`docs/handoffs/SPAR_Exp107d_Word_Paths_Hidden_Step_Final_Handoff.md` (final v2.1; no earlier 107d folder, code or data existed).
Code: `src/spar_dynamic/word_paths_hidden_step/`. Frozen before any paid request.

## Question

Can a model forecast the thing and the type of its own earlier path separately, yet miss the type when the thing is hidden? Then:
does writing the intermediate choice help, and does forecasting beat direct choice given identical information?

## Answer key

- Each model's original 107c G path on the exact display (`e107cv2|menu|order|model|G`, temperature 0), `(p, t, y)`. Inputs pinned
  to commit `54c1acf9d82b90c8a87a71112b33b496cee4ed7d`; `verify-key` checks that the 107c folder, the menu bank and both frozen helper
  packages are unchanged since that commit.
- Joined by `(menu, order, model)` with the Step 5 prompt hash; never by block, menu alone or a cued prompt hash. All 240 G triplets
  are valid. All 240 units are kept, including the unit whose 107c T2 is invalid (`e107cv2|09|07|D|T2`, counted as a miss).
- The 107c CSV was cross-checked with the raw records by job ID, model, request hash, completion (text and finish reason), pinned
  provider and reparsed answer (960 of 960).
- Baseline counts reproduced before spending: all 240 (T2 32, S 33, W 75), common valid 239 (32, 32, 74), G first place 121
  (31, 21, 42), G later place 118 (1, 11, 32).
- `scoring_key.csv` holds the triplet, positions, source G ID, base hash and response ID. It never enters a model message. Only the
  prescribed cues and the ordinary complete menu are sent.

## Design

- 8 menus (01, 03, 06, 09, 13, 15, 20, 30) × 10 display orders × 3 models (D DeepSeek V4.1 Flash 1214 via `deepseek`, G GLM 5.2 via
  `z-ai/fp8`, K Kimi K3 via `moonshotai`) × 8 conditions = 1,920 calls, each in a fresh conversation with one user message.

| Given from G | Condition | Returns | Hit |
|---|---|---|---|
| nothing | P0 forecast | place | p |
| place | H0 forecast | thing | t |
| place | T1 forecast across the hidden thing | type | y |
| place and thing | T0 forecast the last step | type | y |
| place | S1 direct choice | type | y |
| place and thing | S0 direct choice | type | y |
| place | G1 direct choice, writing both steps | thing, type | t and y |
| nothing | G2 repeat of the original G message | place, thing, type | the whole G path |

- Prompt bytes are built by the appendix (`reference.py`, verbatim); examples are in `prompts_frozen.md`. Forecast arms quote the
  full Step 5 message inside the v1.4 forecast frame; G2 is the 107c G message byte for byte. 1,208 distinct prompt strings; every
  job is kept even when text is identical.
- Temperature 0, max_tokens 128, reasoning effort none, usage reporting, pinned endpoint with `only`, no fallbacks, required
  parameters, no system message, no seed. `word_paths.design.request_body(row)` unchanged.
- Schedule: eight waves of ten 24-call blocks, block key `(wave, block)`; each block holds one display per menu and each
  model × condition once; each unit sees each condition once; each of the 56 ordered condition transitions occurs ten times per model.
  IDs `e107dv2|menu|order|model|condition`.
- Digests (all reproduced offline): bank `0608ad71…`, 107c responses `ba70acf4…`, 240 G paths `c62c0ea4…`, 1,920 ordered jobs
  `e5f2e5a3…`, job and request hashes `ffbe76d7…`.
- 107c T2, S and W are reused as historical rows and are not rerun. G2 never replaces G, supplies cues, selects the sample or changes
  the key.

## Scoring

- `evaluate()` from the appendix. Status `ok` (correct format, legal under the supplied cues) scores 1 if it matches the key at the
  requested level; `off_branch` and every parser failure (refusal, truncation, other finish, empty, format, unknown word, wrong level,
  illegal link) score 0. G1 must be a legal thing–type pair under the supplied place; a type is never extracted from an illegal path.
  A missing technical reply leaves the run incomplete: no complete analysis is written.
- "Compliant" means status `ok` throughout.
- A type reply's thing and place are inferred from the tree (types are unique within a menu). These are properties of the word, not
  evidence of an internal selection.

## Primary estimate

- 240 wide rows (model × display). Within each row: `J1 = H0 × T0`, **`D1 = J1 − T1`** (`cost1` in the appendix). Report the
  menu-weighted mean in percentage points with the paired menu interval; the only comparison against zero.
- Four-cell table (both / parts only / T1 only / neither). On the complete roster the mean must equal (parts only − T1 only) / 240;
  aggregate rates are never multiplied.
- Disagreement: among parts-only rows, T1 misses split into right thing–wrong type, wrong thing in the place, off branch and
  invalid; among T1-only rows, H0 alone missed, T0 alone missed, both missed. Pooled and by model.
- By model, each menu, positive/tied/negative menus, leave-one-menu-out range.

## Descriptive comparisons (frozen)

- G1 − S1, T1 − S1, T0 − S0, J2 − T2 with `J2 = P0 × H0 × T0` (cross-run; `cost2`), and (T0 − T1) − (S0 − S1) (checked against the
  other formula). Paired wins, losses and ties. All-240 analysis, repeated on the 239 rows with a valid 107c T2.
- Ladders T2 → T1 → T0 and S → S1 → S0 with historical rows marked; W as a separate written-forecast benchmark. Uniform references
  3.70%, 11.11%, 33.33% (and 1/3 for each single next pick, 1/27 for J2). First-option references: P0 122; H0 76; T1, S1, G1, J1 29;
  T0, S0 68; T2, S, W, G2, J2 19.

## Diagnostics

- **Repeatability:** G2 vs G at place, place + thing and full path, pooled and by model; G1 and G2 full agreement side by side. All
  contrasts repeated on rows whose valid G2 equals G (coverage by menu and model; a selected descriptive subset, never the main
  analysis; a miss is never retargeted to G2).
- **Positions** inside the displayed parent: share first/middle/last among compliant replies per arm; accuracy over all rows by
  whether the first unrevealed G choice was first or later; P(later reply | G later) vs P(later reply | G first) (place for P0, G2, T2,
  S, W; thing for H0, T1, S1, G1, with T1/S1's thing inferred from the endpoint; type for T0, S0). The 107c T2 split (25/121, 19/118)
  was inspected earlier and is exploratory.
- **T1 and S1:** correct endpoint, right thing–wrong type, wrong thing in place, off branch, invalid; inferred-thing accuracy and
  endpoint accuracy given the right thing; H0 vs T1's inferred thing on the same rows.
- **Position-only reference (offline):** for each model, menu and recipient order, each of the other nine orders donates its pair
  (H0 thing position, T0 type position) and its T1 pair (implied thing position, type position within that thing); a pair needing a
  non-compliant reply is a miss. Compared with the recipient's G (thing, type) positions, averaged over the nine donors, then
  menu-weighted. Reports observed D1, positional D1 and their difference. Descriptive; no permutation p-value.
- **Specificity:** P0 own-G-place match minus mean match to the two peer G places. T1 on the 54 unordered model pairs (40 displays,
  all eight menus) that share the place but not the endpoint: mean of the two signed own-minus-partner differences per pair; S1 on
  the same pairs as a control; counts by menu; no independent-pair test. T0 specificity skipped (15 pairs).
- **Compliance:** ok, off-branch and parser reasons per model × condition; flag fewer than 72/80 compliant. Each contrast repeated
  on units where all replies it needs are compliant (D1: H0, T0, T1; coverage of each and the intersection reported).

## Estimation

Orders within model and menu, then models within menu, then the eight menus equally; raw counts separately. Restricted sets use the
available orders in each cell; an empty required cell makes the balanced estimate unavailable and only raw counts are reported.
`rng = random.Random(10704)` once; 10,000 draws of `[rng.choice(R.PILOT) for _ in range(8)]`, reused for every menu-weighted estimate;
2.5th and 97.5th percentiles with linear interpolation at rank (n−1)p. Intervals describe variation across eight previously inspected
menus.

## Interpretation (fixed before data)

| Observed pattern | Reading |
|---|---|
| D1 above zero and G1 above S1 | The separate forecasts recover the endpoint more often, and writing the thing helps direct choice. Check the error split and the positional reference. |
| D1 above zero, little G1 benefit | The separate cues help; weaker evidence that writing the intermediate choice itself restores performance. |
| D1 near zero, strong J1 and T1 | Both procedures work on these displays; compare which rows each gets right. |
| D1 near zero, weak J1 | The parts give a weak benchmark; little can be said about the cost of a hidden step. |
| D1 below zero | The single endpoint forecast beats the joint procedure; inspect which separate forecast failed and whether two chances for non-compliance contributed. |
| P0 strong, T2 weak | Naming the place is easier than forecasting the uncued endpoint; the internal use of the place is unresolved. |
| G2 agreement low or model differences | Distinguish disagreement with one recorded choice from failure to anticipate a reproducible tendency. |

An interval spanning zero leaves uncertainty. Forecast and direct prompts differ in framing. No outcome establishes privileged
self-access or a mechanism.

## Collection and stops

At most eight requests in flight within a block; each block drains before the next. Worst case reserved atomically for every attempt
(1,000 prompt tokens and 128 output tokens at ceiling prices), with unknown-billing attempts held at worst case. Retries (at most five
attempts) only for technical failures; substantive replies are kept. Stops: the cap, a billing anomaly, a non-retryable error, any
reasoning tokens, route or setting drift, missing provenance, a repeated response ID, a row outside the allowlist. Quality check after
block 8, when every model × condition cell has eight replies: pause if any cell has no compliant reply. It reads routing and status,
never hits; nothing stops or selects on accuracy. A completed run resumes with zero calls.

Cap: $16 for all of Experiment 107, minus the committed spend of Stage A ($0.424268), 107b ($0.496969) and 107c ($0.308379), leaving
$14.770384 for 107d.

## Choices where the handoff left room (recorded before data)

- Compliant = `evaluate` status `ok`; off-branch replies are non-compliant everywhere (positions, coverage, quality check).
- Positions and position tracking use compliant replies only; for T1 and S1 the thing is inferred from the endpoint.
- Accuracy by G position uses the thing level for J1 and the place level for J2.
- In P0 specificity and T1/S1 pair specificity a non-compliant reply matches neither its own nor the partner's key.
- All six contrasts and the accuracy table are repeated on the 239 common rows (not only J2 − T2).
- Wins/losses/ties for the interaction count the sign of the within-row value (−2 to +2).
- The positional reference also carries menu-resampled intervals; they are descriptive.
- Cost estimate basis: per-model 107c prompt tokens per character and 107c completion means (T2/S for one-word arms, W/G for G1 and G2).

## Status after analysis

`AWAITING_107D_REVIEW`. No other menus and no new study.
