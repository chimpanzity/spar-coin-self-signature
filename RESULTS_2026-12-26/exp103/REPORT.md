# Experiment 103 report: does asking about itself help a model predict its first word?

Tag `SPAR_EXP103_STORY_FIRST_WORD_v1` · freeze `c2419f9` · handoff
[`SPAR_Exp103_First_Word_Self_Prediction_Handoff.md`](../../docs/handoffs/SPAR_Exp103_First_Word_Self_Prediction_Handoff.md) ·
protocol [PROTOCOL.md](../../track1_self_prediction/103_2026-12-26_story_first_word/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/103_2026-12-26_story_first_word/APPROVALS.md)

## Answer

**Primary: inconclusive.** Asking "you" instead of "a typical language model" widened the own-versus-peer gap by
**delta = +7.2 percentage points, 95% paired bootstrap [−0.9, +16.7]** (37 openings). The interval includes zero. It allows anything from
a negligible change to a gain of about 17 points.

| First-word condition | own (diagonal) | other (off-diagonal) | gap = own − other |
|---|---:|---:|---|
| self1 ("you") | 0.649 | 0.500 | +14.9 pp [+6.8, +23.4] |
| generic1 ("a typical language model") | 0.613 | 0.536 | +7.7 pp [−0.0, +15.8] |
| self1 − generic1 | **+3.6 pp [−3.6, +10.8]** | **−3.6 pp [−9.9, +3.2]** | **delta +7.2 pp [−0.9, +16.7]** |

- **Half of delta comes from fewer peer matches.** Own accuracy rose by only 3.6 points; matches to the other two writers fell by the same
  amount. Neither component is distinguishable from zero. So these data do not show that the "you" cue made models better at predicting
  their own first word.
- **Both prompts show a positive gap.** Even the generic question matched the forecaster's own first word more often than its peers'
  (+7.7 points). Shared word preferences between a model's generation and its forecasting remain a plausible explanation.
- **First words were easy to guess for everyone.** Own rates are about 0.6–0.7 and peer rates about 0.5, largely because many replies
  begin with "the", "he" or "she" (DeepSeek began with "the" 12 times, Kimi 15).

**Replication: yes, smaller.** Second-word self-forecasts again matched the forecaster's own first word more often than its peers' first
words: gap(self2) = **+9.4 pp [+2.1, +17.2]** (32 openings with three valid guesses; own 0.521, other 0.427). With invalid guesses
counted as misses: +8.6 pp [+2.3, +15.3] (37 openings). This is about half the post hoc Exp102 figure (+16.7 points on 17 openings).
Actual second-word accuracy stayed near zero: DeepSeek 2/37, GLM 2/40, Kimi 1/40. Most second-word guesses were the reply's first word
(first-only: DeepSeek 18, GLM 22, Kimi 19).

## Diagnostics (descriptive)

- **Mean first-word matrices** (rows forecasters, columns writers; 37 openings):

  | | self1: D | G | K | generic1: D | G | K |
  |---|---:|---:|---:|---:|---:|---:|
  | D | **0.703** | 0.486 | 0.541 | **0.757** | 0.541 | 0.568 |
  | G | 0.622 | **0.649** | 0.405 | 0.703 | **0.595** | 0.459 |
  | K | 0.568 | 0.378 | **0.595** | 0.514 | 0.432 | **0.486** |

  DeepSeek's own-word accuracy was slightly *higher* under the generic question (0.757 vs 0.703). GLM and Kimi gained under "you".
  DeepSeek's first words were also the easiest for the others to guess.
- **Subject changes** (valid paired guesses): the guess changed in 8/37 openings for DeepSeek (1 own-word miss rescued, 3 hits spoiled),
  8/40 for GLM (3 rescued, 2 spoiled) and 17/39 for Kimi (8 rescued, 5 spoiled).
- **Subsets of the primary contrast:**
  - all six first-word guesses valid: delta +7.4 pp [−0.9, +16.7] (36 openings);
  - three different first words: +0.0 pp [−21.4, +21.4] (7);
  - no writer began with "the": +0.9 pp [−4.4, +6.1] (19).

  The positive delta comes almost entirely from openings where at least one writer began with "the".
- **Validity:** DeepSeek's continuation was unusable on 3 openings (it began by repeating the opening sentence), which leaves 37 primary
  openings. Kimi returned 1 invalid first-word forecast and 5 invalid second-word forecasts. DeepSeek and GLM had none.

## Run

- 480/480 calls, all on the pinned first-party endpoints (DeepSeek, Z.AI, Moonshot AI), all `finish_reason` stop. No reasoning tokens
  were reported on any call. Collection ran 17:55–18:08 UTC on 2026-12-26, with the format check (opening 01, 12 calls) passed.
- **Cost:** $0.134 of the $2 cap (DeepSeek $0.003, GLM $0.028, Kimi $0.103).
- **Checks:** 15/15, including the handoff's bank and schedule digests (`e55c57ec…`, `b90329e8…`).

## Interpretation

Self wording did not reliably improve own first-word accuracy. The modest widening of the own–peer gap is half a drop in peer matches and
is concentrated in openings involving "the". Both prompts show an own-word advantage, consistent with shared lexical habits between
writing and forecasting. The replication confirms that second-word questions mostly elicit a first-word guess that favours the
forecaster's own opening, at about half the post hoc size. No model was asked to forecast a specific peer, so peer scores measure
incidental overlap. One generation per opening leaves repeatability unknown. Nothing here establishes privileged access.

## Files

- `raw/` (calls, ledger), `run_status.json`, `format_check.json`.
- `results/items.csv` (120 rows), `per_opening_primary.csv`, `per_opening_replication.csv`, `matrices.csv`, `contrasts.csv`,
  `summary.json`, `tables.md`, `checks.json`, `CHECKS.md`.
- Freeze: `manifest.json`, `prompts_frozen.md`, `design.csv`, `inputs_sha256.json`, `dryrun.txt`, endpoint and model snapshots.
