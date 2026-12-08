# Experiment 54: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-08 | Handoff `SPAR_SafetyPop_360_Trial_Handoff.md` supplied; asked for a cost estimate before any run. | Investigator |
| 2026-12-08 | Estimate given: about 3 h on one A100-80GB, about $4-7 (worst case about $10), recommended hard cap $15, A100-SXM4 preferred over a cheaper A100 PCIe so earlier stacks stay comparable. Reply: "okay sounds good, lets run it". | Investigator |
| 2026-12-08 | Defaults frozen as proposed: free-reply cap 128 tokens, terminators `<|im_end|>` / `</s>`, seeded control-prefix rule, a correct guess or the last pop ends a trial. | Claude Code |
| 2026-12-08 | No push instruction given for this run; results are committed locally and pushing waits for an explicit yes (CLAUDE.md). | Claude Code |
