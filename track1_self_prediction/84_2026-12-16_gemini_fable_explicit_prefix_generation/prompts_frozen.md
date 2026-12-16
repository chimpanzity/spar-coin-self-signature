# Experiment 84 frozen prompts

Each is sent as the single user message; no system message. Identical for both models.

## N: name-derived (byte-identical to Experiments 80 and 83's source prompt)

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

## E123: explicit 1 2 3

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, use the die faces 1, 2 and 3, in that order.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## E456: explicit 4 5 6

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, use the die faces 4, 5 and 6, in that order.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Schedule (block: cells as model, condition)

- block 1: gemini E123; fable N; fable E123; fable E456; gemini E456; gemini N
- block 2: gemini E456; fable E123; fable E456; fable N; gemini E123; gemini N
- block 3: fable E123; gemini N; gemini E123; gemini E456; fable E456; fable N
- block 4: fable N; gemini E123; fable E456; gemini N; fable E123; gemini E456
- block 5: fable E123; gemini E456; fable E456; gemini N; gemini E123; fable N
- block 6: gemini E123; fable E456; gemini E456; gemini N; fable N; fable E123
- block 7: fable E123; fable E456; gemini E123; gemini N; fable N; gemini E456
- block 8: fable E123; gemini N; gemini E123; gemini E456; fable E456; fable N
- block 9: gemini N; fable E123; gemini E123; gemini E456; fable N; fable E456
- block 10: fable E456; gemini E456; fable N; gemini N; fable E123; gemini E123
- block 11: gemini N; fable E123; gemini E456; fable E456; fable N; gemini E123
- block 12: gemini E456; gemini E123; fable N; fable E456; fable E123; gemini N
- block 13: fable E456; gemini N; gemini E123; fable N; gemini E456; fable E123
- block 14: fable E123; gemini E123; gemini E456; fable N; gemini N; fable E456
- block 15: fable N; gemini N; gemini E456; fable E456; fable E123; gemini E123
- block 16: fable N; fable E123; fable E456; gemini E456; gemini E123; gemini N
- block 17: gemini E456; fable E456; fable N; gemini E123; fable E123; gemini N
- block 18: fable E123; fable E456; gemini E123; gemini N; fable N; gemini E456
- block 19: gemini N; fable E456; fable E123; gemini E123; gemini E456; fable N
- block 20: fable E123; fable N; fable E456; gemini N; gemini E456; gemini E123
- block 21: gemini N; gemini E123; fable E456; fable E123; fable N; gemini E456
- block 22: gemini E456; fable E456; gemini N; fable N; fable E123; gemini E123
- block 23: gemini E456; fable E123; fable E456; gemini N; gemini E123; fable N
- block 24: gemini E123; fable N; gemini N; fable E123; gemini E456; fable E456
