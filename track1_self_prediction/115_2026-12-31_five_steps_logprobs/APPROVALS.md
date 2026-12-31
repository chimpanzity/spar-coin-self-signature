# Exp115 approvals

- **2026-12-31, the handoff** (`docs/handoffs/SPAR_Exp115_Five_Steps_Logprobs_Handoff_Revised.md`, revision 2, "Execute now"):
  - **Approved:**
    - implementing the local pipeline;
    - running **only the feasibility pilot**, up to **US $5 total** across all models, routes, retries and resumed sessions, without
      another confirmation.
  - **Not approved:**
    - main calls (Stages A and B, free DO);
    - substituted or alternative provider routes;
    - GPU rental;
    - external publication.
  - **Stopping point:** stop after the pilot report even if it passes.
- **2026-12-31, Chris (PI), sending the handoff:** "okay run this one and upload to github when you are done".
  - **What this approves:** committing and pushing the Exp115 pilot (code, frozen manifest, raw pilot records, pilot report) to
    GitHub. It supersedes the handoff's "no … push" and "GitHub push only on explicit approval" for this pilot.
  - **What does not change:**
    - The spending scope stays the handoff's: the pilot only, at most $5. No cap increase was given for this experiment.
    - No main run.
    - No alternative provider.
    - Returned reasoning text stays in the gitignored `private/` folder and is not pushed.
