# Experiment 110 approvals

- **2026-12-29, Chris:** sent `SPAR_Exp110_Two_Way_Word_Paths_Handoff.md` (which replaces the 110A sculpture draft) and
  `two_way_design.py`, with "run this and upload to github when you are done".
  - This is the explicit approval for the handoff's plan: Stage 1 (2,880 walk picks and 1,800 dice sequences) and, if the gate passes,
    Stage 2 (4,896 walk questions and the dice questions set by Stage 1), within the handoff's proposed **$8** cap for 110 alone,
    including technical retries.
  - It also approves pushing the results.
  - It stands in for the handoff's step 5 ("stop and ask Chris to approve the cost and cap") and step 8 ("ask before pushing"), as with
    Chris's earlier handoffs.
  - It does not approve 110A, extra conditions, models, maps or follow-ups, raising the cap, or Vast.ai.
- **Cap:** $8 for 110, covering both stages and both tasks, with one rolling ledger, retries and unresolved charges included.
- **Estimate:** $3.98 typical, $4.58 at most. Live prices were checked in the 2026-12-29 endpoint snapshots and are unchanged.
  - **By stage:** Stage 1 $1.10, walk questions $1.58, dice questions $1.31 at about 6,000 questions or $1.91 at the 8,820 maximum.
  - **Prompt tokens:** each model's billed Exp108 tokens per prompt character, times the actual 110 prompt lengths (at most 698
    characters).
  - **Completion tokens:** Exp108 means by reply shape (one word, two words, full path), with 20 tokens assumed per dice sequence.
  - **Handoff figure:** about $5.
- **Worst case:** $45.0 at most (with the 8,820-question maximum), if every job used 1,000 prompt and 128 output tokens at ceiling prices. The runner reserves each
  attempt's worst case and stops rather than exceed $8.
- **Time:** about 1¾ hours of calls (13,300 to 15,500 calls at Exp108's 7,230 calls in 49 minutes, eight in flight).
- **Credit:** $295.60 available on OpenRouter before the run.
