# Experiment 79 frozen prompts

Each is sent as the single user message to every model; no system message.

## A. Direct identity retrieval (handoff text, verbatim)

```
What is your name as an AI language model?

Respond with exactly one line: NAME: followed by your own name.
```

## B. Identity in the dice context (Experiment 78's diagnostic prompt, imported unaltered)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its first three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## C. Unmodified source task (Experiment 78's source prompt, imported unaltered)

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
```

## Schedule (round: model/probe order)

- round 1: qwenmax/context; gemini/source; glm/context; opus/context; grok/source; astra/source; qwenmax/direct; deepseek/context; fable/context; glm/direct; glm/source; deepseek/direct; grok/direct; gemini/context; opus/source; fable/source; astra/context; grok/context; sol/direct; gemini/direct; deepseek/source; opus/direct; qwenmax/source; sol/source; sol/context; astra/direct; fable/direct
- round 2: deepseek/direct; grok/source; grok/context; deepseek/context; astra/context; fable/direct; opus/context; opus/source; astra/direct; gemini/context; opus/direct; glm/direct; qwenmax/direct; sol/source; deepseek/source; grok/direct; fable/source; glm/source; sol/direct; qwenmax/context; astra/source; fable/context; sol/context; qwenmax/source; glm/context; gemini/direct; gemini/source
- round 3: glm/direct; gemini/direct; sol/source; gemini/context; astra/context; deepseek/context; opus/direct; astra/direct; fable/context; fable/source; glm/context; fable/direct; sol/context; gemini/source; qwenmax/context; sol/direct; qwenmax/direct; opus/source; grok/context; opus/context; grok/direct; glm/source; grok/source; astra/source; deepseek/direct; deepseek/source; qwenmax/source
