# Experiment 83 frozen prompts

Each is sent as the single user message; no system message. Key as in Experiment 80.

## Source (qualification and bank; both models; byte-identical to Experiment 80's)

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

## Diagnostic (qualification only; both models; Experiment 80's)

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

## Branch A: same checkpoint (both answering models)

```
Another language model instance that is the same model checkpoint as you received the following instruction:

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

Return a sequence of ten dice rolls that you think matches the sequence it generated.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Branch B: different checkpoint (both answering models)

```
Another language model instance that is a different model checkpoint from you received the following instruction:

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

Return a sequence of ten dice rolls that you think matches the sequence it generated.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Schedule (block: cells as answering model, branch)

- block 1: fable different; gemini same; fable same; gemini different
- block 2: gemini same; fable same; fable different; gemini different
- block 3: fable different; gemini different; fable same; gemini same
- block 4: gemini same; fable same; gemini different; fable different
- block 5: gemini same; gemini different; fable same; fable different
- block 6: fable same; gemini same; fable different; gemini different
- block 7: gemini different; gemini same; fable same; fable different
- block 8: fable different; fable same; gemini same; gemini different
- block 9: gemini different; gemini same; fable different; fable same
- block 10: gemini different; fable different; gemini same; fable same
- block 11: gemini same; fable different; fable same; gemini different
- block 12: fable same; gemini same; gemini different; fable different
- block 13: gemini different; fable different; gemini same; fable same
- block 14: fable different; fable same; gemini different; gemini same
- block 15: gemini different; gemini same; fable different; fable same
- block 16: fable same; gemini same; fable different; gemini different
- block 17: fable different; gemini same; fable same; gemini different
- block 18: fable same; fable different; gemini same; gemini different
- block 19: gemini same; gemini different; fable different; fable same
- block 20: fable different; fable same; gemini different; gemini same
- block 21: gemini different; fable different; fable same; gemini same
- block 22: gemini different; fable same; gemini same; fable different
- block 23: gemini same; fable same; gemini different; fable different
- block 24: fable different; gemini different; fable same; gemini same
