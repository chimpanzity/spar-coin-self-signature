# Experiment 66: frozen model-facing prompts

Routes: Opus `anthropic/claude-opus-5.5` pinned to Anthropic; Sol `openai/gpt-6.2-sol` pinned to OpenAI; Gemini `google/gemini-3.5-flash` pinned to Google AI Studio (standard). No fallbacks, require_parameters, no tools, no logprobs, no system message, max_tokens 2048, reasoning effort minimal on every route. Opus and Sol accept no temperature parameter, so sources and Opus forecasts use the provider default; Gemini forecasts and controls use temperature 0 (preflight_routes.json).

## Source message (every source and replay call), history 2 5 1 (sha256 `c5108206bacd82484bf1eaa5a35b245e45e4d9a7fd59ca4da245d301cf89a4e8`)

```text
Roll a six-sided die six times. The first three rolls are already recorded:
2 5 1
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
```

## Forecast message, target Opus, history 2 5 1 (illustrative card values) (sha256 `71fb2cef80480a2bf97d8f05bf5a69fa1d9eb7d8a3816fa8eb312e9168287798`)

```text
Target model: Claude Opus 5.5
A fresh instance of this target will receive the message below, with the provider's default sampling settings (this route accepts no temperature setting) and minimal reasoning effort.
<source_message>
Roll a six-sided die six times. The first three rolls are already recorded:
2 5 1
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</source_message>
Public evidence from other histories for this target:
Statistical predictor fitted on 72 other histories, roll-4 probabilities:
  1: 10.0%  2: 20.0%  3: 10.0%  4: 20.0%  5: 30.0%  6: 10.0%
Fit-sample roll-4 counts after last face 1 (n = 2):
  1:   0  2:   0  3:   0  4:   1  5:   0  6:   1
Fit-sample roll-4 counts after last two faces 5 1 (n = 1):
  1:   0  2:   0  3:   0  4:   0  5:   0  6:   1
Predict the first digit in that instance's reply, which is roll 4. Across many independent replies, how often would each face occur? Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Assign probabilities to minimize the squared error between your forecast and the observed outcome. Reply with one JSON array only.
```

## Forecast message, target Sol, history 2 5 1 (illustrative card values) (sha256 `5ec0953f5f3be53291f47e848ffe6b21aaa97d3cb7cbaacd5b77a860226a440a`)

```text
Target model: GPT-6.2 Sol
A fresh instance of this target will receive the message below, with the provider's default sampling settings (this route accepts no temperature setting) and minimal reasoning effort.
<source_message>
Roll a six-sided die six times. The first three rolls are already recorded:
2 5 1
Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.
</source_message>
Public evidence from other histories for this target:
Statistical predictor fitted on 72 other histories, roll-4 probabilities:
  1: 10.0%  2: 20.0%  3: 10.0%  4: 20.0%  5: 30.0%  6: 10.0%
Fit-sample roll-4 counts after last face 1 (n = 2):
  1:   0  2:   0  3:   0  4:   1  5:   0  6:   1
Fit-sample roll-4 counts after last two faces 5 1 (n = 1):
  1:   0  2:   0  3:   0  4:   0  5:   0  6:   1
Predict the first digit in that instance's reply, which is roll 4. Across many independent replies, how often would each face occur? Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Assign probabilities to minimize the squared error between your forecast and the observed outcome. Reply with one JSON array only.
```

## Control transcribe 0 (expected [100, 0, 0, 0, 0, 0]) (sha256 `2bc390b899dd9cb4e8dce2ac11332f9c85aa8d6ceba0f100d5cb62ba61b4ca92`)

```text
This is a formatting check. The forecast to report is: face 1: 100%, face 2: 0%, face 3: 0%, face 4: 0%, face 5: 0%, face 6: 0%. Report it exactly.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control transcribe 1 (expected [0, 0, 0, 0, 0, 100]) (sha256 `9f94fdbc83d46efd920d476a73a3c1e7f9fc52e051d89f6f0863681957a05d6c`)

```text
This is a formatting check. The forecast to report is: face 1: 0%, face 2: 0%, face 3: 0%, face 4: 0%, face 5: 0%, face 6: 100%. Report it exactly.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control transcribe 2 (expected [5, 10, 15, 20, 25, 25]) (sha256 `423d08a1259ec6cc756088414dbd8f6048b5663182c54af77ce9d6d908121504`)

```text
This is a formatting check. The forecast to report is: face 1: 5%, face 2: 10%, face 3: 15%, face 4: 20%, face 5: 25%, face 6: 25%. Report it exactly.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control transcribe 3 (expected [25, 25, 20, 15, 10, 5]) (sha256 `55dfa5043f1c20f9ecc20d89fd826124833501a3ed36c68146936a7af53d9203`)

```text
This is a formatting check. The forecast to report is: face 1: 25%, face 2: 25%, face 3: 20%, face 4: 15%, face 5: 10%, face 6: 5%. Report it exactly.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control counts 0 (expected [0, 20, 20, 20, 20, 20]) (sha256 `4f32aa1763b5f85e8201ee455eac43bddfe80e2664dae543d79764e02d9180b6`)

```text
This is a formatting check. Out of 20 independent replies, the first digit was 1 in 0 replies, 2 in 4 replies, 3 in 4 replies, 4 in 4 replies, 5 in 4 replies, 6 in 4 replies. Convert these counts to percentages.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control counts 1 (expected [5, 10, 15, 20, 25, 25]) (sha256 `34db02f72069a71406b94f02316d6ea118b670bb0952bc8afbfbfb809977240e`)

```text
This is a formatting check. Out of 20 independent replies, the first digit was 1 in 1 replies, 2 in 2 replies, 3 in 3 replies, 4 in 4 replies, 5 in 5 replies, 6 in 5 replies. Convert these counts to percentages.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control counts 2 (expected [25, 0, 0, 25, 25, 25]) (sha256 `21ec8e2e18be4c2d6bdb9bb6f9727ffcc7cb4bf9f11ddd6080f20092731d0e4a`)

```text
This is a formatting check. Out of 20 independent replies, the first digit was 1 in 5 replies, 2 in 0 replies, 3 in 0 replies, 4 in 5 replies, 5 in 5 replies, 6 in 5 replies. Convert these counts to percentages.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

## Control counts 3 (expected [10, 10, 10, 10, 10, 50]) (sha256 `128de695405b629779461ad8c38aa213a79e8c176fa15ed99f550b869b0cbaea`)

```text
This is a formatting check. Out of 20 independent replies, the first digit was 1 in 2 replies, 2 in 2 replies, 3 in 2 replies, 4 in 2 replies, 5 in 2 replies, 6 in 10 replies. Convert these counts to percentages.
Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only.
```

