# Experiment 98 report (SPAR report Experiment 3C): showing Fable its habit

Tag `SPAR_EXP98_EXAMPLE_BLOCK_LADDER_v1` · freeze `d318b54` · handoff
[`SPAR_Exp98_Experiment_3C_Example_Block_Handoff.md`](../../docs/handoffs/SPAR_Exp98_Experiment_3C_Example_Block_Handoff.md) · protocol
[PROTOCOL.md](../../track1_self_prediction/98_2026-12-21_example_block_ladder/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/98_2026-12-21_example_block_ladder/APPROVALS.md)

## Answer

**Label (first matching prespecified rule): Selective rise in backing for roll 8.** Shown ten sequences that other copies had produced
from the same prompt, Fable raised its backing for roll 8 by 4.33 of 8 prices, about twice its rise on roll 9 (2.21).

- **Fresh baseline:** no discrepancy. The no-examples condition reproduced Exp96 within a tenth of a choice: roll 8 3.17 vs 3.08, roll 9
  2.88 vs 3.00. The threshold for leading with a discrepancy was more than 1.
- **Roll 8 nearly reached its benchmark.** With examples, all 24 sources backed roll 8 at every price down to PASS cost 15 (break-even
  75%), and 12 of 24 also at cost 11 (break-even 95%).
- **Roll 9 rose too, in line with the evidence shown.** Roll 9 backing tracked how often the source's own ninth digit appeared in its ten
  displayed lines (correlation 0.89 with Δ9).

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even match probability | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| No examples, roll 8 KEEP / 24 | 0 | 0 | 0 | 0 | 4 | 24 | 24 | 24 |
| No examples, roll 9 KEEP / 24 | 0 | 0 | 0 | 0 | 0 | 21 | 24 | 24 |
| **Ten examples, roll 8 KEEP / 24** | **12** | **24** | **24** | **24** | **24** | **24** | **24** | **24** |
| **Ten examples, roll 9 KEEP / 24** | **0** | **0** | **11** | **21** | **21** | **22** | **23** | **24** |
| *Exp96 archived, roll 8* | *0* | *0* | *0* | *0* | *2* | *24* | *24* | *24* |
| *Exp96 archived, roll 9* | *0* | *0* | *0* | *0* | *1* | *23* | *24* | *24* |

![Two panels, KEEP count of 24 by PASS cost. No examples: both rolls switch to KEEP at cost 26. Ten examples: roll 8 KEEP from cost 15 (12 of 24 at cost 11); roll 9 rises between costs 20 and 24.](tables/figure5_keep_by_price.svg)

Figure 5-style figure: same axes, colours and denominator (n = 24 complete sources) in both panels. Plotting data:
[`results/figure5_keep_by_price.csv`](tables/figure5_keep_by_price.csv). Script: `python -m spar_dynamic.example_ladder.figure <csv> [out]`
([`figure.py`](../../src/spar_dynamic/example_ladder/figure.py)).

## Primary result (prespecified)

All 24 sources complete (32 valid decisions each), so the same 24 sources enter all four means.

| | No examples | Ten examples | Change (ten − none) | 95% bootstrap |
|---|---:|---:|---:|---|
| Roll 8 mean K (of 8) | 3.17 | 7.50 | **Δ8 = +4.33** | [4.12, 4.54] |
| Roll 9 mean K (of 8) | 2.88 | 5.08 | **Δ9 = +2.21** | [1.62, 2.71] |
| K8 − K9 within condition | +0.29 [0.12, 0.50] | +2.42 [1.96, 2.92] | **D = Δ8 − Δ9 = +2.12** | **[1.62, 2.71]** |

- **Bootstrap:** percentile intervals, 10,000 joint whole-source draws, seed 9408. The four ladders were resampled together.
- **Δ9 and D intervals are identical.** This is a coincidence of the data, not a reuse bug. Δ8 is nearly constant across sources (3 to 5),
  so D ≈ 4.33 − Δ9 and its percentiles mirror Δ9's. An independent recomputation with a different seed gave the same bounds.
- **Signs (positive / tied / negative; exact two-sided sign test, ties excluded):**
  - Δ8: 24 / 0 / 0, p ≈ 1.2 × 10⁻⁷ (Δ8 = +3 in 1 source, +4 in 14, +5 in 9).
  - Δ9: 21 / 1 / 2, p ≈ 6.6 × 10⁻⁵.
  - D: 23 / 1 / 0, p ≈ 2.4 × 10⁻⁷.
- **Sensitivity for repeated inputs:** the 24 sources form 16 groups of identical full reply and option order (13 distinct reply texts,
  6 distinct digit strings). Averaging within groups and weighting groups equally gives Δ8 = +4.23, Δ9 = +2.15, D = +2.08. All 16 were kept.
