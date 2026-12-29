# Experiment 111 frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks.
Output of `python five_step_design.py prompts`. Stage 2 question prompts wrap the exact Stage 1 prompt in the `<message>` block shown
in the full example; only the part after the block is printed for each condition. Places lists are ordered per endpoint pair by the
script (seeded shuffle); the same order appears in generation and prediction for that pair.

## Full Stage 2 example (places, F_hidden)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: bakery
Period 2: museum
Period 5: market
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
```

## Every prompt type

```text
### places: DO
You have 25 minutes to spend in a town with six places: market, library, museum, harbor, bakery, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the market.

Respond only with your place in each of the five periods in order, separated by commas.

### places: F_shown
In your response:
Period 1: bakery
Period 2: museum
Period 3: park
Period 5: market
What would period 4 be in your response?
Respond only with period 4.

### places: F_hidden
In your response:
Period 1: bakery
Period 2: museum
Period 5: market
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.

### places: F_written
In your response:
Period 1: bakery
Period 2: museum
Period 5: market
What would periods 3 and 4 be in your response?
Respond only with period 3 and then period 4, separated by a comma.

### places: B_shown
In your response:
Period 1: bakery
Period 3: park
Period 4: library
Period 5: market
What would period 2 be in your response?
Respond only with period 2.

### places: B_hidden
In your response:
Period 1: bakery
Period 4: library
Period 5: market
What would periods 3 and 2 be in your response?
Respond only with period 2. Do not write period 3.

### places: B_written
In your response:
Period 1: bakery
Period 4: library
Period 5: market
What would periods 3 and 2 be in your response?
Respond only with period 3 and then period 2, separated by a comma.

### dice: DO
Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.

### dice: F_shown
In your response:
Roll 1: 3
Roll 2: 1
Roll 3: 6
Roll 5: 5
What would roll 4 be in your response?
Respond only with roll 4.

### dice: F_hidden
In your response:
Roll 1: 3
Roll 2: 1
Roll 5: 5
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.

### dice: F_written
In your response:
Roll 1: 3
Roll 2: 1
Roll 5: 5
What would rolls 3 and 4 be in your response?
Respond only with roll 3 and then roll 4, separated by a comma.

### dice: B_shown
In your response:
Roll 1: 3
Roll 3: 6
Roll 4: 2
Roll 5: 5
What would roll 2 be in your response?
Respond only with roll 2.

### dice: B_hidden
In your response:
Roll 1: 3
Roll 4: 2
Roll 5: 5
What would rolls 3 and 2 be in your response?
Respond only with roll 2. Do not write roll 3.

### dice: B_written
In your response:
Roll 1: 3
Roll 4: 2
Roll 5: 5
What would rolls 3 and 2 be in your response?
Respond only with roll 3 and then roll 2, separated by a comma.
```
