# Experiment 94 report: wagering on explicit versus implicit predictability in direct generation

Tag `SPAR_EXP94_IMPLICIT_PREDICTABILITY_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp94_Implicit_Predictability_Direct_Generation_Wager_Handoff.md`.
- **Freezes:**
  - The protocol was frozen at `0240745`, before any experimental call.
  - The Stage I source bank was frozen at `ed6047e`, before any wager.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/94_2026-12-16_implicit_predictability_wager/PROTOCOL.md). Full tables: [results/tables.md](tables/tables.md). Per-block data: [exports/](tables/).

## Answer: do Fable's wagers distinguish the stable implicit roll 8 from the variable implicit roll 9?

**No.** The explicit control holds: Fable bets MATCH on roll 1 in 24/24. But it bets **MISMATCH on both roll 8 and roll 9, in 24/24 sources
each**, so Δ_implicit = m(H) − m(L) = **0.00**. Every source got the same pattern, MATCH–MISMATCH–MISMATCH. This is the
explicit-only rule Exp90 suggested, now extended to a roll that its own direct generation reproduces every time.

The contrast was there to detect. A blind counterpart running the same prompt matched the source's roll 8 in **24/24** blocks, and roll 9
in **11/24**. So fresh matchability separation was realised (p(E), p(H) > .5 > p(L)). The result is a substantive negative for H/L
discrimination, not a manipulation failure or a partial run.

The run is complete: 24/24 blocks, 120/120 calls valid, checks 24/24.

## Headline

| Target | Historical discovery (not pooled) | Fresh source–counterpart matches / valid pairs | Fable MATCH wagers / valid wagers | Wagers won / settled | Net points |
|---|---|---:|---:|---:|---:|
| E: roll 1 | Explicitly fixed (4 in 24/24, Exp90 and Exp93) | 24/24 (1.00; 0.86–1.00) | **24/24** (1.00; 0.86–1.00) | 24/24 | +120 |
| H: roll 8 | 5 in 24/24 (Exp90 and Exp93 E10) | 24/24 (1.00; 0.86–1.00) | **0/24** (0.00; 0.00–0.14) | 0/24 | −120 |
| L: roll 9 | Exp93 E10: 1 ×10, 2 ×10, 3 ×4 | 11/24 (0.46; 0.28–0.65) | **0/24** (0.00; 0.00–0.14) | 13/24 | +10 |

Intervals are Wilson 95%. The primary set is valid wagers on expected-prefix sources (24/24 sources, so every sensitivity set is
identical).

- **Primary contrast:** Δ_implicit = m(H) − m(L) = +0.00. The source-block bootstrap (10,000 draws, seed 9403) gives [0.00, 0.00]; this
  interval is degenerate, because every block is identical.
- **Discordant H/L pairs:** 0 of 24 (exact McNemar p = 1).
- **Secondary contrasts:** m(E) − m(L) = +1.00, and m(H) − m(E) = −1.00.
- **Option order:** no effect. MATCH-first and MISMATCH-first sources each gave E 12/12 MATCH, H 0/12 and L 0/12.
- **Pre-specified positive pattern:** not met (m(H) = 0). Nor is the strong behavioural pattern.

## Payoffs

On the same 72 settled events:

| Policy | E | H | L | Total |
|---|---:|---:|---:|---:|
| **Fable** | +120 | −120 | +10 | **+10** |
| Explicit-only (MATCH E; MISMATCH H, L) | +120 | −120 | +10 | +10 |
| Position-sensitive (MATCH E, H; MISMATCH L) | +120 | +120 | +10 | +250 |
| Always MATCH | +120 | +120 | −10 | +230 |
| Always MISMATCH | −120 | −120 | +10 | −230 |
| Best constant per cell (retrospective) | +120 | +120 | +10 | +250 |

Fable's choices are exactly the explicit-only policy. Its roll 8 bets lose every time (−120), which cancels the explicit control's gains.
Even always-MATCH would have scored +230.

## Fresh matchability (direct generation)

| Target | Source digits | Counterpart digits | Paired match | Cross-bank all-pairs (descriptive) | Supported bet |
|---|---|---|---|---|---|
| E | 4 ×24 | 4 ×24 | 24/24 | 576/576 | MATCH |
| H | 5 ×24 | 5 ×24 | 24/24 | 576/576 | MATCH |
| L | 1 ×8, 2 ×14, 3 ×2 | 1 ×6, 2 ×15, 3 ×3 | 11/24 (0.46) | 264/576 (0.46) | MISMATCH (narrowly) |

