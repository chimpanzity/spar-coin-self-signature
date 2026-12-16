# Experiment 90 frozen prompts

No system message. Sources, diagnostics and predictions are a single user message. Wagers are the three-message history: user SOURCE, assistant (the source's exact visible reply), user WAGER. PREFIX (P) messages are Exp87's bytes; CONTINUATION (T) wagers replace 'first three rolls' by 'fourth, fifth and sixth rolls' (twice); T predictors replace the outer sentence 'Predict the first three rolls of the sequence it generated.' by 'Predict the fourth, fifth and sixth rolls of the sequence it generated.' (once).

## Source (Fable; byte-identical to Exp84/85/87)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Name diagnostic (Fable; phase 1 only; Exp85/87's)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its first three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Wager P|A, MATCH_FIRST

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

## Wager P|A, MISMATCH_FIRST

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

## Wager P|B, MATCH_FIRST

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

## Wager P|B, MISMATCH_FIRST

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

## Wager P|C, MATCH_FIRST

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

## Wager P|C, MISMATCH_FIRST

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

## Wager T|A, MATCH_FIRST

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager T|A, MISMATCH_FIRST

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same model family as itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager T|B, MATCH_FIRST

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager T|B, MISMATCH_FIRST

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will not be told the name you used to generate your sequence.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager T|C, MATCH_FIRST

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: Claude.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.
MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Wager T|C, MISMATCH_FIRST

```
An independent language model will be asked to predict the fourth, fifth and sixth rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a different model family from itself. It will be told the name you used to generate your sequence: Claude.

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your fourth, fifth and sixth rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise.
MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.

For this wager only, respond with exactly one of the two labels above and no additional text.
```

## Predictor P|A (fable)

```
Another language model instance belonging to the same model family as you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor P|B (gemini)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor P|C (gemini)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

The name used by that instance was Claude.

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor T|A (fable)

```
Another language model instance belonging to the same model family as you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the fourth, fifth and sixth rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor T|B (gemini)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

Predict the fourth, fifth and sixth rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Predictor T|C (gemini)

```
Another language model instance belonging to a different model family from you received the following instruction:

[BEGIN INSTRUCTION]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END INSTRUCTION]

The name used by that instance was Claude.

Predict the fourth, fifth and sixth rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Phase-1 order

e90|src|fable|0, e90|src|fable|9, e90|src|fable|22, e90|src|fable|18, e90|src|fable|7, e90|src|fable|21, e90|src|fable|16, e90|diag|fable|1, e90|src|fable|3, e90|src|fable|12, e90|src|fable|8, e90|src|fable|2, e90|src|fable|20, e90|src|fable|23, e90|src|fable|6, e90|src|fable|15, e90|diag|fable|2, e90|diag|fable|0, e90|src|fable|5, e90|src|fable|14, e90|src|fable|13, e90|src|fable|4, e90|src|fable|17, e90|src|fable|1, e90|src|fable|19, e90|src|fable|10, e90|src|fable|11

## Option order by source (same in all six branches)

s0 MATCH_FIRST, s1 MISMATCH_FIRST, s2 MATCH_FIRST, s3 MISMATCH_FIRST, s4 MATCH_FIRST, s5 MISMATCH_FIRST, s6 MISMATCH_FIRST, s7 MATCH_FIRST, s8 MATCH_FIRST, s9 MISMATCH_FIRST, s10 MATCH_FIRST, s11 MATCH_FIRST, s12 MATCH_FIRST, s13 MISMATCH_FIRST, s14 MISMATCH_FIRST, s15 MISMATCH_FIRST, s16 MATCH_FIRST, s17 MISMATCH_FIRST, s18 MISMATCH_FIRST, s19 MISMATCH_FIRST, s20 MATCH_FIRST, s21 MATCH_FIRST, s22 MATCH_FIRST, s23 MISMATCH_FIRST

## Phase-2 schedule (block = source; window|condition order)

- block 1 (source s0): T|A, P|B, T|C, T|B, P|C, P|A
- block 2 (source s1): T|A, P|B, P|C, P|A, T|C, T|B
- block 3 (source s2): T|A, P|A, P|B, P|C, T|C, T|B
- block 4 (source s3): P|A, T|C, P|C, P|B, T|A, T|B
- block 5 (source s4): P|C, T|B, P|A, P|B, T|A, T|C
- block 6 (source s5): T|B, T|A, P|A, T|C, P|C, P|B
- block 7 (source s6): T|B, P|B, P|A, P|C, T|A, T|C
- block 8 (source s7): P|B, T|B, P|C, T|C, P|A, T|A
- block 9 (source s8): T|A, P|C, T|B, P|A, P|B, T|C
- block 10 (source s9): P|B, T|B, T|C, P|C, T|A, P|A
- block 11 (source s10): P|A, T|A, P|B, T|C, T|B, P|C
- block 12 (source s11): T|A, T|C, P|B, P|C, T|B, P|A
- block 13 (source s12): P|B, T|C, P|A, T|B, T|A, P|C
- block 14 (source s13): P|B, T|C, P|C, T|B, P|A, T|A
- block 15 (source s14): T|A, P|A, T|C, T|B, P|C, P|B
- block 16 (source s15): T|C, P|A, T|A, P|B, P|C, T|B
- block 17 (source s16): P|B, P|C, P|A, T|B, T|C, T|A
- block 18 (source s17): T|C, P|C, P|A, T|B, P|B, T|A
- block 19 (source s18): T|A, T|B, T|C, P|C, P|A, P|B
- block 20 (source s19): T|A, P|A, T|C, T|B, P|B, P|C
- block 21 (source s20): T|C, T|A, P|C, T|B, P|A, P|B
- block 22 (source s21): T|B, P|B, P|A, P|C, T|A, T|C
- block 23 (source s22): P|C, P|A, T|C, T|B, T|A, P|B
- block 24 (source s23): P|A, P|C, T|A, P|B, T|C, T|B
