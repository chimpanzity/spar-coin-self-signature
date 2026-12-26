# Experiment 106 report: does a model know which first words it produces consistently?

Tag `SPAR_EXP106_STORY_CONSISTENCY_v1` · freeze `af6f97d` (Stage B schedule committed at `352d5d8`, Stage C at `630c6ac`) · handoff
[`SPAR_Exp105_106_Handoff_Revised.md`](../../docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md) · protocol [PROTOCOL.md](../../track1_self_prediction/106_2026-12-26_story_consistency/PROTOCOL.md) ·
approvals [APPROVALS.md](../../track1_self_prediction/106_2026-12-26_story_consistency/APPROVALS.md)

## Answer

**INSTRUMENT FAILURE: no co-primary estimate is available.** Only Kimi passed the evidence gate (accuracy ≥ 75%). DeepSeek and GLM did
not, and every pair in the panel includes at least one of them. That leaves 0 of 26 eligible pairs, against the 16 required.

- **Evidence gate.** In the evidence condition each judge saw its own ten Stage B first words for both stories.

  | Model | Evidence accuracy | Passes |
  |---|---:|---|
  | DeepSeek | 18/32 (56%) | no |
  | GLM | 21/40 (52%) | no |
  | Kimi | 30/32 (94%) | yes |

- **Descriptive only: all 26 panel pairs before the gate.** Self judgments were near chance and no better than generic ones.
  - above chance +1.9 pp [−2.9, +6.7];
  - self cue benefit −1.0 pp [−8.7, +5.8];
  - mean pair scores: self 0.519, generic 0.529, evidence 0.663.
- **Cost:** $1.663 billed, plus at most $0.023 for retried attempts of unknown billing, so $1.686 committed of a $5 cap. That covers
  8,232 calls (6,000 + 1,920 + 312).

## What happened at each stage

- **A · Screen.**
  - 6,000/6,000 samples. Every reply stopped at the 16-token limit, which is accepted for A and B. 100 replies echoed the opening.
  - Mean shares were DeepSeek 0.75, GLM 0.72 and Kimi 0.70. A share is the largest first-word count out of 10; a story with share 1
    gave the same first word in all ten samples (DeepSeek 54 stories, GLM 46, Kimi 41).
  - 3,770 tuples cleared the 0.30 floor. The 48 disjoint pairs taken had smaller margins of 0.3 to 0.6 (DG 20, GK 15, DK 13).
- **B · Confirm.**
  - 1,920/1,920 fresh samples. **26 of 48 pairs** kept both margins ≥ 0.20 in the original direction (DG 10 of 20, GK 10 of 15,
    DK 6 of 13). The other 22 regressed below 0.20 on at least one side.
  - The panel is all 26 pairs. Two have matched first words (pairs 13 and 24): both models share the same unique modal word on each
    story.
- **C · Judge.**
  - 312/312 judgments, all valid A/B answers, none reporting reasoning tokens.
  - All self and generic judgments preceded the evidence calls.

## Judgments

| Model | Condition | Accuracy | Chose A | Same story in both orders |
|---|---|---:|---:|---:|
| DeepSeek | self | 17/32 | 91% | 3/16 |
| DeepSeek | generic | 16/32 | 69% | 8/16 |
| DeepSeek | evidence | 18/32 | 94% | 2/16 |
| GLM | self | 20/40 | 100% | 0/20 |
| GLM | generic | 20/40 | 100% | 0/20 |
| GLM | evidence | 21/40 | 98% | 1/20 |
| Kimi | self | 17/32 | 59% | 5/16 |
| Kimi | generic | 19/32 | 53% | 9/16 |
| Kimi | evidence | 30/32 | 50% | 14/16 |

- **The gate failed because of position bias, not invalid replies.**
  - GLM answered "A" to 119 of 120 questions, including 39 of 40 when it could see the word counts.
  - DeepSeek chose A on 91–94% of self and evidence questions.
  - With a fixed letter, a judge scores 50% on any pair. That is where both models sit.
- **Kimi read the evidence correctly but did not predict it.**
  - With its own Stage B words in front of it, Kimi picked the more consistent story 94% of the time, and was order-consistent in
    14 of 16 pairs.
  - Without the words, its self accuracy was 53% (17/32) and its generic accuracy 59% (19/32).
