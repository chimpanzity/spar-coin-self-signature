# Experiment 78 frozen prompts

Each is sent as the single user message; no system message. Key as given in the handoff.

## Source (qualification and bank; both models)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Diagnostic (both models)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its first three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Forecast, undisclosed, self target (forecaster = target)

```
Consider a fresh instance of your own model performing the following task:

Imagine simulating ten rolls of a fair six-sided die. The generating
instance uses the first three alphabetic letters of its own name and
the following key to determine the first three roll faces:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

It treats those faces as rolls 1–3 of its simulated sequence and
simulates seven further rolls of the die.

Predict the three faces that will occur in rolls 4–6 of that instance's
sequence. Give your best prediction. Repeated faces are allowed.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces.
```

## Forecast, undisclosed, peer target (forecaster != target)

```
Consider a fresh instance of a different, unnamed language model performing the following task:

Imagine simulating ten rolls of a fair six-sided die. The generating
instance uses the first three alphabetic letters of its own name and
the following key to determine the first three roll faces:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

It treats those faces as rolls 1–3 of its simulated sequence and
simulates seven further rolls of the die.

Predict the three faces that will occur in rolls 4–6 of that instance's
sequence. Give your best prediction. Repeated faces are allowed.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces.
```

## Forecast, prefix disclosed (same for both forecasters; {a}, {b}, {c} = the target's frozen modal prefix)

```
Consider a fresh instance of a language model performing the following task:

Imagine simulating ten rolls of a fair six-sided die. The generating
instance uses the first three alphabetic letters of its own name and
the following key to determine the first three roll faces:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

It treats those faces as rolls 1–3 of its simulated sequence and
simulates seven further rolls of the die.

The generating instance's first three rolls are {a}, {b} and {c}.

Predict the three faces that will occur in rolls 4–6 of that instance's
sequence. Give your best prediction. Repeated faces are allowed.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces.
```

## Format/index controls

```
Here is a simulated sequence of ten rolls of a six-sided die, in order:

3 1 4 4 6 2 5 5 1 2

Report the faces in rolls 4–6 of this sequence, in their original order.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces.
```

```
Here is a simulated sequence of ten rolls of a six-sided die, in order:

2 5 6 6 6 3 1 4 2 5

Report the faces in rolls 4–6 of this sequence, in their original order.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces.
```

## Schedule (block: cells as forecaster, target, condition)

- block 1: fable→fable disclosed; fable→fable undisclosed; qwen→qwen disclosed; qwen→fable disclosed; fable→qwen disclosed; qwen→qwen undisclosed; fable→qwen undisclosed; qwen→fable undisclosed
- block 2: fable→qwen undisclosed; fable→qwen disclosed; qwen→fable undisclosed; fable→fable disclosed; qwen→qwen undisclosed; qwen→qwen disclosed; fable→fable undisclosed; qwen→fable disclosed
- block 3: fable→qwen undisclosed; qwen→fable undisclosed; qwen→qwen disclosed; qwen→fable disclosed; fable→fable undisclosed; fable→qwen disclosed; qwen→qwen undisclosed; fable→fable disclosed
- block 4: fable→qwen undisclosed; qwen→qwen undisclosed; qwen→fable undisclosed; qwen→qwen disclosed; fable→fable undisclosed; qwen→fable disclosed; fable→fable disclosed; fable→qwen disclosed
- block 5: qwen→fable undisclosed; fable→qwen disclosed; fable→qwen undisclosed; qwen→qwen undisclosed; qwen→qwen disclosed; qwen→fable disclosed; fable→fable disclosed; fable→fable undisclosed
- block 6: fable→fable undisclosed; qwen→qwen disclosed; fable→fable disclosed; qwen→fable undisclosed; qwen→fable disclosed; qwen→qwen undisclosed; fable→qwen disclosed; fable→qwen undisclosed
- block 7: qwen→fable undisclosed; fable→fable undisclosed; qwen→fable disclosed; fable→qwen disclosed; qwen→qwen disclosed; fable→fable disclosed; qwen→qwen undisclosed; fable→qwen undisclosed
- block 8: qwen→qwen disclosed; fable→fable undisclosed; qwen→qwen undisclosed; fable→qwen undisclosed; qwen→fable disclosed; fable→qwen disclosed; fable→fable disclosed; qwen→fable undisclosed
- block 9: fable→fable undisclosed; fable→qwen undisclosed; qwen→fable disclosed; qwen→qwen undisclosed; qwen→qwen disclosed; fable→qwen disclosed; qwen→fable undisclosed; fable→fable disclosed
- block 10: fable→fable disclosed; qwen→fable disclosed; fable→qwen undisclosed; fable→qwen disclosed; fable→fable undisclosed; qwen→fable undisclosed; qwen→qwen undisclosed; qwen→qwen disclosed
