# Experiment 58: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-09 | Handoff `SPAR_Opus_Commit_Then_Keep_or_Pass.md` supplied with "run this then push to github". The handoff proposes $25 as the maximum across both stages including retries. As in Experiments 55–57, "run this" is the go-ahead to freeze and run under that cap; the push is pre-authorised by the same message. | Investigator |
| 2026-12-09 | Pre-launch estimate at live prices (Opus $4/M input, $20/M output; Sol $2/M, $10/M), with Experiment 57's measured completion lengths (Opus 94 tokens per call including reasoning; Sol 5): Stage A about $1.2 (444 calls), Stage B about $0.6 (300 calls), total about $1.8. The worst single Opus call at the 2,048 cap is about $0.04. Hard cap $25; new requests stop at $24.40. | Claude Code |
| 2026-12-09 | The handoff leaves three points open; they were frozen as follows. (1) Sol's smoke and controls run only if Stage B activates. (2) If Sol fails its controls, its observer calls still run and are reported as unqualified. (3) An invalid commit gets no decision call and no reprompt. | Claude Code |
