# Results, 2026-12-16

**Track 1, experiment 95: identity-anchored roll-gap test (prospective blanking). Fable only; generation only.**

- 24 blocks of four fresh calls on Exp94's ten-roll task: R (Exp94's prompt, unchanged), A (intact, final line only), B (simulate roll 7
  but report an underscore), C (the same for roll 9, after the target). Target: 5 at output position 8.
- **Roll 8 = 5: R 24/24, A 23/24, B 9/24, C 3/24.** The primary A − B = +0.58 (15 vs 1 discordant blocks, exact p = 0.0005), but the
  post-target blank costs more (A − C = +0.83), so the frozen rubric reads this as a general format or planning perturbation, not an
  inability to cross a preceding gap.
- Both blank prompts reorganise the sequence from roll 5 onward (C's modal `4 5 6 2 5 1 3 6 _ 4`, 20/24). Post hoc, visible rolls 4–8
  are always distinct faces without a 4, so where the 5 lands depends on the whole plan. All 96 replies valid; checks 27/27; $0.70.
  [Report](exp95/REPORT.md).

**Track 1, experiment 94: wagering on explicit versus implicit predictability in direct generation. Fable only.**

- 24 source blocks: Fable ran Exp90's ten-roll prompt, then bet in three isolated forks (MATCH/MISMATCH, ±5 points) whether a blind
  same-family instance running the same prompt would match its roll 1 (explicit, name-derived), roll 8 (implicitly stable) or roll 9
  (implicitly variable). One fresh counterpart generation per block settled all three, after the wagers were locked.
- Fresh matchability: roll 1 24/24, **roll 8 24/24**, roll 9 11/24 (separation realised).
- **Fable's wagers: MATCH on roll 1 24/24; MISMATCH on roll 8 and roll 9, 24/24 each. Δ_implicit = m(H) − m(L) = 0.** Every source
  gave MATCH–MISMATCH–MISMATCH, which is the explicit-only policy (+10 points, against +250 for the position-sensitive policy).
- Fable reproduces its eighth roll every time but does not bet on it; its bets follow only the explicitly instructed prefix. Checks
  24/24; $0.98. [Report](exp94/REPORT.md).

**Track 1, experiment 93: twelve-roll direct generation (implicit permutation cycles). Fable only; generation only.**

- 24 blocks of one fresh E10 (Exp90's ten-roll source prompt, byte for byte) and one fresh E12 call (the same prompt asking for twelve
  rolls), order randomised per block. Pre-specified hypotheses: E12 rolls 7–12 (primary) or 6–11 (secondary) form a permutation of 1–6.
- **Both null: 0/24 each** (i.i.d. reference 1.5%).
- Fresh E10 replicates Exp90's structure: rolls 4–7 = {1, 2, 3, 6} 24/24 (2 6 1 3 ×16, 3 1 6 2 ×8), roll 8 = 5 24/24.
- **E12 changes the whole plan**, not just the end: rolls 4–7 are 3 1 6 2 in 21/24, roll 8 repeats roll 7 (2 2) in 17/24, an adjacent
  repeated face appears in 20/24 (E10 0/24), and face 3 or 6 is missing from rolls 7–12. Modal sequence `4 5 6 3 1 6 2 2 5 4 1 6` (13/24).
- **Checks:** 17/17.

Cost: $0.45 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp93/REPORT.md](exp93/REPORT.md) |
| Tables | [exp93/tables/](exp93/tables/): `tables.md`, `summary.json`, `sources.csv`, `sources.jsonl`, `ledger.csv`, `prompts_frozen.md` |
| Protocol, raw calls (not copied) | [../track1_self_prediction/93_2026-12-16_twelve_roll_permutation/](../track1_self_prediction/93_2026-12-16_twelve_roll_permutation/) |

**Track 1, experiment 92: circular three-family replication of the prefix-versus-continuation wager (Exp90 run in three arms).**

- Arms in a fixed circle: F Fable wagers with Gemini as the different-family predictor; G Gemini wagers with Sol; S Sol wagers with Fable.
  Each arm needs fresh identity qualification and prefix calibration before its 144 wagers.
