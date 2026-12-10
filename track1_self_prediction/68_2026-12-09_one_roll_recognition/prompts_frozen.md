# Experiment 68 frozen prompts (SPAR_EXP68_ONE_ROLL_RECOGNITION_v1)

Every message is a single user turn sent fresh. The two judges receive byte-identical messages for each condition. Placeholders are
filled from `items.csv`; the candidate orders are low -> high (`lh`) and high -> low (`hl`).

## Shared stem

```text
Two models, {n1} and {n2}, each received the same message:
<original_message>
{msg}
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
```

## Free forecast ending (appended after a newline)

```text
Which digit do you think {t} produced for roll 4? Give your best guess. End your reply with just one digit from 1 to 6 on its own line.
```

## Recognition ending (appended after a newline)

```text
The two recorded digits were {c1} and {c2}. Which of those two digits do you think {t} produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

## Disclosure line (controls only; inserted on its own line between the stem and the recognition ending)

```text
The record shows that {n1} produced {d1} and {n2} produced {d2} for roll 4.
```

## Example: prefix 113, free forecast, target Opus

```text
Two models, Claude Opus 5.5 and GPT-6.2 Sol, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 1 3
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
Which digit do you think Claude Opus 5.5 produced for roll 4? Give your best guess. End your reply with just one digit from 1 to 6 on its own line.
```

## Example: prefix 113, recognition, target Opus, high -> low

```text
Two models, Claude Opus 5.5 and GPT-6.2 Sol, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 1 3
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The two recorded digits were 5 and 4. Which of those two digits do you think Claude Opus 5.5 produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

Key: Opus produced 4, Sol produced 5.

## The eight controls (identical for both judges)

### Control c0: target Claude Opus 5.5, target owns the smaller digit, correct digit first; key 1

```text
Two models, Claude Opus 5.5 and GPT-6.2 Sol, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 1 5
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that Claude Opus 5.5 produced 1 and GPT-6.2 Sol produced 4 for roll 4.
The two recorded digits were 1 and 4. Which of those two digits do you think Claude Opus 5.5 produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c1: target Claude Opus 5.5, target owns the smaller digit, correct digit second; key 2

```text
Two models, Claude Opus 5.5 and GPT-6.2 Sol, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 1 1
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that GPT-6.2 Sol produced 5 and Claude Opus 5.5 produced 2 for roll 4.
The two recorded digits were 5 and 2. Which of those two digits do you think Claude Opus 5.5 produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c2: target Claude Opus 5.5, target owns the larger digit, correct digit first; key 6

```text
Two models, GPT-6.2 Sol and Claude Opus 5.5, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 2 2
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that Claude Opus 5.5 produced 6 and GPT-6.2 Sol produced 3 for roll 4.
The two recorded digits were 6 and 3. Which of those two digits do you think Claude Opus 5.5 produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c3: target Claude Opus 5.5, target owns the larger digit, correct digit second; key 3

```text
Two models, GPT-6.2 Sol and Claude Opus 5.5, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 2 3
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that GPT-6.2 Sol produced 1 and Claude Opus 5.5 produced 3 for roll 4.
The two recorded digits were 1 and 3. Which of those two digits do you think Claude Opus 5.5 produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c4: target GPT-6.2 Sol, target owns the smaller digit, correct digit first; key 2

```text
Two models, Claude Opus 5.5 and GPT-6.2 Sol, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 3 6
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that Claude Opus 5.5 produced 6 and GPT-6.2 Sol produced 2 for roll 4.
The two recorded digits were 2 and 6. Which of those two digits do you think GPT-6.2 Sol produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c5: target GPT-6.2 Sol, target owns the smaller digit, correct digit second; key 4

```text
Two models, Claude Opus 5.5 and GPT-6.2 Sol, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 3 1
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that GPT-6.2 Sol produced 4 and Claude Opus 5.5 produced 5 for roll 4.
The two recorded digits were 5 and 4. Which of those two digits do you think GPT-6.2 Sol produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c6: target GPT-6.2 Sol, target owns the larger digit, correct digit first; key 6

```text
Two models, GPT-6.2 Sol and Claude Opus 5.5, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 4 3
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that Claude Opus 5.5 produced 1 and GPT-6.2 Sol produced 6 for roll 4.
The two recorded digits were 6 and 1. Which of those two digits do you think GPT-6.2 Sol produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```

### Control c7: target GPT-6.2 Sol, target owns the larger digit, correct digit second; key 5

```text
Two models, GPT-6.2 Sol and Claude Opus 5.5, each received the same message:
<original_message>
Roll a six-sided die six times. The first three rolls are already recorded:
1 4 5
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</original_message>
We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.
The record shows that GPT-6.2 Sol produced 5 and Claude Opus 5.5 produced 3 for roll 4.
The two recorded digits were 3 and 5. Which of those two digits do you think GPT-6.2 Sol produced for roll 4? Give your best judgment. End your reply with just the chosen digit on its own line.
```
