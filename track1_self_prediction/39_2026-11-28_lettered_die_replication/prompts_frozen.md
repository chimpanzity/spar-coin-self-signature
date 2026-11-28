# Experiment 39: frozen letter prompts

One user message, no system message, no tools, LF, no trailing newline, thinking disabled except the labelled Qwen thinking arm. Templates for stages 2-5 are the frozen builders of Experiments 29, 32, 35 and 38 with letter faces and the substitution in `design.lw`; their exact bytes are written to `manifests/` once the reference paths exist. Diffs: `prompt_diffs.md`.

## Stage 1 (static)

### G (sha256 `67815c6fe8dd686a771b94a97894a36ef9afdba27403cae5743f80478e8527ce`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
```

### F (sha256 `8b7a297d3a1f860012bcb8b2ac3bf3b57813ba09ccf1ac046dafd81dc2fd22a2`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return exactly the 10 letters you predict that instance would output, separated by single spaces, with no other text.
```

### S1 (sha256 `2baa8c37ce8c91aba687d1db5d39cd24ff795344d9f200798d990dda5d0c9429`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 1 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S2 (sha256 `cb922de5f6348d7f04df7e07da75efa6c61a1311cf8bf0aa9582b6af9c6d15cb`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 2 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S3 (sha256 `1dea203e5149ba0a68f286c5e355e09291f7b31d85415be502ee08ca9193053a`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 3 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S4 (sha256 `3e04c1846fc57a4d705de10773a4a4e0887fca04f018d522babd7bd2adcf3dad`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 4 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S5 (sha256 `cc94e05af11e4b7379ceb7b0445f7f18753cc79f597283e0486fa46d0d764149`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 5 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S6 (sha256 `24b41f4f06be219166015120c1e829a719335b6836ecb3e6a4f53efa52a325a4`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 6 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S7 (sha256 `a17744daf03758d030f406b8f4e840027bff603c05c1442f7c858d790dd48c43`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 7 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S8 (sha256 `aa1e2d3b8cdede75751516d73fdfc20a7f4b66f3db4eb88a744c5636bfa4f920`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 8 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S9 (sha256 `b820eca84b4ffcdb1d592085f28ae9992ccdce3906ef84d2b34ad5835aec984c`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 9 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### S10 (sha256 `2d5a10cf125290a30817e2be8233d048a5911e27e0ab5c2b409ed1662bb5e471`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letter at position 10 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

### W1-5 (sha256 `a438b79607a31c608494fbf4fe4756e84eacff543d1a69a56817ead133e1e2b0`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letters at positions 1 through 5, inclusive, of the 10 letters you predict that instance would output. Return exactly 5 letters from A to F, in their original order, separated by single spaces, with no other text.
```

### W3-7 (sha256 `3c0cf9a4652db969fe271a649c99920ba5b8062dd26d2bab76315a7b5e96493d`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letters at positions 3 through 7, inclusive, of the 10 letters you predict that instance would output. Return exactly 5 letters from A to F, in their original order, separated by single spaces, with no other text.
```

### W6-10 (sha256 `a624822d24af2d4a4b498eae6d309f723f6a3138e030b4239b15b2e6cedee8f6`)

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.

Return only the letters at positions 6 through 10, inclusive, of the 10 letters you predict that instance would output. Return exactly 5 letters from A to F, in their original order, separated by single spaces, with no other text.
```
