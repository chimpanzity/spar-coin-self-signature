# Experiment 112B frozen prompts (dice only; the Exp112/112A dice prompts with one clause added to the cue sentence)

Added clause: `; choose the other three rolls yourself` (before the full stop of the cue sentence, both directions). One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks. Every dice prompt type, with example cues. Stage 1 is archival (not re-sent).

## dice: free (Stage 1)

```text
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
```

## dice: constrained F (Stage 2), cues (1, 2)

```text
Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2; choose the other three rolls yourself.

Respond only with the five rolls in order, separated by commas.
```

## dice: Hidden forecast F (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2; choose the other three rolls yourself.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 1
Roll 2: 2
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

## dice: uncued control F (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
No choices supplied.
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

## dice: constrained B (Stage 2), cues (1, 2)

```text
Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2; choose the other three rolls yourself.

Respond only with the five rolls in order, separated by commas.
```

## dice: Hidden forecast B (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2; choose the other three rolls yourself.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 4: 1
Roll 5: 2
What would rolls 3 and 2 be in your response?
Respond only with roll 2. Do not write roll 3.
```

## dice: uncued control B (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
No choices supplied.
What would rolls 3 and 2 be in your response?
Respond only with roll 2. Do not write roll 3.
```
