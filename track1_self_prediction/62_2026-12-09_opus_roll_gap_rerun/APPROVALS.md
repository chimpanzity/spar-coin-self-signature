# Experiment 62: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-09 | Handoff `SPAR_Opus_Roll_Gap_Rerun_Handoff.md` supplied with "run this one, no permission needed, upload to github when done". It amends Experiment 61's lookup controls only. The handoff's proposed $25 ceiling is the hard cap across all stores including retries; the push is pre-authorised. | Investigator |
| 2026-12-09 | Estimate unchanged from Experiment 61: 5,508 scored calls, about $18.02 at Experiment 59's per-call means. Experiment 61's fresh controls cost $0.0634 for 37 calls (odds $0.00195, lookup $0.00137 per call), in line with those means. | Claude Code |
| 2026-12-09 | Implementation choices the handoff leaves open. (1) Isolated copy `src/spar_dynamic/roll_gap_rerun/`; Experiment 61's package is imported only for equality asserts and the offline replay. (2) Schedules, item and call IDs and seeds are kept from Experiment 61 so every non-lookup message hash matches; "new run IDs" is met by the new tag, directory and ledgers (call IDs are unique within this run, and nothing is resumed from Experiment 61). (3) The lookup last-line rule takes the last nonempty line split on "\n", stripped of surrounding whitespace; markdown such as `**4**` or a trailing period is invalid. | Claude Code |
