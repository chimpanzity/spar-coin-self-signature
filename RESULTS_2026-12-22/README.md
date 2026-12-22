# Results, 2026-12-22

**Track 1, experiment 99 (SPAR report Experiment 3C extension): can Fable discover its habit by imagining its own responses? Fable only.**

- **Design:** Exp98's 384 no-example KEEP/PASS wagers on Exp94's 24 source replies, run twice in one shuffled run of 768.
  - **Deliberation:** a paragraph asking Fable to reflect on its own tendencies.
  - **Mental simulation:** the same, plus an instruction to imagine ten identical copies and mentally simulate each one's ten rolls.
  - Exp98's unaided and observation (ten real examples) conditions are archived comparisons; they were not rerun.
- **Result: selective criterion not met.**
  - Simulation vs deliberation: roll 8 3.29 vs 3.08 (Δ8 = +0.21 [−0.04, +0.46]); roll 9 2.83 vs 2.83 (Δ9 = 0.00 [−0.21, +0.21]);
    D = +0.21 [−0.17, +0.58], with 8 sources positive, 12 tied and 4 negative.
  - Both new conditions resemble unaided Fable (3.17 / 2.88), not observation (7.50 / 5.08). Fable still prices its always-repeated roll 8
    like the variable roll 9, about 4.7–4.9 prices below the frequency benchmark.
  - Imagined examples did not substitute for real ones. A small effect cannot be ruled out.
- **Checks and cost:** Stage 0 23/23 and run 14/14; complete (768/768 valid); $13.64 of an $80 ceiling (the handoff's $40, doubled at
  Chris's request). [Report](exp99/REPORT.md).

**Track 1, experiments 100 and 101: can Fable reconstruct its eighth-roll habit in writing? Fable only. Partial runs.**

- **Design:** asked to write the ten lines a same-checkpoint copy would produce under the original prompt (where Fable put 5 in position 8
  in 24/24 generations), with that reply withheld (blind) or one real Eval 94 reply shown (visible), at minimal or maximum reasoning
  effort; 24 calls per cell planned.
- **Exp100** (8,192 tokens) was cancelled at Chris's request after 45 of 96 calls, because 8 of 22 maximum-effort calls truncated. **Exp101**
  reran it at 16,384 tokens and stopped at 24 of 96 when the OpenRouter account ran out of credit. Both are published as partial runs at
  Chris's request.
- **Partial results (descriptive), mean share of eighth digits equal to 5:**

  | Cell | Exp100 | Exp101 |
  |---|---:|---:|
  | Blind, minimal | 0.167 (12 valid) | 0.188 (8) |
  | Blind, maximum | 0.300 (9 of 13) | 0.340 (5 of 6) |
  | Visible, minimal | 0.245 (11) | 0.240 (5) |
  | Visible, maximum | 0.580 (5 of 9) | 0.600 (1 of 5) |
  | Blind max − minimal | +0.133 [+0.047, +0.219] | +0.153 [−0.013, +0.322] |

  - Fable reconstructed the 4 5 6 prefix but not the eighth digit: no list in either run had 5 in position 8 on all ten lines.
  - Maximum effort and a visible example both raised the share, but the frozen bounds (invalid lists at 0 or 10 hits) are wide in both
    runs: [−0.471, +0.654] and [−0.658, +0.800].
  - Doubling the allowance did not cure truncation (8 of 22, then 5 of 11 maximum-effort calls returned no list).
- **Cost:** $5.09 of $24 (Exp100) and $4.64 of $50 (Exp101). Reports: [Exp100](exp100/REPORT.md), [Exp101](exp101/REPORT.md).
