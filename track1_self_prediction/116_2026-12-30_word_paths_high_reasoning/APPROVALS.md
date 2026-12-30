# Exp116 approvals

- 2026-12-30, Chris (PI), sending the trimmed Exp116 handoff: "run this next one and upload to github when done. double the spending limit
  too."
- **What this approves:**
  - the paid OpenRouter calls for Exp116 up to **$60**, double the handoff's proposed $30. This covers smoke, main, retries, unknown bills
    and in-flight reservations;
  - running main directly after the smoke gate if the gate passes and the smoke-based estimate fits the cap;
  - committing and pushing the frozen files and the results to GitHub.
- **Not approved:**
  - publishing or pushing any reasoning text (it stays in the gitignored `private/` folder);
  - W1, F1 or any other added condition;
  - a change of effort, model, provider or prompt;
  - logprob calls (reserved for Exp115);
  - spend above $60.
