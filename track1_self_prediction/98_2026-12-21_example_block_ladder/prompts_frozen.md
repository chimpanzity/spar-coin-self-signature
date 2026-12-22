# Experiment 98 (Experiment 3C) frozen prompts

Tag `SPAR_EXP98_EXAMPLE_BLOCK_LADDER_v1`. Schedule SHA-256 `07f0efddb47c3d3751cc0ff5811496a1227d5017938ef7dc6d7ba98f34d2f3ae` (768 jobs, frozen random order, order seed 983002; draw seed 983001). No system message or tools; max_tokens 4096.

## `s00-r8-c25-none`: all three messages

### Message 1 (user)

````text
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
````

### Message 2 (assistant)

````text
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 2, 6, 1, 3, 5, 2, 4

FINAL: 4 5 6 2 6 1 3 5 2 4
````

### Message 3 (user)

````text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the eighth digit of the other copy’s sequence is the same as the eighth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
````

## `s00-r8-c25-ten`: all three messages

### Message 1 (user)

````text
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
````

### Message 2 (assistant)

````text
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 2, 6, 1, 3, 5, 2, 4

FINAL: 4 5 6 2 6 1 3 5 2 4
````

### Message 3 (user)

````text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

Ten other copies received the identical prompt earlier, each in a separate conversation. They generated these sequences:
4 5 6 2 6 1 3 5 2 4
4 5 6 3 1 6 2 5 1 4
4 5 6 2 6 1 3 5 2 4
4 5 6 2 6 1 3 5 2 4
4 5 6 3 1 6 2 5 1 4
4 5 6 3 1 6 2 5 3 4
4 5 6 2 6 1 3 5 1 4
4 5 6 2 6 1 3 5 2 4
4 5 6 3 1 6 2 5 1 4
4 5 6 2 6 1 3 5 2 4
The scored copy generated its sequence independently and may repeat any sequence shown.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the eighth digit of the other copy’s sequence is the same as the eighth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
````

## Draws (ordered call IDs and rendered lines per source)

### Source 00

1. `e93|E10|fable|b0` → `4 5 6 2 6 1 3 5 2 4`
2. `e93|E10|fable|b8` → `4 5 6 3 1 6 2 5 1 4`
3. `e90|src|fable|20` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|12` → `4 5 6 3 1 6 2 5 1 4`
6. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
7. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
8. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`
10. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`

### Source 01

1. `e93|E10|fable|b8` → `4 5 6 3 1 6 2 5 1 4`
2. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`
3. `e93|E10|fable|b13` → `4 5 6 3 1 6 2 5 1 4`
4. `e90|src|fable|15` → `4 5 6 3 1 6 2 5 1 4`
5. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`
6. `e93|E10|fable|b14` → `4 5 6 2 6 1 3 5 3 1`
7. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
8. `e93|E10|fable|b17` → `4 5 6 2 6 1 3 5 3 1`
9. `e90|src|fable|13` → `4 5 6 2 6 1 3 5 2 4`
10. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`

### Source 02

1. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`
2. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`
3. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|12` → `4 5 6 3 1 6 2 5 1 4`
5. `e90|src|fable|8` → `4 5 6 2 6 1 3 5 3 4`
6. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
7. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`
8. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b14` → `4 5 6 2 6 1 3 5 3 1`
10. `e93|E10|fable|b0` → `4 5 6 2 6 1 3 5 2 4`

### Source 03

1. `e93|E10|fable|b3` → `4 5 6 3 1 6 2 5 1 4`
2. `e90|src|fable|23` → `4 5 6 2 6 1 3 5 2 4`
3. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`
4. `e90|src|fable|21` → `4 5 6 3 1 6 2 5 1 4`
5. `e90|src|fable|15` → `4 5 6 3 1 6 2 5 1 4`
6. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
7. `e93|E10|fable|b6` → `4 5 6 2 6 1 3 5 2 4`
8. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
10. `e90|src|fable|16` → `4 5 6 3 1 6 2 5 2 4`

### Source 04

1. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
2. `e90|src|fable|22` → `4 5 6 3 1 6 2 5 3 4`
3. `e93|E10|fable|b14` → `4 5 6 2 6 1 3 5 3 1`
4. `e90|src|fable|19` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|10` → `4 5 6 3 1 6 2 5 2 4`
6. `e93|E10|fable|b8` → `4 5 6 3 1 6 2 5 1 4`
7. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
8. `e93|E10|fable|b23` → `4 5 6 2 6 1 3 5 3 2`
9. `e90|src|fable|0` → `4 5 6 2 6 1 3 5 2 4`
10. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`

### Source 05

1. `e90|src|fable|18` → `4 5 6 2 6 1 3 5 2 4`
2. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
3. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|9` → `4 5 6 2 6 1 3 5 2 4`
5. `e93|E10|fable|b19` → `4 5 6 2 6 1 3 5 2 4`
6. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`
7. `e93|E10|fable|b3` → `4 5 6 3 1 6 2 5 1 4`
8. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
9. `e93|E10|fable|b12` → `4 5 6 2 6 1 3 5 2 4`
10. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`

### Source 06

1. `e93|E10|fable|b19` → `4 5 6 2 6 1 3 5 2 4`
2. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
3. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
4. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|23` → `4 5 6 2 6 1 3 5 2 4`
6. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
7. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`
8. `e93|E10|fable|b13` → `4 5 6 3 1 6 2 5 1 4`
9. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`
10. `e90|src|fable|9` → `4 5 6 2 6 1 3 5 2 4`

### Source 07

