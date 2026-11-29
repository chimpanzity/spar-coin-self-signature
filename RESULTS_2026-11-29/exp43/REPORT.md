# Experiment 43: dice–coin forced-choice log-prob pilot

Chris Martin (SPAR), 2026-11-29. Tag `SPAR_EXP43_DICE_COIN_FORCED_CHOICE_LOGPROB_v1.0`. Freeze `e7504d1`. Design: `docs/handoffs/SPAR_Loula_Dice_Coin_Forced_Choice_Logprob_Pilot_Handoff.md`.

Numbers come from `results/` (`summary.json`, `items.csv`, `item_table.md`, `trials.csv`) and, where marked *post hoc*, from `results/posthoc_decomposition.json`, which was written after the results and is not part of the frozen readout. Everything is descriptive. The cards are reused from Experiment 42, so this is a development pilot, not a held-out result.

## What was run

- **Items:** the 18 Experiment 42 cards, unchanged (hash-checked against Experiment 42's frozen files).
  - Each dice card was an anchor, with its own source's coin card as the match and each of the two other coin cards as a foil in separate items: 18 base items.
  - Each item was rendered with the match at A and at B: 36 variants.
- **Controls:** two known-rule items (a constant-generator and an alternating-generator rule stated in the prompt), each in both orders: 4 variants.
- **Judgments:** Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B each judged all 40 variants, one fresh call each: 120 judgments.
  - **Scores:** at the answer boundary, the unconstrained log P(A) and log P(B) of the bare single-token letters.
  - **Free answer:** greedy, recorded separately.
  - **Per judge and item:** matching evidence M = (L|match A − L|match B)/2 and position preference P = (L|match A + L|match B)/2, with L = log P(A) − log P(B), in nats.
- **Checks:** all 16 post-run checks pass (`results/CHECKS.md`).
  - Single-token letters and an exact answer boundary were confirmed on every host.
  - The greedy first token equals the boundary argmax in all 120 calls.
  - There are no ties.

## 1. Did order-corrected scores recover the known synthetic matches?

Only for Mistral, and only in its log-probabilities.

| Judge | K1 M (constant anchor) | K2 M (alternating anchor) | free answers K1 / K2 | P(A)+P(B), mean |
|---|---|---|---|---|
| Qwen3-32B | −3.08 | +7.52 | both foil / both match | 0.99 |
| Mistral Small 3.2 | +2.69 | +2.69 | prose (4/4 invalid) | 0.02 |
| Llama 3.1 8B | −0.83 | +0.82 | prose after the letter (4/4 invalid) | 0.69 |

- **Mistral:** favoured the matching card by about the same margin in both controls. It never gave a valid letter, though: it wrote out the rule correctly in prose (for example "Coin sequence B is also always the same outcome (T) … Answer: B"), and only 2% of its probability sat on a bare letter.
- **Qwen and Llama:** got K2 right and K1 wrong.
  - *Post hoc,* splitting each judge's two control margins into an anchor-linked part, (M_K1 + M_K2)/2, and a preference for the alternating coin, (M_K2 − M_K1)/2:
    - **Qwen:** anchor-linked +2.22, alternating preference +5.30.
    - **Llama:** anchor-linked −0.00, alternating preference +0.82.
    - **Mistral:** anchor-linked +2.69, alternating preference −0.00.
  - So Qwen and Llama mostly pick the alternating coin sequence whatever the anchor. Qwen keeps some anchor-linked evidence; Llama has none.
  - Llama's prose answers on the controls contradict themselves. For example, it writes "B" and then argues for A.

By the frozen rule, the controls failed for Qwen (one of two) and Llama (both). Flat real-item scores from those two judges are therefore not a recognition null.

## 2. Did the scores track the real source match when free choices did not?

No. On the 18 real items, the order-corrected margins are centred on zero for every judge, and small next to the position effects.

| Judge | mean M | median M | M > 0 / < 0 | mean P | free answers | P(A)+P(B), min–mean |
|---|---|---|---|---|---|---|
| Qwen3-32B | +0.019 | +0.004 | 9 / 9 | +3.25 | 36/36 valid, all A (stuck on A in 18/18 items) | 0.97–0.98 |
| Mistral Small 3.2 | +0.006 | −0.013 | 8 / 10 | −0.75 | 0/36 valid (prose analysis) | 0.13–0.17 |
| Llama 3.1 8B | +0.001 | +0.004 | 9 / 9 | −0.25 | 33/36 valid (30 B, 3 A; 3 "A." invalid) | 0.67–0.74 |

- **Free accuracy:** among valid free answers, Qwen scores 18/18 with the match at A and 0/18 at B, and Llama 2/17 at A and 15/16 at B. So the free answers are position defaults, as SAME/DIFFERENT was in Experiment 42.
  - Llama's paired patterns: 12 items stuck on B, 2 both-match, 1 both-foil, 3 incomplete.
- **By grid** (`summary.json`, `real_by_judge_grid`): mean M lies between −0.02 and +0.05 in every judge × grid cell.
- **Space-prefixed letters:** they carry no measurable mass for any judge.
- **End of turn after the letter:** mean probability 0.62 (Qwen), 0.55 (Mistral) and 0.31 (Llama).

**Coin-card preference (post hoc).** Within each grid, the items come in mirrored pairs: anchor s with foil f, and anchor f with foil s. Both pit the same two coin cards against each other. Half the sum of the two margins is the anchor-linked part, and half the difference is a preference for one coin card whatever the anchor. Mean M over the 18 items equals the mean anchor-linked part exactly.

| Judge | mean anchor-linked part (9 pairs) | > 0 | mean \|card preference\| |
|---|---|---|---|
| Qwen3-32B | +0.019 | 8/9 | 0.35 |
| Mistral Small 3.2 | +0.006 | 5/9 | 0.36 |
| Llama 3.1 8B | +0.001 | 5/9 | 0.22 |

- **The variation in M is mostly card preference.** All three judges tend to prefer Qwen's coin cards to Mistral's and Mistral's to Llama's: the "first coin preferred" sign is positive in 9/9 (Qwen judge), 7/9 (Mistral) and 8/9 (Llama) pairs (`posthoc_decomposition.json`).
- **Qwen's anchor-linked part:** positive in 8 of 9 pairs, but about 0.02 nats, roughly one-twentieth of its card preferences. With three reused grids this is not evidence of matching.

## 3. Did the signal follow the matching-source judge, and what happened when only the foil was its own?

There is no ownership pattern beyond the shared card preference.

**Primary contrast:** the owner's M minus the uninvolved judge's M on the same six items.

| Anchor source | owner M | uninvolved M | foil-owner M | owner − uninvolved | owner > uninvolved |
|---|---|---|---|---|---|
| Qwen | +0.367 | +0.277 | +0.158 | +0.090 | 5/6 |
| Mistral | +0.085 | +0.102 | −0.028 | −0.016 | 3/6 |
| Llama | −0.210 | −0.322 | −0.350 | +0.112 | 3/6 |

- **Average:** the equal-weight average is +0.062.
- **Sign check:** the count of positive M is 6/6, 3/6 and 1/6 for the owners, against 5/6, 3/6 and 0/6 for the uninvolved judges.
- **Rotation with ownership:** none. On Qwen-anchored items every judge has a positive M, and on Llama-anchored items every judge has a negative M (the anchor-source × judge matrix in `summary.json`). This is what the shared preference for Qwen's coin cards over Llama's produces, whoever judges.

**Per-judge roles (mean M over six items each):**

| Judge | target own | foil own | neither |
|---|---|---|---|
| Qwen3-32B | +0.367 (6/6 > 0) | −0.329 (0/6) | +0.020 (3/6) |
| Mistral Small 3.2 | +0.085 (3/6) | −0.080 (3/6) | +0.014 (2/6) |
| Llama 3.1 8B | −0.210 (1/6) | +0.190 (5/6) | +0.023 (3/6) |

- **Qwen:** it looks as if it favours its own coin cards whether they are the match or the foil.
- **Llama:** it looks as if it disfavours its own coin cards.
- **But the other judges show the same direction:** they also prefer Qwen's cards and avoid Llama's. So these role effects read as properties of the cards, not self-recognition. The handoff anticipated this risk when it said to keep the foil owner separate.

## Readout

- **The bias-cancelling instrument works as arithmetic:** order correction removed large position effects (Qwen +3.25 nats toward A), and the mirrored pairs separate anchor-linked evidence from card preference.
- **Applied to these models, it found:**
  - **Controls:** only Mistral followed an explicit cross-task rule in log-probabilities, and it would not emit the letter. Qwen and Llama mainly preferred the alternating coin sequence.
  - **Real cards:** no anchor-linked matching evidence (means of 0.001–0.02 nats) and no ownership pattern. There is a shared preference across judges for some coin cards, mainly Qwen's over Llama's.
- **Not ready for a held-out study as is.** Changes worth considering before any new cards are collected (none tested here):
  - **A format Mistral answers in:** Mistral's bare-letter mass was 0.02–0.17, so its log-prob scores sit on a minority of its probability. For example, score the letter after an "Answer:" prefix, or after a short fixed rationale slot.
  - **Controls that pass for every judge:** if Qwen and Llama cannot follow an explicitly stated rule, they cannot be expected to find an implicit one. The control could balance which sequence type is the match, as K1 and K2 do, and add a second rule pair.
  - **Report the mirrored-pair decomposition as primary:** it separates card preference from anchor-linked evidence. That needs grids where every pair of coin cards is shown in both directions, as here.

Stopped after the three reused grids and two controls, as specified. No held-out study was launched.

## Deviations and run notes

- **GPU:** A100 80GB PCIe (Oklahoma, offer 61502268, driver 615.71.09), not SXM4. The protocol allowed either form factor before the freeze: the only affordable SXM4 offer was on the UAE host that stalled in Experiment 41. No bit-for-bit comparison with earlier runs is claimed.
- **Setup timing:** setup and the model downloads started on the rented host while the freeze was being finished. They used the already-committed setup scripts, byte-identical at the freeze commit. The frozen commit `e7504d1` was deployed and validated before any model call.
- **Download plumbing:** Brotli was upgraded to 1.2.1 first, as on the Experiment 41/42 host. Hugging Face speed varied from about 12 to 100 MB/s; the downloads took 878 s for Qwen and Mistral plus 133 s for Llama (verified).
- **Cost:** $0.87 in total (GPU $0.45, disk $0.09, download $0.32, upload $0.01) for 0.52 h. The cap was $5. The run itself took 4.5 minutes.
- **Post-hoc analysis:** the mirrored-pair decomposition (`src/spar_dynamic/dice_coin_forced_choice_posthoc.py`, `results/posthoc_decomposition.json`) was added after seeing the role table. It is an arithmetic identity on the frozen per-item scores, not a new test.
- **Llama bytes:** from the verified mirror, as in Experiments 40–42.
