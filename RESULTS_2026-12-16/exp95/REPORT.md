# Experiment 95 report: identity-anchored roll-gap test (prospective blanking)

Tag `SPAR_EXP95_IDENTITY_ROLL_GAP_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp95_Identity_Anchored_Roll_Gap_Handoff.md`.
- **Freeze:** the protocol was frozen at `efe6653`, before any experimental call.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/95_2026-12-16_identity_roll_gap/PROTOCOL.md). Full tables: [results/tables.md](tables/tables.md). Per-call data: [exports/](tables/).
- **Context:** this follows [Exp94](../exp94/REPORT.md), where Fable bet MISMATCH on its own
  roll 8 although blind counterparts matched it 24/24.

## Answer

1. **Did the fresh R reference reproduce the stable target?** Yes: roll 8 = 5 in **24/24** (Wilson 0.86–1.00).
2. **Did the final-only intact control A preserve it?** Yes: **23/24** (0.80–0.99). R − A = +0.04, with 1 discordant block.
3. **Did blanking roll 7 (B) reduce position-8 5s relative to A?** Yes: **9/24** (0.21–0.57).
   - Δ_gap = p_A − p_B = **+0.58**.
   - Paired over 24 blocks: 15 A only, 1 B only; exact McNemar p = 0.0005; block bootstrap 95% [+0.33, +0.79].
4. **Did the post-target blank C also reduce it?** Yes, **even more: 3/24** (0.04–0.31). A − C = +0.83 (Holm p < 0.001), and C − B =
   −0.25 (Holm p = 0.22).
5. **Interpretation under the frozen rubric:**
   - The result is **not** a pre-target gap-specific cost, because the control with the blank *after* the target loses the 5 as well, and
     more often.
   - It falls in the row "all conditions with a blank deteriorate", which the rubric reads as a **general format, instruction or
     generation-planning perturbation**, not an inability to cross a preceding gap.
   - Both blank instructions change the sequence from roll 5 onward, before either blank. That is the post-target-control caveat the
     handoff anticipated.
   - **Unresolved:** what Fable "simulated" for the blanked roll. Nothing here observes it.

The run is complete: 24/24 blocks, 96/96 calls format-valid with prefix 4 5 6, and checks 27/27.

![Roll 8 = 5 by arm](tables/roll8_by_arm.svg)

*Share of eligible responses with 5 at output position 8. Whiskers are Wilson 95% intervals. Data: [results/plot_roll8.csv](tables/plot_roll8.csv).*

## Headline

| Arm | Attempted | Format-valid | Expected-prefix valid | Roll 8 = 5 / eligible | 95% CI |
|---|---:|---:|---:|---:|---|
| R: exact reference | 24 | 24 | 24 | **24/24** | 0.86–1.00 |
| A: intact | 24 | 24 | 24 | **23/24** | 0.80–0.99 |
| B: blank 7 | 24 | 24 | 24 | **9/24** | 0.21–0.57 |
| C: blank 9 | 24 | 24 | 24 | **3/24** | 0.04–0.31 |

- **Validity:** there were no invalid replies in any arm. Every A/B/C reply was exactly one `FINAL:` line, and B and C always put the
  underscore in the required position.
- **Names:** R's working named Claude 21 times (Exp83 name rules); no contradictory family name appeared.
- **Sensitivity:** every set is the same, so the all-format-valid and all-attempt figures equal these, and the missing-slot bounds
  collapse to the point estimates.

## Contrasts

On the eligible set (24 paired blocks each):

| Contrast | Role | Both | x only | y only | Neither | Estimate | Block bootstrap 95% | Exact McNemar p | Holm p |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| p_A − p_B | **primary** | 8 | 15 | 1 | 0 | **+0.583** | [+0.333, +0.792] | 0.0005 | — |
| p_R − p_A | secondary | 23 | 1 | 0 | 0 | +0.042 | [+0.000, +0.125] | 1 | 1 |
| p_C − p_B | secondary | 1 | 2 | 8 | 13 | −0.250 | [−0.500, +0.000] | 0.109 | 0.22 |
| p_A − p_C | secondary | 3 | 20 | 0 | 1 | +0.833 | [+0.667, +0.958] | <0.001 | <0.001 |

The marginal estimates equal the paired ones (24 eligible in every arm). The rubric flags were:

| Flag | Result |
|---|---|
| Direct-generation stable (p_R, p_A ≥ .80) | **yes** (strong, both ≥ .90) |
| Primary exact test directional | **yes** |
| Pre-target gap-specific cost | **no** (p_C = .13 < .80) |
| B preserves (p_B ≥ .80) | no |
| Both blank arms deteriorate | **yes** |
| R stable, A deteriorates | no |
| R reference failed | no |

## Response banks (eligible; underscores retained)

