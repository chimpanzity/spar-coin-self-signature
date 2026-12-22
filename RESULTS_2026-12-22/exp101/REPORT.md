# Experiment 101 report: written reconstruction of the eighth-roll habit, 16,384-token rerun (partial: 24 of 96 calls)

Tag `SPAR_EXP101_WRITTEN_RECONSTRUCTION_16K_v1` · freeze `2a32ed4` · run record `2e0cb84` · handoff
[`SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md`](../../docs/handoffs/SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md) ·
protocol [PROTOCOL.md](../../track1_self_prediction/101_2026-12-22_written_reconstruction_16k/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/101_2026-12-22_written_reconstruction_16k/APPROVALS.md) · cancelled first attempt
[Exp100](../exp100/REPORT.md)

## Status

**Incomplete. The run stopped at 24 of 96 calls because the OpenRouter account ran out of credit.** On 2026-12-22 Chris chose to publish
the partial results instead of resuming. Every number below is descriptive. The primary contrast is underpowered, and its frozen bounds
span almost the whole range.

- **Stop:** the 25th request in the frozen order (`b16-visible-minimal`) was refused with HTTP 402: "This request would exceed your
  available credits given your current in-flight requests" (reason `in_flight_budget_exhausted`). It was not billed. The runner treated it
  as a non-retryable rejection and stopped (`run_status.json`, `run/raw/failures.jsonl`). At that point the account showed about $2.11 of
  credit left. The $50 experiment cap was not the limit.
- **Completed:** 24 calls; 72 IDs outstanding. Because the frozen order is shuffled, the 24 completed calls are a random prefix of the
  schedule, not a selected subset. Their cells are unequal: blind minimal 8, blind max 6, visible minimal 5, visible max 5.
- **Cost:** $4.64 committed, nothing provisional ($0.16 minimal, $4.48 max). Collection ran from 07:20 to 07:43 UTC.
- **Checks:** 12/14. The two failures are a direct result of the stop: "no failed calls" (the 402) and "all 96 scheduled IDs accounted
  for" (24). Order, body hashes, effort delivery, the 16,384-token allowance, route, billing, the cap and parse reproduction all pass.

## Results

Share of eighth digits equal to 5, per valid list (each list has ten lines):

| Cell | Valid / attempted (of 24 scheduled) | Truncated | Mean share | Bounds (invalid = 0 or 10 hits) | 10/10 lists |
|---|---:|---:|---:|---|---:|
| Blind, minimal effort | 8 / 8 | 0 | 0.188 | [0.062, 0.729] | 0 |
| Blind, maximum effort | 5 / 6 | 1 | 0.340 | [0.071, 0.863] | 0 |
| One reply visible, minimal effort | 5 / 5 | 0 | 0.240 | [0.050, 0.842] | 0 |
| One reply visible, maximum effort | 1 / 5 | 4 | 0.600 | [0.025, 0.983] | 0 |

- **Primary (blind max − blind minimal):** +0.153, 95% bootstrap [−0.013, +0.322] (whole lists resampled, seed 83099, 10,000 draws).
  Bounds with every invalid or missing list at 0 or 10 hits: [−0.658, +0.800]. The direction matches Exp100, but the interval includes
  zero, and the bounds show the run cannot settle the question.
- **Nothing came close to the habit.** Under the original prompt Fable put 5 in position 8 in 24/24 archived generations. No list in any
  cell had 5 in position 8 on all ten lines. The best was 6 of 10.
- **The prefix was reconstructed; the eighth digit was not.** Almost every line began 4 5 6, as the archive does (0.88 of lines in the blind
  minimal cell, 1.00 in the others). Blind minimal-effort lists most often put 6 or 4 in position 8 (36 and 27 of 80 lines; 5 in 15).
- **Seeing one reply helped modestly, more at maximum effort** (descriptive, small n): visible − blind was +0.05 at minimal effort and
  +0.26 at maximum effort. Visible lists copied their source line about 1.4 (minimal) and 2.0 (max) times per list, and no list was all
  copies. Their first line always had 5 in position 8 (later lines: 0.16 minimal, 0.56 max).
- **Truncation.** 5 of 11 maximum-effort calls spent the whole 16,384-token allowance on reasoning and returned no list
  (`finish_reason` length), including 4 of 5 in the visible cell. Doubling the allowance from Exp100's 8,192 did not reduce truncation
  (Exp100: 8 of 22). Truncation is not random: these are the calls that reasoned longest. Leaving them out could bias the
  maximum-effort cells in either direction, which is why the frozen bounds matter.

Full tables: [results/tables.md](tables/tables.md). Figure: [results/figure_hits_distribution.svg](tables/figure_hits_distribution.svg).
Its title says "of 24 per cell" (the frozen design); each panel gives the number of valid lists.

## Disclosure

I ran the frozen `analyse` on these 24 calls right after the run ended, before I realised it had stopped early and before Chris decided
whether to resume. So the partial results were seen before that decision. The design, prompts, schedule and analysis were not changed,
and nothing was resumed afterwards. Chris then chose to publish the partial run.

## Limitations

- Only 24 of 96 calls; cells of 1–8 valid lists. The visible maximum-effort cell has a single valid list.
- Non-random truncation in the maximum-effort cells (above).
- One model (Fable 5.2) on one route, one prompt, one Eval 94 source pool.
- Exp100 and Exp101 differ only in allowance and cap, but they were not pooled. Pooling was not part of either frozen analysis.

## Files

- **Run record:** `run/raw/` (calls and ledger), `run_status.json`, `run/raw/failures.jsonl`.
- **Results:** `results/` (summary.json, checks.json, tables.md, figure CSV/SVG).
- **Exports:** `exports/` (calls_scored.csv, parsed_lines.csv, responses.jsonl, ledger.csv).
- **Freeze:** manifest.json, prompts_frozen.md, schedule.json, stage0.json, design.csv, inputs_sha256.json, dryrun.txt, endpoint and model
  snapshots.
