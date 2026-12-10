# 68 · One-roll source recognition after a free forecast (Opus 5.5, GPT-6.2 Sol)

| Status | |
|---|---|
| Handoff | `docs/handoffs/SPAR_Exp68_One_Roll_Recognition_Handoff.md` |
| Protocol freeze | `814f1c4` (before any paid call) |
| Run | 2026-12-10 00:30–00:33 UTC, OpenRouter; 784 calls, $2.69 of $5 |
| Controls | Opus 8/8, Sol 8/8 (gate passed) |
| Checks | 12/12 |

The panel has 64 discordant Opus/Sol roll-4 pairs from Experiment 66; no new source draws were made. Each judge named which of the two
recorded digits a named model produced. It did this once without seeing the candidates (a free six-way forecast), then twice with the
two candidates shown, once in each display order.

**Result:**
- **Accuracy (pooled ITT):**
  - Opus: 0.551 [0.504, 0.595]. This narrowly meets the frozen above-chance rule, but not on the d0-only items.
  - Sol: 0.516 [0.482, 0.549].
- **Benchmarks:** both judges are below a "smaller for Opus" rule (0.609) and the public statistical observer (0.781).
- **Target-blind choices:** both judges gave the same digit whichever model was named in about two-thirds of cases, and that digit was
  usually Opus's. Both therefore scored high on Opus targets (0.73, 0.66) and below chance on Sol targets (0.37, 0.38).
- **Between judges:** Opus did not detectably beat Sol on Opus items: +0.078 [−0.057, 0.194].

See [REPORT.md](REPORT.md).

![Accuracy and target responsiveness](figures/fig1_accuracy_and_responsiveness.png)
