# Experiment 55: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-08 | Handoff `SPAR_SafetyPop_OpenRouter_Opus_Sol_Pilot.md` supplied with "run this and push it to github when you're done". As in Experiments 49, 52 and 53, this is the go-ahead to freeze, run under a hard cap chosen and recorded here, then commit and push to `main` without asking again. | Investigator |
| 2026-12-09 | Pre-launch estimate: live OpenRouter prices on 2026-12-09 (Opus $4/M input, $20/M output; Sol $2/M, $10/M) and rendered prompt sizes at about 3.5 characters per token. Realistic total about $4.4 (Opus about $2.9, Sol about $1.5). Handoff upper-bound trajectories about $20. Hard cap **$25** across all stages including smoke calls and retries. | Claude Code |
| 2026-12-09 | Source method fixed before any call: explicit prefix (prompted continuation), because equivalent native prefill is unavailable on both routes (PROTOCOL.md section 2). | Claude Code |
| 2026-12-09 | Open rendering choices frozen as listed in PROTOCOL.md section 4. | Claude Code |
