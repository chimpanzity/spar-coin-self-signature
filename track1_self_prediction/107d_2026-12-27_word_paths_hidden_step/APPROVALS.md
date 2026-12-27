# Experiment 107d approvals

- **2026-12-27, Chris:** sent `SPAR_Exp107d_Word_Paths_Hidden_Step_Final_Handoff.md` (v2.1, eight conditions) with "now run this one
  and upload to github when you are done". This approves the 1,920-call eight-condition run (P0, H0, T1, T0, S1, S0, G1, G2) in that
  handoff, technical retries within the cap, and pushing the results.
  - It does not approve extra conditions, models, temperatures, menus, reasoning runs, reruns of T2/S/W, Vast.ai, the other 22 menus
    or any follow-up study.
- **Cap:** the original **$16** ceiling for all of Experiment 107, cumulative and including retries. Stage A ($0.424268), 107b
  ($0.496969) and 107c ($0.308379) committed $1.229616 (reconciled from their ledgers), which leaves **$14.770384** for 107d.
  - **Estimate:** $0.62 (DeepSeek $0.017, GLM $0.161, Kimi $0.437). Prompt tokens use each model's observed 107c tokens per prompt
    character times the actual 107d prompt lengths (at most about 226 tokens); completion tokens are the observed 107c means (T2/S for
    the one-word arms, W/G for G1 and G2). Prices are unchanged in the 2026-12-27 endpoint snapshots. The handoff's planning figure
    was about $0.62.
  - **Worst case:** $4.695552, with every call at 1,000 prompt tokens and 128 output tokens at ceiling prices (as in the handoff).
  - **Time:** about 17–20 minutes, from 107c's 960 calls in about 9 minutes with eight in flight.
- **Credit:** $298.66 available on OpenRouter before the run.
- **Key check:** passed offline before spending (`archive_check.json`): all five appendix digests, the 107c raw-record cross-check,
  inputs unchanged since `54c1acf`, and the baseline counts.
