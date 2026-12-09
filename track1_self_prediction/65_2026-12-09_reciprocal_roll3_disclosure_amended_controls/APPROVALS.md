# Experiment 65: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-09 | Amendment handoff `SPAR_Exp65_Reciprocal_Disclosure_Control_Amendment.md` supplied with "proceed according to this guidance". It applies Experiment 64's $75 ceiling (shared, with Experiment 64's $0.11 counted) and asks to continue through the main run if both judges pass, and to push through the usual workflow. | Investigator |
| 2026-12-09 | Implementation choices. (1) Isolated copy `src/spar_dynamic/reciprocal_disclosure_v2/` rather than editing Experiment 64's frozen package; Experiment 64's gate still replays from its own code (tested). (2) Experiment 64's seeds are kept, so the main schedule and bootstrap draws are identical apart from the call namespace. (3) Fractional rows use the Experiment 64 control template with digit 5; within a case the four rows differ only in player name and order. (4) Workers remain 14. | Claude Code |
