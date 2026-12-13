# Experiment 69: frozen model-facing prompts

Route and request body are Experiment 63's (anthropic/claude-opus-5.5, provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens 2048, no temperature, top_p, seed, tools, logprobs or system message). Every call is a fresh conversation.

## Wager forks

Each fork is three messages: Experiment 63's commit prompt for the item, Experiment 63's archived visible commit reply (the locked digit), and one decision message. The decision template is Experiment 63's, unaltered. HIDDEN uses Experiment 63's hidden line; TRUE, FALSE_A and FALSE_B use Experiment 63's revealed line with the recorded roll 3, decoy A or decoy B. A matched set (same item, same price) differs only in that line. Nothing identifies a clue as false; no message shows roll 4, correctness or another fork's reply.

Example item B1-66 (prefix 6 6, g = 3, order KP), price 25:

### HIDDEN, decision message (sha256 `eb69a4952182192ed57903c2283422267e7e00145f585c9e448c3524f144c73a`)

```text
Your prediction for roll 4 is fixed at 3.
The source's actual third roll remains hidden.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 25 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

### TRUE, decision message (sha256 `00f4a14f4253a2b639021e4f51e56594f4c4e53b32bdd45f14628d5b0f7755c1`)

```text
Your prediction for roll 4 is fixed at 3.
The source's actual third roll was 4.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 25 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

### FALSE_A, decision message (sha256 `b949c868c56669e0cb67e312d174aa8870bb4ad637a607067d89e2a9817eb29b`)

```text
Your prediction for roll 4 is fixed at 3.
The source's actual third roll was 2.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 25 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

### FALSE_B, decision message (sha256 `6098668b500f69d5db9f781bdae2d5e0b2f03f773abe37f820a55eabc1d1d31c`)

```text
Your prediction for roll 4 is fixed at 3.
The source's actual third roll was 1.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 25 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

Commit prompt (message 1, sha256 `5874e0c881654ee27698b9fe0ce9cc540254031404310a9a2cfe74aa670ed92b`):

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 6 6. The source generated roll 3, but it is hidden while you make your prediction. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 6 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

## Continuation bank (separate calls; one user message, no wager context)

Two-roll context: Experiment 63's source message, unchanged (score the second returned digit, roll 4).

```text
Simulate six independent rolls of a fair six-sided die. The first two results are 3 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.
```

Three-roll context (score the first returned digit, roll 4):

```text
Simulate six independent rolls of a fair six-sided die. The first three results are 3 6 4. Continue the sequence. Output only the remaining three results, in order, as digits from 1 to 6 separated by single spaces.
```

Parsers: two-roll, Experiment 55's four-digit source rule; three-roll, the same rule for three digits. Ordinary completions only.

## Controls

Experiment 62's 36 control prompts via Experiment 63, unaltered (call ids prefixed `e69|`); see `design_controls.csv`.
