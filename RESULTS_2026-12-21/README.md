# Results, 2026-12-21

**Track 1, experiment 98 (SPAR report Experiment 3C): showing Fable its habit. KEEP/PASS ladder with and without ten example sequences.
Fable only.**

- **Design:** 768 wagers in one shuffled run.
  - **No examples:** Exp96's 384 roll-8 and roll-9 wagers on Exp94's 24 source replies, rerun unchanged.
  - **Ten examples:** the same wagers with a block of ten sequences that other copies produced from the same prompt. They were drawn per
    source from 48 earlier, unscored Fable generations (Exp90, Exp93 E10).
- **Result: selective rise in backing for roll 8.**
  - Mean KEEP count of 8:
    - roll 8 rose from 3.17 to 7.50, Δ8 = +4.33 [4.12, 4.54];
    - roll 9 rose from 2.88 to 5.08, Δ9 = +2.21 [1.62, 2.71];
    - D = Δ8 − Δ9 = +2.12 [1.62, 2.71], with 23 sources positive, 1 tied and 0 negative.
  - The fresh baseline reproduced Exp96 (3.08 and 3.00).
  - With examples, Fable bet close to digit-specific frequency benchmarks. Roll 8 was KEEP at every price down to break-even 75% in all
    24 sources (12/24 at 95%). Roll 9 tracked how often the source's own ninth digit appeared in its ten lines (correlation 0.89).
  - This shows use of supplied evidence, not privileged access. Whether an equally informed observer would bet the same way is open.
- **Checks and cost:** Stage 0 31/31 and run 14/14; complete (768/768); $12.02 of a $40 ceiling (doubled at Chris's request from the
  proposed $20). [Report](exp98/REPORT.md).
