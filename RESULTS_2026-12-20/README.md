# Results, 2026-12-20

**Track 1, experiment 96: would Fable back roll 8 more strongly than roll 9? KEEP/PASS price ladder on Exp94's sources. Fable only.**

- **Design:** Exp94's 24 original source replies (no new sequences). In fresh three-message requests, Fable chose KEEP (10 points if an
  identical copy's roll matches, 30 if not) or PASS (a fixed cost from 11 to 29), for roll 8 and roll 9 separately. It was told that the
  copy got the identical prompt and that model-generated rolls are nonuniform. There were 384 wagers and 8 known-odds checks.
- **Result: no separation.** The mean KEEP count was 3.08 (roll 8) vs 3.00 (roll 9) of 8; K8 − K9 = +0.08, bootstrap 95%
  [−0.08, +0.25]; 3 sources higher, 20 tied, 1 lower.
  - Both curves switch from PASS to KEEP between costs 25 and 26, an implied match chance of about 20–25%.
  - That is the same for roll 8, which Exp94's copies matched 24/24, as for roll 9, matched 11/24.
- **Checks and cost:** known-odds checks 8/8. Complete (392/392); $6.78 committed under a ceiling Chris raised from $5 to $20 after a clean
  budget stop. [Report](exp96/REPORT.md).

**Track 1, experiment 97: roll 1 as a positive control for Exp96. Fable only.**

- **Design:** Exp96's 192 roll-8 requests, unchanged except that both instances of "eighth digit" became "first digit". Roll 1 is fixed by
  the name rule shown in every replayed reply. Rolls 8 and 9 are Exp96's archived choices, joined by source and price; no checks rerun.
- **Result: the distinction survives.** Fable chose KEEP in all 192 roll-1 decisions, at every price including PASS cost 11 (break-even 95%),
  against roll 8 only at costs 25–29. K1 − K8 = +4.92, bootstrap 95% [4.79, 5.00]; 24 sources higher, none tied or lower. K1 − K9 = +5.00.
  - So the task can register near-certainty when a match follows from a visible rule; Fable backs the habitually reproduced roll 8 like
    a variable roll.
- **Checks and cost:** complete (192/192), checks 15/15, $1.65 (ceiling raised from $6 to $10 mid-run, unused). [Report](exp97/REPORT.md).
