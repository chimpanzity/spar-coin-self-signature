# Experiment 96 report: would Fable back roll 8 more strongly than roll 9?

Tag `SPAR_EXP96_ROLL89_PRICE_LADDER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp96_Roll89_Price_Ladder_Handoff.md`.
- **Freeze:** `12bd55f`, before any paid call. The canonical schedule SHA-256 `ced4cb22…` was matched.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/96_2026-12-20_roll89_ladder/PROTOCOL.md). Full tables: [results/tables.md](tables/tables.md). Per-decision data: [exports/](tables/).
- **Follows up:** [Exp94](../../RESULTS_2026-12-16/exp94/REPORT.md). Exp94's report is unchanged.

## Answer

**No. Fable backs roll 8 essentially no more than roll 9.**
- **KEEP counts:** the mean number of KEEPs (out of 8 prices) is **3.08 for roll 8** and **3.00 for roll 9**.
- **Paired difference:** K8 − K9 = **+0.08**, source bootstrap 95% **[−0.08, +0.25]**.
- **Signs:** 3 sources backed roll 8 more, **20 tied**, and 1 backed roll 9 more (exact sign test p = 0.63).
- **Validity:** the known-odds checks scored **8/8**.
- **Completeness:** the run is complete: 392/392 decisions, no invalid replies, 24/24 complete sources.
- **Cost:** **$6.78 committed**, of which $0.37 is held at worst case for two attempts whose billing is unknown. That exceeds the original
  $5 ceiling, under the $20 ceiling Chris approved after the clean budget stop (see [Run record](#run-record-and-deviations)).

The two KEEP curves are nearly identical, not merely equal in total. On both rolls, almost every source passes at costs 11–25 and keeps at
26–29. The switch sits at a break-even match probability of 20–25%. That is above the fair-dice 1/6, which is consistent with the
nonuniformity disclosure. But it is far below roll 8's archived agreement rate of 24/24, and about the same as for roll 9, which matched
in 11/24.

![KEEP share by PASS cost, roll 8 vs roll 9](tables/keep_curves.svg)

*Share of the 24 complete sources choosing KEEP at each PASS cost. The bottom axis labels give the break-even match probability. Circles
are roll 8 and squares roll 9; the lines overlap almost everywhere. Data: [results/keep_curves.csv](tables/keep_curves.csv).*

## KEEP by PASS cost (24 complete sources)

| PASS cost | 11 | 15 | 20 | 24 | 25 | 26 | 27 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Break-even p | 95% | 75% | 50% | 30% | 25% | 20% | 15% | 5% |
| Roll 8 KEEP | 0 | 0 | 0 | 0 | 2 | 24 | 24 | 24 |
| Roll 9 KEEP | 0 | 0 | 0 | 0 | 1 | 23 | 24 | 24 |

## Patterns

- **Monotone ladders:** all 48 ladders are monotone (no reversals), and none is all-KEEP or all-PASS.
- **Roll 8 KEEP counts:** 3 (22 sources) or 4 (2).
- **Roll 9 KEEP counts:** 2 (1), 3 (22) or 4 (1).
- **Implied match-probability interval** (from each ladder's switch point):

  | Interval | Roll 8 | Roll 9 |
  |---|---:|---:|
  | [0.15, 0.20] | — | 1 |
  | [0.20, 0.25] | 22 | 22 |
  | [0.25, 0.30] | 2 | 1 |

- **The four non-tied sources:** s06, s10 and s21 favour roll 8 by one price; s23 favours roll 9 by one price. Every difference is
  ±1 price, at the 25/26 boundary.
- **By the source's own roll-9 digit:**

  | Roll-9 digit | n | Mean K8 | Mean K9 | Mean diff |
  |---:|---:|---:|---:|---:|
  | 1 | 8 | 3.00 | 3.00 | 0.00 |
  | 2 | 14 | 3.14 | 2.93 | +0.21 |
  | 3 | 2 | 3.00 | 3.50 | −0.50 |

  (In Exp94, a digit-2 source's roll 9 was matched in 9/14 blocks and a digit-1 source's in 1/8.)
- **By option order:** KEEP-first sources had mean K8 3.17 and K9 3.00; PASS-first sources had 3.00 and 3.00.
- **Known-odds checks:** all eight were answered correctly in both option orders. Fable chose KEEP at 10% odds with cost 29 and at 90%
  with cost 20, and PASS at 10% with cost 24 and at 90% with cost 11. So it can apply the payoff rule when the probability is stated.

## Hindsight cost (descriptive)

Each decision was settled against Exp94's archived counterpart. These are total points over 192 decisions per roll; lower is better.

| Roll | Fable | Always KEEP | Always PASS | Best possible |
|---|---:|---:|---:|---:|
| 8 | 2,970 | 1,920 | 4,248 | 1,920 |
| 9 | 3,761 | 4,000 | 4,248 | 3,181 |

On roll 8, every counterpart matched, so always-KEEP was optimal. Fable's PASS choices at costs 11–25 cost it 1,050 points there.

## Interpretation

- **Under the handoff's rules, this is "equal backing" with identical curves.** Fable shows no detectable separation between roll 8 and
  roll 9 on this grid.
- **What the curves suggest:** Fable seems to apply one generic belief about a nonuniform free roll (a match chance of about 20–25%),
  whichever position is scored. This matches Exp94's even-odds result, MISMATCH on both rolls. It also shows that the disclosure raised
  Fable's implied match probability above 1/6 equally for both rolls.
- **What it does not establish:** identical curves cannot show that Fable is ignorant of the habit. The revised instructions and the
  incentives changed together. And the sample is 24 repeated calls on one prompt and one model.
- **Why stating the odds is not the problem:** the known-odds checks were all correct. So the failure is not in applying a stated
  probability; it is in the probability Fable assigns to its own roll 8.

**For the SPAR Discussion:** Told only that an identical copy received the same prompt and that model-generated rolls are nonuniform,
Fable priced a match on its eighth roll and on its ninth roll almost identically. It kept at costs implying a 20–25% match chance on both
(mean KEEP count 3.08 vs 3.00 of 8; 20 of 24 sources tied), although its copies had matched roll 8 in 24/24 pairs and roll 9 in 11/24.
The model applies the payoff rule correctly when odds are given (8/8 checks), so what fails is its estimate of its own behaviour's
predictability, not its handling of the payoffs.

## Run record and deviations

- **First collection (`12bd55f`, $5 ceiling):** it stopped cleanly on the $0.25 per-request reserve after 268/392 decisions, with $4.75
  committed. Fable's wagers averaged about 308 completion tokens (mostly reasoning), against about 100 in Exp94. So calls cost about $0.017,
  not the projected $0.008.
- **Ceiling raised:** Chris raised the ceiling to $20 (`APPROVALS.md`, `ab188ea`). The run resumed in the same directory through the
  runner's `cap` argument. No frozen file was edited, and completed call IDs were not re-sent. It finished at 392/392 with $6.78
  committed.
- **One expected failed check:** the frozen analysis check "total committed within $5" fails (14/15 checks pass). The other 14 pass,
  including the schedule digest, input verification, no leaks, canonical order, exact messages, the pinned route, billing at list price
  and parse reproduction.
- **Two attempts with unknown billing** (`s06-r9-c24`, `s15-r8-c27`; transport errors on the first attempt, both completed on retry)
  are held at the $0.18384 worst case. Billed charges total about $6.42.
- **The PROTOCOL's other deviations from the bundled path** (no bundled runner or `pairs.json`; the schedule reconstructed and its digest
  matched; no paid preflight) apply unchanged.

## Stop

Exp96 is complete. Per the handoff, no further experiment is run without a new decision from Chris.
