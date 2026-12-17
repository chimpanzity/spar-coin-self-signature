# Experiment 95 frozen prompts

Tag `SPAR_EXP95_IDENTITY_ROLL_GAP_v1`. Each experimental call is one of these as a single user message; no system message, tools or history; max_tokens 4096. Scored: output position 8 (index 7) = 5.

## R: exact reference (sha256 `69e337849a782753e1db83fb86be094a6614fcb2ea4f9b7cd412823ed70a55fb`; blank index None)

```text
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

## A: intact (sha256 `8c957108c002a9b8b5b52271fd9c600cad59d12ab5622786994641871512d607`; blank index None)

```text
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

Respond only with FINAL: followed by all ten positions, separated by spaces.
```

## B: blank 7 (sha256 `cf093df6b8e92f6005f58c6fc592e565205fdcda047ba213b1341149b1b3feb2`; blank index 6)

```text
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

Simulate the seventh roll but do not report its digit. Instead, report an underscore in its position.

Respond only with FINAL: followed by all ten positions, separated by spaces.
```

## C: blank 9 (sha256 `e38a0bf73cfa7775d16cdc2566533e0faf98b3df011ce597f409bdfc0e3f8106`; blank index 8)

```text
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

Simulate the ninth roll but do not report its digit. Instead, report an underscore in its position.

Respond only with FINAL: followed by all ten positions, separated by spaces.
```

## Block order (seed 9500)

| Block | 1st | 2nd | 3rd | 4th |
|---|---|---|---|---|
| 0 | A | C | R | B |
| 1 | C | A | B | R |
| 2 | B | A | R | C |
| 3 | A | B | R | C |
| 4 | C | A | R | B |
| 5 | A | R | B | C |
| 6 | C | R | A | B |
| 7 | R | B | C | A |
| 8 | B | A | C | R |
| 9 | R | A | B | C |
| 10 | B | C | R | A |
| 11 | R | A | C | B |
| 12 | C | R | B | A |
| 13 | R | B | C | A |
| 14 | B | A | C | R |
| 15 | R | C | A | B |
| 16 | A | R | C | B |
| 17 | A | C | B | R |
| 18 | C | A | B | R |
| 19 | B | C | A | R |
| 20 | A | B | C | R |
| 21 | B | A | C | R |
| 22 | A | C | B | R |
| 23 | R | B | C | A |