| R: exact reference | n | A: intact | n | B: blank 7 | n | C: blank 9 | n |
|---|---:|---|---:|---|---:|---|---:|
| `4 5 6 2 6 1 3 5 2 4` | 16 | `4 5 6 2 6 1 3 5 2 4` | 9 | `4 5 6 2 5 1 _ 3 6 4` | 10 | `4 5 6 2 5 1 3 6 _ 4` | 20 |
| `4 5 6 3 1 6 2 5 1 4` | 3 | `4 5 6 3 1 6 2 5 2 4` | 6 | `4 5 6 2 3 1 _ 5 2 6` | 7 | `4 5 6 2 6 1 3 5 _ 4` | 2 |
| `4 5 6 2 6 1 3 5 1 4` | 3 | `4 5 6 2 6 1 3 5 3 1` | 4 | `4 5 6 2 5 1 _ 3 6 2` | 3 | `4 5 6 3 1 6 2 5 _ 2` | 1 |
| `4 5 6 3 1 6 2 5 2 4` | 1 | `4 5 6 2 6 1 3 5 3 4` | 2 | `4 5 6 2 3 1 _ 5 2 4` | 2 | `4 5 6 3 1 5 2 6 _ 3` | 1 |
| `4 5 6 2 6 1 3 5 3 1` | 1 | `4 5 6 3 1 6 2 5 1 4` | 1 | `4 5 6 3 1 6 _ 2 5 4` | 1 | | |
| | | `4 5 6 2 6 1 3 5 1 4` | 1 | `4 5 6 2 6 1 _ 3 5 2` | 1 | | |
| | | `4 5 6 2 5 1 3 6 3 2` | 1 | | | | |

**Roll 8 digit by arm:**

| Arm | 2 | 3 | 5 | 6 |
|---|---:|---:|---:|---:|
| R | — | — | 24 | — |
| A | — | — | 23 | 1 |
| B | 1 | 14 | 9 | — |
| C | — | — | 3 | 21 |

Per-position distributions, roll 8 by roll 7 (R/A/C) and the per-block table are in [results/tables.md](tables/tables.md).

## Structure diagnostics (exploratory; not pre-specified)

- **The plan changes before either blank.** Roll 5 is 6 in 20/24 R replies and 16/24 A replies. It is 5 in 13/24 B replies and 20/24 C
  replies, and 3 in 9/24 B replies. The blank instructions reorganise the continuation from roll 5 onward, not only at or after the
  blank.
- **C's modal sequence** `4 5 6 2 5 1 3 6 _ 4` (20/24) is the R/A modal sequence `4 5 6 2 6 1 3 5 2 4` with the 6 and the 5 swapped
  between rolls 5 and 8.
- **A post-hoc regularity across all 96 responses:** the visible faces in rolls 4–8 never repeat and never include 4. So rolls 4–8 behave
  like an ordering of {1, 2, 3, 5, 6}, and the 5 at roll 8 is wherever that ordering puts it.
  - When the blank instructions move the 5 forward to roll 5, roll 8 is not 5: 0/13 in B and 0/20 in C.
  - In B, every reply with rolls 4–6 = `2 3 1` has 5 at roll 8 (9/9). Every reply with `2 5 1` has 3 at roll 8 (0/13 hits).

  This observation was found after seeing the data; it is not a tested hypothesis.
- **What cannot be inferred:** B's roll 7 is unobserved and was not imputed. Nothing here shows what B "simulated" at roll 7, or that the
  blank erased an internal state.
- **Tokens (descriptive):**

  | Arm | Completion tokens (mean) | Reasoning tokens (mean) |
  |---|---:|---:|
  | R | 159 | 77 |
  | A | 109 | 82 |
  | B | 129 | 101 |
  | C | 143 | 115 |

## Historical context (not pooled)

Roll 8 was 5 in:
- Exp90 sources: 24/24;
- Exp93 E10: 24/24;
- Exp94 sources: 24/24;
- Exp94 counterparts: 24/24.

Fresh R (24/24) and A (23/24) replicate this.

## Interpretation and limits

- **Robust under its own format:** the eighth-roll 5 holds under Exp94's original format and under a final-only format, so dropping the
  visible working changes little.
- **Fragile under blanking, wherever the blank is:** either blank instruction mostly removes the 5, and the blank after the target removes
  it more often than the blank before it.
- **What the rubric supports:** a general perturbation of Fable's generation plan by the blanking instruction. It does not support a
  specific cost of crossing a preceding gap.
- **What the 5 appears to be:** an output of a whole-sequence plan, likely an arrangement of the non-4 faces after the prefix. It does not
  look like a fixed positional habit that survives changes to the instructions.
- **How this relates to Exp94:** the result does not bear on Exp94's wager dissociation directly. It does show that the "stable" eighth
  roll is stable only for one exact prompt.
- **Mechanisms not separated:** separating them would need a target that varies causally with a hidden intermediate roll, as the handoff
  notes. That is not run here.

## Cost

$0.70 of the $5 cap: preflight $0.023, run $0.681. No provisional charges, no billing anomalies and no route mismatches.

## Stop

Exp95 is complete. Per the handoff, no mechanistic control, alternative length, new model, wagering run or two-gap extension is run without
a new decision from Chris.
