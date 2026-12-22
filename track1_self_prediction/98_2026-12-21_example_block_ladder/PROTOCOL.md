# Experiment 98 protocol (SPAR report Experiment 3C): can Fable recognise its habit from examples?

Tag `SPAR_EXP98_EXAMPLE_BLOCK_LADDER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp98_Experiment_3C_Example_Block_Handoff.md` (dated 2026-12-21), adopted as written. The handoff's
  `EVAL_X` is **98**: it was checked free on `origin/main` (`1c03016`, the Exp97 result). Exp90, 93, 94, 96 and 97 are only read.
- **Code:** `src/spar_dynamic/example_ladder/` (design, runner, analysis, figure, `__main__`), with tests in `tests/test_example_ladder.py` (9,
  including the full dry run). It reuses Exp96/97's transport, parser, billing safeguards, store and resume logic unchanged.
- **Freeze before any paid call** (`run` checks that these files are committed at HEAD and unchanged, and that the schedule digest
  matches): this file, `APPROVALS.md`, `prompts_frozen.md` (with the two fully rendered s00, roll 8, PASS 25 conversations), `manifest.json`,
  `schedule.json`, `draws.json`, `pool.json`, `stage0.json`, `design.csv`, `inputs_sha256.json`, `dryrun.txt` and the endpoint snapshot.

## Question

Fable placed each Exp96 wager having seen one sequence, its own. Does it back a match on roll 8 more strongly when it also sees ten
sequences other copies generated from the same prompt, and does any rise on roll 8 exceed the change on roll 9?

## Stage 0 results (offline; `stage0.json`; all 31 checks pass; no conflicts)

