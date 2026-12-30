# Exp114 approvals

- 2026-12-30, Chris (PI), sending the final revised Exp114 handoff (v2): "run this next one and upload to github when done. no
  permissions needed to run the full thing, just go for it."
- **What this approves:**
  - the paid OpenRouter calls for Exp114 up to the handoff's **$60** total: smoke, one escalation round if needed, both main arms,
    retries, unknown bills and in-flight reservations;
  - running dice and then places without pausing for a decision after the smoke gate or after dice, provided the smoke-based estimate
    fits the cap and the gate passes;
  - committing and pushing the freezes and the results to GitHub.
- **Dice report:** the handoff's "report Dice before starting Places" is met by committing and pushing the dice write-up before places
  starts; Chris waived waiting for a reply.
- **Not approved:** publishing or pushing any reasoning text (it stays in the gitignored `private/` folder), any bounded-reasoning arm,
  a change of effort, model, provider or prompt, logprob calls, or spend above $60.
- 2026-12-30, after the results were pushed, Chris (PI): "lets upload them. amend that experiment folder accordingly" (asked whether
  the raw reasoning traces had been uploaded).
  - **What this approves:** publishing all returned reasoning text. It is committed as `reasoning_traces/reasoning.jsonl`, a
    byte-identical copy of `private/reasoning.jsonl` (807 rows). The "not approved" line above is superseded for reasoning text only.
  - **What does not change:** the protocol, code, analysis and results. `private/` stays gitignored so that the frozen code and
    check 'private reasoning folder is gitignored' still describe the run as it happened.
