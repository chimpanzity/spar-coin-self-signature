# 62 · Opus roll-gap KEEP/PASS price sweep, rerun (v1.1)

| Status | |
|---|---|
| Freeze | `1c77e67` (amends Experiment 61 at `54665ee`: lookup controls only) |
| Run | 2026-12-09, 5,420 calls, $17.39 of $25 |
| Controls | odds 24/24; lookups 6/6 and 6/6 under the amended last-line rule (0/12 in strict bare-digit format) |
| Checks | 18/18 |

Opus predicted roll 3 (next) and roll 4 (one-roll gap, roll 3 hidden) from the same 288 fresh sources; each valid digit was forked over 8 PASS prices.

- **Accuracy:** 57.4% → 12.6% (paired −44.8 points [−58.7, −30.3], n = 277).
- **Backing:** 3.35 → 2.36 of 8 (−0.99 [−1.16, −0.81]); a general drop, about one price step.
- **Primary (roll-4 same-digit AUC):** 0.580 [0.483, 0.684], **not positive**; 37 hits / 250 misses, 61% of pairs tied.
- **Intervening-roll matches:** 144/250 errors (57.6%), at the 57.0% coincidence baseline; backed like correct guesses (2.38 vs 2.24).
- **Replication (roll 3):** overall AUC 0.700 [0.611, 0.784]; same-digit 0.625 [0.517, 0.717].

![KEEP rate by price](figures/keep_rate_by_price.png)

See [REPORT.md](REPORT.md).
