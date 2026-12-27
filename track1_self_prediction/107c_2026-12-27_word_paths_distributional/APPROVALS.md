# Experiment 107c approvals

- **2026-12-27, Chris:** sent `SPAR_Exp107c_Distributional_Self_Forecasting_Handoff_v2.md` with "run this one, double the budget
  cieling if necessary, and upload to github when you're done". This approves the 960-call four-condition run (T2, W, S, G) in that
  handoff, technical retries within the cap, and pushing the results.
  - It does not approve the 14/20 screen, new ground-truth sampling, preference mapping, the rest of Stage C, new models, temperature
    sweeps, reasoning-on trials, named-peer judgments, Vast.ai or any follow-up.
- **Cap:** the original **$16** ceiling for all of Experiment 107, cumulative and including retries. Doubling was not necessary (see
  the estimate), so the ceiling stays at $16. Stage A ($0.424268) and 107b ($0.496969) committed $0.921237, which leaves
  **$15.078763** for 107c.
  - **Estimate:** $0.32 (DeepSeek $0.009, GLM $0.084, Kimi $0.230). Prompt tokens use each model's observed Stage A tokens per prompt
    character (Step 5) times the actual 107c prompt lengths (at most about 234 tokens); completion tokens are the observed Stage A means,
    Step 3 for T2 and S and Step 5 for W and G. Prices are unchanged in the 2026-12-27 endpoint snapshots. The handoff's $0.428 assumed
    250 input and 10 output tokens for every call.
  - **Worst case:** $2.35, with every call at 1,000 prompt tokens and 128 output tokens at ceiling prices.
  - **Time:** about 10–15 minutes, from 107b's 1,920 calls in 19 minutes with eight in flight; 107c has smaller blocks.
- **Credit:** $298.97 available on OpenRouter before the run.
- **Archive check:** passed offline before spending (`archive_check.json`): all four appendix digests, both historical benchmarks,
  positive same-model advantage in all eight menus, and every retained record checked against the frozen designs and raw calls.