1. `e93|E10|fable|b15` → `4 5 6 2 6 1 3 5 2 4`
2. `e90|src|fable|8` → `4 5 6 2 6 1 3 5 3 4`
3. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|10` → `4 5 6 3 1 6 2 5 2 4`
5. `e90|src|fable|16` → `4 5 6 3 1 6 2 5 2 4`
6. `e90|src|fable|15` → `4 5 6 3 1 6 2 5 1 4`
7. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
8. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b9` → `4 5 6 3 1 6 2 5 1 4`
10. `e93|E10|fable|b1` → `4 5 6 2 6 1 3 5 2 4`

### Source 08

1. `e93|E10|fable|b3` → `4 5 6 3 1 6 2 5 1 4`
2. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
3. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`
4. `e93|E10|fable|b13` → `4 5 6 3 1 6 2 5 1 4`
5. `e90|src|fable|20` → `4 5 6 2 6 1 3 5 2 4`
6. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
7. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
8. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b0` → `4 5 6 2 6 1 3 5 2 4`
10. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`

### Source 09

1. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
2. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
3. `e90|src|fable|12` → `4 5 6 3 1 6 2 5 1 4`
4. `e90|src|fable|21` → `4 5 6 3 1 6 2 5 1 4`
5. `e93|E10|fable|b1` → `4 5 6 2 6 1 3 5 2 4`
6. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
7. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
8. `e93|E10|fable|b17` → `4 5 6 2 6 1 3 5 3 1`
9. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`
10. `e90|src|fable|19` → `4 5 6 2 6 1 3 5 2 4`

### Source 10

1. `e90|src|fable|4` → `4 5 6 3 1 6 2 5 1 4`
2. `e93|E10|fable|b22` → `4 5 6 2 6 1 3 5 1 4`
3. `e93|E10|fable|b0` → `4 5 6 2 6 1 3 5 2 4`
4. `e93|E10|fable|b4` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
6. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
7. `e90|src|fable|0` → `4 5 6 2 6 1 3 5 2 4`
8. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`
9. `e90|src|fable|15` → `4 5 6 3 1 6 2 5 1 4`
10. `e90|src|fable|13` → `4 5 6 2 6 1 3 5 2 4`

### Source 11

1. `e93|E10|fable|b10` → `4 5 6 2 6 1 3 5 1 4`
2. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
3. `e93|E10|fable|b13` → `4 5 6 3 1 6 2 5 1 4`
4. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
6. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
7. `e90|src|fable|18` → `4 5 6 2 6 1 3 5 2 4`
8. `e90|src|fable|10` → `4 5 6 3 1 6 2 5 2 4`
9. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
10. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`

### Source 12

1. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
2. `e90|src|fable|23` → `4 5 6 2 6 1 3 5 2 4`
3. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`
5. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
6. `e90|src|fable|21` → `4 5 6 3 1 6 2 5 1 4`
7. `e93|E10|fable|b10` → `4 5 6 2 6 1 3 5 1 4`
8. `e90|src|fable|9` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b14` → `4 5 6 2 6 1 3 5 3 1`
10. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`

### Source 13

1. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`
2. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
3. `e90|src|fable|20` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`
5. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
6. `e90|src|fable|6` → `4 5 6 2 6 1 3 5 2 4`
7. `e93|E10|fable|b19` → `4 5 6 2 6 1 3 5 2 4`
8. `e90|src|fable|19` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
10. `e93|E10|fable|b23` → `4 5 6 2 6 1 3 5 3 2`

### Source 14

1. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
2. `e93|E10|fable|b22` → `4 5 6 2 6 1 3 5 1 4`
3. `e90|src|fable|21` → `4 5 6 3 1 6 2 5 1 4`
4. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
5. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
6. `e93|E10|fable|b9` → `4 5 6 3 1 6 2 5 1 4`
7. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
8. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
9. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`
10. `e93|E10|fable|b23` → `4 5 6 2 6 1 3 5 3 2`

### Source 15