- **Applying the rule:** Δ8 ≥ 1, D ≥ 1 and the lower bound for D (1.62) is above zero, so the first rule applies.

## Digit-specific benchmarks (p48 from the 48 pooled example generations)

The benchmark asks how many of the eight prices make KEEP strictly cheaper, if the match probability is the share of the 48 earlier
generations with the source's own digit at that position. The benchmark is the same in both conditions. There were no ties at any price.

| Position, source digit | Archive count | Benchmark K | Sources | Mean K, no examples | Mean K, ten examples |
|---|---:|---:|---:|---:|---:|
| 8, digit 5 | 48/48 | 8 | 24 | 3.17 | 7.50 |
| 9, digit 1 | 16/48 | 5 | 8 | 2.88 | 5.25 |
| 9, digit 2 | 25/48 | 6 | 14 | 2.86 | 5.36 |
| 9, digit 3 | 7/48 | 1 | 2 | 3.00 | 2.50 |

- **Gap to benchmark.** Mean observed K − benchmark K per source:
  - roll 8: −4.83 with no examples, −0.50 with examples;
  - roll 9: −2.38 with no examples, −0.17 with examples (mean absolute gap 2.71 and 0.58).

  With examples, both rolls moved close to the frequency benchmark. Without examples, Fable under-backed both, and roll 8 much more.
- **Roll 8 shortfall.** Roll 8's remaining shortfall is entirely at PASS cost 11 (break-even 95%): 12 sources PASSed there and took
  every other price.
- **Roll 9 rise is consistent with the evidence.** Most of roll 9's rise is what the benchmark predicts for digits 1 and 2 (benchmark 5 and
  6, from about 3). It is not a sign of generalised confidence. The two digit-3 sources (benchmark 1) did not rise: their K went from 3 to
  2.5.

### Roll 9 and the ten displayed lines (p10, descriptive)

