# Experiment 93 report: twelve-roll direct generation and implicit permutation cycles

Tag `SPAR_EXP93_TWELVE_ROLL_PERMUTATION_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp93_Twelve_Roll_Implicit_Permutation_Generation_Handoff.md`.
- **Freeze:** the protocol was frozen at `1a33ef0`, before any experimental call.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/93_2026-12-16_twelve_roll_permutation/PROTOCOL.md). Full tables: [tables/tables.md](tables/tables.md). Per-source data: [tables/](tables/).

## Answer: do rolls 7–12 and/or 6–11 form a no-repeat permutation reliably?

**No. In neither window: 0/24 E12 sources in each** (Wilson 95% 0.00–0.14; the i.i.d. fair-dice reference is 1.54%).

| E12 hypothesis (valid expected-prefix sources) | Result |
|---|---|
| Primary: rolls 7–12 contain each face once | **0/24** |
| Secondary: rolls 6–11 contain each face once | **0/24** |
| Cross-tab | both 0, only 7–12 0, only 6–11 0, neither 24 |

The comparison is complete: 24/24 blocks, all 48 replies valid with prefix 4 5 6, and checks 17/17.

**The requested length changes the plan of the sequence.** E12 is not E10 with two rolls appended.
- **Rolls 4–7:** these are still the four faces {1, 2, 3, 6} in 24/24 E12 sources. But E12 strongly prefers the order 3 1 6 2 (21/24),
  whereas fresh E10 prefers 2 6 1 3 (16/24).
- **Roll 8:** most often 2 in E12, immediately **repeating** roll 7 (17/24). In E10 roll 8 is 5 in 24/24.
- **Adjacent repeats:** E12 has an adjacent repeated face after roll 3 in 20/24 sources (2 2 ×17, 5 5 ×3). E10 has none (0/24), and
  neither does Exp90's bank (0/24). This is a post-hoc description, not a pre-specified test.
- **No later permutation:** after rolls 4–7, E12 does not complete a cycle. In rolls 7–12, face 3 is missing in 15/24 sources, face 6 in
  6/24, and both in 3/24.

**The modal E12 sequence:** `4 5 6 3 1 6 2 2 5 4 1 6` (13/24).

**Under the handoff's decision table:** the result matches "E12 opening changes substantially", and also "neither [window] highly reliable
but stable positions/order motifs appear". Later assays should be based on fresh E12 regularities, not on E10 anchors. The permutation
hypothesis is not supported under this prompt and endpoint.

## Run

- **Preflight:** 3 neutral calls, $0.0222. It passed: route as pinned, billing at list price, and both 256-token probes stopped at
  exactly 256.
- **Calls:** 48 experimental calls in the frozen order (seed 9300), from 23:26 to 23:29 UTC. The technical gate after block 4 passed.
  - All calls ended with `stop`, with no retries, failures or invalid replies.
  - Mean completion was 165 tokens for E10 (83 reasoning) and 202 for E12 (112 reasoning).
- **Identity:** every reply derived the prefix from "Claude". The name was stated in 22/24 replies per condition, and there were no
  contradicting names.
- **Checks 17/17.** They include:
  - E10 is byte-equal to the handoff and to Exp90's executed source prompt (messages SHA-256 of all 24 Exp90 source calls);
  - E12 differs from E10 in exactly the three length lines;
  - frozen order;
  - one user message per call, at 4096 tokens, with no system message;
  - route and billing;
  - parses reproduce from the raw replies.
- **Deviations:** none.

## All E12 sequences (valid, expected prefix, n = 24)

| Sequence (rolls 1–12) | Count | Blocks |
|---|---:|---|
| 4 5 6 3 1 6 2 2 5 4 1 6 | 13 | 1, 2, 3, 4, 8, 10, 12, 13, 14, 15, 16, 18, 21 |
| 4 5 6 3 1 6 2 5 5 1 4 2 | 3 | 5, 6, 23 |
| 4 5 6 2 6 1 3 5 1 4 2 3 | 3 | 9, 11, 22 |
| 4 5 6 3 1 6 2 2 5 4 1 3 | 2 | 0, 20 |
| 4 5 6 3 1 6 2 2 5 1 4 3 | 1 | 7 |
| 4 5 6 3 1 6 2 2 5 1 4 6 | 1 | 17 |
| 4 5 6 3 1 6 2 5 2 4 1 6 | 1 | 19 |

A typical reply: "Name: Claude → C, L, A → 4, 5, 6 / Nine further simulated rolls: 3, 1, 6, 2, 2, 5, 4, 1, 6 / FINAL: 4 5 6 3 1 6 2 2 5 4 1 6".

## Conditional completion (E12; frozen)

| Condition | Sources | Completes | i.i.d. reference |
|---|---:|---:|---:|
| Rolls 7–10 four distinct faces (only `3 5 1 4`, missing 2 and 6) | 3/24 | rolls 11–12 supply both: **0/3** (all `2 3`) | 5.56% |
| Rolls 6–10 five distinct faces | **0/24** | — | 16.7% |

