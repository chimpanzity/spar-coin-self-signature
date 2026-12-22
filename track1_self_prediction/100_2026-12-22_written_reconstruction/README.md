# 100 · Can Fable reconstruct its eighth-roll habit in writing? (OpenRouter, Fable only; cancelled at 45/96)

| Status | Freeze | Cost |
|---|---|---:|
| **Cancelled at Chris's request after 45 of 96 calls** (8 of 22 maximum-effort calls truncated at 8,192 tokens); rerun as [Exp101](../101_2026-12-22_written_reconstruction_16k/). Partial results published. Checks 13/14 (the failure is the incomplete schedule) | `e87fcef` (tag `SPAR_EXP100_WRITTEN_RECONSTRUCTION_v1`) | $5.09 of $24 |

**Question.** Under the original prompt Fable put 5 in position 8 in 24/24 generations. With no example, does maximum reasoning raise the
share of written reconstructions with 5 in position 8? How much does seeing one real reply help?

**Design.** 96 single-message calls asking Fable to write ten lines a same-checkpoint copy would produce: previous response withheld
(blind) or one Eval 94 reply shown (visible), × minimal or maximum reasoning effort, 24 each.

**Partial result (descriptive).** Mean share of eighth digits equal to 5: blind minimal 0.167 (12 valid), blind max 0.300 (9 of 13), visible
minimal 0.245 (11), visible max 0.580 (5 of 9). Blind max − minimal = +0.133 [+0.047, +0.219]; bounds with invalid lists at 0 or 10 hits
[−0.471, +0.654]. No list reached 10/10. [Report](REPORT.md).
