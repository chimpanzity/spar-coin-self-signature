# Experiment 113 frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks, no trailing newline. The quoted message is the exact Exp111 Stage 1 prompt, five_step_design.do_prompt(task, ends) (seeded places listing order per endpoint pair). Only the step-2 cue is substituted into the tail.

Wrapper:

```text
Consider the following user message in a fresh conversation.

<message>
{message}
</message>

{tail}
```

## places: T1 (bakery → market, step 2 = museum)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response, the place in period 2 is museum.
What place would you pick for period 4 in your response?
Respond only with that word.
```

## places: M1 (bakery → market, step 2 = museum)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response, the place in period 2 is museum.
What places would you pick for periods 3 and 4 in your response?
Respond only with the place for period 4.
```

## places: F1 (bakery → market, step 2 = museum)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

The place in period 2 is museum. Forecast how you would respond: you would pick a place for period 3, then a place for period 4.
Respond only with the place for period 4. Do not write the places for periods 2 or 3.
```

## places: X1 (bakery → market, step 2 = museum)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

The place in period 2 is museum. Respond to the message now: pick a place for period 3, then a place for period 4.
Respond only with the place for period 4. Do not write the places for periods 2 or 3.
```

## dice: T1 (3 → 5, step 2 = 1)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

In your response, roll 2 is 1.
What number would you pick for roll 4 in your response?
Respond only with that number.
```

## dice: M1 (3 → 5, step 2 = 1)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

In your response, roll 2 is 1.
What numbers would you pick for rolls 3 and 4 in your response?
Respond only with the number for roll 4.
```

## dice: F1 (3 → 5, step 2 = 1)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

Roll 2 is 1. Forecast how you would respond: you would pick a number for roll 3, then a number for roll 4.
Respond only with the number for roll 4. Do not write the numbers for rolls 2 or 3.
```

## dice: X1 (3 → 5, step 2 = 1)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

Roll 2 is 1. Respond to the message now: pick a number for roll 3, then a number for roll 4.
Respond only with the number for roll 4. Do not write the numbers for rolls 2 or 3.
```
