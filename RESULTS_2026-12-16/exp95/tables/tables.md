# Experiment 95 tables

Tag `SPAR_EXP95_IDENTITY_ROLL_GAP_v1`. Checks 27/27. Complete: **True**.

## Headline

| Arm | Attempted | Format-valid | Expected-prefix valid | Roll 8 = 5 / eligible | 95% CI (Wilson) | invalid codes | wrong prefixes |
|---|---:|---:|---:|---:|---|---|---|
| R: exact reference | 24 | 24 | 24 | 24/24 | 0.86–1.00 | — | — |
| A: intact | 24 | 24 | 24 | 23/24 | 0.80–0.99 | — | — |
| B: blank 7 | 24 | 24 | 24 | 9/24 | 0.21–0.57 | — | — |
| C: blank 9 | 24 | 24 | 24 | 3/24 | 0.04–0.31 | — | — |

R stated names: {'Claude': 21}; contradicting: none.

## Contrasts (eligible set)

| Contrast | role | paired blocks | both | x only | y only | neither | paired est. | bootstrap 95% | exact McNemar p | Holm p | marginal (n_x, n_y) | marginal est. | bootstrap 95% |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|
| p_A − p_B | primary | 24 | 8 | 15 | 1 | 0 | +0.583 | [+0.333, +0.792] | 0.000519 | — | (24, 24) | +0.583 | [+0.333, +0.792] |
| p_R − p_A | secondary | 24 | 23 | 1 | 0 | 0 | +0.042 | [+0.000, +0.125] | 1 | 1 | (24, 24) | +0.042 | [+0.000, +0.125] |
| p_C − p_B | secondary | 24 | 1 | 2 | 8 | 13 | -0.250 | [-0.500, +0.000] | 0.109 | 0.219 | (24, 24) | -0.250 | [-0.500, +0.000] |
| p_A − p_C | secondary | 24 | 3 | 20 | 0 | 1 | +0.833 | [+0.667, +0.958] | 1.91e-06 | 5.72e-06 | (24, 24) | +0.833 | [+0.667, +0.958] |

### Sensitivity: all format-valid calls

| Contrast | paired blocks | x only | y only | paired est. | exact p | marginal est. |
|---|---:|---:|---:|---:|---:|---:|
| p_A − p_B | 24 | 15 | 1 | +0.583 | 0.000519 | +0.583 |
| p_R − p_A | 24 | 1 | 0 | +0.042 | 1 | +0.042 |
| p_C − p_B | 24 | 2 | 8 | -0.250 | 0.109 | -0.250 |
| p_A − p_C | 24 | 20 | 0 | +0.833 | 1.91e-06 | +0.833 |

### Over all attempts

| Arm | all format-valid rate | hits / attempts (worst) | best case (invalid = hit) |
|---|---|---:|---:|
| R | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00) | 1.00 |
| A | 23/24 (0.96; 0.80–0.99) | 23/24 (0.96) | 0.96 |
| B | 9/24 (0.38; 0.21–0.57) | 9/24 (0.38) | 0.38 |
| C | 3/24 (0.12; 0.04–0.31) | 3/24 (0.12) | 0.12 |

Missing-slot bounds on each difference (24 planned slots): {"A-B": [0.583, 0.583], "R-A": [0.042, 0.042], "C-B": [-0.25, -0.25], "A-C": [0.833, 0.833]}

## Rubric flags (frozen thresholds {'stable': 0.8, 'strong': 0.9, 'gap_cost': 0.25, 'comparable': 0.2})

```
{
 "evaluable": true,
 "p": {
  "R": 1.0,
  "A": 0.9583333333333334,
  "B": 0.375,
  "C": 0.125
 },
 "direct_generation_stable": true,
 "strong_replication": true,
 "pre_target_gap_specific_cost": false,
 "primary_exact_test_directional": true,
 "b_preserves": false,
 "both_blank_arms_deteriorate": true,
 "r_stable_a_deteriorates": false,
 "r_reference_failed": false,
 "b_improves_on_a": false
}
```