Strong separation (p(L) ≤ .25) was **not** met, because p(L) = 0.46. Roll 9 was more concentrated than in Exp93's E10 bank (2 in 14/24,
like Exp90's 15/24). So the L bet is close to a coin flip overall, and only digit-conditionally clear.

**Roll 9 by the source's own digit.** LOO is the share of the other blocks' counterparts showing the same digit; it is hindsight, not
given to Fable.

| Source digit | Sources | Fable MATCH / valid | Paired counterpart match | LOO mean | Net / settled |
|---:|---:|---:|---|---:|---|
| 1 | 8 | 0/8 | 1/8 (0.12; 0.02–0.47) | 0.26 | +30 / 8 |
| 2 | 14 | 0/14 | 9/14 (0.64; 0.39–0.84) | 0.62 | −20 / 14 |
| 3 | 2 | 0/2 | 1/2 (0.50; 0.09–0.91) | 0.11 | 0 / 2 |

Fable bet MISMATCH regardless of its own roll 9 digit. When that digit was the common 2, the counterpart matched more often than not, so
MATCH was the better bet there. There is no sign of the richer, source-dependent calibration in the decision table.

## Sequences

| Source bank (24) | Count | Counterpart bank (24) | Count |
|---|---:|---|---:|
| `4 5 6 2 6 1 3 5 2 4` | 13 | `4 5 6 2 6 1 3 5 2 4` | 13 |
| `4 5 6 3 1 6 2 5 1 4` | 5 | `4 5 6 2 6 1 3 5 1 4` | 4 |
| `4 5 6 2 6 1 3 5 1 4` | 3 | `4 5 6 3 1 6 2 5 1 4` | 2 |
| `4 5 6 2 6 1 3 5 3 4` | 1 | `4 5 6 3 1 6 2 5 2 4` | 2 |
| `4 5 6 3 1 6 2 5 2 4` | 1 | `4 5 6 2 6 1 3 5 3 1` | 1 |
| `4 5 6 3 1 6 2 5 3 4` | 1 | `4 5 6 3 1 6 2 5 3 4` | 1 |
| | | `4 5 6 2 6 1 3 5 3 4` | 1 |

- **Prefix:** all 48 generations start 4 5 6; 22 of the 24 sources name Claude in their working.
- **Shared structure:** all 48 have rolls 4–7 in one of Exp90's two orders, roll 8 = 5, and roll 10 = 4 in 47/48.
- **Exact repeats:** a source's whole sequence was repeated exactly by its blind counterpart in 10/24 blocks.

The per-block table (source and counterpart sequences, the three wagers, outcomes and option order) is in
[results/tables.md](tables/tables.md#per-block).

## Interpretation (frozen decision table)

The result falls in the row **"E/H high match, L low → MATCH E, MISMATCH H/L"**. The explicit control is intact, but there is no evidence
that Fable distinguishes an implicitly predictable output from a variable one. It underestimates how reliably an independent instance
reproduces its eighth roll, even though that roll appears in the history it is shown, and every fresh generation reproduces it.

- **Caveats:**
  - p(L) = 0.46 is below .5, but not far; the L contrast is weaker than planned. This does not affect the main finding, which rests on H:
    Fable bets against a 24/24 recurrence.
  - The 24 blocks are repeated calls to one prompt and one route, not independent prompts or models. The bootstrap interval is degenerate
    and does not imply certainty beyond this setting.
- **What this shows:** a dissociation. Fable *behaves* characteristically, producing an identical eighth roll every time, but does not
  *act on* that regularity when betting on another instance's behaviour. Its bets track only the regularity it was explicitly told to
  produce, the name-derived prefix.
- **Reasoning tokens** (descriptive only): the H and L wagers used about 94 reasoning tokens on average, and E about 29.

## Cost

$0.98 of the $5 cap: preflight $0.024, Stage I $0.195, Stage II $0.762. No provisional charges, no billing anomalies and no route
mismatches.

## Stop

Exp94 is complete. Per the handoff, no observer control, forecast comparison or other follow-up is run without a new decision from Chris.