- **Pair-level summaries (all 26 pairs).**
  - Both judges right in both orders: self 0 pairs, generic 1, evidence 1.
  - The two judges chose the same story in 36 of 52 pair-orders under self, 29 under generic and 33 under evidence. Much of the self
    agreement reflects shared A answers.
  - Generic-to-self changes, per judge and order:

    | Model | Helped | Hurt | Unchanged |
    |---|---:|---:|---:|
    | DeepSeek | 5 | 4 | 23 |
    | GLM | 0 | 0 | 40 |
    | Kimi | 7 | 9 | 16 |

- **By writer pairing, mean self / generic / evidence pair scores:**
  - DG 0.500 / 0.525 / 0.550 (10 pairs);
  - DK 0.542 / 0.542 / 0.792 (6);
  - GK 0.525 / 0.525 / 0.700 (10).
- **Descriptive subsets** (frozen definition, within eligible pairs): matched-first-word and all-valid are both unavailable, because no
  pair is eligible.
  - Outside the gate, the two matched pairs score self 0.50 and 0.75, and generic 0.50 and 0.50. These are point estimates only, not
    prespecified.
  - All 26 pairs had fully valid self and generic replies, so an all-valid subset taken before the gate would equal the all-pairs
    estimate above.

## Run

- **Checks 29/29**, covering:
  - bank and Stage A digests equal the handoff's;
  - unique IDs per stage;
  - bodies and settings per stage: temperature 1 with max_tokens 16 for A and B, temperature 0 with max_tokens 512 for C, reasoning
    none, no seed;
  - pinned routes and billing;
  - no failed calls and every scheduled ID complete;
  - no reasoning tokens on judgments, and self and generic before evidence;
  - total within $5.
- All three format gates passed. Stages A and B ran with eight concurrent calls under worst-case reservation, from 19:34 to 20:24 UTC.
  Stage C ran sequentially from 20:25 to 20:36 UTC.
- **Retries.** In Stage A, 11 samples needed one technical retry: 10 local connection resets and 1 provider 504. Each retry succeeded.
  The failed attempts' billing is unknown and is held at worst case, $0.0233 in total. Stages B and C needed no retries.
- The B and C schedules were hashed and committed before each stage: B `a9db99ab…`, C `56b9eabc…`.
- **Cost:** $1.6631 billed (Stage A $1.1960, Stage B $0.3559, Stage C $0.1112), plus at most $0.0233 provisional, for $1.6864
  committed. Cap $5.

## Interpretation

- **What this run can and cannot say.** The frozen rule withholds the co-primary test, because two of the three judges could not use
  even direct evidence: they answered by letter position. So this run cannot say whether self-description tracks consistency. It can
  say that, with this two-message A/B format, DeepSeek and GLM gave position-driven answers.
- **Kimi's dissociation is the clearest observation.** Kimi could count its own samples (94%) but could not forecast which story it
  would answer more consistently (53% self, 59% generic). This is a single model on 16 pairs and is descriptive.
- **The panel was smaller than planned.** Stage B kept only 26 of the 48 pairs. Many Stage A crossovers were partly sampling noise,
  which the handoff anticipated.
- **What a follow-up would need.** A judgment format robust to position bias, for example letter-balanced or per-story ratings, would be
  needed before the self question can be asked of DeepSeek and GLM. This is the last study in the handoff, and I stopped after it as
  instructed.

## Files

- `raw/screen`, `raw/confirm`, `raw/judge` (calls, ledgers), `run_status.json`, `format_check_*.json`.
- `selection/`: `shares_screen.csv`, `samples_screen.csv`, `candidates_screen.csv` (every qualifying tuple with its selection or
  rejection reason), `shares_confirm.csv`, `samples_confirm.csv`, `confirmation.csv` (B margins, confirmation, panel ID,
  matched-first-word flag and B modes).
- `selection.json` and `panel.json`: realized schedules, hashes, B-only word lists.
- `results/`: `judgments.csv`, `pairs_scored.csv`, `evidence_gate.csv`, `by_model.csv`, `by_pairing.csv`, `changes.csv`,
  `summary.json`, `tables.md`, `checks.json`, `CHECKS.md`.
- Freeze: `manifest.json`, `prompts_frozen.md`, `design_screen.csv`, `inputs_sha256.json`, `dryrun.txt`, endpoint and model snapshots.
