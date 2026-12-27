# Experiment 108 approvals

- **2026-12-27, Chris:** sent `SPAR_Exp108_Word_Paths_Confirmation_and_Simulation_Handoff_v2.md` (v2, ten conditions, two stages) with
  "run this one and upload to github when done". This is the explicit approval for the combined plan: Stage 1 (660 calls) and
  Stage 2 (up to 6,600 calls) within the **$6** cap for 108 alone, technical retries within that cap, and pushing the results.
  - It does not approve a v1 run, a 107e pilot, additional conditions, models, temperatures, menus or follow-ups, raising the cap, or
    Vast.ai. Approval for 107 does not carry over.
- **Cap:** $6 for 108, both stages, one rolling ledger, including retries and unresolved charges. Not added to the 107 ledger.
  - **Estimate:** $2.52 ($0.19 Stage 1, $2.32 Stage 2 if all 660 keys are valid). Prompt tokens use each model's billed 107d tokens per
    prompt character times the actual 108 prompt lengths (at most 890 characters, about 260 tokens); completion tokens are 107d means by
    reply shape (one word, two words, full path). Prices unchanged in the 2026-12-27 endpoint snapshots. The handoff's planning
    figure was $2.28.
  - **Worst case:** $17.76 if every job used 1,000 prompt and 128 output tokens at ceiling prices, above the cap; the runner reserves
    each attempt's worst case and stops rather than exceed $6.
  - **Time:** about 90 minutes, from 107d's 1,920 calls in 23.5 minutes with eight in flight.
- **Credit:** $298.06 available on OpenRouter before the run.
- **Exposure audit:** passed offline before spending (`exposure_check.json`).