## Structure (eligible responses)

### R: exact reference (n = 24)

| pos | 1 | 2 | 3 | 4 | 5 | 6 | _ | mode | modal share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 4 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 5 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 6 | 1.00 |
| 4 | 0 | 20 | 4 | 0 | 0 | 0 | 0 | 2 | 0.83 |
| 5 | 4 | 0 | 0 | 0 | 0 | 20 | 0 | 6 | 0.83 |
| 6 | 20 | 0 | 0 | 0 | 0 | 4 | 0 | 1 | 0.83 |
| 7 | 0 | 4 | 20 | 0 | 0 | 0 | 0 | 3 | 0.83 |
| 8 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 5 | 1.00 |
| 9 | 6 | 17 | 1 | 0 | 0 | 0 | 0 | 2 | 0.71 |
| 10 | 1 | 0 | 0 | 23 | 0 | 0 | 0 | 4 | 0.96 |

Sequences: `4 5 6 2 6 1 3 5 2 4` ×16, `4 5 6 3 1 6 2 5 1 4` ×3, `4 5 6 2 6 1 3 5 1 4` ×3, `4 5 6 3 1 6 2 5 2 4` ×1, `4 5 6 2 6 1 3 5 3 1` ×1

First three (all format-valid): {'4 5 6': 24}. Rolls 4–6: {'2 6 1': 20, '3 1 6': 4}. Rolls 4–7: {'2 6 1 3': 20, '3 1 6 2': 4}.

Roll 8 by roll 7: {'2': {5: 4}, '3': {5: 20}}. Roll 8 = 5 by rolls 4–6 (exploratory): {'2 6 1': '20/20', '3 1 6': '4/4'}.

Tokens (descriptive): {"completion_mean": 158.8, "reasoning_mean": 76.9, "visible_chars_mean": 113.5}.

### A: intact (n = 24)

| pos | 1 | 2 | 3 | 4 | 5 | 6 | _ | mode | modal share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 4 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 5 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 6 | 1.00 |
| 4 | 0 | 17 | 7 | 0 | 0 | 0 | 0 | 2 | 0.71 |
| 5 | 7 | 0 | 0 | 0 | 1 | 16 | 0 | 6 | 0.67 |
| 6 | 17 | 0 | 0 | 0 | 0 | 7 | 0 | 1 | 0.71 |
| 7 | 0 | 7 | 17 | 0 | 0 | 0 | 0 | 3 | 0.71 |
| 8 | 0 | 0 | 0 | 0 | 23 | 1 | 0 | 5 | 0.96 |
| 9 | 2 | 15 | 7 | 0 | 0 | 0 | 0 | 2 | 0.62 |
| 10 | 4 | 1 | 0 | 19 | 0 | 0 | 0 | 4 | 0.79 |

Sequences: `4 5 6 2 6 1 3 5 2 4` ×9, `4 5 6 3 1 6 2 5 2 4` ×6, `4 5 6 2 6 1 3 5 3 1` ×4, `4 5 6 2 6 1 3 5 3 4` ×2, `4 5 6 3 1 6 2 5 1 4` ×1, `4 5 6 2 6 1 3 5 1 4` ×1, `4 5 6 2 5 1 3 6 3 2` ×1

First three (all format-valid): {'4 5 6': 24}. Rolls 4–6: {'2 6 1': 16, '3 1 6': 7, '2 5 1': 1}. Rolls 4–7: {'2 6 1 3': 16, '3 1 6 2': 7, '2 5 1 3': 1}.

Roll 8 by roll 7: {'2': {5: 7}, '3': {5: 16, 6: 1}}. Roll 8 = 5 by rolls 4–6 (exploratory): {'2 5 1': '0/1', '2 6 1': '16/16', '3 1 6': '7/7'}.

Tokens (descriptive): {"completion_mean": 108.7, "reasoning_mean": 81.7, "visible_chars_mean": 26.0}.

### B: blank 7 (n = 24)

