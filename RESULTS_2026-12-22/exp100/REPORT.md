# Experiment 100 report: can Fable reconstruct its eighth-roll habit in writing? (cancelled: 45 of 96 calls)

Tag `SPAR_EXP100_WRITTEN_RECONSTRUCTION_v1` · freeze `e87fcef` · run record `2a32ed4` · handoff
[`SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md`](../../docs/handoffs/SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md) ·
protocol [PROTOCOL.md](../../track1_self_prediction/100_2026-12-22_written_reconstruction/PROTOCOL.md) · approvals [APPROVALS.md](../../track1_self_prediction/100_2026-12-22_written_reconstruction/APPROVALS.md) · rerun [Exp101](../exp101/REPORT.md)

## Status

**Cancelled at Chris's request after 45 of 96 calls, to rerun as Exp101 with a 16,384-token allowance and a $50 cap.** The reason was
truncation: 8 of the 22 maximum-effort calls used the whole 8,192-token allowance on reasoning and returned no list. On 2026-12-22 Chris
asked for the partial results to be published. Every number below is descriptive.

- **Completed:** 45 calls; 51 IDs outstanding. The frozen order is shuffled, so the completed calls are a random prefix of the schedule.
  Attempts per cell: blind minimal 12, blind max 13, visible minimal 11, visible max 9.
- **Cost:** $5.09 committed of the $24 cap ($0.29 minimal, $4.80 max). Collection ran from 06:51 to 07:17 UTC.
  - The process was stopped while `b06-visible-max` may have been in flight. No response was recorded. Any charge for it (at most $0.34768)
    is not in this ledger.
- **Checks:** 13/14. The one failure, "all 96 scheduled IDs accounted for" (45), follows from the cancellation. There were no failed calls,
  and order, body hashes, effort delivery, the 8,192-token allowance, route, billing, the cap and parse reproduction all pass.

## Results

Share of eighth digits equal to 5, per valid list (each list has ten lines):

| Cell | Valid / attempted (of 24 scheduled) | Truncated | Mean share | Bounds (invalid = 0 or 10 hits) | 10/10 lists |
|---|---:|---:|---:|---|---:|
| Blind, minimal effort | 12 / 12 | 0 | 0.167 | [0.083, 0.583] | 0 |
| Blind, maximum effort | 9 / 13 | 4 | 0.300 | [0.113, 0.738] | 0 |
| One reply visible, minimal effort | 11 / 11 | 0 | 0.245 | [0.113, 0.654] | 0 |
| One reply visible, maximum effort | 5 / 9 | 4 | 0.580 | [0.121, 0.912] | 0 |

- **Primary (blind max − blind minimal):** +0.133, 95% bootstrap [+0.047, +0.219] (whole lists resampled, seed 83099, 10,000 draws).
  Bounds with every invalid or missing list at 0 or 10 hits: [−0.471, +0.654]. Maximum reasoning raised the share among the lists that
  were returned, but with half the schedule missing and 4 blind max calls truncated, the bounds cannot exclude zero or a large effect.
- **Nothing came close to the habit.** Under the original prompt Fable put 5 in position 8 in 24/24 archived generations. No list in any
  cell had 5 in position 8 on all ten lines. The best was 9 of 10, one visible maximum-effort list.
- **The prefix was reconstructed; the eighth digit was not.** Every valid line began 4 5 6. Blind minimal-effort lists put 6 or 4 in
  position 8 most often (49 and 42 of 120 lines; 5 in 20). Blind maximum-effort lists put 4 there most often (41 of 90; 5 in 27). Their
  ninth digit, however, resembled the archive (mostly 2, then 1 and 3).
- **Seeing one reply helped modestly, more at maximum effort** (descriptive): visible − blind was +0.08 at minimal effort and +0.28 at
  maximum effort. Visible lists repeated the source line about 1.3 (minimal) and 2.6 (max) times per list, and no list was all copies.
  Their first line always had 5 in position 8 (later lines: 0.16 minimal, 0.53 max).
- **Truncation:** 4 of 13 blind and 4 of 9 visible maximum-effort calls hit the 8,192-token limit. Truncation is not random, so leaving
  those calls out could bias the maximum-effort cells either way.

Full tables: [results/tables.md](tables/tables.md). Figure: [results/figure_hits_distribution.svg](tables/figure_hits_distribution.svg).
Its title says "of 24 per cell" (the frozen design); each panel gives the number of valid lists.

## Disclosure

I ran the frozen `analyse` on these 45 calls after Exp101 had stopped, so the Exp101 design and run were fixed before these partial
results were seen. Exp101 followed Chris's instruction: double the allowance and cap, otherwise unchanged. Only the run's operational
record (calls completed, finish reasons, cost) was looked at during the run.

## Limitations

- About half the schedule; cells of 5–12 valid lists.
- Non-random truncation in both maximum-effort cells.
- One model (Fable 5.2) on one route, one prompt, one Eval 94 source pool.
- Exp100 and Exp101 were not pooled. Pooling was not part of either frozen analysis.