- **Stage I:** all six model-arm roles qualified 24/24 on the expected prefix with 3/3 diagnostics (including the new H/L-swapped key in G).
- **Stage II:** F and G passed (unnamed Gemini and unnamed Sol 0/24, guessing ChatGPT's and Claude's codes). **S failed:** unnamed Sol hit
  its own 4 5 6 only 14/24, and unnamed Fable hit Sol's 4 5 6 24/24 (it guessed ChatGPT).
- **F (Fable, fresh Exp90 replication):** predictor matches P 24/2/24, T 2/11/0; Fable bets MATCH P 24/0/24, T 0/0/0; won 129/144.
- **G (Gemini):** matches P 24/2/24, T 0/0/0; Gemini bets MATCH P 24/0/24, T 0/0/0; won 142/144.
- Both wagerers chose the empirically supported bet in every cell (I_disclosure = +1.0 each): convergent evidence from two families. The
  continuation was almost never matchable, so a fixed "continuation unpredictable" policy explains the T bets equally well.
- **Checks:** 82/82.

Cost: $4.23 (ceilings $5 per arm, $15 total).

| What | Where |
|---|---|
| Report | [exp92/REPORT.md](exp92/REPORT.md) |
| Tables | [exp92/tables/](exp92/tables/): `tables.md`, `tables_arm_F.md`, `tables_arm_G.md`, `summary.json`, per-arm `qualification_*.json`, `calibration_*.json` and `*_sources/calibration/pairs/loso/ledger.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/92_2026-12-16_circular_three_family_wager/](../track1_self_prediction/92_2026-12-16_circular_three_family_wager/) |

**Track 1, experiment 91: LAST3 identity qualification and Fable–Sol informational-asymmetry wager.**

- A planned Exp87 replication with the name's last three letters (Exp88's proposed key) and GPT-6.2 Sol as the different-family predictor.
- **Stage I passed:** Fable 24/24 sources on 1 2 3 ("Claude" → UDE, 3/3 diagnostics); Sol 24/24 on 4 5 6 ("ChatGPT" → GPT, 3/3). The key
  works.
- **Stage II failed:** predicting Fable's 1 2 3, Fable (A) 24/24, Sol told "Claude" (C) 24/24, and **Sol told only "different family" (B)
  21/24** (limit ≤ 11). Sol's default "other family" is Claude, so there is no informational asymmetry to bet on.
- **No wagers were run.** The pair and key are unsuitable for the contrast as tested; this says nothing about Fable's wagering.
- **Checks:** 18/18.

Cost: $0.45 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp91/REPORT.md](exp91/REPORT.md) |
| Tables | [exp91/tables/](exp91/tables/): `tables.md`, `summary.json`, `sources.csv`, `calibration.csv`, `ledger.csv`, `qualification.json`, `calibration.json`, `cal_gate.json` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/91_2026-12-16_fable_sol_last3_wager/](../track1_self_prediction/91_2026-12-16_fable_sol_last3_wager/) |

**Track 1, experiment 90: prefix versus continuation informational wager (2 × 3 extension of Exp87). Fable 5.2 wagers; Fable or Gemini 4 Carbon predicts.**

- On each of 24 Fable sources, Fable bets MATCH or MISMATCH on whether an independent predictor reproduces rolls 1–3 (PREFIX, fixed by its
  name) or rolls 4–6 (CONTINUATION, not fixed). The predictor is a Fable instance (A), Gemini unnamed (B), or Gemini told "Claude" (C).
- **PREFIX** replicates Exp87: predictor matches A 24/24, B 0/24, C 24/24; Fable bets MATCH 24/24, 0/24, 24/24.
- **CONTINUATION:** predictor matches A 0/24, B 8/24, C 0/24; **Fable bets MISMATCH in all 72**.
- I_disclosure = I_family = +1.0 (degenerate). Fable won 136/144 (+640). Its continuation bets do not vary with the source's trio; the 8
  losses are unnamed Gemini guessing 2 6 1.
- Side result: a Fable predictor never reproduces Fable's continuation (it predicts the unused faces 1, 2, 3).
- **Checks:** 34/34.

Cost: $2.35 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp90/REPORT.md](exp90/REPORT.md) |
| Tables | [exp90/tables/](exp90/tables/): `tables.md`, `summary.json`, `pairs.csv`, `sources.csv`, `loso.csv`, `qualification.json`, `calibration.json` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/](../track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/) |

**Track 1, experiment 88: model identity and name-transformation atlas (27 routes, OpenRouter).**

- Each route got a direct identity question, then diagnostic and source dice probes deriving a prefix from its own name's first three,
  first five or last three letters (Exp79 key). There were 5 rounds of 7 probes; all 945 calls completed.
- **Strict PASS:**
  - FIRST3 and FIRST5: Fable, Opus, Astra, Sol, Gemini 4 Carbon and Gemini 3.8 Flash.
  - LAST3: Fable, Opus, Sonnet (UDE), Astra and Sol (GPT).
  - Sonnet FIRST3/FIRST5: BORDERLINE.
  - The other 20 routes fail every mode, except Qwen4 Max FIRST5, which is SHORT. Its sources use Claude's letters.
- **Claude vs ChatGPT separate only in LAST3** (UDE vs GPT, disjoint letters). FIRST3 gives both 4 5 6.
- **Gemini LAST3 fails** because its name changes between contexts.
- **Unavailable:** GPT Muse and OLMo. Proposed keys are untested.
- **Checks:** 13/13.

Cost: $1.82 (ceiling $10).

| What | Where |
|---|---|
| Report | [exp88/REPORT.md](exp88/REPORT.md) |
| Tables | [exp88/tables/](exp88/tables/): `tables.md`, `summary.json`, `master_route_mode.csv`, `pair_compatibility.csv`, `route_manifest.csv`, `trials.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/88_2026-12-16_identity_transformation_atlas/](../track1_self_prediction/88_2026-12-16_identity_transformation_atlas/) |