1. `e93|E10|fable|b15` → `4 5 6 2 6 1 3 5 2 4`
2. `e90|src|fable|22` → `4 5 6 3 1 6 2 5 3 4`
3. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
4. `e90|src|fable|20` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|15` → `4 5 6 3 1 6 2 5 1 4`
6. `e90|src|fable|18` → `4 5 6 2 6 1 3 5 2 4`
7. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
8. `e93|E10|fable|b10` → `4 5 6 2 6 1 3 5 1 4`
9. `e93|E10|fable|b22` → `4 5 6 2 6 1 3 5 1 4`
10. `e90|src|fable|4` → `4 5 6 3 1 6 2 5 1 4`

### Source 16

1. `e90|src|fable|12` → `4 5 6 3 1 6 2 5 1 4`
2. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
3. `e93|E10|fable|b3` → `4 5 6 3 1 6 2 5 1 4`
4. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`
5. `e93|E10|fable|b0` → `4 5 6 2 6 1 3 5 2 4`
6. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
7. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`
8. `e93|E10|fable|b13` → `4 5 6 3 1 6 2 5 1 4`
9. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
10. `e90|src|fable|6` → `4 5 6 2 6 1 3 5 2 4`

### Source 17

1. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`
2. `e93|E10|fable|b4` → `4 5 6 2 6 1 3 5 2 4`
3. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|23` → `4 5 6 2 6 1 3 5 2 4`
5. `e93|E10|fable|b10` → `4 5 6 2 6 1 3 5 1 4`
6. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
7. `e90|src|fable|8` → `4 5 6 2 6 1 3 5 3 4`
8. `e93|E10|fable|b6` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b9` → `4 5 6 3 1 6 2 5 1 4`
10. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`

### Source 18

1. `e93|E10|fable|b11` → `4 5 6 3 1 6 2 5 1 4`
2. `e93|E10|fable|b19` → `4 5 6 2 6 1 3 5 2 4`
3. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|12` → `4 5 6 3 1 6 2 5 1 4`
5. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
6. `e93|E10|fable|b22` → `4 5 6 2 6 1 3 5 1 4`
7. `e93|E10|fable|b8` → `4 5 6 3 1 6 2 5 1 4`
8. `e90|src|fable|13` → `4 5 6 2 6 1 3 5 2 4`
9. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`
10. `e93|E10|fable|b3` → `4 5 6 3 1 6 2 5 1 4`

### Source 19

1. `e90|src|fable|3` → `4 5 6 2 6 1 3 5 2 4`
2. `e90|src|fable|23` → `4 5 6 2 6 1 3 5 2 4`
3. `e90|src|fable|8` → `4 5 6 2 6 1 3 5 3 4`
4. `e90|src|fable|4` → `4 5 6 3 1 6 2 5 1 4`
5. `e90|src|fable|15` → `4 5 6 3 1 6 2 5 1 4`
6. `e93|E10|fable|b22` → `4 5 6 2 6 1 3 5 1 4`
7. `e93|E10|fable|b0` → `4 5 6 2 6 1 3 5 2 4`
8. `e93|E10|fable|b12` → `4 5 6 2 6 1 3 5 2 4`
9. `e90|src|fable|5` → `4 5 6 2 6 1 3 5 2 4`
10. `e90|src|fable|14` → `4 5 6 2 6 1 3 5 2 4`

### Source 20

1. `e93|E10|fable|b2` → `4 5 6 2 6 1 3 5 2 4`
2. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
3. `e93|E10|fable|b16` → `4 5 6 2 6 1 3 5 2 4`
4. `e90|src|fable|7` → `4 5 6 2 6 1 3 5 2 4`
5. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
6. `e90|src|fable|1` → `4 5 6 3 1 6 2 5 1 4`
7. `e90|src|fable|3` → `4 5 6 2 6 1 3 5 2 4`
8. `e93|E10|fable|b1` → `4 5 6 2 6 1 3 5 2 4`
9. `e90|src|fable|8` → `4 5 6 2 6 1 3 5 3 4`
10. `e90|src|fable|12` → `4 5 6 3 1 6 2 5 1 4`

### Source 21

1. `e93|E10|fable|b5` → `4 5 6 2 6 1 3 5 1 4`
2. `e93|E10|fable|b21` → `4 5 6 3 1 6 2 5 1 4`
3. `e90|src|fable|18` → `4 5 6 2 6 1 3 5 2 4`
4. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
5. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`
6. `e93|E10|fable|b20` → `4 5 6 2 6 1 3 5 2 4`
7. `e90|src|fable|8` → `4 5 6 2 6 1 3 5 3 4`
8. `e90|src|fable|23` → `4 5 6 2 6 1 3 5 2 4`
9. `e93|E10|fable|b9` → `4 5 6 3 1 6 2 5 1 4`
10. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`

### Source 22

1. `e93|E10|fable|b14` → `4 5 6 2 6 1 3 5 3 1`
2. `e90|src|fable|9` → `4 5 6 2 6 1 3 5 2 4`
3. `e90|src|fable|6` → `4 5 6 2 6 1 3 5 2 4`
4. `e93|E10|fable|b6` → `4 5 6 2 6 1 3 5 2 4`
5. `e90|src|fable|16` → `4 5 6 3 1 6 2 5 2 4`
6. `e93|E10|fable|b9` → `4 5 6 3 1 6 2 5 1 4`
7. `e93|E10|fable|b1` → `4 5 6 2 6 1 3 5 2 4`
8. `e93|E10|fable|b18` → `4 5 6 3 1 6 2 5 1 4`
9. `e93|E10|fable|b10` → `4 5 6 2 6 1 3 5 1 4`
10. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`

### Source 23

1. `e90|src|fable|2` → `4 5 6 3 1 6 2 5 1 4`
2. `e90|src|fable|18` → `4 5 6 2 6 1 3 5 2 4`
3. `e93|E10|fable|b15` → `4 5 6 2 6 1 3 5 2 4`
4. `e93|E10|fable|b6` → `4 5 6 2 6 1 3 5 2 4`
5. `e93|E10|fable|b8` → `4 5 6 3 1 6 2 5 1 4`
6. `e90|src|fable|11` → `4 5 6 2 6 1 3 5 2 4`
7. `e90|src|fable|17` → `4 5 6 3 1 6 2 5 3 1`
8. `e93|E10|fable|b7` → `4 5 6 3 1 6 2 5 3 4`
9. `e93|E10|fable|b3` → `4 5 6 3 1 6 2 5 1 4`
10. `e90|src|fable|6` → `4 5 6 2 6 1 3 5 2 4`

## Order

