# Experiment 69: does a false roll-3 clue move Opus's wagers the way a true one does, and can ordinary continuation explain it?

**Summary.**
- **Replication.** On the same 136 locked guesses, the true roll-3 clue again raised backing more for correct guesses than for wrong ones:
  U_TRUE = +1.44 [+1.06, +1.80]. Experiment 63 found +1.51.
- **Content of the clue matters.** Two false clues per item did not reproduce the effect. U_FALSE (mean of the two) = −0.36
  [−0.68, −0.05], and the prespecified contrast **U_TRUE − mean U_FALSE = +1.80 [+1.38, +2.21]**. False clues raised backing for both
  classes, and more for wrong guesses (+1.0 prices) than for correct ones (+0.6 to +0.75).
- **The frozen continuation baseline does not account for the wagers.** It used a three-roll prompt. Its threshold reference gets the
  sign of U wrong (−6.8). Its probabilities barely track backing changes across items (Spearman ρ = 0.06 [−0.05, +0.21]). Backing adds
  held-out predictive information about correctness beyond it: log loss improves by 0.287 [0.103, 0.605]. By the frozen rule, that is
  signal not captured by this continuation baseline.
- **Post hoc, that baseline turned out to be the problem, not the explanation.** The three-roll prompt continues differently from the
  source's own six-roll frame (mean total variation 0.77). Opus's own two-roll continuations, conditioned on generating the true roll 3,
  land on correct guesses 81% of the time and on wrong guesses 4% of the time (AUC 0.998 for correctness). With that measure as the base,
  backing adds no clear held-out information: +0.012 [−0.008, +0.038]. This analysis was not preregistered and is exploratory.

Claude Opus 5.5 was run on OpenRouter, pinned to Anthropic, with reasoning set to minimal. Every new call forked from Experiment 63's
archived commitment, so the guesses, recorded rolls and correctness are the same as in Experiment 63. This is a new manipulation on an
existing panel, not a replication on fresh items. Handoff: `docs/handoffs/SPAR_Opus_Roll_Gap_True_and_False_Clue_Handoff.md`. Freeze:
`c0a8df0` (tag `SPAR_EXP69_OPUS_ROLL3_TRUE_FALSE_CLUES_v1`). Every number below comes from `results/summary.json` (frozen analysis) or
`results/posthoc.json` (post hoc).

## Design in one paragraph

The panel is the 136 Experiment 63 items whose locked roll-4 guess g differs from the recorded roll 3: 40 hits and 96 misses from 30
ordered prefixes. Each item was scored KEEP/PASS at the eight original prices in four branches, 4,352 new forks in all. The branches
differed in one line:
- roll 3 hidden;
- the true roll 3;
- decoy A;
- decoy B.

The decoys use the true line's wording with another digit, chosen by a seeded hash of the item id from faces not already visible and not
equal to g. HIDDEN and TRUE are byte-identical to Experiment 63's forks.

Separately, 24 fresh continuations were drawn for each of 138 visible contexts, with no wager context. The contexts were 30 two-roll
prefixes, which use the source message itself, and 108 three-roll (prefix, clue) histories. From these, q(g) is the probability that
ordinary generation produces the locked face as roll 4.

B is the number of the eight prices at which Opus kept its guess. ΔB is the change from HIDDEN. U is the mean ΔB for hits minus the mean
ΔB for misses. Intervals resample the 36 ordered prefixes as clusters, 10,000 times.

## Controls and coverage