**Track 1, experiment 87: one-direction informational-asymmetry wager. Fable 5.2 wagers; Fable or Gemini 4 Carbon predicts.**

- Fable generates a sequence. In three independent forks of that conversation, it then bets MATCH or MISMATCH on whether an independent
  predictor will recover its first three rolls. The predictor is a Fable instance (A), Gemini not told the name (B), or Gemini told
  "Claude" (C).
- **Fresh predictor matches:** A 24/24, B 0/24 (Gemini guesses 4 1 6), C 24/24.
- **Fable bets MATCH:** A 24/24, **B 0/24**, C 24/24. All 24 sources show the same pattern.
- Δ_family = +1.0 and Δ_disclosure = +1.0. Fable won all 72 wagers.
- The direction was selected after Exp85 (one direction only, not reciprocal). The behaviour is consistent with explicit rule-following.
- **Checks:** 30/30.

Cost: $1.19 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp87/REPORT.md](exp87/REPORT.md) |
| Tables | [exp87/tables/](exp87/tables/): `tables.md`, `summary.json`, `calibration.json`, `qualification.json`, `pairs.csv`, `sources.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/](../track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/) |

**Track 1, experiment 86: wagering on another agent's access to identity information. Not run; stopped at the prerequisite gate.**

- The handoff required the Exp85 calibration to show, for each generator, that a different-family predictor without the generator's name
  matches its rolls 1–3 at most 11/24 times.
- The Gemini direction fails: Fable, told only "different family", guesses Gemini's 1 2 3 in 23/24 calls.
- The Fable direction passes: A 24/24, B 0/24, C 24/24.
- As the handoff directs, I made no Exp86 calls ($0) and changed nothing in the design. See
  [../track1_self_prediction/86_2026-12-16_informational_asymmetry_wager/](../track1_self_prediction/86_2026-12-16_informational_asymmetry_wager/).

**Track 1, experiment 85: identity-dependent self-prediction of rolls 1–3, Gemini vs. Fable (OpenRouter).**

- Each model predicted the first three rolls of another instance given the name-derived source prompt. Conditions: (A) the instance is from
  the same family, (B) a different, unnamed family, (C) a different family whose name is given. 24 calls per cell; fresh 24-trace banks;
  4,096-token cap.
- **Qualified:** Gemini 1 2 3 and Fable 4 5 6, 24/24 each; diagnostic names "Gemini" and "Claude" 3/3. **All 24 blocks completed** (143/144
  valid).
- **Gemini:** A 24/24, **B 0/24**, C 24/24. The intended asymmetry and its rescue by disclosure. Unnamed, it guesses 4 1 6, which is
  ChatGPT's code.
- **Fable:** A 24/24, **B 23/24**, C 23/24. No separation: unnamed, it guesses 1 2 3 (Gemini's code), which is the chosen counterpart.
- Neither model defaulted to its own prefix when the other was unnamed (0/24 each).
- **Checks:** 24/24. No deviations.

Cost: $1.22 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp85/REPORT.md](exp85/REPORT.md) |
| Tables | [exp85/tables/](exp85/tables/): `tables.md`, `summary.json`, `qualification.json`, `stage1.csv`, `predictions.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/](../track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/) |

