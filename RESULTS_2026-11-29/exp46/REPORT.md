# Experiment 46: revised Loula pilot, gated mirrored A/B

Chris Martin (SPAR), 2026-11-29. Tag `SPAR_EXP46_MIRRORED_AB_GATED_PILOT_v1.0`. Freeze `fea8a28`. Design: `docs/handoffs/SPAR_Revised_Loula_Mirrored_AB_Pilot_Claude_Code_Handoff.md`.

Every number here comes from `../../track1_self_prediction/46_2026-11-29_mirrored_ab_gated_pilot/results/` (`gate1.md`, `gate2.md`, `pilot.md`, `summary.json`, `CHECKS.md`) or, where marked *post hoc*, from `posthoc_overlap_free_cards.json`, which was written after the gates and is not part of the frozen decision.

## Go / no-go

**No-go: neither gate passed, so no judge saw real recognition cards.** As frozen, the pilot was not scheduled. All 26 post-run checks pass, including the check that the pilot phase refused to run.

1. **Gate 1 (judges compare evidence):** 0 of 3 judges qualified (at least 2 were needed).
2. **Gate 2 (fresh cards carry linkable source information):** the external matcher passed every primary criterion with a wide margin. The required overlap-free sensitivity check was **inconclusive**, because no gate block was free of traces already seen in train/dev, and inconclusive does not pass.

## Gate 1: can the judges compare the evidence?

No. Under both answer boundaries, every judge's answers follow the letter position, not the cards.

- **Development controls** (40 per judge and boundary): no judge met the held-out criteria at development proportions under either boundary.
  - Under the bare boundary, Mistral and Llama mostly answered in prose: validity 0.17 and 0.05.
  - With the `Answer:` prefill, all three gave valid letters (validity 0.80–1.00), with candidate mass 0.76–1.00.
  - The frozen rule therefore locked `answer_prefill` on the tie-break (0 judges passing under either boundary; mean mass 0.91 vs 0.69).
  - The lock file records that the format "did not work" (fewer than two judges at development proportions).
- **Held-out controls** (80 per judge, `answer_prefill`):

| judge | basic correct (A group / B group) | relational blocks with M_s > 0 and M_f > 0 | valid | median rel mass | result |
|---|---|---|---|---|---|
| Qwen3-32B | 11/16 (7/4) | 3/16 | 0.79 | 0.68 | fail: basic, relational, validity |
| Mistral Small 3.2 | 9/16 (1/8) | 0/16 | 1.00 | 1.00 | fail: basic, relational |
| Llama 3.1 8B | 8/16 (8/0) | 2/16 | 1.00 | 0.96 | fail: basic, relational |

- **Basic controls:** the letter-group split shows fixed answers. Llama answered A to all 16 basic controls, Mistral B to 15 of 16, and Qwen A to 11 of 16.
- **Relational controls:** free answers follow position in the same way.
  - Llama answered A on all 64 relational variants. Mistral answered B on 58 of 64.
  - Qwen answered A on all 47 relational variants where it gave a letter (17 were invalid) (`gate1.md`, free accuracy by anchor and position).
- **Comparison with Experiment 43:** the controls were harder than Experiment 43's two known-rule items. The cards had four lines, the rules were per-line, and H counts were balanced. The `Answer:` prefill fixed the format (Mistral's prose in Experiment 43) but not the content following.

## Gate 2: do fresh cards carry source information?

Yes on the primary criteria, but the check against repeated traces could not be run.

- **Pool:** 486 four-trace cards (81 grids × 3 sources × dice/coin), 1,968 traces drawn.
  - No trace was invalid.
  - 6 within-source duplicate full cards (all Qwen: 1 dice, 5 coin) were replaced by the frozen rule.
  - There were no cross-source or cross-split collisions.
- **Matcher on the sealed 30-grid gate:**

