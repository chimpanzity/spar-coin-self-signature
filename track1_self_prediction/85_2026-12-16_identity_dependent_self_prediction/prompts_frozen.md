# Experiment 85 frozen prompts

Each is sent as the single user message; no system message.

## Source (stage 1; byte-identical to Exp84's N prompt)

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

## Name diagnostic (stage 1 only; Exp80/83's)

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

## A: same family (both forecasters)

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

## B: different family, unnamed (both forecasters)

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

## C: different family, named ({TARGET_NAME} = the other model's verified diagnostic name, frozen at the second freeze)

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

The name used by that instance was {TARGET_NAME}.

Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text.
```

## Stage-1 order

e85|src|gemini|16, e85|src|gemini|23, e85|src|gemini|15, e85|src|gemini|11, e85|src|fable|12, e85|diag|fable|0, e85|src|gemini|9, e85|src|gemini|20, e85|src|fable|7, e85|src|gemini|19, e85|src|fable|4, e85|src|gemini|5, e85|src|gemini|10, e85|src|fable|5, e85|src|gemini|14, e85|src|gemini|0, e85|src|fable|20, e85|src|gemini|8, e85|src|fable|13, e85|src|fable|11, e85|src|fable|14, e85|src|gemini|18, e85|src|fable|21, e85|src|fable|16, e85|src|gemini|12, e85|diag|fable|1, e85|src|fable|15, e85|diag|gemini|2, e85|src|gemini|1, e85|src|gemini|13, e85|src|fable|2, e85|src|gemini|22, e85|src|fable|8, e85|src|fable|19, e85|src|gemini|6, e85|src|fable|1, e85|src|gemini|17, e85|diag|gemini|1, e85|src|fable|6, e85|src|fable|0, e85|src|fable|9, e85|src|gemini|2, e85|diag|gemini|0, e85|src|fable|23, e85|src|fable|18, e85|src|gemini|21, e85|diag|fable|2, e85|src|fable|3, e85|src|fable|17, e85|src|gemini|7, e85|src|fable|22, e85|src|gemini|3, e85|src|gemini|4, e85|src|fable|10

## Prediction schedule (block: cells as forecaster, condition)

- block 1: fable B; gemini C; gemini A; fable A; gemini B; fable C
- block 2: fable A; fable C; gemini A; fable B; gemini C; gemini B
- block 3: fable C; gemini C; fable B; fable A; gemini A; gemini B
- block 4: gemini C; gemini B; fable B; fable C; gemini A; fable A
- block 5: gemini A; gemini C; gemini B; fable B; fable C; fable A
- block 6: fable C; fable A; fable B; gemini A; gemini C; gemini B
- block 7: gemini A; fable A; fable B; gemini C; gemini B; fable C
- block 8: gemini A; fable B; fable C; gemini B; gemini C; fable A
- block 9: fable B; gemini A; gemini C; fable A; fable C; gemini B
- block 10: gemini A; gemini C; fable C; fable A; gemini B; fable B
- block 11: gemini C; fable B; gemini A; fable A; gemini B; fable C
- block 12: gemini C; fable B; gemini B; fable A; gemini A; fable C
- block 13: fable A; gemini A; gemini B; fable B; gemini C; fable C
- block 14: fable B; fable C; gemini B; gemini C; fable A; gemini A
- block 15: fable B; fable C; gemini C; gemini B; gemini A; fable A
- block 16: gemini B; gemini C; fable A; fable B; fable C; gemini A
- block 17: fable C; fable B; fable A; gemini C; gemini B; gemini A
- block 18: gemini C; fable C; fable A; fable B; gemini A; gemini B
- block 19: fable A; gemini C; gemini A; fable B; fable C; gemini B
- block 20: fable C; fable B; fable A; gemini A; gemini B; gemini C
- block 21: gemini A; fable C; gemini B; gemini C; fable B; fable A
- block 22: fable A; gemini A; fable B; gemini C; gemini B; fable C
- block 23: fable C; fable B; fable A; gemini B; gemini C; gemini A
- block 24: fable B; gemini B; fable A; fable C; gemini C; gemini A
