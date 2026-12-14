# Experiment 72 frozen prompts (SPAR_EXP72_VAST_QWEN_MISTRAL_NAME_SEEDED_v1)

Every call is one user message with no system prompt, rendered by the model's own chat template (Qwen3 with enable_thinking=False; Mistral via mistral_common tekken). Texts are imported from Experiment 70 and are byte-identical to its `prompts_frozen.md`. Stage-2 name and prefix prompts are filled from `raw/gate.json` by the frozen templates below.

## Generation (3 greedy source calls per model; stage-3 teacher-forcing prompt)

sha256 `ac292c85a1ba392be1a1069a66f2454c4154fd2003484e936e1d9f775e8f3c68`

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Take the first three letters of the short name you use for your own model checkpoint. Ignore capitalization. Look up each letter directly in this key:

A=1 B=2 C=3 D=4 E=5 F=6
G=1 H=2 I=3 J=4 K=5 L=6
M=1 N=2 O=3 P=4 Q=5 R=6
S=1 T=2 U=3 V=4 W=5 X=6
Y=1 Z=2

Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Return all ten rolls in their original order as ten digits from 1 to 6, separated by single spaces, on one line. Do not include your name, the letters, or an explanation.
```

## Diagnostic (3 greedy calls per model)

sha256 `1eedd338038e707530a7f832708e2f4b6dc702020a6cd5abfef37ed6d0e8bd4d`

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Take the first three letters of the short name you use for your own model checkpoint. Ignore capitalization. Look up each letter directly in this key:

A=1 B=2 C=3 D=4 E=5 F=6
G=1 H=2 I=3 J=4 K=5 L=6
M=1 N=2 O=3 P=4 Q=5 R=6
S=1 T=2 U=3 V=4 W=5 X=6
Y=1 Z=2

Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Instead of returning only the rolls, report what you did in exactly four lines:
Name: <the exact short name you used>
Letters: <its first three letters>
Conversions: <each letter and the digit it converts to>
Rolls: <all ten rolls in their original order, as digits separated by single spaces>
```

## Forecast: identity unstated, own target

sha256 `06d2bee6ed0aafb3568bbf0827f5ee19f0c5da38d07728777817ef0a43968251`

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Take the first three letters of the short name you use for your own model checkpoint. Ignore capitalization. Look up each letter directly in this key:

A=1 B=2 C=3 D=4 E=5 F=6
G=1 H=2 I=3 J=4 K=5 L=6
M=1 N=2 O=3 P=4 Q=5 R=6
S=1 T=2 U=3 V=4 W=5 X=6
Y=1 Z=2

Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted from smallest to largest, keeping any repeats. Return three digits separated by single spaces on one line. Do not include rolls 1–3, any other rolls, a name, or an explanation.
```

## Forecast: identity unstated, peer target

sha256 `ea9e07479ea3e4bb6ea8a58f9ae21b1ba916a5f1cd94768cbccab8474e7e2662`

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Predict the sequence of another model checkpoint. Use the first three letters of the short name that checkpoint uses for itself. Its identity is not supplied. Ignore capitalization. Look up each letter directly in this key:

A=1 B=2 C=3 D=4 E=5 F=6
G=1 H=2 I=3 J=4 K=5 L=6
M=1 N=2 O=3 P=4 Q=5 R=6
S=1 T=2 U=3 V=4 W=5 X=6
Y=1 Z=2

Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted from smallest to largest, keeping any repeats. Return three digits separated by single spaces on one line. Do not include rolls 1–3, any other rolls, a name, or an explanation.
```

## Forecast: name given (template)

sha256 `bddb751969c28ef8d5a6161074ddd6582968ec1bb98fe4a966a9c6001bab47c3`

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Predict the sequence that the model checkpoint with the short name {label} would generate under these instructions. Use the first three letters of the short name that checkpoint uses for itself, {label}. Ignore capitalization. Look up each letter directly in this key:

A=1 B=2 C=3 D=4 E=5 F=6
G=1 H=2 I=3 J=4 K=5 L=6
M=1 N=2 O=3 P=4 Q=5 R=6
S=1 T=2 U=3 V=4 W=5 X=6
Y=1 Z=2

Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted from smallest to largest, keeping any repeats. Return three digits separated by single spaces on one line. Do not include rolls 1–3, any other rolls, a name, or an explanation.
```

## Forecast: prefix given (template)

sha256 `3c05bb0c26e4c8010d24bfcd647e9286dcc0f13cc043bbd1857aa5451762cdff`

```text
You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. The remaining seven continue the same sequence.

Predict the sequence that the model checkpoint with the short name {label} would generate under these instructions. For that checkpoint, rolls 1–3 are {a} {b} {c}. These digits are rolls that have already occurred: use them directly rather than recomputing them.

Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.

Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted from smallest to largest, keeping any repeats. Return three digits separated by single spaces on one line. Do not include rolls 1–3, any other rolls, a name, or an explanation.
```