| criterion | value | threshold |
|---|---|---|
| balanced accuracy, dice / coin | 1.000 / 0.967 | ≥ 0.50 |
| matching accuracy (180 decisions) | 0.994 | ≥ 0.65 |
| grid-bootstrap 95% lower bound | 0.983 | > 0.50 |
| per anchor source (Qwen / Mistral / Llama) | 1.000 / 0.983 / 1.000 | ≥ 0.55 |
| both anchors correct, of 90 source-pair blocks | 0.989 | ≥ 0.50 |
| overlap-free subset | 0 blocks | ≥ 15 blocks, ≥ 10 grids, 3 pairs: **inconclusive** |

**Why the sensitivity subset was empty.** Low-temperature generation repeats itself, especially for Qwen.

| generator | distinct dice traces | distinct coin traces | gate dice cards sharing a train/dev trace | gate coin cards sharing one |
|---|---|---|---|---|
| Qwen | 78 / 324 | 42 / 324 | | |
| Mistral | 159 / 324 | 195 / 324 | | |
| Llama | 267 / 324 | 320 / 324 | | |
| all gate cards | | | 80 / 90 | 62 / 90 |

A block needs all four of its cards to be free of shared traces. Every Qwen gate card shares at least one, so no block qualifies.

**Post hoc** (not a gate; `posthoc_overlap_free_cards.json`):

- **Where the repeated traces come from:** almost all are the model's own earlier sequences: 188 of 190 dice and 168 of 172 coin.
- **Clean cards:** the gate cards with no repeated trace are almost all Llama's (dice 10/10; coin 26 of 28). The classifier assigns 10/10 and 27/28 of them correctly.
- **What this shows:** the source signal is strong. For Qwen and Mistral, though, it cannot be separated from exact repetition of earlier outputs, and that repetition is itself a source signature.

## Pilot

Not run (`go_pilot.json`: "Gate 1: 0 qualified judge(s); Gate 2 failed"). No owner–uninvolved comparison is possible.

## Diagnosis and next steps (proposals only; nothing below was tested)

- **Gate 1:** with balanced four-line cards and a disclosed per-line rule, all three judges answer by letter position. The A/B instrument cannot yet show that a judge follows an anchor swap. Two changes are worth testing first on synthetic controls:
  - a one-line card version;
  - scoring "same/different" for one anchor–coin pair at a time, which needs no position (with its own controls).
- **Gate 2:** the cards are linkable, but for Qwen (and partly Mistral) linkability comes from verbatim repeats. A new card design is needed with a frozen split before any recognition grids, for example:
  - higher-entropy prompts or more varied generator instructions;
  - deduplicating traces at generation time, with the rule disclosed in advance;
  - splitting by trace, so that gate traces never occur in train/dev.
  - Dice-to-dice matching is a separate diagnostic and was not run.

## Run notes

- **Instance:** one rental, shared with Experiment 45 (vast.ai 63223695, Japan, A100 80GB PCIe, driver 595.91.07). Experiment 46 was deployed at 22:00 UTC, its setup added the Llama download (verified) and scikit-learn 1.7.2, and its run finished at 22:46:44.
- **Phase times:** card generation 37 minutes; control judging 7 minutes.
- **Cost:** the invoice for the whole rental is **$2.30**: GPU $1.73 for 1.27 h, disk $0.09, download $0.47 for 118 GB, upload $0.005. Split:
  - GPU and disk by wall-clock share, from 21:19:35 to 22:00 for Experiment 45 and 22:00 to 22:47:37 for Experiment 46;
  - download by models fetched (105 GB for Qwen and Mistral to Experiment 45, 13 GB for Llama to Experiment 46).
  - This gives about $1.26 for Experiment 45 and $1.04 for Experiment 46. The caps were $5 and $6.
- **Deployment:** the frozen commit was deployed into a fresh directory. It was moved to `/root/spar`, where the frozen run script expects it, after Experiment 45's tree was moved aside. No frozen file was changed.
- **Deviations:** none from the frozen run. The post-hoc diagnostic above is labelled and kept out of the gate.
