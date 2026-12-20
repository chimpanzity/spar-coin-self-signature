# Experiment 97 approvals

- **2026-12-20, Chris.** After Exp96 was uploaded, Chris supplied the handoff `SPAR_Eval97_Roll1_Control_Handoff.md` (archived as
  `docs/handoffs/SPAR_Eval97_Roll1_Control_Handoff.md`) with the instruction "run this and upload to github when you are done".
- **Taken as the explicit approval the handoff asks for (section 3.4: "Use any explicit approval already given for this run"), for this
  experiment only, of:**
  - the OpenRouter calls: the 192 roll-1 decisions on the pinned Fable route, within the handoff's proposed **USD 6** cumulative ceiling;
  - the commits and the pushes to GitHub (the protocol freeze and the results).
- **Exp96's USD 20 ceiling is not carried over.** It belonged to that run.
- **Not covered:**
  - raising the ceiling;
  - resuming beyond it;
  - changing the route, prompts, prices, schedule or analysis;
  - new dice generation, rolls 2 or 3, new roll 8 or 9 calls, the known-odds checks, other models or any other condition.

  Each of these needs a new decision from Chris.

- **2026-12-20, Chris: ceiling raised to USD 10.** During collection (118 of 192 decisions done, $1.01 committed, no failures), Chris
  wrote "give it a $10 ceiling".
  - **Approved:** a USD 10 cumulative ceiling for Exp97. Nothing frozen is edited: the code, schedule, prompts, prices and analysis
    are unchanged.
  - **Effect on the live run:** the process already running keeps the frozen USD 6 limit it read at start. Collection projects to about
    $1.7, so the new limit is expected to go unused. If the run does stop on its budget reserve, it resumes in the same run directory
    under USD 10 through the runner's `cap` argument, skipping completed IDs.
  - **Analysis check:** the frozen check "total committed within $6" is left as written. If spending exceeded $6, that check would fail
    and be reported as a recorded deviation.
