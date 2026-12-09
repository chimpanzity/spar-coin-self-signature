# Experiment 67: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-09 | Handoff `SPAR_Exp67_Opus_Format_Conflict_Handoff.md` supplied with "now run this one, no permission needed, and upload to github when you are done". The proposed $35 ceiling is the hard cap; the push is pre-authorised. Experiment 66 was already used by the held-out forecast experiment, so this is 67, as the handoff anticipates. | Investigator |
| 2026-12-09 | Implementation choices. (1) Routes and Store imported from Experiment 66 unchanged; Opus and Sol reject temperature, so sources and the Opus judge use the provider default (documented before the freeze); Gemini temperature 0. (2) Forecast parser: "exactly one JSON list" read literally (one list anywhere in the reply, valid), with whole-reply strictness reported. (3) Per-prefix mean Brier for observer CV; pooled equal-weight over the four source x mode cells. (4) Control prefix 4 2 6. (5) Bootstrap over the blocks represented among selected prefixes. (6) Example trials: the three strongest confirmed Opus conflicts by confirmation margin, fixed in the cohort freeze. | Claude Code |