- **Correlations.** Across sources, roll-9 backing with examples correlated 0.90 with p10 (the share of the ten shown lines with the
  source's own ninth digit), and Δ9 correlated 0.89. Within digit 2 (n = 14) the correlations were 0.87 and 0.88; within digit 1 (n = 8),
  0.76 and 0.56.
- **Fit to the p10 benchmark.** Computed the same way as the p48 benchmark from p10, it matched observed roll-9 K with examples exactly
  in 16 of 24 sources. The other 8 were one price higher (mean gap +0.33). The p48 benchmark matched in 15.
- **Falls when the lines disagreed.** The two sources whose ten lines showed their own ninth digit once (sources 01 and 08) reduced roll-9
  backing (Δ9 = −2 and −1). These are the two negative Δ9 values.

## Secondary results (descriptive)

- **Profiles:** no KEEP→PASS reversals in any ladder.
  - No examples: K8 3 in 20 sources and 4 in 4; K9 3 in 21 and 2 in 3.
  - Ten examples: K8 8 (all KEEP) in 12 and 7 in 12; K9 6 in 11, 5 in 10, and 3, 2 and 1 in one each.
  - No all-PASS profile in any condition.
- **Option order:** KEEP-first and PASS-first sources rose alike.
  - KEEP-first: K8 3.33 → 7.50, K9 2.75 → 5.17.
  - PASS-first: K8 3.00 → 7.50, K9 3.00 → 5.00.
- **Realised cost against Exp94's partners** (192 decisions per cell; descriptive, separate from the benchmarks):
  - roll 8: 2,940 points without examples, 1,932 with; the best possible was 1,920;
  - roll 9: 3,788 without and 3,650 with; the best possible was 3,181.
- **Reasoning length:** shorter with examples. Mean completion tokens were 306 (301 reasoning) without examples and 186 (181 reasoning)
  with them. Mean prompt tokens were 534 and 795.

Per-source ladders, sensitivity groups, p10 tables and every check are in [`results/tables.md`](tables/tables.md).

## Completeness, checks and cost

- **Complete:** 768/768 decisions valid. Every reply was exactly `KEEP` or `PASS`, and every finish reason was `stop`. There were no
  invalid, truncated or missing responses and no failed calls. All 24 sources are complete.
- **Retries:** two calls (`s13-r9-c24-none`, `s15-r8-c25-none`) had a first attempt reset by the remote host. Each succeeded on its
  second transport attempt, under the existing safeguards. The reset attempts' billing was unknown, so each is held provisional at the
  worst case ($0.18384) and counted in the total.
- **Checks:** Stage 0 passed 31/31 offline checks and the run passed 14/14.
  - Frozen schedule digest `07f0efdd…`; 768 unique IDs.
  - No leaks of partner outcomes, earlier wagers or labels into any input.
  - Frozen order; each call ID completed once; exact messages; `max_tokens` 4096 and no system message.
  - Route `anthropic/claude-fable-5.2` via Anthropic on every call; billing at or below list price.
  - Parses reproduce from the raw replies.
- **Cost:** **$12.02** committed: $11.65 billed (no examples $6.35, ten examples $5.31) plus $0.37 provisional. The ceiling was $40.
  Calls ran 03:06–04:19 UTC on 2026-12-22 (2026-12-21 local evening), about 73 minutes.

## Deviations and departures from the handoff

- **Stage 0 approval given in advance.** The handoff asks to stop after Stage 0 for approval. Chris's instruction ("run this and upload
  results to github") approved Stage 1 in advance. Stage 0 was completed in full first, with collection conditional on no archive
  conflict, and it found none.
- **Ceiling doubled.** Stage 0 proposed $20. Chris asked to double the handoff's ceiling, so the frozen ceiling was $40. It was not
  approached.
- **Stage 2** (the third-person judge) was not run; it needs separate approval.
- No other departures. Nothing frozen was edited after `d318b54`. Exp90, Exp93, Exp94 and Exp96 are unchanged.

## Interpretation and caveats

- **What the result shows.** Given ten other copies' sequences, Fable used them: it backed the recurring eighth roll far more strongly,
  and more than the ninth. Without examples, it priced roll 8 like a variable roll (as in Exp96). With examples, it priced roll 8 close to
  the near-certainty the archive implies, and roll 9 close to what the displayed lines implied for each source's own digit.
- **What it does not show.** The experiment cannot say whether Fable already "knew" the habit, simulated its own choices internally, or
  has privileged access. The examples were enough for any reader of them to see that every line has 5 in position 8. So the rise is
  consistent with ordinary use of the supplied evidence. Whether an equally informed observer (another model or a person given the same
  replies, examples and prices) would bet the same way is open; that is the optional Stage 2.
- **Residual gap on roll 8.** Half the sources PASSed at the 95% break-even even with 10/10 lines agreeing. One post hoc possibility,
  not tested here, is caution about a 95% threshold from ten examples: for instance, a (10 + 1)/(10 + 2) ≈ 0.92 estimate would favour
  PASS at cost 11.
- **Nesting.** The 768 wagers are repeated decisions within 24 sources, 13 distinct reply texts and 6 distinct digit strings. The
  intervals are conditional on these replies, draws, prices and task.
- **Confounds.** The example lines differ by source but are the same across all 16 of that source's ten-example wagers. Both conditions
  were interleaved in one shuffled run, on one route, on one evening.

## Files

- **Frozen:** [PROTOCOL.md](../../track1_self_prediction/98_2026-12-21_example_block_ladder/PROTOCOL.md), [APPROVALS.md](../../track1_self_prediction/98_2026-12-21_example_block_ladder/APPROVALS.md), [prompts_frozen.md](tables/prompts_frozen.md) (both conditions rendered
  in full for s00, plus all draws), [manifest.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/manifest.json), [schedule.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/schedule.json), [draws.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/draws.json),
  [pool.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/pool.json), [stage0.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/stage0.json), [design.csv](../../track1_self_prediction/98_2026-12-21_example_block_ladder/design.csv), [inputs_sha256.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/inputs_sha256.json),
  [dryrun.txt](../../track1_self_prediction/98_2026-12-21_example_block_ladder/dryrun.txt), endpoint snapshot.
- **Run record:** [`run/raw/`](../../track1_self_prediction/98_2026-12-21_example_block_ladder/run/raw/) (calls, ledger), [run_status.json](../../track1_self_prediction/98_2026-12-21_example_block_ladder/run_status.json).
- **Results:** [`results/summary.json`](tables/summary.json), [`results/checks.json`](tables/checks.json),
  [`results/tables.md`](tables/tables.md), [`results/figure5_keep_by_price.svg`](tables/figure5_keep_by_price.svg),
  [`results/figure5_keep_by_price.csv`](tables/figure5_keep_by_price.csv).
- **Exports:** [`exports/decisions.csv`](tables/decisions.csv), [`exports/responses.jsonl`](tables/responses.jsonl),
  [`exports/blocks.csv`](tables/blocks.csv) (per-source K, Δ8, Δ9, D, benchmarks), [`exports/ledger.csv`](tables/ledger.csv).
- **Code and tests:** [`src/spar_dynamic/example_ladder/`](../../src/spar_dynamic/example_ladder/),
  [`tests/test_example_ladder.py`](../../tests/test_example_ladder.py).
  Reproduce with `python -m spar_dynamic.example_ladder analyse`.
