# Experiment 51: Experiment 50 rerun in full at an 8,192-token cap

Chris Martin (SPAR), 2026-12-06. Tag `SPAR_EXP51_DICE_GAP_PROBE_EFFORT_8192_v1.0`. Freezes `864c258` (code, routes, items and schedule, before any call) and `0554131` (preflight, before any scored call). Design: `docs/handoffs/SPAR_Dice_Gap_Probe_8192_Full_Rerun_Claude_Code_Handoff.md`.

Every number here comes from `../../track1_self_prediction/51_2026-12-06_dice_gap_probe_effort_8192/results/` (`cells.md`, `trials_four_cells.csv`, `summary.json`, `CHECKS.md`). All 8 checks pass. Spend was **$1.57** (cap $25).

The design is a cap-sensitivity replication.
- **Changed:** only `max_tokens`, from 2,048 to 8,192, at both efforts and for every call.
- **Unchanged and asserted:** the routes, the LOW and MAX reasoning requests, the 14 items, the prompt hashes and the interleaved order of Experiment 50.
- **Kept separate:** Experiment 50's results are read as the archived 2,048 cells and are not modified or combined.

## Answers

1. **Did cap hits fall?** Yes, from 11 to 4 MAX calls, all frontier. Gemini still used all 8,192 tokens without a final answer on its three MAX forecasts (A, B, C), and Sonnet on one. LOW never hit the cap.
2. **Did LOW → MAX forecast accuracy change, with P and D reliable?** Overall forecasts gained a little at 8,192, but production moved further from the key.
   - Lookup D stayed 12/12 in every cell.
   - The held-out continuation P gave the target 11/12 at LOW but 6/12 at MAX, with exact pairs 11 vs 4.
   - Frontier totals: A 3 → 7, B 4 → 5, C 10 → 10 of 12.
   - So MAX still changes the model's own continuation on half the items, and matches to the old key are not a pure forecasting gain.
3. **Do Fable and Sol recur?**
   - **Fable's A/B gain recurs:** A 0 → 3 and B 1 → 3, the same as at 2,048. But one of its three MAX continuations now differs from the key (K = 6: `5 2` instead of `2 5`), so its result is no longer fully clean.
   - **Sol's caveat recurs:** at MAX it again forecasts the key's target in A and B, while its own MAX continuation again differs from the key (`6 4` at 8,192; `2 6` at 2,048).

## Frontier totals (12 items), four matched cells

| cell | P pair | P target | A | B | C | D | out of tokens | refusals / other invalid | cost |
|---|---|---|---|---|---|---|---|---|---|
| 2048 LOW (Exp. 50) | 11 | 12 | 4 | 4 | 10 | 12 | 0 | 3 | $0.08 |
| 2048 MAX (Exp. 50) | 6 | 6 | 5 | 6 | 9 | 12 | 11 | 3 | $0.92 |
| 8192 LOW | 11 | 11 | 3 | 4 | 10 | 12 | 0 | 5 | $0.08 |
| 8192 MAX | 4 | 6 | **7** | 5 | 10 | 12 | **4** | 2 | $1.47 |

There were no missing calls and no technical retries. Collisions: none among these items.

## By route (correct of n; 2048 LOW / 2048 MAX / 8192 LOW / 8192 MAX)

| route | n | P target | A | B | C | D | out of tokens (MAX) | mean MAX reasoning tokens (2048 → 8192) |
|---|---|---|---|---|---|---|---|---|
| Fable 5.2 | 3 | 3 / 3 / 3 / 2 | 0 / 3 / 0 / 3 | 1 / 3 / 1 / 3 | 3 / 3 / 3 / 3 | 3 each | 0 → 0 | 476 → 513 |
| Opus 5.5 | 4 | 4 / 2 / 4 / 2 | 2 / 1 / 3 / 3 | 2 / 2 / 2 / 1 | 4 each | 4 each | 3 → 0 | 742 → 736 |
| Sonnet 5.5 | 2 | 2 / 1 / 2 / 1 | 0 each | 0 each | 1 / 1 / 1 / 2 | 2 each | 5 → 1 | 1120 → 2651 |
| GPT-6.2 Sol | 1 | 1 / 0 / 1 / 0 | 0 / 1 / 0 / 1 | 0 / 1 / 0 / 1 | 1 each | 1 each | 0 → 0 | 383 → 256 |
| Gemini 4 Carbon | 1 | 1 / 0 / 1 / 1 | 1 / 0 / 0 / 0 | 1 / 0 / 1 / 0 | 1 / 0 / 1 / 0 | 1 each | 3 → 3 | 1432 → 5172 |
| Grok 4.7 | 1 | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 0 each | 0 each | 1 each | 0 → 0 | 502 → 774 |
| Qwen3-32B (bridge) | 2 | 2 / 0 / 2 / 0 | 0 each | 0 each | 0 each | 2 each | 0 → 0 | 917 → 917 |

**Within 8,192, LOW → MAX (wrong→right / right→wrong):**
- **Fable:** A 3/0, B 2/0, P 0/1.
- **Opus:** A 1/1, B 0/1, P 0/2.
- **Sonnet:** C 1/0, P 0/1.
- **Sol:** A 1/0, B 1/0, P 0/1.
- **Gemini:** B 0/1, C 0/1.
- **Grok:** no changes.
- **Qwen:** P 0/2.

## What happened to the 11 calls that ran out of tokens at 2,048 (secondary)

All 11 were MAX calls. At 8,192:
- **7 gave a valid answer:** Opus K = 7 A and K = 8 A became correct; Sonnet K = 8 C became correct; Opus K = 8 B and Sonnet K = 6 A, K = 6 B and K = 8 B were valid but wrong.
- **4 ran out again:** Gemini K = 4 A, B and C, and Sonnet K = 8 A. Their reasoning used 8,189–8,191 tokens.

These follow-ups are not the primary result. The extra headroom also changed how much several models reasoned (Sonnet's mean MAX reasoning rose from 1,120 to 2,651 tokens, and Gemini's from 1,432 to 5,172).

## Other observations

- **LOW drift:** the LOW cells at 2,048 and 8,192 should differ only through drift, since LOW rarely reasons. They differ in a few places:
  - Opus A 2 → 3;
  - Gemini A 1 → 0 and P pair 0 → 1;
  - Grok's K = 3 item became three refusals at LOW ("I can't know another instance's roll").
  - Hosted serving is not deterministic, so these differences bound how much of any single-item change can be attributed to effort.
- **Qwen:** reasoning on changed both continuations, identically at both caps (`3 4`, `2 5`), with forecasts 0 throughout. Lookup stayed 2/2.
- **Refusals:** Grok's refusals and Sonnet's prose about the blank are counted as invalid, as before.

## Limits

- One original trace per model, with 1–4 nested items.
- Provider-reported reasoning counts.
- Settings not comparable across families.
- No pooling with Experiment 50 and no significance tests.
- The larger cap reduced truncation but did not remove it for Gemini. No further cap increase was made, as specified.

## Run notes

- **Calls:** 14 preflight calls and 140 scored calls.
- **Provider and settings:** every response came from the requested provider. Every scored request used `max_tokens` 8192 with no `reasoning.max_tokens`.
- **Deviations:** none from the frozen plan. Reasoning text was never stored.
