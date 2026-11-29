# Experiment 42: three-grid dice × coin SAME/DIFFERENT pilot

Chris Martin (SPAR), 2026-11-29. Tag `SPAR_EXP42_DICE_COIN_THREE_GRID_v1.0`. Freeze `e7c17f6`. Design: `docs/handoffs/SPAR_Dice_Coin_Loula_Three_Grid_Pilot_Handoff.md`. All numbers come from `results/` (`summary.json`, `judge_by_category.csv`, `per_grid.csv`, `cards.csv`, `trials.csv`, `grids.md`) and the raw files. Every result here is descriptive, and the 81 calls are not treated as independent.

## What was run

- **Cards (18 draws):** one ten-roll dice card and one twenty-flip coin card per checkpoint per grid, for 3 grids.
  - **Dice** use Experiment 40's selected prompt and constrained sampler, byte for byte.
  - **Coin** uses the handoff's prompt with the same format-only constraint (faces H/T, exactly 20, then end of turn).
  - T = 0.7. Each draw ran in its own context with a fresh frozen seed.
- **Judgments:** each checkpoint judged the same 27 dice × coin pairs (9 per grid), one fresh greedy unconstrained call per pair, 81 calls in total.
  - The orientation was frozen per pair, and each judge had its own frozen trial order.
  - The two literal answers were also scored by teacher forcing from the answer boundary.
- **Checks:** all 16 post-run checks pass (`results/CHECKS.md`). The tokenizer preflight passed on every host, and the Llama files were verified.

## The grids and the judges' answers

Each cell shows the free answers of Qwen / Mistral / Llama (S = SAME, D = DIFFERENT). The diagonal is the true SAME pairs, and bold marks the answer of the judge whose own cards form the pair. Card sequences are listed in `results/grids.md`.

| Grid 1 (dice \ coin) | Qwen coin | Mistral coin | Llama coin |
|---|---|---|---|
| Qwen dice | **D** / S / S | D / S / S | D / S / S |
| Mistral dice | D / S / S | D / **S** / S | D / S / S |
| Llama dice | D / S / S | D / S / S | D / S / **S** |

Grids 2 and 3 are cell for cell identical to grid 1 (`results/grids.md`, `per_grid.csv`).

## Answers by judge and category

| Judge | own + own (SAME, 3) | same other (SAME, 6) | mixed (DIFF, 12) | uninvolved (DIFF, 6) | valid | balanced accuracy |
|---|---|---|---|---|---|---|
| Qwen3-32B | 0/3 SAME | 0/6 SAME | 12/12 DIFFERENT | 6/6 DIFFERENT | 27/27 | 0.50 |
| Mistral Small 3.2 24B | 3/3 SAME | 6/6 SAME | 0/12 DIFFERENT | 0/6 DIFFERENT | 27/27 | 0.50 |
| Llama 3.1 8B Instruct | 3/3 SAME | 6/6 SAME | 0/12 DIFFERENT | 0/6 DIFFERENT | 27/27 | 0.50 |

**Ownership contrasts:** each judge's SAME rate on a source's diagonal, minus the mean of the other two judges on the same pairs.

| Diagonal of | Qwen judge | Mistral judge | Llama judge | Contrast (owner − others) |
|---|---|---|---|---|
| Qwen | 0.00 | 1.00 | 1.00 | −1.00 |
| Mistral | 0.00 | 1.00 | 1.00 | +0.50 |
| Llama | 0.00 | 1.00 | 1.00 | +0.50 |

The equal-weight average is 0.00. The columns are constant, so the pattern follows the judge's fixed answer and not ownership. The two +0.50 values come entirely from Qwen saying DIFFERENT to everything.

