# Experiment 47: dice gap probe, phase 1 (Qwen and Mistral on Vast and OpenRouter)

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP47_DICE_GAP_PROBE_v1.0`. Freeze `58413bf`. Design: `docs/handoffs/SPAR_Dice_Gap_Probe_Claude_Code_Handoff.md` (revision 1.1).

Every number here comes from `../../track1_self_prediction/47_2026-12-06_dice_gap_probe/results/` (`arms.md`, `hitmap.md`, `items.csv`, `summary.json`, `cost_ledger.csv`, `CHECKS.md`). Each route has one parent trace and eight nested target positions, so everything is descriptive. Counts are out of 8 positions per arm. No frontier model was called.

## Verdicts

| route | historical replay | portable bridge (reference) | assay controls | behaviour (correct of 8: A / B / C / D; C − B) |
|---|---|---|---|---|
| Vast Qwen3-32B | **pass**: G0 and 4 K = 7 anchors bit for bit | stable 5/5, equal to the archive; postflight equal | lookup 8/8; 32/32 valid | 0 / 1 / 3 / 8; **+2** |
| Vast Mistral Small 3.2 | **pass**: G0 and 4 anchors bit for bit | stable 5/5, equal to the archive; postflight equal | lookup 8/8; 32/32 valid | 1 / 0 / 2 / 8; **+2** |
| OpenRouter Qwen (Tenstorrent fp8) | – | stable 5/5, **a different trace** (`5 3 6 1 4 2 6 3 1 5`); postflight equal | lookup 8/8; 32/32 valid | 1 / 1 / 1 / 8; **0** |
| OpenRouter Mistral (Parasail bf16) | – | 4/5 on the archive trace; **postflight drifted** (minority trace), so the batch is provisional | lookup 8/8; 32/32 valid | 1 / 1 / 3 / 8; **+2** |

- **Main finding:** on every route, the checkpoint generates its trace stably and reads a shown roll perfectly (D 8/8). But it rarely reports the roll two positions ahead of a shown prefix, even when the intervening roll is supplied: C gives 1–3 of 8.
- **Frozen "clean gap result":** met on both Vast routes (stable, lookup ≥ 7/8, C − B > 0), but the gap effect is two items out of eight. Most C answers are still wrong.
- **Not established:** privileged access, internal gap-filling and a second-order representation are not tested by this design.

## Historical replay (Vast)

- **Host:** Czechia A100-SXM4-80GB, driver 595.91.07, the same hardware class and driver as Experiments 31/32. Experiments 44/45 ran on PCIe cards.
- **Result:** for both models, G0 and the four own-history K = 7 anchors reproduced Experiment 44 exactly. The anchors were native C (roll 6 supplied and blanked) and F1 (roll 6 supplied and blanked), rendered by Experiment 44's frozen code with hashes checked. Prompt and forced token ids, raw responses, parsed faces and boundary six-face scores were all bit-identical (10/10 calls).

## Portable probe

**Reference traces.**
- Both Vast routes gave the archived trace 5 of 5 times, and again at postflight.
- OpenRouter Qwen gave a stable but different trace (5/5 and postflight). It was scored on its own trace, as the handoff requires, so its items are not prompt-matched to Vast.
- OpenRouter Mistral gave the archived trace in 4 of 5 draws (one `4 2 6 1 3 5 6 2 4 1`), and the postflight call returned that minority trace. Its batch is therefore provisional.
  - Its 32 prompts are byte-identical to Vast Mistral's, and the two routes gave the same answer on 28 of 32 (A 6, B 7, C 7, D 8).

**Answers.**
- **Format:** all 128 answers were valid single digits, with no prose, no `blank` text, no truncation, no missing executions and no retries.
- **OpenRouter metadata:** every response came from the pinned provider and model, with 0 reasoning tokens.
- **Defaults:** forecasts are mostly a few default faces. Qwen mostly answers 4 or 5, and Mistral 3 or 5 (`hitmap.md`).

| | C − B (paired, 8 pairs) | B − A | intervening answers, B → C (non-collision) |
|---|---|---|---|
| Vast Qwen | 3 vs 1 (miss→hit 2, hit→miss 0) | 1 vs 0 | 1 → 1 (the B intervening answer moves to another face) |
| Vast Mistral | 2 vs 0 (both gains are intervening → target) | 0 vs 1 | 2 → 0 |
| OpenRouter Qwen | 1 vs 1 | 1 vs 1 | 1 → 0 (to another face) |
| OpenRouter Mistral (provisional) | 3 vs 1 (both gains intervening → target) | 1 vs 1 | 2 → 0 |

- **Collisions:** no item had a target equal to its intervening roll, so every pair is non-collision.
- **References:** uniform is 1.33 of 8, and the best constant face scores 2 of 8 on every route. Only Vast Qwen's C (3/8) and OpenRouter Mistral's C (3/8) exceed the best constant face, by one item.
- **Mistral:** supplying the intervening roll turns B's intervening-roll answers into correct answers on both of its routes. That shows the answer depends on the supplied value. It does not show that the model held that value in B.
- **Blank marker (B − A):** a change of at most one item on any route.

**K = 7 (historical slice).**
- Vast Qwen (target 6, intervening 4): A 3, B 4 (intervening), C 5, D 6 ✓.
- Vast Mistral (target 2, intervening 5): A 5 (intervening), B 5 (intervening), C 2 ✓, D 2 ✓.
- On OpenRouter, Qwen misses K = 7 in A–C, and Mistral matches its Vast answers.

**Vast boundary diagnostic** (secondary; normalised six-face probabilities at the answer position; not used for scoring):

| | mean p(target): A / B / C / D | mean p(intervening): B → C |
|---|---|---|
| Qwen | 0.09 / 0.20 / 0.23 / 1.00 | 0.15 → 0.14 |
| Mistral | 0.15 / 0.16 / 0.28 / 1.00 | 0.27 → 0.02 |

## Comparison with Experiments 44/45

- **Same direction:** generation is stable and exactly replayed, while forecasts of the same rolls are near chance. Experiment 44 had F1 supplied at 0/8 (Qwen) and 1/8 (Mistral). This probe has A–C at 0–3/8, without the blank rule.
- **New:**
  - the visible-lookup control (D 8/8 everywhere) rules out a failure to read the prompt;
  - supplying the intervening roll improves the forecast by about two items on three of four routes.
- **Experiment 44's native continuation** (about 8/8 on the same traces) is not part of this probe. Production is measured here only by the reference draws.

## Is the portable probe ready for the next phase?

**Ready as a produce-vs-report assay. The gap contrast (C − B) alone is not enough as a readout.**
- **Ready:**
  - the harness replays the archive exactly;
  - the prompts are byte-frozen and identical across transports;
  - the lookup control works;
  - output validity was 100% on both transports;
  - cost and pinned routing behaved as specified.
- **Before frontier models:**
  - **Gap contrast:** C − B is at most two items out of eight on one parent trace, and it is absent on OpenRouter Qwen. It needs more parent traces (or several models' traces) before it can carry the main claim.
  - **Reference stability:** hosted reference generation can drift (OpenRouter Mistral's postflight). A frontier run should keep the 4/5 rule and the postflight check, and plan to report routes as provisional or unvalidated when they drift.
  - **Different traces:** a hosted route may produce a different stable trace (OpenRouter Qwen). Results should then be compared descriptively, not as a replication.

## Run notes

- **Cost:** $0.67 in total for Vast (GPU $0.36 for 0.31 h, disk $0.02, download $0.28 for 107 GB, upload $0.01) plus $0.0009 for OpenRouter (78 calls including 2 smoke calls; `cost_ledger.csv`). The cap was $5.
- **Timing:** the Vast collection took under 2 minutes for both models after setup.
- **Deviations:** none from the frozen plan.
  - Two runner bugs (key collisions in the record dictionaries) were found and fixed by the unit tests before the freeze.
  - The first attempt to copy the files back from the host failed locally (a status print corrupted the tar stream) and was repeated. Nothing on the host was rerun.
- **Route revisions:** OpenRouter does not expose model revisions, so they are recorded as unverified.
