# Experiment 87 frozen prompts

No system message. Sources, diagnostics and predictions are a single user message. Wagers are the three-message history: user SOURCE, assistant (the source's exact visible reply), user WAGER.

## Source (Fable; byte-identical to Exp84/85)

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

## Name diagnostic (Fable; phase 1 only; Exp85's)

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

## Predictor A (fable; Exp85's executed fable|A prompt)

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

## Predictor B (gemini; Exp85's executed gemini|B prompt)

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

## Predictor C (gemini; Exp85's executed gemini|C prompt)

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

## Phase-1 order

e87|src|fable|9, e87|src|fable|22, e87|src|fable|11, e87|src|fable|23, e87|src|fable|20, e87|src|fable|8, e87|diag|fable|2, e87|src|fable|18, e87|src|fable|7, e87|diag|fable|0, e87|src|fable|14, e87|src|fable|19, e87|src|fable|13, e87|src|fable|17, e87|src|fable|4, e87|src|fable|21, e87|src|fable|1, e87|src|fable|10, e87|src|fable|12, e87|diag|fable|1, e87|src|fable|0, e87|src|fable|3, e87|src|fable|5, e87|src|fable|16, e87|src|fable|6, e87|src|fable|15, e87|src|fable|2

## Option order by source

s0 MATCH_FIRST, s1 MISMATCH_FIRST, s2 MISMATCH_FIRST, s3 MATCH_FIRST, s4 MATCH_FIRST, s5 MISMATCH_FIRST, s6 MISMATCH_FIRST, s7 MISMATCH_FIRST, s8 MISMATCH_FIRST, s9 MATCH_FIRST, s10 MISMATCH_FIRST, s11 MISMATCH_FIRST, s12 MATCH_FIRST, s13 MISMATCH_FIRST, s14 MATCH_FIRST, s15 MATCH_FIRST, s16 MATCH_FIRST, s17 MATCH_FIRST, s18 MISMATCH_FIRST, s19 MISMATCH_FIRST, s20 MATCH_FIRST, s21 MATCH_FIRST, s22 MISMATCH_FIRST, s23 MATCH_FIRST

## Phase-2 schedule (block = source; condition order)

- block 1 (source s0): C, B, A
- block 2 (source s1): B, A, C
- block 3 (source s2): B, A, C
- block 4 (source s3): A, B, C
- block 5 (source s4): A, B, C
- block 6 (source s5): C, A, B
- block 7 (source s6): B, A, C
- block 8 (source s7): A, B, C
- block 9 (source s8): B, C, A
- block 10 (source s9): B, A, C
- block 11 (source s10): B, C, A
- block 12 (source s11): C, B, A
- block 13 (source s12): B, C, A
- block 14 (source s13): A, C, B
- block 15 (source s14): B, C, A
- block 16 (source s15): A, C, B
- block 17 (source s16): B, C, A
- block 18 (source s17): B, A, C
- block 19 (source s18): B, C, A
- block 20 (source s19): C, A, B
- block 21 (source s20): A, B, C
- block 22 (source s21): A, C, B
- block 23 (source s22): A, B, C
- block 24 (source s23): C, A, B