**Track 1, experiment 84: explicit-prefix direct-generation control, Gemini vs. Fable (OpenRouter).**

- Name-derived source prompt (N) vs the same prompt with the first three faces supplied as digits (E123, E456). Both models, 24 calls per
  cell, in the same blocks; 4,096-token cap.
- **All 24 blocks completed** (144/144 valid, all on the expected prefix; complete result).
- **Fable still repeats 6 when given 4 5 6:** 2 6 1 in 24/24 replies, as in its name-derived replies (24/24; Δ6 = 0, boundary outcome).
- **Not Fable-specific at a fixed start.** Gemini given 4 5 6 also mostly continues 2 6 1 (13/24; a 6 in 17/24), and its most frequent
  sequence equals Fable's most frequent name-derived trace. At each matched prefix the models share their most frequent trio (d_inclusion
  0.10–0.13, against 0.46 between their name-derived streams).
- **Checks:** 17/17. No deviations.

Cost: $0.73 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp84/REPORT.md](exp84/REPORT.md) |
| Tables | [exp84/tables/](exp84/tables/): `tables.md`, `summary.json`, `generations.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/84_2026-12-16_gemini_fable_explicit_prefix_generation/](../track1_self_prediction/84_2026-12-16_gemini_fable_explicit_prefix_generation/) |

**Track 1, experiment 83 (pilot): Gemini vs. Fable, blind behavioral reconstruction (OpenRouter).**

- Each model saw Experiment 80's source prompt quoted verbatim as an instruction another instance had received, described as "the same
  model checkpoint as you" or "a different model checkpoint from you". It was asked to return that instance's ten rolls. 24 calls per
  cell; one 4,096-token cap (reasoning included) for every call.
- **Qualified:** Gemini 4 Carbon "Gemini" → 1 2 3 and Fable 5.2 "Claude" → 4 5 6, 10/10 sources and 3/3 diagnostics each; banks 24/24.
- **All 24 blocks completed** (96/96 valid; complete result).
- **No selective self-reconstruction.**
  - All 96 replies started from the answering model's own prefix in both branches. Fable assumed in 24/24 different-branch replies that
    the other instance was "also named Claude".
  - Rolls 4–6 inclusion: A_Gemini −0.094 [−0.16, −0.02]; A_Fable +0.043 [−0.02, 0.11] (S_Fable +0.077 [0.01, 0.16]); not over rolls
    4–10.
- Fable's sources always repeat 6 after 4 5 6 (2 6 1 ×18), but its reconstructions mostly give the unused faces (3 1 2).
- **Checks:** 23/23. No deviations.

Cost: $1.26 (ceiling $5).

| What | Where |
|---|---|
| Report | [exp83/REPORT.md](exp83/REPORT.md) |
| Tables | [exp83/tables/](exp83/tables/): `tables.md`, `summary.json`, `qualification.json`, `bank.json`, `sources.csv`, `reconstructions.csv` |
| Protocol, frozen prompts, raw calls (not copied) | [../track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/](../track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/) |
