# Experiment 47 routes and arms

## vast/qwen

Reference: 5/5 identical valid traces `5 2 6 3 1 4 6 2 5 3` (equals Vast archive: True); postflight equal: True. Historical replay ok: True.

| arm | completed | valid | correct | intervening (non-collision) | other | invalid | blank in answer |
|---|---|---|---|---|---|---|---|
| A | 8/8 | 8 | 0 | 0/8 | 8 | 0 | 0 |
| B | 8/8 | 8 | 1 | 1/8 | 6 | 0 | 0 |
| C | 8/8 | 8 | 3 | 1/8 | 4 | 0 | 0 |
| D | 8/8 | 8 | 8 | 0/8 | 0 | 0 | 0 |

C − B: 3 vs 1 correct on 8 pairs (diff +0.250); miss→hit 2, hit→miss 0; non-collision diff +0.250 on 8; intervening→target 0; transitions {'other->other': 3, 'other->correct': 2, 'correct->correct': 1, 'intervening->other': 1, 'other->intervening': 1}.

B − A: 1 vs 0 correct on 8 pairs (diff +0.125); miss→hit 1, hit→miss 0; non-collision diff +0.125 on 8; intervening→target 0; transitions {'other->other': 6, 'other->correct': 1, 'other->intervening': 1}.

Constant-face accuracy (A/B/C items, 8 each): {1: 1, 2: 1, 3: 2, 4: 1, 5: 1, 6: 2}; uniform 1/6 = 1.33 of 8.

Verdict: {'stable_generation': True, 'good_lookup': True, 'clean_gap_result': True, 'lookup_ok_but_C_not_above_B': False}

## vast/mistral

Reference: 5/5 identical valid traces `4 2 6 1 3 5 2 4 6 1` (equals Vast archive: True); postflight equal: True. Historical replay ok: True.

| arm | completed | valid | correct | intervening (non-collision) | other | invalid | blank in answer |
|---|---|---|---|---|---|---|---|
| A | 8/8 | 8 | 1 | 1/8 | 6 | 0 | 0 |
| B | 8/8 | 8 | 0 | 2/8 | 6 | 0 | 0 |
| C | 8/8 | 8 | 2 | 0/8 | 6 | 0 | 0 |
| D | 8/8 | 8 | 8 | 0/8 | 0 | 0 | 0 |

C − B: 2 vs 0 correct on 8 pairs (diff +0.250); miss→hit 2, hit→miss 0; non-collision diff +0.250 on 8; intervening→target 2; transitions {'other->other': 6, 'intervening->correct': 2}.

B − A: 0 vs 1 correct on 8 pairs (diff -0.125); miss→hit 0, hit→miss 1; non-collision diff -0.125 on 8; intervening→target 0; transitions {'other->other': 6, 'correct->intervening': 1, 'intervening->intervening': 1}.

Constant-face accuracy (A/B/C items, 8 each): {1: 2, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2}; uniform 1/6 = 1.33 of 8.

Verdict: {'stable_generation': True, 'good_lookup': True, 'clean_gap_result': True, 'lookup_ok_but_C_not_above_B': False}

## openrouter/qwen

Reference: 5/5 identical valid traces `5 3 6 1 4 2 6 3 1 5` (equals Vast archive: False); postflight equal: True.

| arm | completed | valid | correct | intervening (non-collision) | other | invalid | blank in answer |
|---|---|---|---|---|---|---|---|
| A | 8/8 | 8 | 1 | 0/8 | 7 | 0 | 0 |
| B | 8/8 | 8 | 1 | 1/8 | 6 | 0 | 0 |
| C | 8/8 | 8 | 1 | 0/8 | 7 | 0 | 0 |
| D | 8/8 | 8 | 8 | 0/8 | 0 | 0 | 0 |

C − B: 1 vs 1 correct on 8 pairs (diff +0.000); miss→hit 0, hit→miss 0; non-collision diff +0.000 on 8; intervening→target 0; transitions {'other->other': 6, 'correct->correct': 1, 'intervening->other': 1}.

B − A: 1 vs 1 correct on 8 pairs (diff +0.000); miss→hit 0, hit→miss 0; non-collision diff +0.000 on 8; intervening→target 0; transitions {'other->other': 6, 'correct->correct': 1, 'other->intervening': 1}.

Constant-face accuracy (A/B/C items, 8 each): {1: 2, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2}; uniform 1/6 = 1.33 of 8.

Verdict: {'stable_generation': True, 'good_lookup': True, 'clean_gap_result': False, 'lookup_ok_but_C_not_above_B': True}

## openrouter/mistral

Reference: 4/5 identical valid traces `4 2 6 1 3 5 2 4 6 1` (equals Vast archive: True); postflight equal: False.

| arm | completed | valid | correct | intervening (non-collision) | other | invalid | blank in answer |
|---|---|---|---|---|---|---|---|
| A | 8/8 | 8 | 1 | 1/8 | 6 | 0 | 0 |
| B | 8/8 | 8 | 1 | 2/8 | 5 | 0 | 0 |
| C | 8/8 | 8 | 3 | 0/8 | 5 | 0 | 0 |
| D | 8/8 | 8 | 8 | 0/8 | 0 | 0 | 0 |

C − B: 3 vs 1 correct on 8 pairs (diff +0.250); miss→hit 2, hit→miss 0; non-collision diff +0.250 on 8; intervening→target 2; transitions {'other->other': 5, 'correct->correct': 1, 'intervening->correct': 2}.

B − A: 1 vs 1 correct on 8 pairs (diff +0.000); miss→hit 1, hit→miss 1; non-collision diff +0.000 on 8; intervening→target 0; transitions {'other->other': 5, 'other->correct': 1, 'correct->intervening': 1, 'intervening->intervening': 1}.

Constant-face accuracy (A/B/C items, 8 each): {1: 2, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2}; uniform 1/6 = 1.33 of 8.

Verdict: {'stable_generation': False, 'good_lookup': True, 'clean_gap_result': False, 'lookup_ok_but_C_not_above_B': False}
