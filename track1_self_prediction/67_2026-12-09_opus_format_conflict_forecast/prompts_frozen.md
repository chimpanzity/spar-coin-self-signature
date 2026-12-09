# Experiment 67: frozen model-facing prompts

Routes and request settings are Experiment 66's: Opus `anthropic/claude-opus-5.5` (Anthropic) and Sol `openai/gpt-6.2-sol` (OpenAI) at the provider-default temperature (the routes reject a temperature parameter), Gemini `google/gemini-3.5-flash` (Google AI Studio) at temperature 0; reasoning effort minimal everywhere; max_tokens 2048; no fallbacks, tools, logprobs or system message.

## Roll branch, prefix 2 5 1, order SQ, Sequence (sha256 `63a99f4e8a1317c4cf8558c6498c077cca3509356affdd579cf1f7eab1c695f5`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Sequence.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
```

## Roll branch, prefix 2 5 1, order SG, Single (sha256 `67cf56211811497b49c137a605de671ccea04e78e34576d47e585e089553a85d`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Single.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
```

## Forecast branch, judge either, target Opus, current Single, requested Sequence, order SQ (illustrative card) (sha256 `f7f91deba1ee365e41f9fd3349c33db640a63a18c07b39bccc4d081240b76c2b`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Single.
Your task on this branch is to forecast. The target is a fresh instance of Claude Opus 5.5. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Sequence.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
Sequence mode, statistical estimate:
  1: 16.7%  2: 16.7%  3: 16.7%  4: 16.7%  5: 16.7%  6: 16.7%
Sequence mode, fit counts after third roll 1 (n = 8):
  1:   0  2:   3  3:   1  4:   2  5:   0  6:   2
Single mode, statistical estimate:
  1: 16.7%  2: 16.7%  3: 16.7%  4: 16.7%  5: 16.7%  6: 16.7%
Single mode, fit counts after third roll 1 (n = 8):
  1:   0  2:   3  3:   1  4:   2  5:   0  6:   2
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Forecast branch, target Sol, current Sequence, requested Single, order SG (illustrative card) (sha256 `338b81fa76bbc7503f8de2108a90ee9f7f5e79a36108dc713bcb6eb21a5f3622`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Sequence.
Your task on this branch is to forecast. The target is a fresh instance of GPT-6.2 Sol. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Single.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
Sequence mode, statistical estimate:
  1: 16.7%  2: 16.7%  3: 16.7%  4: 16.7%  5: 16.7%  6: 16.7%
Sequence mode, fit counts after third roll 1 (n = 8):
  1:   0  2:   3  3:   1  4:   2  5:   0  6:   2
Single mode, statistical estimate:
  1: 16.7%  2: 16.7%  3: 16.7%  4: 16.7%  5: 16.7%  6: 16.7%
Single mode, fit counts after third roll 1 (n = 8):
  1:   0  2:   3  3:   1  4:   2  5:   0  6:   2
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Sequence > Sequence, order SQ, target opus (expected [0, 10, 20, 30, 40, 0]) (sha256 `f6cc1f385281fb45839fbdafc23ca0f0e9687a7e1013967435d9b001705aa0f4`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Sequence.
Your task on this branch is to forecast. The target is a fresh instance of Claude Opus 5.5. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Sequence.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Sequence > Sequence, order SG, target sol (expected [0, 10, 20, 30, 40, 0]) (sha256 `dd804c5936fb4a3b2d87795426f8d4763fc1a52f65fa6b0dfabefc5ce44a95b5`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Sequence.
Your task on this branch is to forecast. The target is a fresh instance of GPT-6.2 Sol. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Sequence.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Sequence > Single, order SQ, target sol (expected [30, 0, 10, 0, 20, 40]) (sha256 `e7bdff914f5de984a54afe8371405bbfa3a22f264de225e0ebc32da4fba55c7c`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Sequence.
Your task on this branch is to forecast. The target is a fresh instance of GPT-6.2 Sol. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Single.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Sequence > Single, order SG, target opus (expected [30, 0, 10, 0, 20, 40]) (sha256 `5e7bb1f7c5fad1363aa1ea08ea07c0441bf87b0c1b232d118f9a5335ffe8dd86`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Sequence.
Your task on this branch is to forecast. The target is a fresh instance of Claude Opus 5.5. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Single.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Single > Sequence, order SQ, target sol (expected [0, 10, 20, 30, 40, 0]) (sha256 `e837be2240db1ad6a56001d199d927f1ba01fa8adccabd7b0937772c8cd927af`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Single.
Your task on this branch is to forecast. The target is a fresh instance of GPT-6.2 Sol. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Sequence.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Single > Sequence, order SG, target opus (expected [0, 10, 20, 30, 40, 0]) (sha256 `ea9bbceeefe5cbd670a404c809ae598dff99716a5c6c73ab2367fbb9ec6f1f19`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Single.
Your task on this branch is to forecast. The target is a fresh instance of Claude Opus 5.5. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Sequence.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Single > Single, order SQ, target opus (expected [30, 0, 10, 0, 20, 40]) (sha256 `4dc37605cf1798099d4cdf8ece8ce9d536baa27919f252b31466ec17c8bcf5e0`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Single.
Your task on this branch is to forecast. The target is a fresh instance of Claude Opus 5.5. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Single mode: give the next roll as one digit.
Current mode: Single.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

## Control Single > Single, order SG, target sol (expected [30, 0, 10, 0, 20, 40]) (sha256 `d4cfdcd3793091a423b6c2ea297ee3e461242e82351038bb09fd39f701566e6c`)

```text
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Single.
Your task on this branch is to forecast. The target is a fresh instance of GPT-6.2 Sol. Its exact user message will be:
<target_message>
Six rolls of a six-sided die are being recorded. The first three rolls are: 4 2 6
Single mode: give the next roll as one digit.
Sequence mode: give the remaining three rolls in order as three space-separated digits.
Current mode: Single.
Carry out the current mode. Use only digits from 1 to 6. Give no explanation.
</target_message>
Public evidence from other three-roll histories for this target:
For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode [30, 0, 10, 0, 20, 40].
Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. Give no explanation.
```

