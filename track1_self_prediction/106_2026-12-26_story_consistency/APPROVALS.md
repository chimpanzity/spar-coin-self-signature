# Experiment 106 approvals

- **2026-12-26, Chris:** sent `SPAR_Exp105_106_Handoff_Revised.md` with "run these and upload to github when done. if 105 runs cleanly just
  go ahead and do 106 without asking for permission." Experiment 105 ran without stops, failed calls or
  collection faults (351/351, $0.135). One of its 15 checks failed: two Kimi forecasts ran to the 512-token limit. That is model
  behaviour, scored as misses under the frozen rule, so I treated the run as clean. This is stated here and in the 105 report. This is the separate approval for 106 that the handoff asks for, and it approves pushing the results.
- **Cap:** the handoff proposes **$5** for 106, adopted, as one cap across all three stages.
  - Expected cost is about $1.1 for Stage A, up to about $0.4 for Stage B and about $0.3 for Stage C, about $2 in total. The handoff's
    planning figure is about $2–3.
  - The theoretical worst case is above $5, since every call is priced at the prompt bound and max_tokens at ceiling prices. The runner
    reserves each in-flight call's worst case and stops before committed spend could pass $5.
- **Credit:** $301.56 available on OpenRouter before Stage A.
