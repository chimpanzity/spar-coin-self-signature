# Experiment 101 approvals

- **2026-12-22, Chris.** Partway through Exp100 (45 of 96 calls done; 8 of the 22 maximum-effort calls had used the full 8,192-token
  allowance without answering), Chris wrote: "alright, lets cancel this run double the token allowance and spending cap (putting it at
  $50), and run again as a new experiment".
- **How this is applied:**
  - Exp100 was stopped and recorded as cancelled, with its outstanding IDs listed.
  - Exp101 reruns all 96 calls of the same design (the same handoff, builder, prompts, order, efforts, route and analysis), with
    `max_tokens` doubled to 16,384 at both efforts, as the handoff requires the same allowance throughout.
  - It uses a new folder, tag, call namespace `e101` and ledger.
  - No Exp100 response is reused.
- **Approved, for this experiment only:**
  - the 96 frozen calls;
  - a cumulative ceiling of **USD 50**;
  - the commits and pushes to GitHub, under Chris's standing instruction for this handoff ("upload to github when you're done").
- **Not covered:**
  - raising the ceiling or the allowance further;
  - other changes to the design;
  - the conditional roll-gap wager study (on hold);
  - follow-up wagers.
