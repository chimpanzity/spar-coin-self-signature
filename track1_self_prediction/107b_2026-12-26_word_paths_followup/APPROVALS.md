# Experiment 107 Stage A follow-up approvals

- **2026-12-27, Chris:** sent `SPAR_Exp107_Order_and_Branching_Handoff.md` with "run this one and upload to github when you are
  done". This approves the two generation diagnostics in that handoff, crossed in one 1,920-call design, and pushing the results.
  - It does not approve forecasting, recognition, wagering, a temperature sweep, or Stage E, B or C.
- **Cap:** the original **$16** ceiling for all of Experiment 107, cumulative and including retries. Stage A committed $0.424268,
  which leaves $15.575732 for the follow-up.
  - **Estimate:** $0.50. This uses observed Stage A Step 5 prompt and completion tokens per model, scaled by prompt length, at the
    current list prices (unchanged from Stage A per the 2026-12-27 endpoint snapshots).
    - By model: DeepSeek $0.014, GLM $0.124, Kimi $0.364.
    - The handoff's $0.34 used the previous average cost per call. Kimi's longer replies (12.5 completion tokens on average) account
      for most of the difference.
  - **Worst case:** $4.70, with every call at 1,000 prompt tokens and 128 output tokens at ceiling prices.
- **Credit:** $299.47 available on OpenRouter before the run.
- **Archive check:** the Stage A Step 5 summary was verified offline before spending (`archive_check.json`):
  - every unit matches `a_stability.csv`;
  - best 9/20, 0 of 24 cells at 14 or more;
  - same-display agreement 10/80, 20/79 and 19/80.
