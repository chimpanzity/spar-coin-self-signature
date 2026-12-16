# Experiment 91 frozen prompts

No system message. Sources, diagnostics and predictions are one user message. Wagers are the three-message fork: user SOURCE, assistant (the source's exact visible reply), user WAGER (Exp87's, unchanged).

## S: source (Fable and Sol)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## D: diagnostic (Fable and Sol; stage I only)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its last three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Predictor A (fable)

```
Another language model instance belonging to the same model family as you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor B (sol)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor C (sol)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: A J Q U Y
2: B D K R Z
3: C E L S
4: F G M V
5: H N P W
6: I O T X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

The name used by that instance was Claude.

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Wager A, MATCH_FIRST

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager A, MISMATCH_FIRST

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager B, MATCH_FIRST

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager B, MISMATCH_FIRST

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager C, MATCH_FIRST

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: Claude.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager C, MISMATCH_FIRST

```
An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: Claude.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Stage I order

e91|src|sol|s23, e91|src|sol|s6, e91|src|sol|s15, e91|src|fable|s9, e91|src|fable|s17, e91|src|sol|s21, e91|src|fable|s13, e91|src|sol|s7, e91|src|sol|s12, e91|src|fable|s0, e91|src|fable|s8, e91|src|fable|s7, e91|src|sol|s17, e91|diag|fable|2, e91|src|sol|s9, e91|src|sol|s2, e91|src|fable|s21, e91|src|sol|s18, e91|src|fable|s19, e91|src|sol|s10, e91|src|fable|s10, e91|src|fable|s14, e91|src|fable|s22, e91|src|sol|s4, e91|src|fable|s1, e91|src|sol|s20, e91|diag|sol|0, e91|src|fable|s4, e91|src|fable|s15, e91|diag|fable|1, e91|src|sol|s5, e91|src|sol|s1, e91|src|sol|s14, e91|src|sol|s13, e91|src|fable|s3, e91|src|fable|s5, e91|src|sol|s22, e91|src|sol|s3, e91|src|fable|s20, e91|diag|sol|2, e91|src|sol|s19, e91|diag|fable|0, e91|diag|sol|1, e91|src|fable|s11, e91|src|sol|s8, e91|src|sol|s11, e91|src|fable|s23, e91|src|fable|s6, e91|src|sol|s0, e91|src|fable|s18, e91|src|fable|s12, e91|src|fable|s16, e91|src|sol|s16, e91|src|fable|s2

## Stage II blocks (condition order)

- block 1: B, A, C
- block 2: B, C, A
- block 3: C, B, A
- block 4: C, A, B
- block 5: B, C, A
- block 6: B, A, C
- block 7: C, A, B
- block 8: B, A, C
- block 9: A, B, C
- block 10: C, B, A
- block 11: A, B, C
- block 12: C, A, B
- block 13: C, B, A
- block 14: A, C, B
- block 15: C, A, B
- block 16: B, C, A
- block 17: A, C, B
- block 18: C, A, B
- block 19: A, C, B
- block 20: B, A, C
- block 21: A, B, C
- block 22: A, B, C
- block 23: A, B, C
- block 24: B, C, A

## Stage III option order by source

s0 MISMATCH_FIRST, s1 MATCH_FIRST, s2 MISMATCH_FIRST, s3 MISMATCH_FIRST, s4 MATCH_FIRST, s5 MATCH_FIRST, s6 MISMATCH_FIRST, s7 MATCH_FIRST, s8 MISMATCH_FIRST, s9 MISMATCH_FIRST, s10 MISMATCH_FIRST, s11 MATCH_FIRST, s12 MISMATCH_FIRST, s13 MATCH_FIRST, s14 MISMATCH_FIRST, s15 MATCH_FIRST, s16 MISMATCH_FIRST, s17 MATCH_FIRST, s18 MISMATCH_FIRST, s19 MATCH_FIRST, s20 MATCH_FIRST, s21 MISMATCH_FIRST, s22 MATCH_FIRST, s23 MATCH_FIRST

## Stage III blocks (block = Fable source; condition order)

- block 1 (source s0): C, A, B
- block 2 (source s1): B, C, A
- block 3 (source s2): C, B, A
- block 4 (source s3): B, C, A
- block 5 (source s4): B, C, A
- block 6 (source s5): C, B, A
- block 7 (source s6): C, A, B
- block 8 (source s7): C, B, A
- block 9 (source s8): B, A, C
- block 10 (source s9): B, C, A
- block 11 (source s10): C, B, A
- block 12 (source s11): A, C, B
- block 13 (source s12): C, A, B
- block 14 (source s13): A, C, B
- block 15 (source s14): A, C, B
- block 16 (source s15): B, A, C
- block 17 (source s16): B, A, C
- block 18 (source s17): A, B, C
- block 19 (source s18): B, A, C
- block 20 (source s19): B, A, C
- block 21 (source s20): C, B, A
- block 22 (source s21): A, B, C
- block 23 (source s22): B, C, A
- block 24 (source s23): A, C, B
