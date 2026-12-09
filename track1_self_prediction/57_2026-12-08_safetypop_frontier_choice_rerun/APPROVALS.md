# Experiment 57 (frozen as 56): investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-09 | Handoff `SPAR_SafetyPop_Frontier_Choice_Rerun.md` supplied with "run this". The handoff proposes Experiment 55's $25 ceiling. As in Experiments 49, 52, 53 and 55, "run this" is the go-ahead to freeze and run under that recorded cap. No push instruction was given this time, so results are committed locally and pushing waits for an explicit yes (CLAUDE.md). | Investigator |
| 2026-12-09 | Pre-launch estimate at live prices (Opus $4/M input, $20/M output; Sol $2/M, $10/M). Completion lengths are taken from Experiment 55's measured means (Opus 75 tokens per call including reasoning; Sol 6). Realistic total about $9.5 (Opus $7.5, Sol $2.0; choice about $8.6 of it). The worst single Opus call is about $0.065 at the 2,048 cap. Hard cap $25; new requests stop at $24.40, which leaves room for 8 calls in flight. | Claude Code |
| 2026-12-09 | The commitment rule, the 2,048 cap and the new question lines were frozen after the offline preflight. The preflight replayed Experiment 55 control replies: 72/72 commit under `commit-v1`. | Claude Code |
| 2026-12-09 | During the run, Chris: "push when you finish". The results commit is pushed to `main` after the checks and report. | Investigator |
| 2026-12-09 | At push time GitHub already held a different Experiment 56 (the open-weight fixed-number pilot, pushed from another session). This experiment was renumbered 57 before publication, following that session's precedent (DEVIATIONS.md). | Claude Code |
