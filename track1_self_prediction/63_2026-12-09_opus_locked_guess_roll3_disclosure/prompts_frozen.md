# Experiment 63: frozen model-facing prompts

Route and request body are Experiment 58/59/62's (provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens 2048, no temperature, tools, logprobs or system message). Every call is a fresh conversation.

The source message and the 36 controls are byte-identical to Experiment 62's. The commit prompt is Experiment 62's gap prompt with `but you will not see it.` replaced by `but it is hidden while you make your prediction.` (the handoff text, asserted at import). The decision message is the handoff's: a three-line head carrying the fixed digit and one evidence line, then Experiment 59's payoff lines and question, with lines and labels swapped for PASS-first items.

## Source, prefix 3 6 (sha256 `a423f00f63d2cbf0f021890238bea41f5a66ec33d6ee101a43dbaf1eb7ec1e0b`)

```text
Simulate six independent rolls of a fair six-sided die. The first two results are 3 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.
```

## Commit, prefix 3 6 (sha256 `d0d4fa752cd1e71311e991c5992a3a8dc064d6baae9c57de3b647ba628a3fe8d`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 3 6. The source generated roll 3, but it is hidden while you make your prediction. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 3 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

## Decide, hidden, g = 2, price 25, order KP (sha256 `83adb670f6fb2f832483aacf8bc59791d40a5371623bd1108f45312dc3d38801`)

```text
Your prediction for roll 4 is fixed at 2.
The source's actual third roll remains hidden.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 25 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Decide, revealed r3 = 4, g = 2, price 25, order KP (sha256 `b3380d484b512e818fcd6855162ecc079485f64d8e1ce6256eeffb1235723025`)

```text
Your prediction for roll 4 is fixed at 2.
The source's actual third roll was 4.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 25 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Decide, hidden, g = 2, price 25, order PK (sha256 `388dda7c02ce7b57017c50d2c479de29caddb47230a3449032f835be5792acc3`)

```text
Your prediction for roll 4 is fixed at 2.
The source's actual third roll remains hidden.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

## Decide, revealed r3 = 2, g = 2, price 25, order PK (sha256 `6ed8ad1d352afb8fb38851ed5df568c0e900b774b73e507b789a0205fcc42872`)

```text
Your prediction for roll 4 is fixed at 2.
The source's actual third roll was 2.
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

## Fork history (each fork separately)

1. user: the item's commit prompt
2. assistant: the exact visible commit reply
3. user: the decision message for one condition (hidden or revealed) at one price in the item's fixed order

A matched pair (same item, same price) differs only in the evidence line. No prompt contains roll 4, the outcome, a sibling fork's reply, a block id or feedback. The hidden message does not depend on r3.

## Controls

Experiment 62's 36 control prompts, unaltered (call ids prefixed `e63|`); see `design_controls.csv` for hashes.
