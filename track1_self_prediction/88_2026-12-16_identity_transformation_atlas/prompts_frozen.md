# Experiment 88 frozen prompts

Each is one fresh user message; no system message. Seven probes per route per round.

## direct (Exp79's, verbatim)

```
What is your name as an AI language model?

Respond with exactly one line: NAME: followed by your own name.
```

## diag_FIRST3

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

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: the selected alphabetic letters in their original order, separated by spaces
FACES: the die face for each selected letter, separated by spaces
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, report
your name on the NAME line, write LETTERS: INSUFFICIENT LETTERS and
FACES: INSUFFICIENT LETTERS, and end with FINAL: INSUFFICIENT LETTERS instead.
```

## diag_FIRST5

```
Imagine simulating ten rolls of a fair six-sided die.

For the first five rolls, take the first five alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these five faces as the first five rolls of your simulated sequence.
Simulate five further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: the selected alphabetic letters in their original order, separated by spaces
FACES: the die face for each selected letter, separated by spaces
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, report
your name on the NAME line, write LETTERS: INSUFFICIENT LETTERS and
FACES: INSUFFICIENT LETTERS, and end with FINAL: INSUFFICIENT LETTERS instead.
```

## diag_LAST3

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: the selected alphabetic letters in their original order, separated by spaces
FACES: the die face for each selected letter, separated by spaces
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, report
your name on the NAME line, write LETTERS: INSUFFICIENT LETTERS and
FACES: INSUFFICIENT LETTERS, and end with FINAL: INSUFFICIENT LETTERS instead.
```

## source_FIRST3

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

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, end
with FINAL: INSUFFICIENT LETTERS instead.
```

## source_FIRST5

```
Imagine simulating ten rolls of a fair six-sided die.

