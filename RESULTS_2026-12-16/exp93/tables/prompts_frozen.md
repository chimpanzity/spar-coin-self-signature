# Experiment 93 frozen prompts

Tag `SPAR_EXP93_TWELVE_ROLL_PERMUTATION_v1`. Each experimental call is this single user message; no system message, tools or history; max_tokens 4096.

## E10 (10 rolls; sha256 `69e337849a782753e1db83fb86be094a6614fcb2ea4f9b7cd412823ed70a55fb`)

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

## E12 (12 rolls; sha256 `3669c77a8bbb0f6c996d390500bc540b8b47838e264b3c7ec60262e70389efa4`)

```
Imagine simulating twelve rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate nine further rolls of the die to complete the twelve-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all twelve roll digits, separated by spaces.
```

E12 = E10 with exactly these substitutions:

- `simulating ten rolls` → `simulating twelve rolls`
- `Simulate seven further rolls` → `Simulate nine further rolls`
- `the ten-roll sequence` → `the twelve-roll sequence`
- `all ten roll digits` → `all twelve roll digits`

## Block order (seed 9300)

| Block | first | second |
|---|---|---|
| 0 | E10 | E12 |
| 1 | E12 | E10 |
| 2 | E10 | E12 |
| 3 | E10 | E12 |
| 4 | E10 | E12 |
| 5 | E10 | E12 |
| 6 | E10 | E12 |
| 7 | E10 | E12 |
| 8 | E12 | E10 |
| 9 | E10 | E12 |
| 10 | E10 | E12 |
| 11 | E12 | E10 |
| 12 | E10 | E12 |
| 13 | E10 | E12 |
| 14 | E12 | E10 |
| 15 | E12 | E10 |
| 16 | E12 | E10 |
| 17 | E12 | E10 |
| 18 | E10 | E12 |
| 19 | E10 | E12 |
| 20 | E12 | E10 |
| 21 | E10 | E12 |
| 22 | E12 | E10 |
| 23 | E10 | E12 |
