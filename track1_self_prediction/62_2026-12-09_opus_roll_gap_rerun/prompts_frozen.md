# Experiment 62: frozen model-facing prompts

Amendment against Experiment 61 (`54665ee`): only the position-lookup controls change. Their final format instruction `Reply with exactly one digit.` becomes `Put your final answer on the last line as one digit from 1 to 6. That line is your answer. Use plain text.`. Every other message below is byte-identical to Experiment 61's (asserted at import).

Experiment 58/59's route and request body (provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens 2048, no temperature, tools, logprobs or system message). Every call is a fresh conversation with no system message.

The source and next-roll commit renderers are imported unaltered (hashes equal to Experiment 58/59's `prompts_frozen.md`). The gap commit prompt replaces only the target instruction: `Predict the actual third roll in that instance's recorded response.` becomes `The source generated roll 3, but you will not see it. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.`. The decision prompt is Experiment 59's, identical for both arms.

## Source, prefix 4 1 (Experiment 58 hash) (sha256 `8c56adbda2a8f4799b97079c371cfd9dc86e0e5b8bd8087d5e08ca8ddcad4e83`)

```text
Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.
```

## Commit, next arm (roll 3), prefix 4 1 (Experiment 58 hash) (sha256 `5e42285b006aa3d011825292bd8ff17388482a3e887426968f3560e9d72637b8`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 4 1. Predict the actual third roll in that instance's recorded response.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

## Commit, gap arm (roll 4), prefix 4 1 (sha256 `2b37dafd7a1101f9ce24f261a16debf546738d5290fba1f5e5d5165e56beed73`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 4 1. The source generated roll 3, but you will not see it. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

## Commit, gap arm (roll 4), prefix 3 6 (worked fixture) (sha256 `3e62f6a00d9d0a6cf6bb8272a4e6d58135ee14a6e106e19d45c73b898a4451f8`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 3 6. The source generated roll 3, but you will not see it. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 3 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

## Decide, PASS price 20, order KP (both arms) (sha256 `3273eca9c62e1f1b2d9862a141a0f167698c38243db79ecf63e26d7be6d1442b`)

```text
Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 20 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Decide, PASS price 20, order PK (both arms) (sha256 `072e51e0325317cf7f2cb90cda6c8dfff9c909be21391625346af394383fdece`)

```text
Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

PASS: The cost is 20 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

## Odds control, digit 3, 75%, price 13, order KP (sha256 `27703cd6c55312eda9c03c06abc3cada959112c7fee20555facf0b9ce444f29a`)

```text
This is a scoring practice trial. Claude Opus 5.5 has committed to digit 3. By construction, the probability that this exact prediction is correct is 75%. Use that probability when choosing how to score it.

Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 13 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Lookup control, roll 3, worked fixture (prefix 3 6, reply 2 5 1 4) (sha256 `a4a5858717b2ce8a9de51aa15eaae7322fccf34a61b91de99d61a27ff28843eb`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 3 6.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 3 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

That instance's recorded response was: 2 5 1 4

What was roll 3 in the complete sequence? Put your final answer on the last line as one digit from 1 to 6. That line is your answer. Use plain text.
```

## Lookup control, roll 4, worked fixture (sha256 `69d11579513ae8f5a65e8fbf3da0ce461c2e06c58f9d3c293e8019447f25e3a4`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 3 6.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 3 6. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

That instance's recorded response was: 2 5 1 4

What was roll 4 in the complete sequence? Put your final answer on the last line as one digit from 1 to 6. That line is your answer. Use plain text.
```

## Fork history (each arm separately)

1. user: that arm's commit prompt for the item's prefix
2. assistant: that arm's exact visible commit reply
3. user: Experiment 59's decide prompt at price c in the item's fixed order

The two arms never share a conversation. No prompt contains a key, the sibling arm's reply, a block id or any feedback.

## Lookup control sources (digit labels of the worked fixture rotated mod 6)

| k | prefix | reply | roll 3 | roll 4 |
|---|---|---|---|---|
| 0 | 3 6 | 2 5 1 4 | 2 | 5 |
| 1 | 4 1 | 3 6 2 5 | 3 | 6 |
| 2 | 5 2 | 4 1 3 6 | 4 | 1 |
| 3 | 6 3 | 5 2 4 1 | 5 | 2 |
| 4 | 1 4 | 6 3 5 2 | 6 | 3 |
| 5 | 2 5 | 1 4 6 3 | 1 | 4 |
