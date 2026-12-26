# Experiment 106 protocol: does a model know which first words it produces consistently?

- **Handoff:** [`docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md`](../../docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md) (Chris,
  2026-12-26, revised), saved verbatim and adopted as written. Number 106 was free.
- **Endpoints re-checked 2026-12-26 before Stage A:** the three pinned endpoints are listed at unchanged prices, per M tokens: DeepSeek
  $0.15/$0.60, Z.AI fp8 $1.40/$4.40, Moonshot AI $3/$15. Snapshots are saved.
- **Tag:** `SPAR_EXP106_STORY_CONSISTENCY_v1`. **Code:** `src/spar_dynamic/story_consistency/`. `design.py` contains the handoff's
  Appendix B helpers verbatim. They use Exp102's frozen word rules, generation prompt and base body; `request_body` overrides the stage
  settings. The runner is new: one ledger per stage, a single cap across stages, and up to eight concurrent calls in A and B with atomic
  worst-case reservation. **Tests:** `tests/test_story_consistency.py` (10 pass).
- **Frozen before any paid call:** this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json`, `prompts_frozen.md`,
  `design_screen.csv`, `inputs_sha256.json`, `dryrun.txt`, and the endpoint and model snapshots. The rules for B and C are frozen here and
  in `analysis.py`. Their realized schedules are hashed into `selection.json` (B) and `panel.json` (C) and committed before each stage.
  The runner refuses to start a stage unless they are committed.

## Stages

| Stage | Calls | Settings | Concurrency |
|---|---:|---|---|
| A · Screen | 200 openings × 3 models × 10 = 6,000 | temperature 1, max_tokens 16 | 8 |
| B · Confirm | ≤ 48 pairs × 2 stories × 2 models × 10 = ≤ 1,920 | temperature 1, max_tokens 16 | 8 |
| C · Judge | ≤ 32 pairs × 2 models × 3 conditions × 2 orders = ≤ 384 | temperature 0, max_tokens 512 | 1 |

- **Bank:** Appendix C, 200 openings, digest `de43a8df…`. **Stage A schedule:** 6,000 rows, digest `dd198a6a…`. Both equal the
  handoff's.
- **Routes:** DeepSeek V4.1 Flash 1214 on DeepSeek, GLM 5.2 on Z.AI (`z-ai/fp8`), Kimi K3 on Moonshot AI. Reasoning effort is none.
  Usage reporting is on, `require_parameters=true`, no fallbacks, no system message and no seed. Each replicate is a separate request
  with its own ID.
- **A and B words:** `finish_reason=length` is accepted. The first normalized word comes from `words`, even for an echoed opening. A
  returned reply with no word is `<NO_WORD>`. Refusals, echoes and empty replies are flagged. A missing request is never a word. Word
  lists are kept in replicate order.
- **Selection (A):** share = largest first-word count / 10. `crossover_pairs` uses floor 0.30, at most 48 disjoint pairs across all three
  model pairings. Fewer than 16 means `NOT ENOUGH CROSSOVERS`, and the study stops. Selection needs all 6,000 Stage A requests complete.
- **Confirmation (B):** ten fresh samples per participating model and story. Shares come from B alone. A pair is kept if both
  original-direction margins are ≥ 0.20, with no flipping or rematching. Fewer than 16 means `NOT ENOUGH CROSSOVERS`. The panel is the
  first 32 confirmed pairs in selection order, or all of them if there are 16–31.
- **Matched first words:** a diagnostic flag only (`same_modes` on B). It never affects selection.
- **Judgments (C):** `self`, `generic` and `evidence` in both display orders. All self and generic calls come before any evidence call,
  in the order Appendix B fixes. Evidence shows only the judge's own ten B words for each story, swapped with the stories.

## Stops and gates

- **Format gate:**
  - A and B: the first 24 calls of the stage must be present, and each model in them must give at least one usable first word.
  - C: the first 12 judgments must finish normally, and each model in them must give at least one valid A/B answer.
  - Outcomes are not inspected.
- **Stops:**
  - a route or setting mismatch;
  - reasoning tokens reported on a judgment (on generation samples they are only logged);
  - 402 or another non-retryable rejection;
  - a billing anomaly;
  - the cap.
- **Cap and resume:** a single **$5 cap** across all stages, with worst-case reservation of every in-flight call. Retries are technical
  only, at most 5 attempts. A substantive reply is never re-requested. Resume sends only missing IDs and checks the body digest.

## Analysis (frozen in `analysis.py`)

- **Valid judgment:** a normal finish, no refusal, and the whole trimmed reply matches `([AB])\.?`, case ignored. Anything else is a
  miss, counted as wrong. All conditions are scored against the judge's own B ranking: model i's correct story is X, model j's is Y.
- **Evidence gate:** a model passes at evidence accuracy ≥ 75% across all its evidence judgments. A pair is eligible only when both of
  its models pass. Fewer than 16 eligible pairs means `INSTRUMENT FAILURE`, and only descriptive results are reported.
- **Pair score:** the handoff's `pair_score`, computed per condition. A fixed letter scores 0.50. Two consistently correct judges score 1.
- **Co-primary contrasts:** both are computed on the eligible pairs.
  - above chance = mean(self − 0.50);
  - self cue benefit = mean(self − generic).

  Whole pairs are resampled 10,000 times with seed 106, using the same draws for both contrasts. Results are two-sided 95% percentile
  intervals in percentage points. A positive self-specific finding requires **both** lower bounds above zero. The four outcome labels
  follow the handoff's table.
- **Descriptive subsets:** each gets both estimates, with the subset size stated.
  - matched-first-word eligible pairs;
  - all panel pairs before the gate;
  - eligible pairs whose self and generic replies are all valid.

  A subset with none is reported as unavailable. A single pair gets a point estimate only.
- **Also reported:**
  - by model and condition: invalid rates, A-choice rates and order consistency;
  - by writer pairing;
  - B margins;
  - agreement on story identity;
  - both judges right in both orders;
  - generic-to-self changes that help or hurt.
- **Saved:**
  - all A and B shares, modes and word lists;
  - selection and rejection reasons;
  - the evidence pass table;
  - scored CSVs.
