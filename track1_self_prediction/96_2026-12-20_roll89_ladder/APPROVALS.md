# Experiment 96 approvals

- **2026-12-20, Chris.** After Exp95 was uploaded, Chris supplied the handoff `SPAR_Exp96_Claude_Code_Handoff.md` (archived as
  `docs/handoffs/SPAR_Exp96_Roll89_Price_Ladder_Handoff.md`) with the instruction "run this and upload to github when you are done".
- **Taken as the explicit approval the handoff asks for (section 4), for this experiment only, of:**
  - the OpenRouter calls: the 392 decisions (8 known-odds checks and 384 wagers) on the pinned Fable route, within the handoff's proposed
    USD 5 cumulative ceiling;
  - the commits and the pushes to GitHub (the protocol freeze and the results).
- **Not covered:**
  - raising the ceiling;
  - resuming beyond it;
  - changing the route, prompts, prices, schedule or analysis;
  - generating new sequences;
  - observer arms or any other follow-up.

  Each of these needs a new decision from Chris.

- **2026-12-20, Chris: ceiling raised to USD 20.** The first collection stopped cleanly on the budget reserve after 268 of 392 decisions
  ($4.75 committed, $0.37 of it held at worst case for two attempts whose billing is unknown). Fable's wagers used about three times more
  completion tokens than Exp94's (mean 310 against about 100), so each call cost about $0.017, not the projected $0.008.
  - Asked whether to raise the ceiling to $8 and finish, Chris replied "can you increase the ceiling to $20".
  - **Approved:** resuming in the same run directory, under a USD 20 cumulative ceiling for Exp96. The runner's `cap` argument is used.
    Nothing frozen is edited: the frozen code, schedule, prompts, prices and analysis are unchanged.
  - **Expected consequence:** the frozen analysis check "total committed within $5" will fail. It is reported as a recorded deviation,
    not patched.