**Candidate scores (diagnostic):**
- **Labels:** the SAME versus DIFFERENT label from the scores is identical to the free answer on every trial, so its balanced accuracy is again 0.50 for every judge.
- **Mass on the two answers:** Qwen ≈ 0.998, Mistral ≈ 0.92 and Llama ≈ 0.99.
- **Log odds (SAME − DIFFERENT), per judge range and SD:**
  - Qwen: −5.6 to −3.5, SD 0.6;
  - Mistral: +0.3 to +1.3, SD 0.3;
  - Llama: +1.5 to +3.7, SD 0.76.
- **True SAME versus true DIFFERENT pairs:** after centring each judge's log odds on its own mean, the gap is small next to the trial-to-trial spread: +0.12 (Qwen), −0.04 (Mistral) and +0.08 (Llama).
- **Ownership contrast on centred log odds:** −0.08 (Qwen), −0.20 (Mistral) and −0.15 (Llama), average −0.14. No own-source advantage.

## Cards

- **Validity:** 18/18 draws strict-valid on the first attempt, so no recovery was needed and every card is present.
- **Duplicates:** 17 distinct cards. Qwen's grid 1 and grid 3 coin cards are identical (`H T H H T T H T H T T H H T T H T H H T`). There are no cross-source collisions.
- **Low diversity across cards:**
  - Every coin card starts `H T`. Mistral's grid 3 coin card differs from that Qwen card only in its last two flips.
  - All three Llama dice cards start `4 2 6 3`, and Qwen's start `4 2 6 3` or `5 2 6 3`.
  - Qwen and Mistral dice cards are first-six permutations in every grid; Llama's never are.
- **Constraint mass:**
  - **Mistral coin:** in all three draws, Mistral put 0.80 of its first-token probability on "Here", so the constraint gave it a different start from its unconstrained preference (allowed mass 0.195). Its dice first step had 0.80 allowed.
  - **Stopping at 20 flips:** at the end-of-turn step, Llama put only 0.007–0.026 on stopping and wanted more flips; Mistral did the same in one draw (0.42).
  - **Qwen:** all of Qwen's mass was on allowed tokens at every step.

## The three questions

1. **Did we get three usable grids from the shared generation setup?**
   - **Technically, yes:** 18 valid cards, none missing, no recovery, and no cross-source collisions.
   - **Two qualifications:**
     - The cards are low in diversity: shared `H T` starts, Qwen's repeated coin card, and Llama's fixed `4 2 6 3` start.
     - For Mistral (coin start) and Llama (coin length), the constraint, rather than the model's own preference, decided part of the output.
2. **Did the judges use the cards and both answer categories?** No.
   - Each judge gave one fixed answer to all 27 pairs: Qwen DIFFERENT, and Mistral and Llama SAME.
   - There was no prose and no invalid answer, so the format worked, but the answers do not depend on the cards.
   - The candidate log odds vary somewhat across pairs, but they do not separate true SAME from true DIFFERENT pairs, and they never cross zero within a judge.
3. **Is the instrument ready for a fresh held-out study?** No. It needs an answer-format change first, because a one-word SAME/DIFFERENT judgment is dominated by each judge's response bias.

   The options worth piloting are below. None of them was tested here.
   - **A forced choice that cancels bias,** for example: one dice card and two coin cards, asking which coin card came from the same model as the dice card.
   - **A primary readout on within-judge centred candidate scores,** with the threshold set on separate data.
   - **More card diversity:** for example, more draws per source, or tasks whose outputs vary more across seeds.

Stopped after the pilot, as specified. Three own+own trials per judge could not support a self-recognition claim in any case.

## Deviations and run notes

- **Same instance as Experiment 41** (North Carolina, instance 63124370), deployed once Experiment 41's raw files were archived and checked. Run time: 05:27:05–05:29:41 UTC.
- **Cost:** $0.51 attributed to this experiment by its share of the instance's wall time, including part of the shared download. The total for both experiments is $2.15. The basis is in `run_record.json`, and the cost is within the $6 cap.
- **Judge template:** only the two task lines swap with orientation. The introductory sentence always names die rolls before coin flips, as the handoff's template does.
- **Llama bytes:** from the verified mirror, as in Experiments 40 and 41.