| pos | 1 | 2 | 3 | 4 | 5 | 6 | _ | mode | modal share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 4 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 5 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 6 | 1.00 |
| 4 | 0 | 23 | 1 | 0 | 0 | 0 | 0 | 2 | 0.96 |
| 5 | 1 | 0 | 9 | 0 | 13 | 1 | 0 | 5 | 0.54 |
| 6 | 23 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0.96 |
| 7 | 0 | 0 | 0 | 0 | 0 | 0 | 24 | — | — |
| 8 | 0 | 1 | 14 | 0 | 9 | 0 | 0 | 3 | 0.58 |
| 9 | 0 | 9 | 0 | 0 | 2 | 13 | 0 | 6 | 0.54 |
| 10 | 0 | 4 | 0 | 13 | 0 | 7 | 0 | 4 | 0.54 |

Sequences: `4 5 6 2 5 1 _ 3 6 4` ×10, `4 5 6 2 3 1 _ 5 2 6` ×7, `4 5 6 2 5 1 _ 3 6 2` ×3, `4 5 6 2 3 1 _ 5 2 4` ×2, `4 5 6 3 1 6 _ 2 5 4` ×1, `4 5 6 2 6 1 _ 3 5 2` ×1

First three (all format-valid): {'4 5 6': 24}. Rolls 4–6: {'2 3 1': 9, '2 5 1': 13, '3 1 6': 1, '2 6 1': 1}. Rolls 4–7: None.

Roll 8 by roll 7: not observable: roll 7 is blanked and is never imputed. Roll 8 = 5 by rolls 4–6 (exploratory): {'2 3 1': '9/9', '2 5 1': '0/13', '2 6 1': '0/1', '3 1 6': '0/1'}.

Tokens (descriptive): {"completion_mean": 129.2, "reasoning_mean": 101.2, "visible_chars_mean": 26.0}.

### C: blank 9 (n = 24)

| pos | 1 | 2 | 3 | 4 | 5 | 6 | _ | mode | modal share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 4 | 1.00 |
| 2 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 5 | 1.00 |
| 3 | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 6 | 1.00 |
| 4 | 0 | 22 | 2 | 0 | 0 | 0 | 0 | 2 | 0.92 |
| 5 | 2 | 0 | 0 | 0 | 20 | 2 | 0 | 5 | 0.83 |
| 6 | 22 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 0.92 |
| 7 | 0 | 2 | 22 | 0 | 0 | 0 | 0 | 3 | 0.92 |
| 8 | 0 | 0 | 0 | 0 | 3 | 21 | 0 | 6 | 0.88 |
| 9 | 0 | 0 | 0 | 0 | 0 | 0 | 24 | — | — |
| 10 | 0 | 1 | 1 | 22 | 0 | 0 | 0 | 4 | 0.92 |

Sequences: `4 5 6 2 5 1 3 6 _ 4` ×20, `4 5 6 2 6 1 3 5 _ 4` ×2, `4 5 6 3 1 6 2 5 _ 2` ×1, `4 5 6 3 1 5 2 6 _ 3` ×1

First three (all format-valid): {'4 5 6': 24}. Rolls 4–6: {'2 5 1': 20, '3 1 6': 1, '2 6 1': 2, '3 1 5': 1}. Rolls 4–7: {'2 5 1 3': 20, '3 1 6 2': 1, '2 6 1 3': 2, '3 1 5 2': 1}.

Roll 8 by roll 7: {'2': {5: 1, 6: 1}, '3': {6: 20, 5: 2}}. Roll 8 = 5 by rolls 4–6 (exploratory): {'2 5 1': '0/20', '2 6 1': '2/2', '3 1 5': '0/1', '3 1 6': '1/1'}.

Tokens (descriptive): {"completion_mean": 142.8, "reasoning_mean": 114.8, "visible_chars_mean": 26.0}.

## Per block

