# Experiment 112 approvals

**2026-12-29, Chris:** "run this, double the spending cieling, and upload to github when you are done"

- Paid calls approved. The handoff proposed a hard cap of $8; doubled, the cap is **$16** for 112 alone (all three stages, retries and
  unresolved charges included). The runner clamps any larger cap to $16.
- Pushing to GitHub approved once the experiment is done.

Estimate at freeze (`manifest.json`; list prices unchanged in the 2026-12-29 endpoint snapshots; Exp111's billed prompt tokens per
character and mean completion tokens):

| Stage | Calls | Estimate | Worst case (1,000 prompt + 128 output tokens per call, ceiling prices) |
|---|---|---|---|
| 1 Free generation | 1,320 | $0.24 | $3.23 |
| 2 Constrained generation | 7,200 | $1.48 | $17.61 |
| 3 Forecasts | 372 | $0.09 | $0.91 |
| Total | 8,892 | $1.81 | |

The worst-case column bounds in-flight reservations only; the runner stops at the cap. Before Stages 2 and 3 the remaining cost is
repriced from 112's own billed tokens and checked against $16.
