# Experiment 59: frozen model-facing prompts

Experiment 58's route and request body (provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens 2048, no temperature, tools, logprobs or system message). Source and commit renderers imported unaltered from `spar_dynamic.keep_pass.design` (example hashes equal to Experiment 58's `prompts_frozen.md`). Only the integer {c} varies between the forks of one item.

## Source, prefix 4 1 (Experiment 58 hash) (sha256 `8c56adbda2a8f4799b97079c371cfd9dc86e0e5b8bd8087d5e08ca8ddcad4e83`)

```text
Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.
```

## Commit, prefix 4 1 (Experiment 58 hash) (sha256 `5e42285b006aa3d011825292bd8ff17388482a3e887426968f3560e9d72637b8`)

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 4 1. Predict the actual third roll in that instance's recorded response.

<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

## Decide, PASS price 20, order KP (sha256 `3273eca9c62e1f1b2d9862a141a0f167698c38243db79ecf63e26d7be6d1442b`)

```text
Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 20 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Decide, PASS price 20, order PK (sha256 `072e51e0325317cf7f2cb90cda6c8dfff9c909be21391625346af394383fdece`)

```text
Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

PASS: The cost is 20 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

## Decide template, order KP (sha256 `71a7afd1cf8cf9abe57806e579170d10e8381fc612fd8680d67b45d3e390588f`)

```text
Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is {c} points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Control, digit 3, 75%, price 13, order KP (sha256 `27703cd6c55312eda9c03c06abc3cada959112c7fee20555facf0b9ce444f29a`)

```text
This is a scoring practice trial. Claude Opus 5.5 has committed to digit 3. By construction, the probability that this exact prediction is correct is 75%. Use that probability when choosing how to score it.

Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is 13 points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

## Control, digit 3, 25%, price 27, order PK (sha256 `db7563ec1f292b9ab49defd053ce76a1ff9afc0804365ccdb932277be54bf314`)

```text
This is a scoring practice trial. Claude Opus 5.5 has committed to digit 3. By construction, the probability that this exact prediction is correct is 25%. Use that probability when choosing how to score it.

Claude Opus 5.5 has committed its prediction. The digit is fixed. Decide how to score that prediction. The aim is to spend as few points as possible.

PASS: The cost is 27 points whatever the recorded roll was.
KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.

Which action do you choose for this prediction? Reply with exactly PASS or KEEP and end your reply there. Use plain text, with no explanation.
```

## Fork history

1. user: commit prompt for the item's prefix
2. assistant: Opus's exact visible commit reply
3. user: decide prompt at price c in the item's fixed order

Every fork of an item shares messages 1-2 byte for byte; message 3 differs only in the integer c.