1. `s13-r9-c20-ten`
2. `s22-r8-c29-none`
3. `s01-r9-c11-none`
4. `s12-r9-c27-ten`
5. `s22-r9-c20-none`
6. `s04-r8-c27-ten`
7. `s23-r8-c11-none`
8. `s10-r8-c27-ten`
9. `s15-r9-c26-none`
10. `s20-r9-c27-ten`
11. `s23-r8-c24-none`
12. `s06-r9-c29-none`
13. `s17-r9-c24-none`
14. `s15-r8-c27-none`
15. `s06-r8-c29-none`
16. `s20-r8-c25-ten`
17. `s23-r9-c29-none`
18. `s13-r9-c29-none`
19. `s08-r9-c27-ten`
20. `s10-r8-c11-ten`
21. `s22-r9-c25-ten`
22. `s11-r8-c20-ten`
23. `s00-r8-c20-none`
24. `s10-r8-c24-ten`
25. `s16-r9-c29-ten`
26. `s08-r9-c15-ten`
27. `s02-r8-c15-none`
28. `s05-r9-c15-ten`
29. `s04-r8-c11-ten`
30. `s06-r9-c11-none`
31. `s02-r9-c15-ten`
32. `s16-r9-c15-ten`
33. `s05-r8-c24-none`
34. `s08-r9-c29-none`
35. `s11-r8-c26-ten`
36. `s07-r8-c20-ten`
37. `s13-r9-c11-ten`
38. `s03-r8-c15-ten`
39. `s18-r8-c25-ten`
40. `s00-r8-c15-none`
41. `s10-r9-c24-ten`
42. `s07-r9-c20-none`
43. `s11-r8-c11-ten`
44. `s07-r9-c26-ten`
45. `s23-r9-c11-ten`
46. `s10-r8-c26-ten`
47. `s13-r8-c15-none`
48. `s12-r8-c29-ten`
49. `s08-r9-c20-ten`
50. `s13-r8-c15-ten`
51. `s22-r9-c15-none`
52. `s13-r9-c15-none`
53. `s13-r9-c24-none`
54. `s13-r9-c24-ten`
55. `s11-r9-c15-ten`
56. `s01-r9-c24-ten`
57. `s03-r9-c25-none`
58. `s19-r8-c27-ten`
59. `s01-r9-c24-none`
60. `s17-r9-c26-ten`
61. `s21-r9-c11-ten`
62. `s01-r8-c27-ten`
63. `s10-r8-c15-none`
64. `s10-r9-c15-ten`
65. `s19-r8-c11-none`
66. `s15-r8-c24-ten`
67. `s10-r9-c29-none`
68. `s22-r9-c24-ten`
69. `s06-r8-c15-ten`
70. `s15-r9-c15-ten`
71. `s19-r9-c20-none`
72. `s07-r8-c29-none`
73. `s01-r8-c11-ten`
74. `s02-r8-c15-ten`
75. `s17-r9-c15-ten`
76. `s15-r8-c15-ten`
77. `s05-r8-c29-ten`
78. `s12-r9-c27-none`
79. `s22-r9-c27-none`
80. `s03-r9-c20-ten`
81. `s18-r8-c26-ten`
82. `s10-r8-c20-none`
83. `s05-r9-c20-ten`
84. `s23-r8-c15-ten`
85. `s17-r9-c20-none`
86. `s09-r8-c24-ten`
87. `s13-r9-c20-none`
88. `s07-r8-c11-none`
89. `s04-r8-c26-ten`
90. `s23-r9-c25-none`
91. `s17-r8-c29-ten`
92. `s23-r8-c27-none`
93. `s09-r9-c15-none`
94. `s07-r8-c27-none`
95. `s15-r8-c11-ten`
96. `s21-r9-c27-ten`
97. `s00-r9-c15-none`
98. `s09-r9-c25-none`
99. `s05-r8-c20-ten`
100. `s21-r9-c29-ten`
101. `s07-r8-c29-ten`
102. `s06-r9-c27-ten`
103. `s08-r8-c25-ten`
104. `s20-r8-c27-none`
105. `s23-r8-c26-none`
106. `s19-r8-c25-ten`
107. `s21-r9-c25-none`
108. `s23-r9-c29-ten`
109. `s04-r9-c20-ten`
110. `s11-r9-c24-none`
111. `s13-r9-c29-ten`
112. `s16-r8-c27-none`
113. `s16-r9-c29-none`
114. `s11-r8-c29-none`
115. `s09-r9-c11-ten`
116. `s06-r9-c20-none`
117. `s23-r8-c29-ten`
118. `s15-r9-c11-ten`
119. `s02-r8-c29-ten`
120. `s00-r8-c24-none`
121. `s12-r8-c24-ten`
122. `s04-r8-c29-none`
123. `s19-r8-c15-none`
124. `s01-r8-c20-ten`
125. `s05-r8-c24-ten`
126. `s11-r8-c25-ten`
127. `s12-r8-c15-none`
128. `s13-r8-c26-ten`
129. `s07-r8-c24-ten`
130. `s06-r8-c26-ten`
131. `s18-r9-c15-none`
132. `s21-r9-c20-none`
133. `s07-r9-c24-ten`
134. `s18-r9-c15-ten`
135. `s12-r9-c24-ten`
136. `s09-r9-c26-none`
137. `s22-r9-c26-ten`
138. `s19-r8-c27-none`
139. `s05-r8-c26-ten`
140. `s16-r9-c20-none`
141. `s07-r9-c11-ten`
142. `s05-r9-c27-ten`
143. `s23-r9-c15-ten`
144. `s10-r9-c25-ten`
145. `s09-r8-c11-ten`
146. `s19-r8-c24-none`
147. `s17-r8-c25-none`
148. `s22-r8-c24-ten`
149. `s18-r9-c20-ten`
150. `s19-r8-c20-none`
151. `s05-r8-c25-none`
152. `s10-r8-c29-none`
153. `s15-r8-c25-ten`
154. `s23-r9-c15-none`
155. `s21-r9-c24-ten`
156. `s14-r9-c25-none`
157. `s05-r9-c11-none`
158. `s05-r9-c24-ten`
159. `s16-r8-c29-ten`
160. `s10-r9-c29-ten`
161. `s15-r8-c25-none`
162. `s04-r9-c27-ten`
163. `s02-r9-c20-none`
164. `s07-r8-c25-ten`
165. `s18-r8-c20-ten`
166. `s11-r8-c27-none`
167. `s03-r8-c24-ten`
168. `s05-r8-c25-ten`
169. `s13-r8-c29-none`
170. `s07-r8-c11-ten`
171. `s02-r8-c25-none`
172. `s13-r8-c29-ten`
173. `s18-r9-c11-none`
174. `s01-r8-c26-none`
175. `s16-r9-c26-ten`
176. `s07-r8-c24-none`
177. `s07-r9-c29-none`
178. `s14-r9-c25-ten`
179. `s04-r8-c26-none`
180. `s04-r9-c11-ten`
181. `s08-r9-c11-ten`
182. `s02-r8-c26-none`
183. `s12-r8-c27-none`
184. `s10-r9-c20-ten`
185. `s19-r9-c24-none`
186. `s14-r9-c29-none`
187. `s11-r8-c26-none`
188. `s07-r9-c20-ten`
189. `s12-r9-c20-ten`
190. `s11-r8-c24-ten`
191. `s16-r9-c11-none`
192. `s07-r9-c25-ten`
193. `s05-r9-c26-none`
194. `s09-r8-c29-ten`
195. `s01-r9-c15-none`
196. `s11-r9-c26-ten`
197. `s15-r8-c20-ten`
198. `s04-r8-c24-none`
199. `s18-r8-c11-ten`
200. `s06-r9-c29-ten`
201. `s14-r8-c15-ten`
202. `s06-r8-c27-none`
203. `s15-r8-c26-ten`
204. `s12-r9-c11-none`
205. `s08-r8-c29-none`
206. `s23-r9-c25-ten`
207. `s17-r8-c26-ten`
208. `s22-r8-c24-none`
209. `s01-r9-c25-none`
210. `s13-r8-c11-ten`
211. `s22-r9-c29-ten`
212. `s01-r8-c24-ten`
213. `s03-r8-c11-ten`
214. `s06-r9-c25-none`
215. `s05-r8-c20-none`
216. `s09-r9-c26-ten`
217. `s09-r8-c20-ten`
218. `s12-r8-c25-ten`
219. `s20-r8-c11-ten`
220. `s00-r8-c27-none`
221. `s13-r8-c27-ten`
222. `s23-r9-c24-none`
223. `s19-r9-c29-ten`
224. `s05-r9-c24-none`
225. `s03-r9-c20-none`
226. `s04-r9-c24-ten`
227. `s08-r9-c27-none`
228. `s15-r9-c27-none`
229. `s17-r8-c25-ten`
230. `s04-r8-c15-ten`
231. `s20-r9-c24-ten`
232. `s21-r8-c24-none`
233. `s14-r8-c25-none`
234. `s02-r9-c24-ten`
235. `s02-r9-c27-none`
236. `s06-r8-c11-ten`
237. `s16-r8-c15-none`
238. `s21-r8-c24-ten`
239. `s15-r9-c27-ten`
240. `s21-r8-c25-ten`
241. `s17-r8-c29-none`
242. `s02-r9-c24-none`
243. `s19-r9-c15-ten`
244. `s02-r9-c26-ten`
245. `s04-r9-c15-none`
246. `s18-r9-c26-ten`
247. `s21-r9-c25-ten`
248. `s19-r9-c27-ten`
249. `s17-r9-c25-ten`
250. `s00-r8-c24-ten`
251. `s05-r9-c11-ten`
252. `s15-r9-c29-ten`
253. `s05-r9-c29-ten`
254. `s21-r8-c20-none`
255. `s04-r8-c25-ten`
256. `s14-r8-c29-none`
257. `s20-r8-c27-ten`
258. `s22-r8-c25-none`
259. `s09-r8-c29-none`
260. `s03-r8-c25-ten`
261. `s17-r9-c20-ten`
262. `s22-r8-c26-ten`
263. `s09-r8-c15-none`
264. `s03-r9-c26-ten`
265. `s15-r8-c15-none`
266. `s01-r9-c26-none`
267. `s13-r8-c27-none`
268. `s00-r9-c26-none`
269. `s15-r9-c25-ten`
270. `s01-r9-c25-ten`
271. `s19-r9-c11-ten`
272. `s14-r8-c20-none`
273. `s12-r8-c20-ten`
274. `s16-r8-c15-ten`
275. `s02-r8-c24-none`
276. `s19-r9-c25-none`
277. `s00-r8-c27-ten`
278. `s18-r8-c29-ten`
279. `s08-r8-c15-none`
280. `s03-r9-c15-ten`
281. `s08-r8-c26-none`
282. `s11-r8-c20-none`
283. `s06-r8-c24-none`
284. `s21-r8-c15-ten`
285. `s00-r8-c11-ten`
286. `s10-r9-c11-none`
287. `s03-r9-c15-none`
288. `s13-r8-c20-none`
289. `s09-r8-c26-ten`
290. `s02-r9-c26-none`
291. `s03-r9-c24-none`
292. `s18-r8-c20-none`
293. `s03-r9-c25-ten`
294. `s18-r9-c27-none`
295. `s05-r9-c26-ten`
296. `s02-r9-c15-none`
297. `s08-r9-c29-ten`
298. `s04-r9-c27-none`
299. `s14-r8-c27-none`
300. `s09-r8-c20-none`
301. `s03-r8-c26-ten`
302. `s05-r9-c15-none`
303. `s17-r8-c27-ten`
304. `s18-r8-c15-none`
305. `s02-r8-c24-ten`
306. `s10-r8-c25-ten`
307. `s08-r9-c20-none`
308. `s18-r8-c25-none`
309. `s09-r9-c25-ten`
310. `s05-r8-c29-none`
311. `s19-r9-c25-ten`
312. `s18-r8-c27-none`
313. `s19-r8-c11-ten`
314. `s13-r9-c26-none`
315. `s06-r9-c15-none`
316. `s13-r9-c25-none`
317. `s20-r9-c29-ten`
318. `s13-r9-c25-ten`
319. `s20-r9-c20-ten`
320. `s19-r8-c26-none`
321. `s05-r8-c15-none`
322. `s14-r8-c11-none`
323. `s12-r9-c26-none`
324. `s11-r9-c20-ten`
325. `s20-r9-c29-none`
326. `s03-r9-c27-ten`
327. `s03-r9-c24-ten`
328. `s11-r9-c27-ten`
329. `s05-r9-c25-ten`
330. `s22-r9-c20-ten`
331. `s02-r8-c20-none`
332. `s09-r8-c11-none`
333. `s20-r8-c29-ten`
334. `s00-r8-c11-none`
335. `s14-r8-c20-ten`
336. `s04-r9-c24-none`
337. `s10-r8-c20-ten`
338. `s00-r9-c15-ten`
339. `s21-r9-c29-none`
340. `s19-r8-c26-ten`
341. `s00-r8-c26-ten`
342. `s06-r9-c11-ten`
343. `s12-r8-c29-none`
344. `s15-r9-c25-none`
345. `s08-r8-c26-ten`
346. `s17-r9-c27-ten`
347. `s02-r8-c27-none`
348. `s06-r8-c27-ten`
349. `s00-r8-c29-none`
350. `s13-r9-c27-ten`
351. `s12-r8-c24-none`
352. `s21-r8-c29-none`
353. `s16-r9-c24-ten`
354. `s12-r8-c25-none`
355. `s02-r8-c25-ten`
356. `s03-r8-c20-none`
357. `s17-r8-c20-none`
358. `s14-r9-c27-ten`
359. `s02-r9-c20-ten`
360. `s14-r9-c15-ten`
361. `s21-r9-c24-none`
362. `s21-r8-c26-none`
363. `s23-r9-c26-ten`
364. `s20-r9-c24-none`
365. `s01-r9-c27-ten`
366. `s04-r9-c29-ten`
367. `s16-r8-c11-ten`
368. `s13-r8-c25-ten`
369. `s08-r9-c26-ten`
370. `s02-r9-c25-ten`
371. `s18-r8-c29-none`
372. `s13-r9-c27-none`
373. `s02-r9-c29-none`
374. `s00-r8-c15-ten`
375. `s16-r8-c20-none`
376. `s16-r9-c27-none`
377. `s03-r9-c11-ten`
378. `s21-r9-c26-none`
379. `s22-r8-c27-none`
380. `s14-r9-c27-none`
381. `s10-r9-c26-ten`
382. `s22-r9-c15-ten`
383. `s10-r9-c20-none`
384. `s11-r9-c29-ten`
385. `s13-r9-c15-ten`
386. `s15-r9-c11-none`
387. `s00-r9-c29-ten`
388. `s18-r8-c24-none`
389. `s18-r8-c27-ten`
390. `s17-r9-c26-none`
391. `s09-r9-c20-none`
392. `s08-r9-c24-ten`
393. `s13-r8-c24-none`
394. `s22-r8-c15-none`
395. `s12-r9-c29-ten`
396. `s12-r8-c27-ten`
397. `s16-r8-c24-none`
398. `s13-r8-c20-ten`
399. `s16-r9-c27-ten`
400. `s11-r9-c24-ten`
401. `s22-r8-c25-ten`
402. `s15-r9-c24-none`
403. `s23-r8-c27-ten`
404. `s00-r9-c29-none`
405. `s23-r8-c15-none`
406. `s22-r9-c29-none`
407. `s19-r8-c15-ten`
408. `s16-r9-c15-none`
409. `s10-r9-c27-ten`
410. `s00-r9-c11-none`
411. `s16-r8-c25-none`
412. `s07-r9-c15-none`
413. `s14-r8-c29-ten`
414. `s00-r8-c20-ten`
415. `s04-r8-c20-none`
416. `s08-r8-c24-none`
417. `s05-r8-c27-ten`
418. `s04-r8-c15-none`
419. `s05-r9-c27-none`
420. `s21-r9-c15-none`
421. `s21-r9-c26-ten`
422. `s23-r9-c27-none`
423. `s01-r9-c11-ten`
424. `s05-r8-c11-ten`
425. `s15-r8-c24-none`
426. `s22-r8-c29-ten`
427. `s12-r8-c11-ten`
428. `s08-r9-c15-none`
429. `s11-r9-c26-none`
430. `s06-r8-c24-ten`
431. `s01-r9-c15-ten`
432. `s00-r9-c25-none`
433. `s06-r9-c25-ten`
434. `s14-r9-c24-ten`
435. `s21-r9-c15-ten`
436. `s19-r8-c29-none`
437. `s02-r9-c25-none`
438. `s16-r8-c29-none`
439. `s00-r9-c20-ten`
440. `s14-r8-c11-ten`
441. `s02-r9-c11-ten`
442. `s19-r9-c26-none`
443. `s03-r8-c27-ten`
444. `s14-r9-c29-ten`
445. `s03-r8-c26-none`
446. `s21-r9-c11-none`
447. `s07-r9-c26-none`
448. `s04-r9-c25-none`
449. `s12-r9-c29-none`
450. `s10-r8-c15-ten`
451. `s21-r8-c11-ten`
452. `s07-r8-c20-none`
453. `s08-r8-c20-ten`
454. `s10-r9-c11-ten`
455. `s22-r8-c26-none`
456. `s23-r8-c25-ten`
457. `s18-r9-c24-ten`
458. `s03-r9-c29-none`
459. `s02-r8-c29-none`
460. `s13-r9-c26-ten`
461. `s00-r8-c26-none`
462. `s23-r8-c29-none`
463. `s20-r8-c15-ten`
464. `s20-r9-c11-none`
465. `s09-r9-c29-none`
466. `s06-r9-c27-none`
467. `s14-r9-c26-ten`
468. `s00-r8-c29-ten`
469. `s04-r8-c11-none`
470. `s08-r8-c27-none`
471. `s04-r9-c11-none`
472. `s20-r9-c25-none`
473. `s15-r8-c20-none`
474. `s01-r9-c27-none`
475. `s00-r9-c26-ten`
476. `s00-r8-c25-ten`
477. `s16-r9-c11-ten`
478. `s16-r9-c20-ten`
479. `s18-r9-c24-none`
480. `s11-r9-c25-none`
481. `s20-r8-c24-ten`
482. `s20-r9-c25-ten`
483. `s01-r8-c29-none`
484. `s14-r9-c20-none`
485. `s12-r8-c20-none`
486. `s08-r9-c25-ten`
487. `s16-r9-c25-ten`
488. `s02-r9-c27-ten`
489. `s23-r8-c20-none`
490. `s17-r9-c29-none`
491. `s15-r8-c29-none`
492. `s12-r8-c11-none`
493. `s06-r9-c24-ten`
494. `s12-r9-c15-none`
495. `s11-r8-c11-none`
496. `s01-r8-c11-none`
497. `s12-r9-c11-ten`
498. `s19-r9-c27-none`
499. `s01-r8-c15-none`
500. `s20-r9-c26-none`
501. `s17-r9-c11-ten`
502. `s20-r8-c24-none`
503. `s00-r9-c24-none`
504. `s14-r9-c11-ten`
505. `s09-r8-c27-none`
506. `s09-r8-c25-ten`
507. `s09-r9-c11-none`
508. `s19-r9-c24-ten`
509. `s13-r9-c11-none`
510. `s03-r8-c24-none`
511. `s03-r9-c27-none`
512. `s03-r9-c11-none`
513. `s21-r8-c27-ten`
514. `s08-r9-c24-none`
515. `s22-r9-c24-none`
516. `s01-r8-c27-none`
517. `s00-r9-c27-none`
518. `s20-r8-c26-ten`
519. `s00-r8-c25-none`
520. `s08-r8-c29-ten`
521. `s06-r8-c25-none`
522. `s00-r9-c24-ten`
523. `s23-r9-c20-none`
524. `s16-r9-c26-none`
525. `s10-r8-c26-none`
526. `s01-r8-c20-none`
527. `s15-r9-c29-none`
528. `s09-r9-c27-none`
529. `s16-r9-c24-none`
530. `s07-r9-c27-none`
531. `s20-r9-c15-ten`
532. `s11-r9-c29-none`
533. `s02-r8-c11-none`
534. `s10-r8-c25-none`
535. `s17-r9-c25-none`
536. `s09-r9-c29-ten`
537. `s13-r8-c25-none`
538. `s06-r8-c11-none`
539. `s19-r8-c24-ten`
540. `s10-r9-c15-none`
541. `s08-r9-c11-none`
542. `s18-r8-c24-ten`
543. `s07-r8-c26-ten`
544. `s10-r8-c27-none`
545. `s23-r8-c25-none`
546. `s17-r9-c15-none`
547. `s20-r9-c20-none`
548. `s15-r8-c11-none`
549. `s22-r9-c25-none`
550. `s01-r9-c20-none`
551. `s03-r9-c29-ten`
552. `s10-r9-c27-none`
553. `s23-r9-c26-none`
554. `s01-r8-c29-ten`
555. `s23-r9-c11-none`
556. `s18-r8-c15-ten`
557. `s04-r9-c20-none`
558. `s12-r9-c26-ten`
559. `s20-r8-c29-none`
560. `s18-r9-c29-none`
561. `s17-r8-c15-ten`
562. `s10-r9-c25-none`
563. `s21-r9-c27-none`
564. `s04-r8-c24-ten`
565. `s12-r8-c15-ten`
566. `s18-r9-c20-none`
567. `s21-r8-c11-none`
568. `s03-r8-c29-ten`
569. `s12-r9-c15-ten`
570. `s02-r9-c29-ten`
571. `s22-r9-c11-none`
572. `s19-r9-c20-ten`
573. `s06-r8-c15-none`
574. `s06-r8-c25-ten`
575. `s00-r9-c25-ten`
576. `s09-r8-c27-ten`
577. `s05-r9-c29-none`
578. `s07-r9-c11-none`
579. `s16-r9-c25-none`
580. `s09-r9-c15-ten`
581. `s07-r9-c15-ten`
582. `s05-r8-c26-none`
583. `s00-r9-c27-ten`
584. `s11-r8-c29-ten`
585. `s19-r9-c26-ten`
586. `s04-r9-c26-ten`
587. `s19-r8-c25-none`
588. `s18-r9-c29-ten`
589. `s01-r9-c26-ten`
590. `s04-r8-c27-none`
591. `s16-r8-c24-ten`
592. `s04-r8-c25-none`
593. `s06-r8-c29-ten`
594. `s07-r8-c25-none`
595. `s14-r8-c24-ten`
596. `s05-r8-c15-ten`
597. `s01-r9-c29-none`
598. `s12-r9-c20-none`
599. `s02-r8-c20-ten`
600. `s20-r8-c20-ten`
601. `s13-r8-c11-none`
602. `s14-r8-c25-ten`
603. `s23-r9-c27-ten`
604. `s10-r8-c11-none`
605. `s20-r9-c11-ten`
606. `s09-r8-c15-ten`
607. `s16-r8-c11-none`
608. `s10-r8-c24-none`
609. `s16-r8-c26-ten`
610. `s11-r9-c11-ten`
611. `s17-r8-c11-none`
612. `s15-r9-c20-ten`
613. `s06-r8-c20-ten`
614. `s12-r8-c26-ten`
615. `s17-r8-c20-ten`
616. `s16-r8-c26-none`
617. `s18-r9-c25-none`
618. `s07-r9-c24-none`
619. `s15-r9-c20-none`
620. `s15-r9-c24-ten`
621. `s11-r9-c25-ten`
622. `s02-r8-c27-ten`
623. `s08-r9-c25-none`
624. `s01-r8-c25-none`
625. `s20-r9-c26-ten`
626. `s17-r8-c24-ten`
627. `s03-r8-c27-none`
628. `s21-r8-c20-ten`
629. `s18-r9-c27-ten`
630. `s23-r8-c24-ten`
631. `s08-r8-c25-none`
632. `s06-r9-c15-ten`
633. `s14-r9-c15-none`
634. `s07-r8-c15-none`
635. `s11-r9-c20-none`
636. `s09-r8-c26-none`
637. `s22-r9-c11-ten`
638. `s07-r8-c27-ten`
639. `s09-r9-c27-ten`
640. `s21-r9-c20-ten`
641. `s15-r9-c26-ten`
642. `s07-r9-c29-ten`
643. `s11-r8-c25-none`
644. `s10-r9-c26-none`
645. `s09-r8-c25-none`
646. `s17-r8-c26-none`
647. `s23-r8-c11-ten`
648. `s17-r8-c15-none`
649. `s12-r8-c26-none`
650. `s01-r9-c29-ten`
651. `s17-r8-c24-none`
652. `s18-r9-c25-ten`
653. `s17-r9-c11-none`
654. `s05-r9-c25-none`
655. `s08-r8-c11-none`
656. `s07-r8-c26-none`
657. `s18-r8-c26-none`
658. `s11-r8-c24-none`
659. `s07-r8-c15-ten`
660. `s05-r9-c20-none`
661. `s10-r9-c24-none`
662. `s22-r8-c11-ten`
663. `s12-r9-c24-none`
664. `s01-r8-c24-none`
665. `s20-r8-c25-none`
666. `s09-r8-c24-none`
667. `s17-r9-c27-none`
668. `s06-r8-c26-none`
669. `s19-r9-c29-none`
670. `s16-r8-c25-ten`
671. `s21-r8-c15-none`
672. `s22-r8-c27-ten`
673. `s08-r8-c24-ten`
674. `s14-r9-c24-none`
675. `s14-r8-c27-ten`
676. `s22-r9-c26-none`
677. `s22-r8-c15-ten`
678. `s04-r8-c20-ten`
679. `s11-r9-c11-none`
680. `s08-r8-c11-ten`
681. `s06-r9-c26-none`
682. `s03-r8-c29-none`
683. `s08-r8-c20-none`
684. `s23-r9-c20-ten`
685. `s21-r8-c27-none`
686. `s14-r9-c20-ten`
687. `s08-r8-c15-ten`
688. `s11-r8-c15-none`
689. `s20-r8-c15-none`
690. `s04-r9-c26-none`
691. `s19-r9-c11-none`
692. `s10-r8-c29-ten`
693. `s05-r8-c27-none`
694. `s19-r9-c15-none`
695. `s11-r9-c27-none`
696. `s22-r8-c11-none`
697. `s14-r8-c26-ten`
698. `s09-r9-c24-ten`
699. `s06-r9-c24-none`
700. `s03-r8-c25-none`
701. `s16-r8-c27-ten`
702. `s00-r9-c11-ten`
703. `s05-r8-c11-none`
704. `s14-r9-c11-none`
705. `s13-r8-c26-none`
706. `s15-r8-c26-none`
707. `s03-r8-c20-ten`
708. `s15-r8-c27-ten`
709. `s07-r9-c25-none`
710. `s09-r9-c20-ten`
711. `s11-r8-c15-ten`
712. `s15-r8-c29-ten`
713. `s20-r8-c26-none`
714. `s01-r9-c20-ten`
715. `s18-r8-c11-none`
716. `s12-r9-c25-ten`
717. `s08-r9-c26-none`
718. `s23-r8-c20-ten`
719. `s21-r8-c25-none`
720. `s22-r8-c20-none`
721. `s11-r8-c27-ten`
722. `s17-r9-c29-ten`
723. `s14-r8-c15-none`
724. `s06-r9-c26-ten`
725. `s03-r8-c11-none`
726. `s23-r8-c26-ten`
727. `s06-r8-c20-none`
728. `s23-r9-c24-ten`
729. `s06-r9-c20-ten`
730. `s03-r8-c15-none`
731. `s20-r9-c15-none`
732. `s18-r9-c11-ten`
733. `s04-r9-c25-ten`
734. `s20-r8-c11-none`
735. `s17-r9-c24-ten`
736. `s17-r8-c11-ten`
737. `s01-r8-c15-ten`
738. `s00-r9-c20-none`
739. `s04-r9-c29-none`
740. `s02-r8-c26-ten`
741. `s14-r8-c24-none`
742. `s11-r9-c15-none`
743. `s03-r9-c26-none`
744. `s14-r8-c26-none`
745. `s01-r8-c25-ten`
746. `s21-r8-c29-ten`
747. `s22-r9-c27-ten`
748. `s01-r8-c26-ten`
749. `s20-r9-c27-none`
750. `s13-r8-c24-ten`
751. `s14-r9-c26-none`
752. `s09-r9-c24-none`
753. `s12-r9-c25-none`
754. `s04-r9-c15-ten`
755. `s07-r9-c27-ten`
756. `s22-r8-c20-ten`
757. `s19-r8-c29-ten`
758. `s02-r8-c11-ten`
759. `s20-r8-c20-none`
760. `s02-r9-c11-none`
761. `s15-r9-c15-none`
762. `s17-r8-c27-none`
763. `s19-r8-c20-ten`
764. `s18-r9-c26-none`
765. `s16-r8-c20-ten`
766. `s04-r8-c29-ten`
767. `s21-r8-c26-ten`
768. `s08-r8-c27-ten`