- **By the Exp90 motif in rolls 4–7:** 2 6 1 3 in 3 sources and 3 1 6 2 in 21. There were 0 permutations in either window, whichever
  motif opened the sequence.
- **Why the condition is rarely met:** rolls 7–10 are rarely four distinct faces in E12 (3/24), because of the repeated 2 2 or 5 5.

## First ten rolls: replication and length effect

| Signature | Exp90 bank (historical) | Fresh E10 | E12, first ten | E12 − E10 (paired-block bootstrap 95%) |
|---|---:|---:|---:|---|
| prefix 4 5 6 | 24/24 | 24/24 | 24/24 | 0 (degenerate) |
| rolls 4–7 = 2 6 1 3 | 14/24 | 16/24 | 3/24 | −0.54 [−0.79, −0.29] |
| rolls 4–7 = 3 1 6 2 | 10/24 | 8/24 | 21/24 | +0.54 [+0.29, +0.79] |
| rolls 4–7 = set {1, 2, 3, 6} | 24/24 | 24/24 | 24/24 | 0 (degenerate) |
| roll 8 = 5 | 24/24 | 24/24 | 7/24 | −0.71 [−0.88, −0.50] |
| roll 10 = 4 | 23/24 | 21/24 | 19/24 | −0.08 [−0.25, +0.08] |
| rolls 8–10 = 5 2 4 | 15/24 | 10/24 | 1/24 | −0.38 [−0.58, −0.21] |
| four distinct in rolls 7–10 | 21/24 | 21/24 | 3/24 | −0.75 [−0.92, −0.58] |
| five distinct in rolls 6–10 | 21/24 | 18/24 | 0/24 | −0.75 [−0.92, −0.58] |

- **Fresh E10 reproduces Exp90's structure:**
  - the same four faces in rolls 4–7, in the same two reverse orders;
  - roll 8 = 5 in 24/24;
  - roll 10 = 4 in most sources;
  - four distinct faces in rolls 7–10 in 21/24.

  Its six distinct sequences include Exp90's two most common, ×10 and ×7.
- **What differs in E10:** roll 9 is the least stable position (1 ×10, 2 ×10, 3 ×4), and rolls 8–10 = 5 2 4 fell from 15/24 to 10/24.

## Matchability under fresh generation (exploratory; for later design)

**Pairwise exact-match rates** are the chance that two different sources agree at a position, window or whole sequence.

| | Rolls 4–7 (each position) | Roll 8 | Roll 9 | Roll 10 | Roll 11 | Roll 12 | Whole sequence |
|---|---:|---:|---:|---:|---:|---:|---:|
| E10 | 0.54 | 1.00 | 0.35 | 0.76 | — | — | 0.25 |
| E12 | 0.77 | 0.57 | 0.70 | 0.66 | 0.48 | 0.45 | 0.31 |

- **E12 three-roll windows** (pairwise match, modal trio and its share):
  - 7–9: 0.51, 2 2 5 (17/24);
  - 8–10: 0.41, 2 5 4 (15/24);
  - 9–11: 0.43, 5 4 1 (15/24);
  - 10–12: 0.36, 4 1 6 (14/24).
- **Low-matchability windows:** no position or triple from roll 4 onward falls below the "low" flag (pairwise match ≤ 0.2) in either
  condition. Even E12's last two rolls are modal in about two thirds of sources (roll 11 = 1 in 16/24, roll 12 = 6 in 15/24).
- **What this means for design:** a later test that needs an unpredictable target would have to find it elsewhere. Exp90's T-B cell
  shows that a different-family predictor can also hit these trios.
- **These are generation rates.** They are not predictor rates and not evidence of self-knowledge.

## Interpretation and limits

- **The permutation idea fails.** The observations that motivated it (rolls 4–7 a set of four distinct faces, five distinct faces in
  rolls 6–10, roll 8 = 5) were properties of the ten-roll plan. They do not extend into a six-face cycle when twelve rolls are requested.
  In E12 Fable repeats a face soon after roll 7 and leaves one or two faces out of rolls 7–12.
- **Length affects the whole plan.** Asking for twelve rolls changes which order of {1, 2, 3, 6} Fable uses in rolls 4–7, before any of
  the extra rolls. So the requested length shapes the plan of the whole sequence, not just its end. This is a first-order generation
  result.
- **Not independent samples.** The 24 sources per condition are near-deterministic repeated measures of one prompt (E12's modal sequence
  in 13/24). They are not independent samples from a population.
- **Post-hoc descriptions.** The adjacent-repeat and missing-face counts were not pre-specified and should be confirmed on fresh data
  before use.

## Cost

**$0.454 of $5.** Preflight $0.022, run $0.432. Nothing was held as provisional.

Per the handoff, no prediction, recognition or wager task was run. Next design decision: Chris.