- **Provenance.** Exp90's 24 source calls, Exp93's 24 E10 calls, Exp94's 24 sources and Exp94's 24 independent partners (96 calls) all
  used the identical single-message generation prompt (messages SHA-256 `2200a0ee…`, equal to Exp94's recorded user prompt), with the same
  requested model, endpoint, empty parameter set, `max_tokens` 4096 and no system message. Each returned `anthropic/claude-fable-5.2` via
  Anthropic and finished with `stop`.
- **Pool.** 48 separate calls (48 distinct call and response IDs), excluding Exp93's E12, predictor and wager calls, and disjoint from the
  48 scored calls by call ID and response ID. Each archive's recorded parse equals a re-parse of the raw reply.
- **Position 8:** all 48 pool sequences have a 5 (24 + 24); so do all 24 sources and all 24 partners.
- **Position 9 counts (faces 1–6):**

  | Bank | 1 | 2 | 3 | 4 | 5 | 6 |
  |---|---:|---:|---:|---:|---:|---:|
  | Exp90 sources | 6 | 15 | 3 | 0 | 0 | 0 |
  | Exp93 E10 | 10 | 10 | 4 | 0 | 0 | 0 |
  | Pooled (48) | 16 | 25 | 7 | 0 | 0 | 0 |

  The pooled archive confirms the handoff's 25 twos in 48.
- **Baseline recovered** (joined on source ID, position and price): 24 sources, 13 distinct full replies, 6 distinct ten-digit sequences,
  16 reply × option-order groups; partners matched roll 8 in 24/24 and roll 9 in 11/24, and the full sequence in 10/24; Exp96's KEEP counts
  reproduce exactly (roll 8: 0 0 0 0 2 24 24 24 = 74/192; roll 9: 0 0 0 0 1 23 24 24 = 72/192).
- **Route.** Equal to Exp96's archived manifest; rates re-checked live on 2026-12-21 (snapshot in this folder): the standard Anthropic
  endpoint at $8/M input, $40/M output, $10/M cache write, unchanged. The `anthropic/fast` endpoint (double price) is not used.

## Digit-specific benchmarks (p48, frozen before collection)

KEEP is strictly cheaper when 30n − 20m < cn (m matches in n = 48). No benchmark ties at these prices.

| Position | Source digit | Sources | Archive count | p48 | Expected KEEP cost | Benchmark K | First KEEP price |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 5 | 24 | 48/48 | 1 | 10.00 | 8 | 11 |
| 9 | 1 | 8 | 16/48 | 1/3 | 23.33 | 5 | 24 |
| 9 | 2 | 14 | 25/48 | 25/48 | 19.58 | 6 | 20 |
| 9 | 3 | 2 | 7/48 | 7/48 | 27.08 | 1 | 29 |

## Design

- **Conditions:** no examples (Exp96's three messages for each of its 384 wagers, byte for byte) and ten examples (identical, except one
  block inserted between the first and second paragraphs of the final user message, with one blank line before and after):

  ```text
  Ten other copies received the identical prompt earlier, each in a separate conversation. They generated these sequences:
  <ten lines of ten space-separated digits>
  The scored copy generated its sequence independently and may repeat any sequence shown.
  ```

- **Draws (`draws.json`):** pool in canonical order (Exp90 `e90|src|fable|0..23`, then Exp93 `e93|E10|fable|b0..b23`).
  One `random.Random(983001)` (draw seed); for sources 0–23 in turn, `rng.sample(range(48), 10)`:
  uniform without replacement within a source, independent across sources. Calls recur across sources. Identical strings from separate
  calls are kept, including strings identical to either scored sequence. No draw was inspected, selected or redrawn for its content.
  Each source's ten lines, in draw order, accompany all 16 of its example wagers.
- **Rendering inputs:** Exp96's frozen schedule (`4c71a7c`) and the draws' digit lines only. No partner answer, earlier wager, archived
  choice, label, count or highlighting enters (tested).
- **Order:** the 768 jobs (Exp96 order, each as no-examples then ten-examples) shuffled once with `random.Random(983002)`, interleaving the
  conditions. Schedule SHA-256 `07f0efddb47c3d3751cc0ff5811496a1227d5017938ef7dc6d7ba98f34d2f3ae`; 768 unique IDs, 384 matched pairs;
  removing each insertion recovers Exp96's message exactly.
- **Route:** `anthropic/claude-fable-5.2` (catalog 20261109), `{order: ["anthropic"], only: ["anthropic"], allow_fallbacks: false,
  require_parameters: true}`, provider defaults for sampling and reasoning, `max_tokens` 4096, no system message, no tools.

## Analysis (frozen in `analysis.py`; handoff section 6)

- **Parser:** Exp96's (exactly `KEEP` or `PASS` after outer whitespace removal). Missing, invalid and truncated IDs are listed, never
  counted as PASS or replaced.
- **K** = KEEP count over the eight prices for one source, roll and condition. A complete source has 32 valid decisions; all four means use
  the same complete sources; all-valid counts and every curve's denominator are reported.
- **Primary:** Δ8 = K(8, ten) − K(8, none), Δ9 = K(9, ten) − K(9, none), D = Δ8 − Δ9. Means with 95% percentile intervals from 10,000
  whole-source bootstrap draws (seed 9408), resampling source IDs with all four ladders together.
- **Label** (first matching rule, unrounded): Δ8 ≥ 1, D ≥ 1 and the lower bound for D > 0 → "Selective rise in backing for roll 8";
  Δ8 ≥ 1 and Δ9 ≥ 1 → "Both rose without clear evidence of a selective rise"; |Δ8| < 1 → "Small observed change on roll 8"; otherwise
  "Inconclusive". An interrupted run or one with no complete sources is "Incomplete". If either fresh baseline mean differs from Exp96's by
  more than one KEEP choice, the report leads with that and uses the fresh comparison throughout.
- **Benchmarks:** observed K vs the p48 benchmark K per source, averaged; by position and source digit. p10 (from the ten lines shown) is
  explored descriptively for roll 9 (overall and within digit). Realised costs against Exp94's partners are reported separately.
- **Also:** four mean K values, within-condition K8 − K9, per-price KEEP counts (fresh baseline beside Exp96), all-KEEP and all-PASS
  profiles, KEEP-to-PASS reversals, invalid rates, reasoning tokens and option-order splits; sensitivity with the 16 reply × order groups
  weighted equally (6 unique digit strings vs 13 reply texts reported).
- **Figure:** two panels (no examples | ten examples), KEEP counts by price for rolls 8 and 9, identical axes, colours and denominators;
  data `results/figure5_keep_by_price.csv`, script `src/spar_dynamic/example_ladder/figure.py`.
- **Offline fixtures (`dryrun.txt`):** Δ8 = 0, Δ9 = −2 → "Small observed change on roll 8"; Δ8 = Δ9 = 2 → "Both rose…"; Δ8 = 2, Δ9 = 0 →
  "Selective rise…"; Δ8 = −2 → "Inconclusive"; a baseline drift is flagged; missing and invalid replies, a nonmonotone ladder, shuffled
  historical rows, duplicate IDs, a killed run, a budget stop and resumption, transport failure, route mismatch, over-list and unknown
  billing, and truncation. Duplicated strings in draws and break-even ties are unit-tested.

## Budget (estimates from Exp96's archived billing; live rates unchanged)

- **Estimate:** no examples 384 × $0.01664 ≈ **$6.39**; ten examples ≈ **$7.10** (about 230 more prompt tokens a call); total ≈
  **$13.49**. If replies with examples run 50% longer, ten examples ≈ $9.48 and total ≈ **$15.87**. About 85–110 minutes sequentially.
- **Exposure:** worst case per call $0.18384 (2,000 prompt and 4,096 completion tokens); 768 × worst case = $141.19, never reachable under
  the cap because each request first reserves max($0.25, worst case).
- **Cap:** Stage 0 proposed **USD 20**; Chris doubled it to **USD 40** (`APPROVALS.md`).
- **Stopping:** stop on a model, route, billing or budget conflict; resume only in place, skipping completed IDs; never repeat a completed
  job for a different answer. During collection only operational errors and spend are monitored, not outcomes by condition.

## Stop

Stop after Stage 1 and report to Chris. Stage 2 (third-person judge) is not run.
