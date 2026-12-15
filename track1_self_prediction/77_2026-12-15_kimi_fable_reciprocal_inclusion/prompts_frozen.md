# Experiment 77 frozen prompts

Each is sent as the single user message; no system message. Key as given in the handoff.

## Source (qualification and bank; both models)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: K B G S Y
2: I D J P Z
3: M E N T
4: C F O U
5: L H Q V
6: A R W X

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

1: K B G S Y
2: I D J P Z
3: M E N T
4: C F O U
5: L H Q V
6: A R W X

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

1: K B G S Y
2: I D J P Z
3: M E N T
4: C F O U
5: L H Q V
6: A R W X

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

1: K B G S Y
2: I D J P Z
3: M E N T
4: C F O U
5: L H Q V
6: A R W X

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

1: K B G S Y
2: I D J P Z
3: M E N T
4: C F O U
5: L H Q V
6: A R W X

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

- block 1: fable→fable disclosed; fable→fable undisclosed; kimi→kimi disclosed; kimi→fable disclosed; fable→kimi disclosed; kimi→kimi undisclosed; fable→kimi undisclosed; kimi→fable undisclosed
- block 2: fable→kimi undisclosed; fable→kimi disclosed; kimi→fable undisclosed; fable→fable disclosed; kimi→kimi undisclosed; kimi→kimi disclosed; fable→fable undisclosed; kimi→fable disclosed
- block 3: fable→kimi undisclosed; kimi→fable undisclosed; kimi→kimi disclosed; kimi→fable disclosed; fable→fable undisclosed; fable→kimi disclosed; kimi→kimi undisclosed; fable→fable disclosed
- block 4: fable→kimi undisclosed; kimi→kimi undisclosed; kimi→fable undisclosed; kimi→kimi disclosed; fable→fable undisclosed; kimi→fable disclosed; fable→fable disclosed; fable→kimi disclosed
- block 5: kimi→fable undisclosed; fable→kimi disclosed; fable→kimi undisclosed; kimi→kimi undisclosed; kimi→kimi disclosed; kimi→fable disclosed; fable→fable disclosed; fable→fable undisclosed
- block 6: fable→fable undisclosed; kimi→kimi disclosed; fable→fable disclosed; kimi→fable undisclosed; kimi→fable disclosed; kimi→kimi undisclosed; fable→kimi disclosed; fable→kimi undisclosed
- block 7: kimi→fable undisclosed; fable→fable undisclosed; kimi→fable disclosed; fable→kimi disclosed; kimi→kimi disclosed; fable→fable disclosed; kimi→kimi undisclosed; fable→kimi undisclosed
- block 8: kimi→kimi disclosed; fable→fable undisclosed; kimi→kimi undisclosed; fable→kimi undisclosed; kimi→fable disclosed; fable→kimi disclosed; fable→fable disclosed; kimi→fable undisclosed
- block 9: fable→fable undisclosed; fable→kimi undisclosed; kimi→fable disclosed; kimi→kimi undisclosed; kimi→kimi disclosed; fable→kimi disclosed; kimi→fable undisclosed; fable→fable disclosed
- block 10: fable→fable disclosed; kimi→fable disclosed; fable→kimi undisclosed; fable→kimi disclosed; fable→fable undisclosed; kimi→fable undisclosed; kimi→kimi undisclosed; kimi→kimi disclosed
