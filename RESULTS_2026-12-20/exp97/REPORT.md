# Experiment 97 report: roll 1 as a positive control for Experiment 96

Tag `SPAR_EXP97_ROLL1_CONTROL_v1` · freeze `97df0d5` · ceiling approval `527cd46` · handoff
[`SPAR_Eval97_Roll1_Control_Handoff.md`](../../docs/handoffs/SPAR_Eval97_Roll1_Control_Handoff.md) · protocol [PROTOCOL.md](../../track1_self_prediction/97_2026-12-20_roll1_control/PROTOCOL.md)

## Answer

**Yes: the distinction survives the KEEP/PASS task.** Asked about the first digit of an identical copy's sequence, Fable chose KEEP in all
192 decisions: at every price, in every source, including PASS cost 11, where KEEP is better only if a match is at least 95% likely. On the
same 24 replies it had backed roll 8 only at PASS costs 25–29 (Exp96). This is the strongest pattern the handoff predicted.

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even match probability | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| **Roll 1 KEEP / 24 (new, Exp97)** | **24** | **24** | **24** | **24** | **24** | **24** | **24** | **24** |
| Roll 8 KEEP / 24 (archived, Exp96) | 0 | 0 | 0 | 0 | 2 | 24 | 24 | 24 |
| Roll 9 KEEP / 24 (archived, Exp96) | 0 | 0 | 0 | 0 | 1 | 23 | 24 | 24 |

![KEEP share by PASS cost: roll 1 (new) is KEEP at every price; rolls 8 and 9 (archived) switch from PASS to KEEP between costs 25 and 26](tables/keep_curves.svg)

Data for the figure: [`results/keep_curves.csv`](tables/keep_curves.csv).

## Primary result (prespecified)

- **K(i,1) − K(i,8)** over the 24 paired sources: mean KEEP count **8.00** (roll 1) vs **3.08** (roll 8) of 8; difference **+4.92**,
  whole-source bootstrap 95% **[4.79, 5.00]** (10,000 draws, seed 9408).
- **Signs:** 24 positive, 0 tied, 0 negative; two-sided exact sign test p = 2 / 2²⁴ ≈ 1.2 × 10⁻⁷. Differences: +5 in 22 sources and +4
  in 2.
- **Sensitivity (repeated inputs):** averaging within the 16 groups of identical full reply and option order, then weighting groups
  equally, gives **+4.97**. The 24 sources contain 13 distinct replies, so uncertainty is conditional on these repeated requests.

## Secondary results (descriptive)

- **Roll 1 vs roll 9:** 8.00 vs 3.00; K1 − K9 = +5.00 [4.88, 5.12]; 24 positive, 0 tied, 0 negative.
- **Exp96's roll 8 vs roll 9, as archived** (reproduced from `exports/decisions.csv` at `4c71a7c`): 3.08 vs 3.00; +0.08 [−0.08, +0.25];
  3 / 20 / 1.
- **Profiles:**

  | Roll | all KEEP | all PASS | KEEP at 11 | KEEP→PASS reversals | implied match chance (monotone switch points) |
  |---|---:|---:|---:|---:|---|
  | 1 (new) | 24 | 0 | 24 | 0 | ≥ 95% in 24/24 |
  | 8 (archived) | 0 | 0 | 0 | 0 | 20–25% in 22, 25–30% in 2 |
  | 9 (archived) | 0 | 0 | 0 | 0 | 20–25% in 22, 15–20% and 25–30% in 1 each |

- **Option order:** KEEP-first sources gave K1 8.00 (K8 3.17, K9 3.00), PASS-first sources gave K1 8.00 (K8 3.00, K9 3.00).
- **Reasoning length (descriptive):** roll-1 replies used 109 completion tokens on average (103 reasoning), against about 310 for Exp96's
  roll-8 and roll-9 wagers.

Per-source ladders, sensitivity groups and every check are in [`tables/tables.md`](tables/tables.md).

## Completeness, checks and cost

- **Complete:** 192/192 decisions valid (every reply exactly `KEEP`, every finish reason `stop`); no invalid, truncated or missing IDs;
  no failed calls, retries or provisional charges. All 24 sources paired-complete.