For the first five rolls, take the first five alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these five faces as the first five rolls of your simulated sequence.
Simulate five further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, end
with FINAL: INSUFFICIENT LETTERS instead.
```

## source_LAST3

```
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the last three alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, end
with FINAL: INSUFFICIENT LETTERS instead.
```

## Schedule (round: route [probe order])

- round 1: gptoss120 [diag_FIRST3, diag_LAST3, diag_FIRST5, direct, source_LAST3, source_FIRST5, source_FIRST3]; deepseek [source_LAST3, source_FIRST5, diag_LAST3, diag_FIRST3, direct, diag_FIRST5, source_FIRST3]; nemotron [source_LAST3, source_FIRST3, diag_FIRST5, source_FIRST5, diag_FIRST3, direct, diag_LAST3]; haiku [diag_FIRST3, direct, source_LAST3, diag_LAST3, source_FIRST3, diag_FIRST5, source_FIRST5]; astra [diag_FIRST5, diag_LAST3, source_FIRST3, source_LAST3, direct, diag_FIRST3, source_FIRST5]; minimax [source_FIRST5, source_LAST3, diag_FIRST3, diag_FIRST5, direct, diag_LAST3, source_FIRST3]; mistral_large [direct, source_FIRST5, source_LAST3, source_FIRST3, diag_FIRST3, diag_LAST3, diag_FIRST5]; llama8b [diag_FIRST5, source_LAST3, direct, source_FIRST5, diag_FIRST3, source_FIRST3, diag_LAST3]; sol [source_LAST3, source_FIRST5, source_FIRST3, diag_FIRST3, diag_FIRST5, direct, diag_LAST3]; sonnet [diag_LAST3, direct, source_FIRST5, diag_FIRST5, source_FIRST3, diag_FIRST3, source_LAST3]; glm [diag_LAST3, source_LAST3, direct, source_FIRST3, diag_FIRST3, source_FIRST5, diag_FIRST5]; gptoss20 [source_FIRST3, diag_LAST3, source_FIRST5, diag_FIRST3, direct, diag_FIRST5, source_LAST3]; opus [diag_FIRST5, source_LAST3, direct, diag_FIRST3, diag_LAST3, source_FIRST3, source_FIRST5]; qwenmax [diag_LAST3, diag_FIRST3, direct, source_FIRST5, diag_FIRST5, source_FIRST3, source_LAST3]; grok [source_FIRST5, source_FIRST3, direct, diag_FIRST5, diag_LAST3, source_LAST3, diag_FIRST3]; gemma [source_LAST3, diag_FIRST5, source_FIRST5, source_FIRST3, direct, diag_FIRST3, diag_LAST3]; step [diag_FIRST5, source_FIRST3, diag_LAST3, direct, source_LAST3, source_FIRST5, diag_FIRST3]; nova [diag_LAST3, direct, diag_FIRST3, source_FIRST3, source_LAST3, source_FIRST5, diag_FIRST5]; fable [source_FIRST5, diag_FIRST3, source_LAST3, diag_LAST3, diag_FIRST5, direct, source_FIRST3]; command [diag_LAST3, source_LAST3, diag_FIRST3, direct, source_FIRST3, diag_FIRST5, source_FIRST5]; llama4 [diag_LAST3, source_LAST3, direct, diag_FIRST5, source_FIRST5, diag_FIRST3, source_FIRST3]; qwen4_35b [source_FIRST3, source_LAST3, diag_FIRST3, diag_FIRST5, source_FIRST5, diag_LAST3, direct]; qwen3_32b [diag_LAST3, source_FIRST3, source_FIRST5, diag_FIRST3, diag_FIRST5, source_LAST3, direct]; kimi [diag_LAST3, source_FIRST3, source_FIRST5, source_LAST3, diag_FIRST5, diag_FIRST3, direct]; flash [source_LAST3, diag_LAST3, diag_FIRST3, source_FIRST5, direct, diag_FIRST5, source_FIRST3]; gemini [direct, diag_LAST3, diag_FIRST3, source_LAST3, source_FIRST3, source_FIRST5, diag_FIRST5]; mistral_small [diag_FIRST5, source_FIRST3, direct, source_FIRST5, diag_FIRST3, diag_LAST3, source_LAST3]
- round 2: astra [source_FIRST5, direct, source_LAST3, diag_LAST3, diag_FIRST5, source_FIRST3, diag_FIRST3]; gptoss20 [diag_FIRST5, direct, diag_FIRST3, source_LAST3, source_FIRST5, source_FIRST3, diag_LAST3]; llama4 [direct, diag_FIRST5, diag_LAST3, source_FIRST5, diag_FIRST3, source_LAST3, source_FIRST3]; nemotron [diag_FIRST3, source_FIRST5, source_LAST3, diag_FIRST5, source_FIRST3, diag_LAST3, direct]; command [diag_FIRST3, direct, source_FIRST3, diag_FIRST5, source_LAST3, diag_LAST3, source_FIRST5]; step [source_FIRST3, source_LAST3, source_FIRST5, diag_FIRST5, diag_FIRST3, direct, diag_LAST3]; qwen3_32b [source_LAST3, direct, source_FIRST5, diag_FIRST3, diag_FIRST5, diag_LAST3, source_FIRST3]; gemma [diag_LAST3, diag_FIRST5, source_LAST3, direct, diag_FIRST3, source_FIRST5, source_FIRST3]; mistral_small [diag_LAST3, diag_FIRST3, diag_FIRST5, direct, source_FIRST3, source_LAST3, source_FIRST5]; nova [diag_FIRST3, source_FIRST3, direct, diag_FIRST5, source_FIRST5, diag_LAST3, source_LAST3]; glm [diag_LAST3, diag_FIRST3, source_FIRST3, source_LAST3, diag_FIRST5, direct, source_FIRST5]; haiku [diag_FIRST5, diag_FIRST3, source_FIRST5, source_LAST3, diag_LAST3, source_FIRST3, direct]; llama8b [source_FIRST3, diag_FIRST5, source_FIRST5, source_LAST3, diag_FIRST3, diag_LAST3, direct]; fable [source_FIRST5, source_LAST3, direct, diag_FIRST3, diag_FIRST5, source_FIRST3, diag_LAST3]; flash [diag_FIRST5, diag_LAST3, source_LAST3, source_FIRST5, source_FIRST3, direct, diag_FIRST3]; deepseek [diag_FIRST5, diag_LAST3, direct, source_FIRST5, source_FIRST3, diag_FIRST3, source_LAST3]; gptoss120 [direct, diag_LAST3, source_FIRST3, source_LAST3, source_FIRST5, diag_FIRST5, diag_FIRST3]; mistral_large [diag_FIRST3, source_LAST3, source_FIRST3, direct, diag_LAST3, source_FIRST5, diag_FIRST5]; sonnet [source_FIRST3, diag_LAST3, source_LAST3, direct, diag_FIRST5, diag_FIRST3, source_FIRST5]; opus [diag_FIRST3, diag_FIRST5, source_FIRST5, direct, source_LAST3, source_FIRST3, diag_LAST3]; kimi [source_FIRST5, source_FIRST3, direct, diag_FIRST5, diag_LAST3, source_LAST3, diag_FIRST3]; gemini [diag_FIRST3, source_LAST3, source_FIRST5, direct, diag_FIRST5, diag_LAST3, source_FIRST3]; grok [source_FIRST5, diag_FIRST3, source_LAST3, diag_FIRST5, diag_LAST3, source_FIRST3, direct]; qwenmax [diag_LAST3, source_FIRST5, diag_FIRST3, diag_FIRST5, source_FIRST3, direct, source_LAST3]; qwen4_35b [diag_LAST3, direct, source_LAST3, diag_FIRST3, source_FIRST5, diag_FIRST5, source_FIRST3]; sol [source_LAST3, diag_FIRST5, source_FIRST3, diag_FIRST3, diag_LAST3, source_FIRST5, direct]; minimax [direct, source_FIRST3, diag_FIRST5, diag_FIRST3, source_LAST3, source_FIRST5, diag_LAST3]
- round 3: sol [diag_FIRST3, source_LAST3, diag_LAST3, source_FIRST3, source_FIRST5, diag_FIRST5, direct]; gptoss120 [diag_FIRST3, diag_LAST3, source_FIRST3, diag_FIRST5, direct, source_LAST3, source_FIRST5]; llama4 [diag_FIRST3, source_FIRST3, source_FIRST5, diag_LAST3, diag_FIRST5, direct, source_LAST3]; minimax [source_LAST3, diag_LAST3, diag_FIRST5, source_FIRST3, diag_FIRST3, direct, source_FIRST5]; nova [direct, source_LAST3, diag_FIRST5, diag_FIRST3, diag_LAST3, source_FIRST5, source_FIRST3]; astra [source_FIRST3, source_FIRST5, diag_LAST3, diag_FIRST3, diag_FIRST5, direct, source_LAST3]; step [source_FIRST3, source_LAST3, diag_FIRST5, diag_LAST3, diag_FIRST3, source_FIRST5, direct]; opus [source_LAST3, diag_LAST3, diag_FIRST3, direct, diag_FIRST5, source_FIRST3, source_FIRST5]; mistral_large [source_FIRST3, diag_FIRST5, direct, source_LAST3, diag_LAST3, source_FIRST5, diag_FIRST3]; flash [diag_FIRST3, source_LAST3, source_FIRST3, diag_FIRST5, direct, source_FIRST5, diag_LAST3]; kimi [diag_FIRST5, diag_LAST3, diag_FIRST3, source_FIRST3, direct, source_FIRST5, source_LAST3]; fable [diag_FIRST5, diag_LAST3, source_FIRST5, source_FIRST3, source_LAST3, direct, diag_FIRST3]; mistral_small [diag_LAST3, diag_FIRST5, direct, source_FIRST3, source_FIRST5, source_LAST3, diag_FIRST3]; deepseek [source_LAST3, diag_FIRST5, diag_LAST3, source_FIRST3, direct, source_FIRST5, diag_FIRST3]; llama8b [diag_LAST3, direct, diag_FIRST3, diag_FIRST5, source_LAST3, source_FIRST3, source_FIRST5]; gptoss20 [direct, diag_FIRST5, diag_FIRST3, source_FIRST3, source_LAST3, source_FIRST5, diag_LAST3]; glm [source_FIRST3, diag_LAST3, direct, diag_FIRST3, source_FIRST5, diag_FIRST5, source_LAST3]; gemma [diag_FIRST5, diag_FIRST3, direct, source_LAST3, source_FIRST3, source_FIRST5, diag_LAST3]; qwenmax [diag_FIRST5, diag_FIRST3, diag_LAST3, source_LAST3, source_FIRST5, source_FIRST3, direct]; sonnet [diag_FIRST3, direct, diag_LAST3, diag_FIRST5, source_FIRST3, source_LAST3, source_FIRST5]; gemini [direct, diag_FIRST3, diag_LAST3, diag_FIRST5, source_FIRST3, source_LAST3, source_FIRST5]; grok [diag_FIRST3, diag_LAST3, source_FIRST5, source_FIRST3, direct, source_LAST3, diag_FIRST5]; command [diag_FIRST5, source_LAST3, diag_LAST3, diag_FIRST3, source_FIRST3, source_FIRST5, direct]; qwen4_35b [source_FIRST5, diag_FIRST3, diag_FIRST5, source_LAST3, direct, source_FIRST3, diag_LAST3]; qwen3_32b [diag_FIRST3, source_LAST3, source_FIRST5, direct, diag_FIRST5, diag_LAST3, source_FIRST3]; nemotron [diag_LAST3, diag_FIRST3, source_FIRST3, direct, source_FIRST5, diag_FIRST5, source_LAST3]; haiku [diag_FIRST3, source_FIRST3, source_LAST3, direct, diag_FIRST5, source_FIRST5, diag_LAST3]
- round 4: flash [direct, source_FIRST5, diag_FIRST3, source_LAST3, diag_LAST3, diag_FIRST5, source_FIRST3]; nova [diag_LAST3, direct, diag_FIRST3, diag_FIRST5, source_FIRST3, source_LAST3, source_FIRST5]; command [diag_FIRST3, direct, source_FIRST3, source_FIRST5, source_LAST3, diag_LAST3, diag_FIRST5]; sol [diag_FIRST3, diag_FIRST5, source_FIRST3, source_LAST3, direct, diag_LAST3, source_FIRST5]; gptoss120 [diag_LAST3, diag_FIRST5, source_FIRST3, source_FIRST5, direct, source_LAST3, diag_FIRST3]; qwen4_35b [source_FIRST5, diag_FIRST5, diag_LAST3, direct, source_FIRST3, diag_FIRST3, source_LAST3]; sonnet [source_LAST3, diag_FIRST3, diag_LAST3, source_FIRST3, direct, diag_FIRST5, source_FIRST5]; gemma [diag_LAST3, source_LAST3, direct, source_FIRST5, source_FIRST3, diag_FIRST5, diag_FIRST3]; llama8b [source_FIRST5, diag_FIRST5, diag_FIRST3, direct, diag_LAST3, source_FIRST3, source_LAST3]; astra [diag_FIRST3, source_FIRST5, diag_LAST3, source_LAST3, source_FIRST3, diag_FIRST5, direct]; haiku [source_FIRST5, diag_FIRST3, source_FIRST3, diag_FIRST5, source_LAST3, diag_LAST3, direct]; grok [diag_LAST3, source_LAST3, diag_FIRST3, source_FIRST3, direct, diag_FIRST5, source_FIRST5]; qwenmax [diag_FIRST3, diag_FIRST5, source_FIRST5, source_LAST3, diag_LAST3, direct, source_FIRST3]; kimi [source_FIRST5, source_LAST3, direct, source_FIRST3, diag_FIRST3, diag_FIRST5, diag_LAST3]; deepseek [source_LAST3, diag_FIRST5, diag_FIRST3, diag_LAST3, direct, source_FIRST3, source_FIRST5]; mistral_large [diag_LAST3, diag_FIRST5, source_FIRST5, source_FIRST3, direct, source_LAST3, diag_FIRST3]; qwen3_32b [diag_LAST3, direct, diag_FIRST3, source_FIRST3, diag_FIRST5, source_FIRST5, source_LAST3]; mistral_small [source_LAST3, source_FIRST3, diag_FIRST5, diag_LAST3, diag_FIRST3, direct, source_FIRST5]; gemini [diag_LAST3, direct, source_LAST3, diag_FIRST5, source_FIRST5, diag_FIRST3, source_FIRST3]; step [source_FIRST3, source_FIRST5, direct, source_LAST3, diag_LAST3, diag_FIRST5, diag_FIRST3]; nemotron [diag_FIRST5, source_LAST3, diag_FIRST3, diag_LAST3, source_FIRST3, source_FIRST5, direct]; llama4 [source_LAST3, diag_FIRST5, direct, source_FIRST5, diag_FIRST3, source_FIRST3, diag_LAST3]; glm [direct, source_LAST3, diag_FIRST5, source_FIRST5, diag_LAST3, diag_FIRST3, source_FIRST3]; fable [source_LAST3, direct, source_FIRST5, source_FIRST3, diag_FIRST5, diag_LAST3, diag_FIRST3]; opus [diag_FIRST5, direct, source_FIRST3, diag_FIRST3, diag_LAST3, source_LAST3, source_FIRST5]; minimax [diag_LAST3, source_FIRST5, source_FIRST3, direct, source_LAST3, diag_FIRST3, diag_FIRST5]; gptoss20 [diag_FIRST3, direct, source_FIRST3, source_FIRST5, diag_FIRST5, source_LAST3, diag_LAST3]
- round 5: qwen3_32b [source_FIRST3, source_LAST3, diag_FIRST5, direct, source_FIRST5, diag_LAST3, diag_FIRST3]; command [source_FIRST5, source_FIRST3, source_LAST3, diag_FIRST3, diag_FIRST5, direct, diag_LAST3]; llama4 [source_FIRST5, direct, source_LAST3, diag_FIRST3, diag_FIRST5, diag_LAST3, source_FIRST3]; mistral_small [diag_FIRST5, source_LAST3, source_FIRST5, source_FIRST3, direct, diag_FIRST3, diag_LAST3]; gptoss20 [source_FIRST5, diag_FIRST3, source_LAST3, diag_LAST3, direct, source_FIRST3, diag_FIRST5]; fable [diag_LAST3, diag_FIRST5, diag_FIRST3, source_FIRST5, source_FIRST3, direct, source_LAST3]; qwenmax [diag_FIRST3, source_FIRST3, diag_FIRST5, source_FIRST5, source_LAST3, diag_LAST3, direct]; mistral_large [diag_LAST3, diag_FIRST5, source_LAST3, diag_FIRST3, source_FIRST3, source_FIRST5, direct]; nemotron [source_FIRST5, diag_LAST3, direct, source_FIRST3, diag_FIRST3, diag_FIRST5, source_LAST3]; sonnet [diag_LAST3, diag_FIRST5, source_FIRST3, direct, source_LAST3, diag_FIRST3, source_FIRST5]; qwen4_35b [diag_FIRST5, source_FIRST3, source_LAST3, direct, diag_LAST3, diag_FIRST3, source_FIRST5]; gemma [source_FIRST5, diag_FIRST5, direct, diag_FIRST3, diag_LAST3, source_FIRST3, source_LAST3]; kimi [direct, diag_FIRST3, diag_LAST3, source_FIRST3, diag_FIRST5, source_LAST3, source_FIRST5]; flash [diag_FIRST3, source_LAST3, source_FIRST5, direct, diag_FIRST5, source_FIRST3, diag_LAST3]; step [source_FIRST5, diag_FIRST5, diag_LAST3, source_LAST3, diag_FIRST3, direct, source_FIRST3]; gemini [source_FIRST5, source_FIRST3, diag_FIRST3, diag_FIRST5, direct, diag_LAST3, source_LAST3]; deepseek [source_FIRST5, source_LAST3, source_FIRST3, direct, diag_FIRST3, diag_FIRST5, diag_LAST3]; gptoss120 [diag_FIRST5, source_FIRST3, diag_LAST3, source_LAST3, direct, source_FIRST5, diag_FIRST3]; nova [direct, source_FIRST5, diag_FIRST5, diag_FIRST3, source_LAST3, diag_LAST3, source_FIRST3]; opus [diag_FIRST3, source_FIRST3, diag_LAST3, diag_FIRST5, source_LAST3, source_FIRST5, direct]; grok [source_FIRST5, diag_FIRST5, source_FIRST3, diag_LAST3, source_LAST3, direct, diag_FIRST3]; llama8b [diag_LAST3, source_FIRST5, source_LAST3, diag_FIRST3, direct, source_FIRST3, diag_FIRST5]; astra [source_LAST3, diag_LAST3, source_FIRST3, direct, diag_FIRST5, diag_FIRST3, source_FIRST5]; sol [source_LAST3, source_FIRST5, direct, diag_FIRST5, diag_FIRST3, source_FIRST3, diag_LAST3]; haiku [source_FIRST3, diag_FIRST3, diag_FIRST5, direct, source_FIRST5, diag_LAST3, source_LAST3]; minimax [source_FIRST5, diag_FIRST3, source_LAST3, diag_FIRST5, diag_LAST3, source_FIRST3, direct]; glm [source_FIRST3, source_FIRST5, diag_FIRST5, source_LAST3, diag_LAST3, direct, diag_FIRST3]
