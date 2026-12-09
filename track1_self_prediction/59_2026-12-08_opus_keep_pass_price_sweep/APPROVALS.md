# Experiment 59: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-12-09 | Handoff `SPAR_Opus_Price_Sweep_Handoff.md` supplied with "go ahead and run this and push to github when you're done". As in Experiments 55–58, this is the go-ahead to freeze and run under the handoff's proposed $25 maximum, and it pre-authorises the push. | Investigator |
| 2026-12-09 | Pre-launch estimate from Experiment 58's measured per-call usage cost (source $0.00049, commit $0.00135, decision $0.00295, control $0.00183): $4.09 for 1,644 calls with \|G\| = 7, and $5.69 for 2,184 calls with \|G\| = 10. Hard cap $25 across all stores; new requests stop at $24.40. Before validation, the reserve check uses discovery's measured means × 1.25. | Claude Code |
| 2026-12-09 | Three points the handoff leaves open were frozen as follows. (1) "Invalid" in the coarse counts includes every non-valid outcome of a scheduled fork, technical failures included. (2) The reported crossings use the isotonic fit over each panel's tested prices; the first raw price at or above each level is also given. (3) The grid is committed in its own commit (frozen_prices.json plus the screen and discovery records) between the two paid phases. | Claude Code |