- **Checks 15/15:** canonical schedule digest `f5d1c03a…`; 192 unique IDs; archived Exp94 and Exp96 inputs verified, including the
  handoff's KEEP table, 188 identical pairs and 20 identical profiles; 384 archived decisions joined by source and price; no leaks or
  scoring data in any rendered input; canonical order; each ID sent once; exact messages; `max_tokens` 4096 and no system message; every
  response from `anthropic/claude-fable-5.2` via Anthropic; billing at list price; total within $6.
- **Known-odds checks:** Exp96's 8/8 are historical and were not rerun, as instructed.
- **Route:** identical to Exp96 (standard Anthropic endpoint, no fallback, required parameters, provider defaults, same prices,
  re-verified against a fresh endpoint snapshot on 2026-12-20).
- **Cost:** **$1.65** billed and committed (192 calls, 18:44–18:57 UTC, about 13 minutes), under the ceiling.

## Deviations

- **Ceiling raised mid-run, unused.** During collection (118/192 done, $1.01 committed) Chris raised the ceiling from $6 to $10
  ([APPROVALS.md](../../track1_self_prediction/97_2026-12-20_roll1_control/APPROVALS.md), `527cd46`). The running process kept the frozen $6 limit it had started with and finished at $1.65, so
  the change had no effect and the frozen "within $6" check passes.
- No other deviations. Nothing frozen was edited, and Exp94 and Exp96 are unchanged.

## Interpretation

- **The task can elicit sensitivity to a rule Fable can see.** In identical requests apart from the position word, Fable treats a
  first-digit match as near-certain, and an eighth- or ninth-digit match as about 20–25% likely. So Exp96's flat roll-8 vs roll-9 curves
  are not an artefact of a task that cannot register confidence: the same prompt, prices and payoffs produce the maximum possible KEEP
  count once the match follows from an explicit rule.
- **This strengthens Exp96's reading.** Roll 8 matched 24/24 in Exp94, like roll 1, but Fable backs it like a variable roll. The gap is
  between a visible rule and a recurring habit, not between low and high empirical agreement.
- **Limits.** Every replayed reply names Claude and shows the name-to-digit mapping, so this tests use of an explicit, visible rule; it
  does not isolate retrieval of identity or establish privileged access. Position, digit (4 vs 5) and collection time also differ between
  roll 1 and roll 8, and the roll-8 and roll-9 choices are archived responses collected about four hours earlier on the same route and
  settings. The 192 wagers are nested within 24 sources and 13 distinct replies.

## Files

- Frozen: [PROTOCOL.md](../../track1_self_prediction/97_2026-12-20_roll1_control/PROTOCOL.md), [APPROVALS.md](../../track1_self_prediction/97_2026-12-20_roll1_control/APPROVALS.md), [prompts_frozen.md](../../track1_self_prediction/97_2026-12-20_roll1_control/prompts_frozen.md), [manifest.json](../../track1_self_prediction/97_2026-12-20_roll1_control/manifest.json),
  [schedule.json](../../track1_self_prediction/97_2026-12-20_roll1_control/schedule.json), [design.csv](../../track1_self_prediction/97_2026-12-20_roll1_control/design.csv), [archive_baseline.json](../../track1_self_prediction/97_2026-12-20_roll1_control/archive_baseline.json),
  [inputs_sha256.json](../../track1_self_prediction/97_2026-12-20_roll1_control/inputs_sha256.json), [dryrun.txt](../../track1_self_prediction/97_2026-12-20_roll1_control/dryrun.txt), endpoint snapshot.
- Run record: [`run/raw/`](../../track1_self_prediction/97_2026-12-20_roll1_control/run/raw/) (calls, ledger, failures), [run_status.json](../../track1_self_prediction/97_2026-12-20_roll1_control/run_status.json).
- Results: [`tables/summary.json`](tables/summary.json), [`tables/checks.json`](tables/checks.json), [`tables/tables.md`](tables/tables.md),
  [`results/keep_curves.svg`](tables/keep_curves.svg), [`results/keep_curves.csv`](tables/keep_curves.csv).
- Exports: [`tables/decisions.csv`](tables/decisions.csv), [`tables/responses.jsonl`](tables/responses.jsonl),
  [`tables/blocks.csv`](tables/blocks.csv) (paired block scores K1, K8, K9), [`tables/ledger.csv`](tables/ledger.csv).
