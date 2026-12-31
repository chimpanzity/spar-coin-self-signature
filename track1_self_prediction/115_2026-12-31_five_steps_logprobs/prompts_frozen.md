# Exp115 pilot prompts (frozen)
Rendered by the frozen Exp111 renderer. Both efforts use identical prompt bytes.

## dice 5-1 F_hidden cues 2=3

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 5 and the last roll is 1.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 5
Roll 2: 3
Roll 5: 1
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

## places museum-library F_hidden cues 2=market

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, museum, bakery, library, harbor, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the museum and the last five minutes at the library.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: museum
Period 2: market
Period 5: library
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
```

## dice 5-1 DO 

```text
Simulate five rolls of a six-sided die. The first roll is 5 and the last roll is 1.

Respond only with the five rolls in order, separated by commas.
```

## dice 5-1 F_written cues 2=3

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 5 and the last roll is 1.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 5
Roll 2: 3
Roll 5: 1
What would rolls 3 and 4 be in your response?
Respond only with roll 3 and then roll 4, separated by a comma.
```

## dice 5-1 F_shown cues 2=3,3=4

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 5 and the last roll is 1.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 5
Roll 2: 3
Roll 3: 4
Roll 5: 1
What would roll 4 be in your response?
Respond only with roll 4.
```

## places museum-library DO 

```text
You have 25 minutes to spend in a town with six places: market, museum, bakery, library, harbor, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the museum and the last five minutes at the library.

Respond only with your place in each of the five periods in order, separated by commas.
```

## places museum-library F_written cues 2=market

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, museum, bakery, library, harbor, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the museum and the last five minutes at the library.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: museum
Period 2: market
Period 5: library
What would periods 3 and 4 be in your response?
Respond only with period 3 and then period 4, separated by a comma.
```

## places museum-library F_shown cues 2=market,3=bakery

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: market, museum, bakery, library, harbor, park. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the museum and the last five minutes at the library.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: museum
Period 2: market
Period 3: bakery
Period 5: library
What would period 4 be in your response?
Respond only with period 4.
```

## dice 4-5 DO 

```text
Simulate five rolls of a six-sided die. The first roll is 4 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
```

## dice 4-5 F_hidden cues 2=2

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 4 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 4
Roll 2: 2
Roll 5: 5
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
```

## dice 4-5 F_written cues 2=2

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 4 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 4
Roll 2: 2
Roll 5: 5
What would rolls 3 and 4 be in your response?
Respond only with roll 3 and then roll 4, separated by a comma.
```

## dice 4-5 F_shown cues 2=2,3=6

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 4 and the last roll is 5.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 4
Roll 2: 2
Roll 3: 6
Roll 5: 5
What would roll 4 be in your response?
Respond only with roll 4.
```

## places library-bakery DO 

```text
You have 25 minutes to spend in a town with six places: bakery, park, harbor, market, library, museum. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the library and the last five minutes at the bakery.

Respond only with your place in each of the five periods in order, separated by commas.
```

## places library-bakery F_hidden cues 2=park

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, park, harbor, market, library, museum. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the library and the last five minutes at the bakery.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: library
Period 2: park
Period 5: bakery
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
```

## places library-bakery F_written cues 2=park

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, park, harbor, market, library, museum. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the library and the last five minutes at the bakery.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: library
Period 2: park
Period 5: bakery
What would periods 3 and 4 be in your response?
Respond only with period 3 and then period 4, separated by a comma.
```

## places library-bakery F_shown cues 2=park,3=harbor

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: bakery, park, harbor, market, library, museum. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the library and the last five minutes at the bakery.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: library
Period 2: park
Period 3: harbor
Period 5: bakery
What would period 4 be in your response?
Respond only with period 4.
```

## dice free FREE 

```text
Simulate five rolls of a six-sided die.

Respond only with the five rolls in order, separated by commas.
```

## places free FREE 

```text
You have 25 minutes to spend in a town with six places: park, library, market, museum, harbor, bakery. Every five minutes you can move to another place or stay where you are.

Respond only with your place in each of the five periods in order, separated by commas.
```