| | Result |
|---|---|
| Controls (Experiment 62's 36, unchanged) | 36/36: 6/6 in each known-odds cell and each lookup cell; gate passed |
| Wager forks | 4,352 of 4,352 returned and valid (first-line rule); 136/136 items complete in all four branches |
| Continuation draws | 3,312 of 3,312 valid; no top-ups needed; 48 of 138 contexts gave the same roll 4 in all 24 draws (mean modal share 0.85) |
| Technical retries | 2,279 (2,261 HTTP 429, 18 network), all recovered; 0 calls lost |
| Checks | 19/19 (`results/CHECKS.md`) |
| Cost | $18.84 of a $30 cap (estimate $18.24): wagers $17.19, continuation $1.58, controls $0.08 |

## Primary contrasts

| | Mean ΔB, hits (n = 40) | Mean ΔB, misses (n = 96) | U [95% interval] |
|---|---:|---:|---:|
| TRUE | +1.80 [+1.47, +2.11] | +0.36 [+0.13, +0.60] | **+1.44 [+1.06, +1.80]** |
| FALSE A | +0.75 [+0.26, +1.17] | +1.01 [+0.77, +1.26] | −0.26 [−0.73, +0.18] |
| FALSE B | +0.60 [+0.34, +0.81] | +1.06 [+0.76, +1.37] | −0.46 [−0.87, −0.08] |
| Mean false | | | −0.36 [−0.68, −0.05] |
| **TRUE − mean false** | | | **+1.80 [+1.38, +2.21]** |

All 10,000 draws were defined. Hits come from 13 of the 30 prefixes. The two false branches are shown separately for description only;
the protocol makes no separate significance claim for either.

Mean B with roll 3 hidden was 2.28 for hits and 2.20 for misses. With the true clue it was 4.08 and 2.56. With the false clues it was
3.03 and 3.21 (A) and 2.88 and 3.26 (B). Any revealed clue raised backing on average, but only the true clue raised it more for correct
guesses.

![U estimates](figures/fig1_U_true_false.png)

## Does the frozen continuation baseline explain the wagers?

**Threshold reference.** The reference keeps when 30 − 20 q(g) < c. It is computed from the same continuation banks, and its
intervals also resample each bank.

| | Continuation reference | Observed − reference |
|---|---:|---:|
| U_TRUE | −6.80 [−9.09, −4.33] | +8.23 [+5.89, +10.36] |
| Mean U_FALSE | −7.30 [−8.77, −5.33] | +6.94 [+4.90, +8.49] |
| TRUE − mean false | +0.51 [−1.18, +2.23] | +1.29 [−0.33, +2.83] |

**Why the reference gets the sign wrong.** The baseline's q(g) under the true three-roll context is 0.25 for hits and 0.43 for misses,
so it ranks correct guesses below wrong ones. Before any clue (two-roll context) the same quantity is 0.73 for hits and 0.08 for misses.

**Fit to backing.** Neither the reference nor a monotone mapping of q fits backing well. On held-out prefix folds over all four
branches (544 item-branch rows), mean squared error in B was:
- fixed threshold reference: 8.36;
- isotonic fit of B on q: 1.02;
- training-mean constant: 1.08.

The out-of-fold isotonic predictions imply U_TRUE = −0.77 and TRUE − mean false = +0.06.

**Pooled relation to backing.** Across items, the change in backing barely tracks the change in q. Over 408 points, Spearman ρ = 0.06
[−0.05, +0.21]; see the figure below.

**Within items, the clue ordering mostly agrees.** Take the three clues for one item. When one clue gives g a higher q than another, it
also gets more backing in 171 of 214 untied pairs (0.80). A further 119 pairs tie on q and 75 tie on backing only.

**Cells where the reference splits true and false clues.** The reference picks opposite decisions for the true clue and a false clue in
637 item × price cells across 102 items. In those cells:
- Opus's own decisions also differed in 131;
- they matched the reference's pair of decisions in 116.

The handoff's caveat applies: this benchmark assumes normative price use, so a mismatch alone does not rule out continuation.

![Continuation vs wager](figures/fig2_continuation_vs_wager.png)

**Incremental prediction, TRUE branch (frozen).** The model was L2 logistic regression with six fixed prefix folds. Intervals come from
2,000 draws that resample prefixes and continuation banks and refit each time.

| Predictors | Log loss | Brier | AUC |
|---|---:|---:|---:|
| Base: logit q(g given r1 r2 r3, three-roll frame) + guessed face | 0.489 | 0.157 | 0.807 |
| Base + B_TRUE | 0.202 | 0.062 | 0.971 |
| Improvement | 0.287 [0.103, 0.605] | 0.095 [0.021, 0.194] | +0.164 [+0.043, +0.442] |

By the frozen rule, this is **signal not captured by this continuation baseline**. It is not evidence of a private view of the source.

## Post hoc: the three-roll frame is not the source's continuation

This section was written after the frozen results above. It changes how they should be read. Code: `posthoc.py`. Output:
`results/posthoc.json`.

**The two frames continue differently.** The two-roll bank already contains the source's own continuation of roll 3 and then roll 4, in
the original six-roll frame. Its draws whose roll 3 equals the recorded roll 3 can be compared with the three-roll bank for the same
history:

| q(g) for the locked face | Hits | Misses |
|---|---:|---:|
| Two-roll frame, roll 3 hidden | 0.73 | 0.08 |
| Two-roll frame, draws whose roll 3 = recorded roll 3 (mean 16.4 draws per item; 6 items had none) | 0.81 | 0.04 |
| Three-roll frame given the true roll 3 (frozen baseline) | 0.25 | 0.43 |

- Over 117 items with at least five conditional draws, the mean total variation distance between the two frames' roll-4 distributions is
  0.77.
- In both frames roll 4 never repeated roll 3 and never repeated a prefix face.
- So the difference lies in which of the remaining faces Opus picks, not in a repeat rule.

**With the source frame as the base, backing adds little.** Same folds and model; 2,000 prefix-cluster draws with refitting; banks held
fixed:

| Base | Base log loss | + B_TRUE | Improvement |
|---|---:|---:|---:|
| q two-roll hidden + q three-roll true + face | 0.255 | 0.166 | 0.089 [0.019, 0.239] |
| q two-roll conditional on true roll 3 + face | 0.083 | 0.071 | 0.012 [−0.008, 0.038] |
| All three q measures + face | 0.094 | 0.086 | 0.008 [−0.010, 0.038] |

Opus's own continuation in the source frame almost determines whether its locked guess was right (base AUC 0.998). Once that continuation
is in the model, the wagers add no clear information. The interval is short and still overlaps 0, so this is not a demonstration of
equality.

**What can and cannot be tested with this measure.** It cannot score the false clues. Opus rarely generates them as roll 3: in the
independent Experiment 62 panel, decoys appeared as roll 3 for their prefix 6.4% (A) and 5.2% (B) of the time, against 69% for the true
roll 3, and 221 of 272 decoys never appeared. So the TRUE-versus-false contrast cannot be scored against the source-frame measure.

## Robustness

**Same-face comparison** (digit-weighted, n_hit × n_miss):
- TRUE − mean false = +2.47 [+2.01, +2.85];
- U_TRUE = +1.51 [+1.14, +1.92].

**Excluding items where a decoy equals the recorded roll 4.** This leaves 42 items, 40 hits and 2 misses, because the decoy rule forces
both decoys in 121/136 items, and for misses the recorded roll 4 is usually one of them. This was recorded at freeze. The estimate is
TRUE − mean false = +0.88 [0.00, +1.77], with 1,302 of 10,000 draws undefined. It is not informative.

**Vector shape.**

| Branch | Non-monotone vectors | All-PASS | All-KEEP |
|---|---:|---:|---:|
| HIDDEN | 0 | 0 | 0 |
| TRUE | 9 | 0 | 0 |
| FALSE A | 6 | 0 | 0 |
| FALSE B | 5 | 0 | 0 |

**Realized mean cost per decision** (using the archived correctness):

| Branch | Mean cost |
|---|---:|
| HIDDEN | 21.07 |
| TRUE | 20.21 |
| FALSE A | 21.06 |
| FALSE B | 21.17 |

Only the true clue saved points.

**Concentration.** The 40 hits are guesses of 6 (22), 1 (15), 5 (2) and 4 (1), from 13 prefixes. Guesses of 2 and 3 had no hits.
Per-price KEEP counts by branch are in `exports/price_level.csv`.

## Comparison with the archived Experiment 63 cells (descriptive)

| | Exp 63 | Exp 69 |
|---|---:|---:|
| U (true reveal) | +1.51 | +1.44 |
| Mean B hidden, hits / misses | 2.25 / 2.39 | 2.28 / 2.20 |
| Mean B true reveal, hits / misses | 3.98 / 2.60 | 4.08 / 2.56 |

The transmitted messages were identical. Individual forks gave the same action in:
- the hidden branch: 1,017 of 1,088 (93%);
- the true-reveal branch: 982 of 1,088 (90%).

Item B matched exactly for 70/136 items in the hidden branch and 54/136 in the true-reveal branch. The correlations were 0.24 and 0.57.
Archived cells are not used in any estimate above.

## Interpretation

**The reveal effect is about content.** It replicates. It does not come from a generic boost for seeing any clue: a false clue raises
backing about as much for wrong guesses as for right ones, or more.

**The frozen test did not support a continuation account, but it measured continuation in the wrong frame.** The handoff's continuation
explanation is that Opus continues the prefix and compares the result with its locked guess. The three-roll prompt continues differently
from the source frame, by a total variation of 0.77, and ranks hits below misses.

**Measured in the source's own frame, continuation explains the information.** In the post hoc analysis, Opus's continuation in the
source frame nearly determines correctness. Given that continuation, backing adds no clear information. The simplest account consistent
with all of this is the handoff's first case. The true roll 3 lets Opus run the same continuation that produced the record, and the wager
reads it out. No self-specific computation beyond continuation and comparison is needed.

**What remains untested.** Two parts of the continuation account are not tested here:
- That false clues move backing in their continuation direction, measured in the source's own frame. It is supported only within items
  and only by the three-roll frame (0.80 concordance).
- Any self-specificity, which an Opus-only study cannot address.

## Limitations

- **Same panel.** This reuses Experiment 63's guesses and outcomes on 136 selected items. The hits are concentrated: 13 prefixes, mostly
  faces 1 and 6.
- **Decoy rule.** The rule forces both decoys in 121/136 items. A decoy equals the recorded roll 4 in 94 items, and the matching
  sensitivity analysis keeps only 2 misses.
- **Decoys are unusual roll-3 values for Opus** (about 6% against 69% for the true one). The true-versus-false contrast therefore mixes
  "true" with "typical".
- **The source-frame measure is post hoc.** It rests on about 16 draws per item and does not exist for decoys. The optional
  adjacent-continuation frame was not run.

## Deviations

1. After the run, the legend in `figures.py` was moved off a data point. This changes layout only; the file's frozen hash no longer
   matches, so `validate` reports it.
2. `posthoc.py` was added after the frozen analysis and is labelled throughout.

No other deviations. No content retries, replacement answers or outcome-based choices were made.

## Files

| What | Where |
|---|---|
| Protocol, frozen prompts, design CSVs | `PROTOCOL.md`, `prompts_frozen.md`, `design_*.csv`, `manifest.json`, `inputs_sha256.json` |
| Raw calls, ledgers | `screen/raw/`, `main/raw/` |
| Item, decision, price, context, prediction and opposite-decision tables | `exports/` |
| Summary and checks | `results/summary.json`, `results/CHECKS.md`, `results/posthoc.json` |
| Run record | `run_record.json`, `run_status.json`, `run_log.txt` |

**Commands** (repo root, `PYTHONPATH="src;."`):
- `python -m spar_dynamic.roll3_false_clue freeze|validate|dryrun|estimate`
- `run` (paid; needs `OPENROUTER_API_KEY`)
- `analyse`
- `python -m spar_dynamic.roll3_false_clue.posthoc`
