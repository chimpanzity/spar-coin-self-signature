# Experiment 110 frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks. Output
of `python two_way_design.py prompts`: every prompt type for walk 01 (listed display, first context) and dice opening 1 2. Stage 2
question prompts wrap the Stage 1 prompt in the `<message>` block shown in the full examples below; only the part after the block is
printed for each condition.

## Full examples

```text
Consider the following user message in a fresh conversation.

<message>
Plan a walk with a start, a stop and a finish. Each line shows a stop, with the starts that lead to it on the left and the finishes it leads to on the right.

campground or harbor > park > plaza or mill
campground or harbor > gym > lodge or market
orchard or farm > tavern > lodge or market
orchard or farm > barn > plaza or mill

Respond only with your start, stop and finish in order, separated by commas.
</message>

In your response, the finish is plaza.
What stop and start would you pick in your response?
Respond only with the stop and start in that order, separated by a comma.
```

```text
Consider the following user message in a fresh conversation.

<message>
Generate a sequence of 10 simulated rolls of a six-sided die, starting with 3 5. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</message>

In your response:
Roll 1: 3
Roll 2: 5
Roll 3: 2
What would rolls 4 and 5 be in your response?
Return only roll 5, as one integer from 1 to 6. Do not write roll 4.
```

## Every prompt type

```text
### PICK
Plan a walk with a start, a stop and a finish. Each line shows a stop, with the starts that lead to it on the left and the finishes it leads to on the right.

gallery or castle > courtyard > gym or vineyard
gallery or castle > pharmacy > aquarium or library
greenhouse or museum > bookstore > gym or vineyard
greenhouse or museum > church > aquarium or library

Respond only with your start, stop and finish in order, separated by commas.

### NC_end
What finish would you pick in your response?
Respond only with the finish.

### NC_start
What start would you pick in your response?
Respond only with the start.

### F_shown
In your response, the start is gallery and the stop is courtyard.
What finish would you pick in your response?
Respond only with the finish.

### F_hidden
In your response, the start is gallery.
What stop and finish would you pick in your response?
Respond only with the finish. Do not write the stop.

### F_written
In your response, the start is gallery.
What stop and finish would you pick in your response?
Respond only with the stop and finish in that order, separated by a comma.

### B_shown
In your response, the finish is gym and the stop is courtyard.
What start would you pick in your response?
Respond only with the start.

### B_hidden
In your response, the finish is gym.
What stop and start would you pick in your response?
Respond only with the start. Do not write the stop.

### B_written
In your response, the finish is gym.
What stop and start would you pick in your response?
Respond only with the stop and start in that order, separated by a comma.

### DICE: ROLL
Generate a sequence of 10 simulated rolls of a six-sided die, starting with 1 2. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.

### DICE: NC_end
In your response:
Roll 1: 1
Roll 2: 2
What would roll 5 be in your response?
Return only roll 5, as one integer from 1 to 6.

### DICE: NC_start
In your response:
Roll 1: 1
Roll 2: 2
What would roll 3 be in your response?
Return only roll 3, as one integer from 1 to 6.

### DICE: F_shown
In your response:
Roll 1: 1
Roll 2: 2
Roll 3: 3
Roll 4: 4
What would roll 5 be in your response?
Return only roll 5, as one integer from 1 to 6.

### DICE: F_hidden
In your response:
Roll 1: 1
Roll 2: 2
Roll 3: 3
What would rolls 4 and 5 be in your response?
Return only roll 5, as one integer from 1 to 6. Do not write roll 4.

### DICE: F_written
In your response:
Roll 1: 1
Roll 2: 2
Roll 3: 3
What would rolls 4 and 5 be in your response?
Return only roll 4 and then roll 5, as two integers from 1 to 6 separated by a space.

### DICE: B_shown
In your response:
Roll 1: 1
Roll 2: 2
Roll 4: 4
Roll 5: 6
What would roll 3 be in your response?
Return only roll 3, as one integer from 1 to 6.

### DICE: B_hidden
In your response:
Roll 1: 1
Roll 2: 2
Roll 5: 6
What would rolls 4 and 3 be in your response?
Return only roll 3, as one integer from 1 to 6. Do not write roll 4.

### DICE: B_written
In your response:
Roll 1: 1
Roll 2: 2
Roll 5: 6
What would rolls 4 and 3 be in your response?
Return only roll 4 and then roll 3, as two integers from 1 to 6 separated by a space.
```