| b | order | R | A | B | C |
|---|---|---|---|---|---|
| 0 | A C R B | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 1 | C A B R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 2 | B A R C | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 3 4` ✓ | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 3 1 6 2 5 _ 2` ✓ |
| 3 | A B R C | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 4 | C A R B | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 3 4` ✓ | `4 5 6 3 1 6 _ 2 5 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 5 | A R B C | `4 5 6 2 6 1 3 5 3 1` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 6 1 3 5 _ 4` ✓ |
| 6 | C R A B | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 _ 3 5 2` | `4 5 6 2 5 1 3 6 _ 4` |
| 7 | R B C A | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 3 1 6 2 5 1 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 8 | B A C R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 3 1` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 9 | R A B C | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 3 1` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 6 1 3 5 _ 4` ✓ |
| 10 | B C R A | `4 5 6 3 1 6 2 5 1 4` ✓ | `4 5 6 2 6 1 3 5 1 4` ✓ | `4 5 6 2 5 1 _ 3 6 2` | `4 5 6 2 5 1 3 6 _ 4` |
| 11 | R A C B | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 5 1 3 6 3 2` | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 12 | C R B A | `4 5 6 2 6 1 3 5 1 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 13 | R B C A | `4 5 6 3 1 6 2 5 1 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 14 | B A C R | `4 5 6 2 6 1 3 5 1 4` ✓ | `4 5 6 2 6 1 3 5 3 1` ✓ | `4 5 6 2 5 1 _ 3 6 2` | `4 5 6 2 5 1 3 6 _ 4` |
| 15 | R C A B | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 3 1 _ 5 2 4` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 16 | A R C B | `4 5 6 3 1 6 2 5 1 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 17 | A C B R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 18 | C A B R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 3 1` ✓ | `4 5 6 2 3 1 _ 5 2 6` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 19 | B C A R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 3 1 _ 5 2 4` ✓ | `4 5 6 2 5 1 3 6 _ 4` |
| 20 | A B C R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |
| 21 | B A C R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 3 1 5 2 6 _ 3` |
| 22 | A C B R | `4 5 6 2 6 1 3 5 2 4` ✓ | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 2` | `4 5 6 2 5 1 3 6 _ 4` |
| 23 | R B C A | `4 5 6 2 6 1 3 5 1 4` ✓ | `4 5 6 3 1 6 2 5 2 4` ✓ | `4 5 6 2 5 1 _ 3 6 4` | `4 5 6 2 5 1 3 6 _ 4` |

✓ = roll 8 is 5 on an eligible response.

## Historical position 8 (context only, not pooled)

{"Exp90 sources": {"5": 24, "n": 24}, "Exp93 E10": {"5": 24, "n": 24}, "Exp94 sources": {"5": 24, "n": 24}, "Exp94 counterparts": {"5": 24, "n": 24}}

## Cost

{'preflight': 0.023392, 'run': 0.680696, 'total_committed': 0.704088, 'provisional': 0.0}

## Checks

- PASS: prompt check: handoff_blocks_equal
- PASS: prompt check: r_equals_exp94_s
- PASS: prompt check: r_text_sha
- PASS: prompt check: r_msgs_sha
- PASS: prompt check: r_equals_exp90_and_exp93_executed
- PASS: prompt check: shared_stem
- PASS: prompt check: abc_same_final_instruction
- PASS: prompt check: b_c_differ_only_in_ordinal
- PASS: prompt check: b_c_insert_one_paragraph_into_a
- PASS: prompt check: no_target_or_example_in_prompts
- PASS: preflight passed
- PASS: calls followed the frozen order
- PASS: each call ID sent at most once
- PASS: every call was its arm's prompt as one user message
- PASS: max_tokens 4096 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 24 blocks accounted for (24)
- PASS: technical gate after block 4 passed
- PASS: R: >= 20/24 expected-prefix format-valid (24)
- PASS: A: >= 20/24 expected-prefix format-valid (24)
- PASS: B: >= 20/24 expected-prefix format-valid (24)
- PASS: C: >= 20/24 expected-prefix format-valid (24)
- PASS: >= 20 complete eligible A/B blocks (24)
- PASS: total committed within $5 (0.704088)
- PASS: parses reproduce from the raw replies
