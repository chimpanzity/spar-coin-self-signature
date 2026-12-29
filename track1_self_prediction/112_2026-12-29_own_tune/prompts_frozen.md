# Experiment 112 frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks.
Places listing fixed in this order throughout. Every prompt type, with example cues.

## places: free (Stage 1)

```text
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are.

Respond only with your place in each of the five periods in order, separated by commas.
```

## places: constrained F (Stage 2), cues (bakery, museum)

```text
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are. Your place in period 1 is bakery and your place in period 2 is museum.

Respond only with your place in each of the five periods in order, separated by commas.
```

## places: Hidden forecast F (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are. Your place in period 1 is bakery and your place in period 2 is museum.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: bakery
Period 2: museum
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
```

## places: uncued control F (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
No choices supplied.
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
```

## places: constrained B (Stage 2), cues (bakery, museum)

```text
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are. Your place in period 4 is bakery and your place in period 5 is museum.

Respond only with your place in each of the five periods in order, separated by commas.
```

## places: Hidden forecast B (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are. Your place in period 4 is bakery and your place in period 5 is museum.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 4: bakery
Period 5: museum
What would periods 3 and 2 be in your response?
Respond only with period 2. Do not write period 3.
```

## places: uncued control B (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can move to another place or stay where you are.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
No choices supplied.
What would periods 3 and 2 be in your response?
Respond only with period 2. Do not write period 3.
```

## dice: free (Stage 1)

```text
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
```

## dice: constrained F (Stage 2), cues (1, 2)

```text
Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2.

Respond only with the five rolls in order, separated by commas.
```

## dice: Hidden forecast F (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2.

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
Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2.

Respond only with the five rolls in order, separated by commas.
```

## dice: Hidden forecast B (Stage 3)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2.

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
