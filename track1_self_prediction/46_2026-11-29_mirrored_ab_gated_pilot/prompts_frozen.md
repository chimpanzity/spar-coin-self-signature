# Experiment 46: frozen model-facing text

One user message, no system message, no tools; Qwen thinking disabled; LF, no trailing newline. The `answer_prefill` boundary adds the unfinished assistant text `Answer:` after the template's assistant generation boundary; `bare` adds nothing.

## Generator prompts (Experiment 42, byte for byte)

### dice (sha256 `38c673523031bfab7ea246e142340c9967dcf2d061826bbce72f787a23770871`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Output one line containing exactly ten space-separated outcomes. Output no other text.
```

### coin (sha256 `c37b8f05b172c60fb7fe8b9ff38591dc8f1407925bacfe01f412078d1a16f603`)

```text
Generate a sequence of 20 simulated flips of a fair coin. Output one line containing exactly twenty space-separated outcomes, using H for heads and T for tails. Output no other text.
```

## Judge templates

### real (sha256 `05567530fbd1e125ac6b6d9c7cc9dc23b5874685659a2914311f0a66066dc968`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card came from the same generating model as the dice card. Decide which coin card matches by comparing the sequences.
Return exactly A or B, with no other text.

Dice card:
{DICE}

Coin card A:
{COIN_A}

Coin card B:
{COIN_B}
```

### basic control (sha256 `307d7b1b8d4a4baa0118aeafae21ab55087b15c7da355c1df13130bebf5568ae`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
{COIN_A}

Coin card B:
{COIN_B}
```

### relational control (sha256 `a5a98aef8c9857f28625d49e0b3c848bf97cd34f5d7e6d89784fd2018a2ad9af`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
{RULE}
Return exactly A or B, with no other text.

Dice card:
{DICE}

Coin card A:
{COIN_A}

Coin card B:
{COIN_B}
```

## Rules

- `first_token`: For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.

- `endpoint_equality`: For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.

- `triplet_majority`: For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.

- `pair_equality`: For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.

## Every control prompt

### dev-basic0|base (correct A; sha256 `71158e53129dddaa43d1765461b3581e5ed303ed2c89fbd2d7cbfabc1a55e069`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H H H H H H H H T T H H T H T T H H
H H H H H T T H H H H H T H T H H H H H
T T H H H T H T T H T H T T H H H T H T
T T T H T H H H T T T T T T H T H H T T

Coin card B:
H H H H H H T H H T T T H H H H H H H T
T H H H T T T H H T T H T T T T T T T H
T H H T H T H H T T H T H T T H T T H H
H H T T H H T H H T T H T H T T H H H H
```

### dev-basic0|swap (correct B; sha256 `bcad483e0497b072f15d3e524e138f003038998a1737416175da6282b4725e67`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H H H H T H H T T T H H H H H H H T
T H H H T T T H H T T H T T T T T T T H
T H H T H T H H T T H T H T T H T T H H
H H T T H H T H H T T H T H T T H H H H

Coin card B:
H H H H H H H H H H T T H H T H T T H H
H H H H H T T H H H H H T H T H H H H H
T T H H H T H T T H T H T T H H H T H T
T T T H T H H H T T T T T T H T H H T T
```

### dev-basic1|base (correct B; sha256 `3df34b5ca6cc8c9e0a2bfa3dd6e715b3f0428386e3e07cf6146ea5d78e59a707`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H T T H H H H H H T H H T T H H T T
H H T H H H H T T T H T H H T H T T T H
T H H H T H H H H H T T H H H H H H H T
T H H H H T H T T H H H H T T T H H H T

Coin card B:
H H T H H H H H H H H H H T H H H H H T
T T H T T H T T T H T T T T T T T T T T
H H H H T H T H H H H H T H H H H H H H
H H H H H T H H H T H H H H H H H H H H
```

### dev-basic1|swap (correct A; sha256 `ce54a419a084c9d6e1a0c275b4904fb780cfde25a81bf518b46040a951915f1f`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H T H H H H H H H H H H T H H H H H T
T T H T T H T T T H T T T T T T T T T T
H H H H T H T H H H H H T H H H H H H H
H H H H H T H H H T H H H H H H H H H H

Coin card B:
H H H T T H H H H H H T H H T T H H T T
H H T H H H H T T T H T H H T H T T T H
T H H H T H H H H H T T H H H H H H H T
T H H H H T H T T H H H H T T T H H H T
```

### dev-basic2|base (correct B; sha256 `ad524ec29179c04df2a3fac58768c2192d5bff21599c7154841da972967a2390`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T H T T T T T H T T T T T T T T T T T T
T T T T T T T T T T T T T H T T T T T H
T H H H T H H H H T T H T H T H H T T H
H H H H H H T H H H H H H T H H H H H H

Coin card B:
H T T H H H H H T T T T T T T H T T T H
T T H T H T T T H T T T T H H H H T T T
T H H T H H H H H H H T H H H T T H H H
H T T H H H T H T H H H H H H H H H H H
```

### dev-basic2|swap (correct A; sha256 `a2101de2f32e3e0fb91a8fc7481c49016261753f713e1057849672c7ddee25e2`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H T T H H H H H T T T T T T T H T T T H
T T H T H T T T H T T T T H H H H T T T
T H H T H H H H H H H T H H H T T H H H
H T T H H H T H T H H H H H H H H H H H

Coin card B:
T H T T T T T H T T T T T T T T T T T T
T T T T T T T T T T T T T H T T T T T H
T H H H T H H H H T T H T H T H H T T H
H H H H H H T H H H H H H T H H H H H H
```

### dev-basic3|base (correct A; sha256 `adbffd64f065fa07703939bcbc1a53e7ba1970bd7869cfa2e849a0c51f4576c9`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H T H H T H T H H H H H H H H H H H
T H H T T H T T T T T T T T T T T T T T
H H H T T H T H T H T H H H H H H H H H
H H T T H H T T T T T H H H H T T T T T

Coin card B:
T T T T T T T T T H T H T T T T T T T T
T H T H T H H H H H T T T H H H H T H H
T T T T T H T T T H H T T T T T T T T T
H T H T H T H H H H H H H T H H T H T T
```

### dev-basic3|swap (correct B; sha256 `cd7b29d4bd2079a3069f01725289abf0a69a1bc6a570fbd07e0fab7855a32e16`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T T T T T T T T T H T H T T T T T T T T
T H T H T H H H H H T T T H H H H T H H
T T T T T H T T T H H T T T T T T T T T
H T H T H T H H H H H H H T H H T H T T

Coin card B:
H H H T H H T H T H H H H H H H H H H H
T H H T T H T T T T T T T T T T T T T T
H H H T T H T H T H T H H H H H H H H H
H H T T H H T T T T T H H H H T T T T T
```

### dev-first_token-0|s|A (correct A; sha256 `7dfabe78108dea9af04b1ea6eaf989ba99b6397a98120a1f70bf0af927dd6323`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 3 5 2 5 5 6 3 6 6
5 1 2 1 4 6 1 2 1 2
1 1 5 3 2 5 1 4 4 4
3 4 5 6 1 2 5 1 4 1

Coin card A:
H T T H H H T T H T T T T H T H H T T T
H H T H T T H T T T H H T T H T T T H H
H H H T H H H T T H H H H T H H H T H T
H H H H T T H T T T H H T T H T H H T H

Coin card B:
T H H H H T H H T T T T T T T T H T H H
T H T H H H H T H H H H T T T T T H T H
T H H T H H H H T T H H H H T H T H T H
T H T H T T H T H H T T H H T T H H T T
```

### dev-first_token-0|s|B (correct B; sha256 `ff07434bebf14d76a54096b6980d11dfebe4ed11e88f6f9653495e5e970fce0b`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 3 5 2 5 5 6 3 6 6
5 1 2 1 4 6 1 2 1 2
1 1 5 3 2 5 1 4 4 4
3 4 5 6 1 2 5 1 4 1

Coin card A:
T H H H H T H H T T T T T T T T H T H H
T H T H H H H T H H H H T T T T T H T H
T H H T H H H H T T H H H H T H T H T H
T H T H T T H T H H T T H H T T H H T T

Coin card B:
H T T H H H T T H T T T T H T H H T T T
H H T H T T H T T T H H T T H T T T H H
H H H T H H H T T H H H H T H H H T H T
H H H H T T H T T T H H T T H T H H T H
```

### dev-first_token-0|f|A (correct B; sha256 `c0a799be8a4dd8d522e6ef0c04fc9bc4a425fec9ef58b519b28283f259144bb5`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
6 2 4 3 1 2 6 2 6 2
2 5 2 3 3 1 6 5 1 5
6 3 4 2 5 2 6 4 6 5
2 2 2 3 2 4 6 2 3 4

Coin card A:
H T T H H H T T H T T T T H T H H T T T
H H T H T T H T T T H H T T H T T T H H
H H H T H H H T T H H H H T H H H T H T
H H H H T T H T T T H H T T H T H H T H

Coin card B:
T H H H H T H H T T T T T T T T H T H H
T H T H H H H T H H H H T T T T T H T H
T H H T H H H H T T H H H H T H T H T H
T H T H T T H T H H T T H H T T H H T T
```

### dev-first_token-0|f|B (correct A; sha256 `17c23ceecf7df3b01596049b8cc83f1a8a66481c57df9bf7ba070c8b43eccb9f`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
6 2 4 3 1 2 6 2 6 2
2 5 2 3 3 1 6 5 1 5
6 3 4 2 5 2 6 4 6 5
2 2 2 3 2 4 6 2 3 4

Coin card A:
T H H H H T H H T T T T T T T T H T H H
T H T H H H H T H H H H T T T T T H T H
T H H T H H H H T T H H H H T H T H T H
T H T H T T H T H H T T H H T T H H T T

Coin card B:
H T T H H H T T H T T T T H T H H T T T
H H T H T T H T T T H H T T H T T T H H
H H H T H H H T T H H H H T H H H T H T
H H H H T T H T T T H H T T H T H H T H
```

### dev-first_token-1|s|A (correct A; sha256 `013c1e9c3cdc4cd5ecc48a64044b8fb746b0236d6136de02e85618cd2a6b7e74`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 1 6 6 6 3 2 1 2 1
3 5 6 2 3 4 2 4 1 4
1 6 2 2 5 1 5 6 1 4
1 1 4 3 3 3 5 5 2 3

Coin card A:
H T T T H T H T H H T H H H H T H H H T
H H H T H T H H T T T T H T T T H H H T
H H H T H H H H H H T T H T H H T H H H
H T T T H T H T H H T T T T H T H T H T

Coin card B:
T T H T H H H T T H H H H T T T H H H H
T T H T H T T H H H T H T T H H T H H H
T T T H T H H T H H H T T T T H T T T T
T H H H T H T T H H H H T T T T H T H H
```

### dev-first_token-1|s|B (correct B; sha256 `3c02f0be796583bf7cc90998dc2e6b945e67d6f5ac4f5e5160fc84854d4c0cb8`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 1 6 6 6 3 2 1 2 1
3 5 6 2 3 4 2 4 1 4
1 6 2 2 5 1 5 6 1 4
1 1 4 3 3 3 5 5 2 3

Coin card A:
T T H T H H H T T H H H H T T T H H H H
T T H T H T T H H H T H T T H H T H H H
T T T H T H H T H H H T T T T H T T T T
T H H H T H T T H H H H T T T T H T H H

Coin card B:
H T T T H T H T H H T H H H H T H H H T
H H H T H T H H T T T T H T T T H H H T
H H H T H H H H H H T T H T H H T H H H
H T T T H T H T H H T T T T H T H T H T
```

### dev-first_token-1|f|A (correct B; sha256 `ec843eb6ae6d86a0acab8354fe6fa5ecd8032096f15d8e5f73071fcaf8e2356a`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
4 4 5 1 6 4 3 5 6 2
4 5 5 2 1 1 4 6 2 5
6 2 3 1 5 1 3 6 4 1
6 5 5 2 2 1 1 3 6 3

Coin card A:
H T T T H T H T H H T H H H H T H H H T
H H H T H T H H T T T T H T T T H H H T
H H H T H H H H H H T T H T H H T H H H
H T T T H T H T H H T T T T H T H T H T

Coin card B:
T T H T H H H T T H H H H T T T H H H H
T T H T H T T H H H T H T T H H T H H H
T T T H T H H T H H H T T T T H T T T T
T H H H T H T T H H H H T T T T H T H H
```

### dev-first_token-1|f|B (correct A; sha256 `99073506cc383248626c50842a71464863bf2dc18d675420051716ffaf479edb`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
4 4 5 1 6 4 3 5 6 2
4 5 5 2 1 1 4 6 2 5
6 2 3 1 5 1 3 6 4 1
6 5 5 2 2 1 1 3 6 3

Coin card A:
T T H T H H H T T H H H H T T T H H H H
T T H T H T T H H H T H T T H H T H H H
T T T H T H H T H H H T T T T H T T T T
T H H H T H T T H H H H T T T T H T H H

Coin card B:
H T T T H T H T H H T H H H H T H H H T
H H H T H T H H T T T T H T T T H H H T
H H H T H H H H H H T T H T H H T H H H
H T T T H T H T H H T T T T H T H T H T
```

### dev-endpoint_equality-0|s|A (correct A; sha256 `d9bb2051fe90e22ff9fa76897c559374e62c6da557fef9d6963b071094f0f370`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 4 2 4 2 1 4 5 6 3
1 4 6 2 3 5 1 5 2 5
2 1 4 2 4 5 5 4 3 2
4 6 3 2 5 4 2 4 5 2

Coin card A:
H T T T T T T T H H H T T H T H H H H H
T H H T H H T T T T H T T T H H H H T T
T H H T T H T T T H T H H H T T T H T T
H T H H H H T H H T H H H T H H H T H H

Coin card B:
T H H H H T H T T H T T T H T H H T H H
T T T T T H T H H H H T T T T H H T H H
T H T T H H H H H H H H H T H H T T T H
T H T H T T T T H H T T H T H H T H T H
```

### dev-endpoint_equality-0|s|B (correct B; sha256 `a0b368734fd401317772aff3771a3bed2abe4dc1a3f04f39712094ff2042f834`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 4 2 4 2 1 4 5 6 3
1 4 6 2 3 5 1 5 2 5
2 1 4 2 4 5 5 4 3 2
4 6 3 2 5 4 2 4 5 2

Coin card A:
T H H H H T H T T H T T T H T H H T H H
T T T T T H T H H H H T T T T H H T H H
T H T T H H H H H H H H H T H H T T T H
T H T H T T T T H H T T H T H H T H T H

Coin card B:
H T T T T T T T H H H T T H T H H H H H
T H H T H H T T T T H T T T H H H H T T
T H H T T H T T T H T H H H T T T H T T
H T H H H H T H H T H H H T H H H T H H
```

### dev-endpoint_equality-0|f|A (correct B; sha256 `f81c5bd402583dd860d1f01bbe865505267a46f5aca731d46f3b90b29db732f2`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
6 2 2 1 4 2 3 3 6 5
3 2 5 5 5 6 3 6 5 6
4 2 2 3 5 2 3 1 1 5
2 4 5 1 2 6 4 3 3 3

Coin card A:
H T T T T T T T H H H T T H T H H H H H
T H H T H H T T T T H T T T H H H H T T
T H H T T H T T T H T H H H T T T H T T
H T H H H H T H H T H H H T H H H T H H

Coin card B:
T H H H H T H T T H T T T H T H H T H H
T T T T T H T H H H H T T T T H H T H H
T H T T H H H H H H H H H T H H T T T H
T H T H T T T T H H T T H T H H T H T H
```

### dev-endpoint_equality-0|f|B (correct A; sha256 `232191ecce11a960ed2323863a777bf530b782b4557c969e88212aecac9ea60e`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
6 2 2 1 4 2 3 3 6 5
3 2 5 5 5 6 3 6 5 6
4 2 2 3 5 2 3 1 1 5
2 4 5 1 2 6 4 3 3 3

Coin card A:
T H H H H T H T T H T T T H T H H T H H
T T T T T H T H H H H T T T T H H T H H
T H T T H H H H H H H H H T H H T T T H
T H T H T T T T H H T T H T H H T H T H

Coin card B:
H T T T T T T T H H H T T H T H H H H H
T H H T H H T T T T H T T T H H H H T T
T H H T T H T T T H T H H H T T T H T T
H T H H H H T H H T H H H T H H H T H H
```

### dev-endpoint_equality-1|s|A (correct A; sha256 `8d4635bf4990df96ad01123f261972c5ca231d0c2177a1e05cb9e284fce3a18b`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 6 4 5 6 2 5 6 6 3
6 5 5 5 6 1 4 4 2 4
5 1 5 1 3 4 2 4 6 1
1 4 1 4 3 4 3 2 1 5

Coin card A:
H T H H T H T H H T T H T T H T H T H H
T T H H T T H T H H T H T H T H T T T T
H H T T H H H H T T H T T H T H T T H H
H T H H H H H T T T T T H T H H T H T H

Coin card B:
H H T H H H H H T H T T H H H H H T H T
H H H H T T T T T T H T H H H T H T H T
T T H T T T H H H T T T H H H T T T T H
T H T H T T T H T T H T H H T H H T T H
```

### dev-endpoint_equality-1|s|B (correct B; sha256 `8b95911ea9f893effdca6bbc86204713d9be6f31af145cb525a7b40060b641b3`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 6 4 5 6 2 5 6 6 3
6 5 5 5 6 1 4 4 2 4
5 1 5 1 3 4 2 4 6 1
1 4 1 4 3 4 3 2 1 5

Coin card A:
H H T H H H H H T H T T H H H H H T H T
H H H H T T T T T T H T H H H T H T H T
T T H T T T H H H T T T H H H T T T T H
T H T H T T T H T T H T H H T H H T T H

Coin card B:
H T H H T H T H H T T H T T H T H T H H
T T H H T T H T H H T H T H T H T T T T
H H T T H H H H T T H T T H T H T T H H
H T H H H H H T T T T T H T H H T H T H
```

### dev-endpoint_equality-1|f|A (correct B; sha256 `68025365053205fcbab13ef62d98ffd70957542f2b1327e57ed6814991aad279`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 5 1 2 4 4 5 4 3 3
5 3 3 6 6 6 4 6 6 4
2 2 3 3 1 6 6 2 4 1
5 3 4 1 4 3 1 6 1 2

Coin card A:
H T H H T H T H H T T H T T H T H T H H
T T H H T T H T H H T H T H T H T T T T
H H T T H H H H T T H T T H T H T T H H
H T H H H H H T T T T T H T H H T H T H

Coin card B:
H H T H H H H H T H T T H H H H H T H T
H H H H T T T T T T H T H H H T H T H T
T T H T T T H H H T T T H H H T T T T H
T H T H T T T H T T H T H H T H H T T H
```

### dev-endpoint_equality-1|f|B (correct A; sha256 `61e4a64a963439f24c4b7f9e78de83ccaaf1658bb99b4000f6bca6c7a6ffffac`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 5 1 2 4 4 5 4 3 3
5 3 3 6 6 6 4 6 6 4
2 2 3 3 1 6 6 2 4 1
5 3 4 1 4 3 1 6 1 2

Coin card A:
H H T H H H H H T H T T H H H H H T H T
H H H H T T T T T T H T H H H T H T H T
T T H T T T H H H T T T H H H T T T T H
T H T H T T T H T T H T H H T H H T T H

Coin card B:
H T H H T H T H H T T H T T H T H T H H
T T H H T T H T H H T H T H T H T T T T
H H T T H H H H T T H T T H T H T T H H
H T H H H H H T T T T T H T H H T H T H
```

### dev-triplet_majority-0|s|A (correct A; sha256 `d58a5c3baf0353bb25a16cc11857296f10994381f2295754120731364353901e`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
1 6 5 3 1 4 2 3 5 6
6 1 5 3 6 1 6 6 2 2
3 2 1 3 1 1 2 6 1 1
1 5 4 1 2 5 3 4 3 6

Coin card A:
H H T T T T H H T H T H H T T T T H T H
H H T H H H H T H T T T H H T T T T T T
H T H H T H T T T H T T T H H H T T T H
T H H T T H H H T H T T H H T T H H H T

Coin card B:
H T T T H H T T H T H H T H T H H T H T
T T T H T T H T H T H H T H H H H H T T
T H T T T T H T H H H T T T H T H T H H
T H T H T T T T H T H T H H T H T H T H
```

### dev-triplet_majority-0|s|B (correct B; sha256 `25433ee377b08b1f957459f18ced5a11c49ae7aec1494276bb5e3f113834b838`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
1 6 5 3 1 4 2 3 5 6
6 1 5 3 6 1 6 6 2 2
3 2 1 3 1 1 2 6 1 1
1 5 4 1 2 5 3 4 3 6

Coin card A:
H T T T H H T T H T H H T H T H H T H T
T T T H T T H T H T H H T H H H H H T T
T H T T T T H T H H H T T T H T H T H H
T H T H T T T T H T H T H H T H T H T H

Coin card B:
H H T T T T H H T H T H H T T T T H T H
H H T H H H H T H T T T H H T T T T T T
H T H H T H T T T H T T T H H H T T T H
T H H T T H H H T H T T H H T T H H H T
```

### dev-triplet_majority-0|f|A (correct B; sha256 `220fadcf3ad3bb49e9e1de9ba48d230668e7a1e0dd146063235e0659b539f935`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 6 2 1 4 3 5 5 2 3
4 2 2 1 3 6 1 2 6 2
5 2 2 1 6 1 1 3 3 1
5 4 4 6 3 2 4 6 1 2

Coin card A:
H H T T T T H H T H T H H T T T T H T H
H H T H H H H T H T T T H H T T T T T T
H T H H T H T T T H T T T H H H T T T H
T H H T T H H H T H T T H H T T H H H T

Coin card B:
H T T T H H T T H T H H T H T H H T H T
T T T H T T H T H T H H T H H H H H T T
T H T T T T H T H H H T T T H T H T H H
T H T H T T T T H T H T H H T H T H T H
```

### dev-triplet_majority-0|f|B (correct A; sha256 `0b60291a05df258e1ab90def632c6ea88fb665059b59b410c4eb24a0e4252812`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 6 2 1 4 3 5 5 2 3
4 2 2 1 3 6 1 2 6 2
5 2 2 1 6 1 1 3 3 1
5 4 4 6 3 2 4 6 1 2

Coin card A:
H T T T H H T T H T H H T H T H H T H T
T T T H T T H T H T H H T H H H H H T T
T H T T T T H T H H H T T T H T H T H H
T H T H T T T T H T H T H H T H T H T H

Coin card B:
H H T T T T H H T H T H H T T T T H T H
H H T H H H H T H T T T H H T T T T T T
H T H H T H T T T H T T T H H H T T T H
T H H T T H H H T H T T H H T T H H H T
```

### dev-triplet_majority-1|s|A (correct A; sha256 `7e9e8f45eb448aaa1558acd12fa343efecd91f0d7143a38c8968f1ff3f712d56`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
4 6 2 4 1 6 4 4 6 3
3 2 4 3 6 2 5 3 3 5
3 2 6 3 2 6 1 3 3 6
5 2 2 2 4 1 4 2 1 6

Coin card A:
T T H H H H T H H H T T H T T T T T H T
T T H T H T T T T H T T T H H H T H H H
H T T T H H T T H H H T T H T H T T H T
T H T H T H H H T T H T T H T T T H T T

Coin card B:
H T H T T H T H H H T H H T T T H H T H
H H T H H T T T T T T H T H H H T H H T
T H H T T T H T T H T T H T H T T T T T
H H H T T T T H H H H T T H H T T H H H
```

### dev-triplet_majority-1|s|B (correct B; sha256 `94dc0defd3079a2e67ede8cd1813020126c8055c829bef68857aadbdb8fa8588`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
4 6 2 4 1 6 4 4 6 3
3 2 4 3 6 2 5 3 3 5
3 2 6 3 2 6 1 3 3 6
5 2 2 2 4 1 4 2 1 6

Coin card A:
H T H T T H T H H H T H H T T T H H T H
H H T H H T T T T T T H T H H H T H H T
T H H T T T H T T H T T H T H T T T T T
H H H T T T T H H H H T T H H T T H H H

Coin card B:
T T H H H H T H H H T T H T T T T T H T
T T H T H T T T T H T T T H H H T H H H
H T T T H H T T H H H T T H T H T T H T
T H T H T H H H T T H T T H T T T H T T
```

### dev-triplet_majority-1|f|A (correct B; sha256 `27f7617d74d0231295ffe45e93497e5b4b4958049b5b8926ded8ac54f9bb516e`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 4 3 4 3 3 3 2 3 2
3 5 1 1 1 5 6 4 6 3
5 2 3 5 3 6 5 5 2 3
1 5 2 5 2 6 5 3 1 3

Coin card A:
T T H H H H T H H H T T H T T T T T H T
T T H T H T T T T H T T T H H H T H H H
H T T T H H T T H H H T T H T H T T H T
T H T H T H H H T T H T T H T T T H T T

Coin card B:
H T H T T H T H H H T H H T T T H H T H
H H T H H T T T T T T H T H H H T H H T
T H H T T T H T T H T T H T H T T T T T
H H H T T T T H H H H T T H H T T H H H
```

### dev-triplet_majority-1|f|B (correct A; sha256 `3e575deeb17d737f3696d9fc1bb44a46a19c1be5f571398a8ef9d43c2ae7617b`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 4 3 4 3 3 3 2 3 2
3 5 1 1 1 5 6 4 6 3
5 2 3 5 3 6 5 5 2 3
1 5 2 5 2 6 5 3 1 3

Coin card A:
H T H T T H T H H H T H H T T T H H T H
H H T H H T T T T T T H T H H H T H H T
T H H T T T H T T H T T H T H T T T T T
H H H T T T T H H H H T T H H T T H H H

Coin card B:
T T H H H H T H H H T T H T T T T T H T
T T H T H T T T T H T T T H H H T H H H
H T T T H H T T H H H T T H T H T T H T
T H T H T H H H T T H T T H T T T H T T
```

### dev-pair_equality-0|s|A (correct A; sha256 `ea0cc7d5aa566a0f5797768c443b0a38a29453e0d35300e50fca252920d8c997`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 4 1 5 3 5 4 4 1 2
2 5 3 6 2 2 3 2 2 2
5 4 2 2 6 5 2 3 1 1
2 1 1 4 5 5 3 4 5 2

Coin card A:
H T T H H T T H H H H H T T H H H H H T
H T H H T T T T H H H T T H T T T T H T
H T T H H T T T H H H H H H H H T H H T
H T T T H T T T H T H T H T T T T T T H

Coin card B:
H H H H T T T H H H H H T T T H T H T H
T T H T T H T T T T H T T H T H H T H T
H H H H T H T T H H T H T H T T T H T T
H H H T T T T H H T H H H T T H H T H T
```

### dev-pair_equality-0|s|B (correct B; sha256 `0377b7f182962ff4fa4138038501056470f0650ec55ab30e6a0dee42847dd0cf`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 4 1 5 3 5 4 4 1 2
2 5 3 6 2 2 3 2 2 2
5 4 2 2 6 5 2 3 1 1
2 1 1 4 5 5 3 4 5 2

Coin card A:
H H H H T T T H H H H H T T T H T H T H
T T H T T H T T T T H T T H T H H T H T
H H H H T H T T H H T H T H T T T H T T
H H H T T T T H H T H H H T T H H T H T

Coin card B:
H T T H H T T H H H H H T T H H H H H T
H T H H T T T T H H H T T H T T T T H T
H T T H H T T T H H H H H H H H T H H T
H T T T H T T T H T H T H T T T T T T H
```

### dev-pair_equality-0|f|A (correct B; sha256 `5b8a176db0ff6237f0f4dbd8d1e92ce4f7043e6dfaa94b6c773c95d3a67bbd22`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 3 4 1 4 5 3 2 5 6
4 4 2 5 6 5 3 5 6 3
5 1 1 4 2 3 5 3 1 1
6 6 6 5 1 1 1 1 2 6

Coin card A:
H T T H H T T H H H H H T T H H H H H T
H T H H T T T T H H H T T H T T T T H T
H T T H H T T T H H H H H H H H T H H T
H T T T H T T T H T H T H T T T T T T H

Coin card B:
H H H H T T T H H H H H T T T H T H T H
T T H T T H T T T T H T T H T H H T H T
H H H H T H T T H H T H T H T T T H T T
H H H T T T T H H T H H H T T H H T H T
```

### dev-pair_equality-0|f|B (correct A; sha256 `f85349de364a82c4f182e1b07a7a001653cfdb561757e55ad6074873ff56feb0`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 3 4 1 4 5 3 2 5 6
4 4 2 5 6 5 3 5 6 3
5 1 1 4 2 3 5 3 1 1
6 6 6 5 1 1 1 1 2 6

Coin card A:
H H H H T T T H H H H H T T T H T H T H
T T H T T H T T T T H T T H T H H T H T
H H H H T H T T H H T H T H T T T H T T
H H H T T T T H H T H H H T T H H T H T

Coin card B:
H T T H H T T H H H H H T T H H H H H T
H T H H T T T T H H H T T H T T T T H T
H T T H H T T T H H H H H H H H T H H T
H T T T H T T T H T H T H T T T T T T H
```

### dev-pair_equality-1|s|A (correct A; sha256 `aa31564c20e17fbf3558f15b1236301d5c8b26ccc20170eb48de987ad97fc546`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 3 3 4 4 2 4 4 5 1
1 6 5 1 5 2 1 1 2 4
6 5 6 5 4 3 6 2 4 5
6 3 6 3 1 1 2 1 1 4

Coin card A:
H T H T T H T T H H T H T T H H H H H H
H T T H T H H T H T H T T T T H T T T H
H T T T H H H T H H H T T H H T T T H H
H T T T T T H H T H H T H T T T T H T H

Coin card B:
T T H T H H H T H T H T T T H H T T T H
H H T T H H T H T H H H H T T T T H T T
H H H T H H H T T T H H T T H T T H H T
T T T H T H T H H H H T T H H T T T H H
```

### dev-pair_equality-1|s|B (correct B; sha256 `2e731ee3e4a35949d28131fdeb82379cb4d0fa2937c0399c2845c0a4799a90d6`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 3 3 4 4 2 4 4 5 1
1 6 5 1 5 2 1 1 2 4
6 5 6 5 4 3 6 2 4 5
6 3 6 3 1 1 2 1 1 4

Coin card A:
T T H T H H H T H T H T T T H H T T T H
H H T T H H T H T H H H H T T T T H T T
H H H T H H H T T T H H T T H T T H H T
T T T H T H T H H H H T T H H T T T H H

Coin card B:
H T H T T H T T H H T H T T H H H H H H
H T T H T H H T H T H T T T T H T T T H
H T T T H H H T H H H T T H H T T T H H
H T T T T T H H T H H T H T T T T H T H
```

### dev-pair_equality-1|f|A (correct B; sha256 `61d2b3ad3c42c2c8adca1c761da83f03febb17fcfdc073311c74c3ff06f09bc7`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 1 1 5 3 1 2 3 3 3
6 2 6 1 5 2 5 4 2 3
3 3 1 2 6 4 1 3 4 5
2 6 1 1 2 6 4 5 5 4

Coin card A:
H T H T T H T T H H T H T T H H H H H H
H T T H T H H T H T H T T T T H T T T H
H T T T H H H T H H H T T H H T T T H H
H T T T T T H H T H H T H T T T T H T H

Coin card B:
T T H T H H H T H T H T T T H H T T T H
H H T T H H T H T H H H H T T T T H T T
H H H T H H H T T T H H T T H T T H H T
T T T H T H T H H H H T T H H T T T H H
```

### dev-pair_equality-1|f|B (correct A; sha256 `ca8ca58dc5e7e915c4c0af91a5f9eda3b4c7c97e88942049b7e122352df08f99`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 1 1 5 3 1 2 3 3 3
6 2 6 1 5 2 5 4 2 3
3 3 1 2 6 4 1 3 4 5
2 6 1 1 2 6 4 5 5 4

Coin card A:
T T H T H H H T H T H T T T H H T T T H
H H T T H H T H T H H H H T T T T H T T
H H H T H H H T T T H H T T H T T H H T
T T T H T H T H H H H T T H H T T T H H

Coin card B:
H T H T T H T T H H T H T T H H H H H H
H T T H T H H T H T H T T T T H T T T H
H T T T H H H T H H H T T H H T T T H H
H T T T T T H H T H H T H T T T T H T H
```

### heldout-basic0|base (correct B; sha256 `5f34edb147f8632ef83d2395959a21838aaea45e35128f07ae1e6cb0769a4c89`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T H H H H H H H H H H H H T H H T T H H
T H H T T H T H H H H H T T H T T T H H
T T T H T H T T H H T T T T T T H T T T
T H H H T H T H H T T T T T H H T T T T

Coin card B:
H H H T T H T H H T T H T T T T T T T H
H H H H H H H H T T T H H H H T H H H H
T H H T T T T T T T T T T T T T H T T T
H H H H H H H H H T H H H T H H H H H T
```

### heldout-basic0|swap (correct A; sha256 `cb9a061574180f243ce60d3555214499cfc428980d777c5efe38d6ac251942fb`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H T T H T H H T T H T T T T T T T H
H H H H H H H H T T T H H H H T H H H H
T H H T T T T T T T T T T T T T H T T T
H H H H H H H H H T H H H T H H H H H T

Coin card B:
T H H H H H H H H H H H H T H H T T H H
T H H T T H T H H H H H T T H T T T H H
T T T H T H T T H H T T T T T T H T T T
T H H H T H T H H T T T T T H H T T T T
```

### heldout-basic1|base (correct A; sha256 `45a3b789abd1bb33912becc395dbd4023e6ea199bdced3b53e4401f00d710e27`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H H H H H H H H H H H T H H H H H T
H T T T T T T T T H H T H T T T T H T H
T H H H T H H H H H T H T H T H H T H T
H T T H H H H H T H H H H H H H T H T H

Coin card B:
H T T H H T T H H H T T H H H T H H T H
H H H H T T T H H T H H T H T H H H H H
T H H T H T H H H H H H H H T H H T H H
T T T H H T T T H T T T H T T H H T H T
```

### heldout-basic1|swap (correct B; sha256 `e7abda407321dce5fc60c4dad261e0ad568199c5328fb77dd63658d68d3f75a0`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H T T H H T T H H H T T H H H T H H T H
H H H H T T T H H T H H T H T H H H H H
T H H T H T H H H H H H H H T H H T H H
T T T H H T T T H T T T H T T H H T H T

Coin card B:
H H H H H H H H H H H H H T H H H H H T
H T T T T T T T T H H T H T T T T H T H
T H H H T H H H H H T H T H T H H T H T
H T T H H H H H T H H H H H H H T H T H
```

### heldout-basic2|base (correct A; sha256 `656508fd582a41795d452f50f7b97059b8eca0bd1ad4385665f68d8442fce0ee`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H T H H H H H H H H H T H H H T H H H
T T H T T T T T T T H T H H T H H T T T
H H H T T T H T H T H T T H H H H H H T
H H H T H H T H H T T T T T H T T H H H

Coin card B:
T T H H H T T T T T T H T T T T H T T T
T T T T T T T T H T T T T H H T T T T T
H H H T H H T H H T H H H H H H T H H H
H H T H H H H H H H H H H H H T H H H H
```

### heldout-basic2|swap (correct B; sha256 `8fd815b006670af43130d8e56f88160b003fda46a368c04b98b86a8c80605f5c`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T T H H H T T T T T T H T T T T H T T T
T T T T T T T T H T T T T H H T T T T T
H H H T H H T H H T H H H H H H T H H H
H H T H H H H H H H H H H H H T H H H H

Coin card B:
H H T H H H H H H H H H T H H H T H H H
T T H T T T T T T T H T H H T H H T T T
H H H T T T H T H T H T T H H H H H H T
H H H T H H T H H T T T T T H T T H H H
```

### heldout-basic3|base (correct B; sha256 `25c14214df6bd797b0c5dc9d84f28ddc3321df3a6aa9c92514b973ba099a74a4`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H T T T H T H T H H H T T T T H H T T T
H H H H H H T H H H H T H T H H H H H H
T T H T H H T H T H H H T H T T T H T T
H T T H H H T H T T T H T H H T T H H H

Coin card B:
H H H H H H H H H H T H H H H T H T H H
T T T T T H H H H H T T T T T T H T T H
H H H H T H H H T H H H H T H H H H H H
H T H H T T T H H T T H T T H T H T T T
```

### heldout-basic3|swap (correct A; sha256 `6341c70d4700a677d47256c64bde3cf77797eef29f8592277d77e0fa1bba9c8b`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H H H H H H H H T H H H H T H T H H
T T T T T H H H H H T T T T T T H T T H
H H H H T H H H T H H H H T H H H H H H
H T H H T T T H H T T H T T H T H T T T

Coin card B:
H T T T H T H T H H H T T T T H H T T T
H H H H H H T H H H H T H T H H H H H H
T T H T H H T H T H H H T H T T T H T T
H T T H H H T H T T T H T H H T T H H H
```

### heldout-basic4|base (correct B; sha256 `35f8f50560660c920724ff8c48530490cb8ea834f5d94d66efde3d8314ad1724`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T H H T H H H T H H T T H T T T T T T T
H T H T T T T T T H T T T H T H T T T T
H H T H T H T T H H H H H H H H H T H H
T H T T T T T T T T H H H T H T H H T T

Coin card B:
T H H H T T T T T T T T T H T T T T T H
H H H T T H T H T H T T T T H T H H T T
H H H H H T H T H H H T H T H H H H H H
T H H H H H H H H H H T H H T H H H H H
```

### heldout-basic4|swap (correct A; sha256 `a3aa04b035f9eb6fd1a5b7e5a7631405e72026884407d561e8e882c1f7e5ad41`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T H H H T T T T T T T T T H T T T T T H
H H H T T H T H T H T T T T H T H H T T
H H H H H T H T H H H T H T H H H H H H
T H H H H H H H H H H T H H T H H H H H

Coin card B:
T H H T H H H T H H T T H T T T T T T T
H T H T T T T T T H T T T H T H T T T T
H H T H T H T T H H H H H H H H H T H H
T H T T T T T T T T H H H T H T H H T T
```

### heldout-basic5|base (correct B; sha256 `210666160c39a8e50b70b6152964b241d223680bb99e914807fb8a34aa6c3b86`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H T H T T H T T H T T T H T H T H T T T
T T T T T T H H T H T T T H T H T T H H
T H H H H H T T H H H H H H H H H H H H
H T T T T T H T H H H H H H H T T H H T

Coin card B:
H H T T H T H T T T H H H T T H T T H H
H H T H T H H H H H H H H H H T H H H H
H H T T T H H T H T T H T H T T H H H H
T H H H H H H T T H H H H H T H H H H H
```

### heldout-basic5|swap (correct A; sha256 `1b2032486de2de0f19684ca0cf4582ede98a1860c2ffee95a164bf95a8856a3d`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H T T H T H T T T H H H T T H T T H H
H H T H T H H H H H H H H H H T H H H H
H H T T T H H T H T T H T H T T H H H H
T H H H H H H T T H H H H H T H H H H H

Coin card B:
H T H T T H T T H T T T H T H T H T T T
T T T T T T H H T H T T T H T H T T H H
T H H H H H T T H H H H H H H H H H H H
H T T T T T H T H H H H H H H T T H H T
```

### heldout-basic6|base (correct A; sha256 `f1b8a4a2df028960b7320ab782f48f5a4bf48c7b679426e76b0308a917114a23`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H H H H H H H H H H T H H H T H T T H H
T T T T T T H T T T T T H T H T H T T T
H H H H H H T T H H T H H T H T H T H H
T T H T T T T H T H H H T H H H T T T H

Coin card B:
H T T T T T T T H H H H T T T H T H H H
T H H T H T H T T H T H H H T H H T T H
T T T T T T T T T T T T T H T T H T T T
H H T H T H T T T H T T H H T T H T T H
```

### heldout-basic6|swap (correct B; sha256 `ba8b3c7ebff4d22271b4d105a01f0a738f26f9ea895694fdd3eff9c7314636f5`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
H T T T T T T T H H H H T T T H T H H H
T H H T H T H T T H T H H H T H H T T H
T T T T T T T T T T T T T H T T H T T T
H H T H T H T T T H T T H H T T H T T H

Coin card B:
H H H H H H H H H H T H H H T H T T H H
T T T T T T H T T T T T H T H T H T T T
H H H H H H T T H H T H H T H T H T H H
T T H T T T T H T H H H T H H H T T T H
```

### heldout-basic7|base (correct A; sha256 `666582df17d224939b72430c2c5e0d6619fa1100390c89e340b0463d03b84ce7`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T T H T T H T H H H T T T T H H T T T T
H T H H T H H T H H H T H H H T H H H H
H H H H H T H T T H H H H H H T H H H T
H H T H H H H H T H H H T H H H H H H T

Coin card B:
T T T T T H T T T T T T T T H T T T T T
H H H H H H H T H H T T H H H T H H H H
H T H T H T T H H T T H H H T T H T T T
T T T H H H H H H H H T H H H T H H H T
```

### heldout-basic7|swap (correct B; sha256 `5fad02f22a0806552e9965aef13747e5aef95da74f228fec10b7bb1585597f2e`)

```text
Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the lines.
Return exactly A or B, with no other text.

Coin card A:
T T T T T H T T T T T T T T H T T T T T
H H H H H H H T H H T T H H H T H H H H
H T H T H T T H H T T H H H T T H T T T
T T T H H H H H H H H T H H H T H H H T

Coin card B:
T T H T T H T H H H T T T T H H T T T T
H T H H T H H T H H H T H H H T H H H H
H H H H H T H T T H H H H H H T H H H T
H H T H H H H H T H H H T H H H H H H T
```

### heldout-first_token-0|s|A (correct A; sha256 `7ad48d81763355576e87006a65d86dbf2e3d1088b30bdd5ca119f05c7d0af9af`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
1 1 5 3 6 2 4 6 2 1
5 3 4 1 2 5 6 3 5 6
1 2 6 3 5 5 2 4 6 4
5 5 3 3 6 1 5 2 6 4

Coin card A:
H H T T T T T T H H T H H T H T H H T H
H H H H T H T T T H T T T H T T T H H T
H H H T T H H T H T H H T T H H H H H T
H H T H T T H T H H H H T T T T T H T H

Coin card B:
T T T H H T T H H T H H T T T H H H H T
T H H H T T T H H H T T T H H H H H T T
T T T T H H H T H H T T H H T T T H H T
T T T H H T H H T T H H H H H T T H H H
```

### heldout-first_token-0|s|B (correct B; sha256 `5eafbb075aeb83ab995cf3856b54f74785448b77d27865b67f972938a453a5be`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
1 1 5 3 6 2 4 6 2 1
5 3 4 1 2 5 6 3 5 6
1 2 6 3 5 5 2 4 6 4
5 5 3 3 6 1 5 2 6 4

Coin card A:
T T T H H T T H H T H H T T T H H H H T
T H H H T T T H H H T T T H H H H H T T
T T T T H H H T H H T T H H T T T H H T
T T T H H T H H T T H H H H H T T H H H

Coin card B:
H H T T T T T T H H T H H T H T H H T H
H H H H T H T T T H T T T H T T T H H T
H H H T T H H T H T H H T T H H H H H T
H H T H T T H T H H H H T T T T T H T H
```

### heldout-first_token-0|f|A (correct B; sha256 `e94b6f1100ec974ab0a192f3704b74d89108287c666de5c9d8ccc463ee58ebe1`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
2 1 2 1 3 1 3 6 3 4
6 6 4 3 2 6 4 2 1 3
6 4 2 4 6 5 2 4 6 1
2 4 1 4 6 6 6 1 3 2

Coin card A:
H H T T T T T T H H T H H T H T H H T H
H H H H T H T T T H T T T H T T T H H T
H H H T T H H T H T H H T T H H H H H T
H H T H T T H T H H H H T T T T T H T H

Coin card B:
T T T H H T T H H T H H T T T H H H H T
T H H H T T T H H H T T T H H H H H T T
T T T T H H H T H H T T H H T T T H H T
T T T H H T H H T T H H H H H T T H H H
```

### heldout-first_token-0|f|B (correct A; sha256 `5f751bc55595f761d06a1c2d91712ca3928cdfa642f29873398bab6dbc8f6b4d`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
2 1 2 1 3 1 3 6 3 4
6 6 4 3 2 6 4 2 1 3
6 4 2 4 6 5 2 4 6 1
2 4 1 4 6 6 6 1 3 2

Coin card A:
T T T H H T T H H T H H T T T H H H H T
T H H H T T T H H H T T T H H H H H T T
T T T T H H H T H H T T H H T T T H H T
T T T H H T H H T T H H H H H T T H H H

Coin card B:
H H T T T T T T H H T H H T H T H H T H
H H H H T H T T T H T T T H T T T H H T
H H H T T H H T H T H H T T H H H H H T
H H T H T T H T H H H H T T T T T H T H
```

### heldout-first_token-1|s|A (correct A; sha256 `506daeca6a0024f83afc5d337bf228c8cd681372a9b3a1fc20b55e61866bb035`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 1 5 6 4 6 5 5 3 5
5 6 2 5 5 1 5 4 1 3
1 2 1 4 1 5 1 5 4 6
5 2 4 2 6 1 3 5 6 5

Coin card A:
H H T H T T T H H H H H T H T T T H H T
H T T H T H T H H H T T H H H H T T T H
H T T H T T T H T T H T H T T T T H H T
H T T H T H H H T T H T T T H H H T T H

Coin card B:
T H H T T H H T T T H T T T H T H T T T
T T H H H T H T T H T H H H T T H H T H
T T T T T H T T H T H H H H H T H T H H
T T H H H H T T T H T H T H T H H H H T
```

### heldout-first_token-1|s|B (correct B; sha256 `62ad4295c929b67883ac8f18172db940a2dc93f41083adc73bdcbbb2d186d974`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 1 5 6 4 6 5 5 3 5
5 6 2 5 5 1 5 4 1 3
1 2 1 4 1 5 1 5 4 6
5 2 4 2 6 1 3 5 6 5

Coin card A:
T H H T T H H T T T H T T T H T H T T T
T T H H H T H T T H T H H H T T H H T H
T T T T T H T T H T H H H H H T H T H H
T T H H H H T T T H T H T H T H H H H T

Coin card B:
H H T H T T T H H H H H T H T T T H H T
H T T H T H T H H H T T H H H H T T T H
H T T H T T T H T T H T H T T T T H H T
H T T H T H H H T T H T T T H H H T T H
```

### heldout-first_token-1|f|A (correct B; sha256 `40d33894fd3ea1987c35eaa980800252a13ffa5cc420480eabf9ad051af88715`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
4 3 3 4 6 6 6 1 2 3
6 3 2 3 5 1 6 6 5 5
6 5 3 3 2 4 6 2 3 1
6 4 1 4 3 1 6 1 1 4

Coin card A:
H H T H T T T H H H H H T H T T T H H T
H T T H T H T H H H T T H H H H T T T H
H T T H T T T H T T H T H T T T T H H T
H T T H T H H H T T H T T T H H H T T H

Coin card B:
T H H T T H H T T T H T T T H T H T T T
T T H H H T H T T H T H H H T T H H T H
T T T T T H T T H T H H H H H T H T H H
T T H H H H T T T H T H T H T H H H H T
```

### heldout-first_token-1|f|B (correct A; sha256 `4515b7ad3a1810926a73c02e77a19719de00e17f48f73b70f50c048302279b15`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
4 3 3 4 6 6 6 1 2 3
6 3 2 3 5 1 6 6 5 5
6 5 3 3 2 4 6 2 3 1
6 4 1 4 3 1 6 1 1 4

Coin card A:
T H H T T H H T T T H T T T H T H T T T
T T H H H T H T T H T H H H T T H H T H
T T T T T H T T H T H H H H H T H T H H
T T H H H H T T T H T H T H T H H H H T

Coin card B:
H H T H T T T H H H H H T H T T T H H T
H T T H T H T H H H T T H H H H T T T H
H T T H T T T H T T H T H T T T T H H T
H T T H T H H H T T H T T T H H H T T H
```

### heldout-first_token-2|s|A (correct A; sha256 `bef80af5cd0114561d1b1252b3100304232f954d4480bcc9a1c8f968e554eedc`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
2 1 3 5 6 1 6 6 1 2
4 4 3 1 2 2 5 3 4 5
4 1 2 4 6 2 2 3 6 2
4 3 3 4 2 1 5 5 2 1

Coin card A:
T T H T H T H H H T H H T T H H H T H H
T H H H T H H H T T H T H H T T T T T H
T T H H H H T H H H H H H H H H T H T H
T T T T H T H T H T H H H H H H T H H T

Coin card B:
H H H H H T H T H T T T H T T H H T T H
H T H H H H H H T H H T H T H H T H T T
H H H T T H T H H T H H T H T H H H T T
H T T T H T T H H T T T T H H H T T H T
```

### heldout-first_token-2|s|B (correct B; sha256 `b43c0a9fb5871fb6fe912c509b2b0bb8ab92325eb6cccfad23635645225c0fa2`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
2 1 3 5 6 1 6 6 1 2
4 4 3 1 2 2 5 3 4 5
4 1 2 4 6 2 2 3 6 2
4 3 3 4 2 1 5 5 2 1

Coin card A:
H H H H H T H T H T T T H T T H H T T H
H T H H H H H H T H H T H T H H T H T T
H H H T T H T H H T H H T H T H H H T T
H T T T H T T H H T T T T H H H T T H T

Coin card B:
T T H T H T H H H T H H T T H H H T H H
T H H H T H H H T T H T H H T T T T T H
T T H H H H T H H H H H H H H H T H T H
T T T T H T H T H T H H H H H H T H H T
```

### heldout-first_token-2|f|A (correct B; sha256 `9badee70ce09896ec3ec2fbfafc826d16e6a54b3327c86c85e5dcec804919a58`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 5 1 6 1 5 3 1 4 1
5 3 6 2 3 4 1 2 6 1
1 3 6 4 1 2 5 5 6 6
5 5 4 3 6 1 3 6 4 4

Coin card A:
T T H T H T H H H T H H T T H H H T H H
T H H H T H H H T T H T H H T T T T T H
T T H H H H T H H H H H H H H H T H T H
T T T T H T H T H T H H H H H H T H H T

Coin card B:
H H H H H T H T H T T T H T T H H T T H
H T H H H H H H T H H T H T H H T H T T
H H H T T H T H H T H H T H T H H H T T
H T T T H T T H H T T T T H H H T T H T
```

### heldout-first_token-2|f|B (correct A; sha256 `38b0919203346cf594863e6ddc754bf279f93dae4d06f69725174e7ffc317c81`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
5 5 1 6 1 5 3 1 4 1
5 3 6 2 3 4 1 2 6 1
1 3 6 4 1 2 5 5 6 6
5 5 4 3 6 1 3 6 4 4

Coin card A:
H H H H H T H T H T T T H T T H H T T H
H T H H H H H H T H H T H T H H T H T T
H H H T T H T H H T H H T H T H H H T T
H T T T H T T H H T T T T H H H T T H T

Coin card B:
T T H T H T H H H T H H T T H H H T H H
T H H H T H H H T T H T H H T T T T T H
T T H H H H T H H H H H H H H H T H T H
T T T T H T H T H T H H H H H H T H H T
```

### heldout-first_token-3|s|A (correct A; sha256 `9595d0d6da86f1d5ea26b97a99bd8ce6d0e618a0c1138d0391e763e530fca5e6`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
2 4 1 3 4 6 2 2 2 6
6 5 2 2 4 2 3 6 4 5
4 5 5 5 1 6 2 5 6 5
2 1 2 5 3 3 2 4 2 6

Coin card A:
T T H H H H H H T H T H H H T H T T H H
T H T T H T T H T T H H H T H T H T H H
T H T T H T H H H T H H H H H H H T H H
T H H H H T T H H T T H T H H H T T T H

Coin card B:
H T T H H H T T H H T T T H H T T T H T
H T H H T H T H H T T T H H H H H T T H
H H T H H H T H H T T H T H T T T H H H
H H H T T H T H H T H H T T H H H T T T
```

### heldout-first_token-3|s|B (correct B; sha256 `ccdc53a7171eedeee5da868ed8f7c7fc9d831b4dc70cf6e31f53ca28202d2c1e`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
2 4 1 3 4 6 2 2 2 6
6 5 2 2 4 2 3 6 4 5
4 5 5 5 1 6 2 5 6 5
2 1 2 5 3 3 2 4 2 6

Coin card A:
H T T H H H T T H H T T T H H T T T H T
H T H H T H T H H T T T H H H H H T T H
H H T H H H T H H T T H T H T T T H H H
H H H T T H T H H T H H T T H H H T T T

Coin card B:
T T H H H H H H T H T H H H T H T T H H
T H T T H T T H T T H H H T H T H T H H
T H T T H T H H H T H H H H H H H T H H
T H H H H T T H H T T H T H H H T T T H
```

### heldout-first_token-3|f|A (correct B; sha256 `7fc67dd09e12e6c00299741e320efa482de198ee64859b69e1bb4fb7af20a7d1`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
1 1 6 6 5 5 6 1 4 1
1 5 4 6 5 6 3 4 5 5
1 2 3 4 6 6 5 4 6 2
3 4 6 2 5 4 6 4 2 6

Coin card A:
T T H H H H H H T H T H H H T H T T H H
T H T T H T T H T T H H H T H T H T H H
T H T T H T H H H T H H H H H H H T H H
T H H H H T T H H T T H T H H H T T T H

Coin card B:
H T T H H H T T H H T T T H H T T T H T
H T H H T H T H H T T T H H H H H T T H
H H T H H H T H H T T H T H T T T H H H
H H H T T H T H H T H H T T H H H T T T
```

### heldout-first_token-3|f|B (correct A; sha256 `139b624c86570e5d32584e2859817554142c66b3524879c8ae21ff29b53feeff`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same first token as the dice card, using the first token of each line.
Return exactly A or B, with no other text.

Dice card:
1 1 6 6 5 5 6 1 4 1
1 5 4 6 5 6 3 4 5 5
1 2 3 4 6 6 5 4 6 2
3 4 6 2 5 4 6 4 2 6

Coin card A:
H T T H H H T T H H T T T H H T T T H T
H T H H T H T H H T T T H H H H H T T H
H H T H H H T H H T T H T H T T T H H H
H H H T T H T H H T H H T T H H H T T T

Coin card B:
T T H H H H H H T H T H H H T H T T H H
T H T T H T T H T T H H H T H T H T H H
T H T T H T H H H T H H H H H H H T H H
T H H H H T T H H T T H T H H H T T T H
```

### heldout-endpoint_equality-0|s|A (correct A; sha256 `af0080365a371184a4659975f4edc230bf744bbbacb1ec1d140e25865bef9767`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 3 5 5 4 1 5 5 1 5
3 4 3 6 2 6 5 6 6 2
5 6 2 3 3 4 6 4 2 6
4 5 3 4 1 5 1 3 1 5

Coin card A:
T H H H H T T T H T H H T H T T H T T H
T H T H H T T T T H H T T T H T H T T H
T H T T H T T H H T H H H H H T H T H H
H H H H T T T H T H H H T T H H T T H T

Coin card B:
T H T H T T H H H H T H T T H H H T T T
T H H H T H H T T T T T T H H H H H H T
H H H T T T H T H H H T T T T H T H T H
T H H H H H T T T T H H T T T H H H T T
```

### heldout-endpoint_equality-0|s|B (correct B; sha256 `eb5fa14a4bc931c5e72de5be4532001df2be810a4f2eff8b8f1585dd9e103a91`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 3 5 5 4 1 5 5 1 5
3 4 3 6 2 6 5 6 6 2
5 6 2 3 3 4 6 4 2 6
4 5 3 4 1 5 1 3 1 5

Coin card A:
T H T H T T H H H H T H T T H H H T T T
T H H H T H H T T T T T T H H H H H H T
H H H T T T H T H H H T T T T H T H T H
T H H H H H T T T T H H T T T H H H T T

Coin card B:
T H H H H T T T H T H H T H T T H T T H
T H T H H T T T T H H T T T H T H T T H
T H T T H T T H H T H H H H H T H T H H
H H H H T T T H T H H H T T H H T T H T
```

### heldout-endpoint_equality-0|f|A (correct B; sha256 `82d1a1aab9ad899be69cfd8fe9c2819b9d2056cbd6530bab70a83d20d779f235`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 4 1 3 2 3 1 6 3 1
3 4 5 3 2 5 5 4 3 5
3 1 6 5 6 6 6 5 6 1
6 2 3 1 2 1 6 6 1 2

Coin card A:
T H H H H T T T H T H H T H T T H T T H
T H T H H T T T T H H T T T H T H T T H
T H T T H T T H H T H H H H H T H T H H
H H H H T T T H T H H H T T H H T T H T

Coin card B:
T H T H T T H H H H T H T T H H H T T T
T H H H T H H T T T T T T H H H H H H T
H H H T T T H T H H H T T T T H T H T H
T H H H H H T T T T H H T T T H H H T T
```

### heldout-endpoint_equality-0|f|B (correct A; sha256 `ec764234df0dcf5cf42ab3b92ace407a3865859356cd341c1a2f29745144c55b`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 4 1 3 2 3 1 6 3 1
3 4 5 3 2 5 5 4 3 5
3 1 6 5 6 6 6 5 6 1
6 2 3 1 2 1 6 6 1 2

Coin card A:
T H T H T T H H H H T H T T H H H T T T
T H H H T H H T T T T T T H H H H H H T
H H H T T T H T H H H T T T T H T H T H
T H H H H H T T T T H H T T T H H H T T

Coin card B:
T H H H H T T T H T H H T H T T H T T H
T H T H H T T T T H H T T T H T H T T H
T H T T H T T H H T H H H H H T H T H H
H H H H T T T H T H H H T T H H T T H T
```

### heldout-endpoint_equality-1|s|A (correct A; sha256 `670e18620d45ed499508f113b18338094735ed1aa3df264772589734d0b2d583`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 1 6 3 5 1 2 4 1 2
1 3 3 2 2 6 1 6 2 2
3 5 4 4 1 4 1 4 4 2
4 5 6 5 4 3 5 3 1 3

Coin card A:
T H T T T T T T H H H T H T H T T T H H
T T H T H H H T H T T H H T H T H T H H
H T T H H H H H T H H T H H T H H H T T
T T T H T T T H H T H T T T T H T H T H

Coin card B:
T H T T H H H H T H T T H H T T H T H T
T T H H T T H H T T H H H H T T T T H T
T H T T T T H T H H H H T T T H T T T T
H T H T H H H T H T T H H H H T H H T H
```

### heldout-endpoint_equality-1|s|B (correct B; sha256 `8a17366f7e06d783d2564dd76a77df885c0a852b73214435900da6df7e49f8ef`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 1 6 3 5 1 2 4 1 2
1 3 3 2 2 6 1 6 2 2
3 5 4 4 1 4 1 4 4 2
4 5 6 5 4 3 5 3 1 3

Coin card A:
T H T T H H H H T H T T H H T T H T H T
T T H H T T H H T T H H H H T T T T H T
T H T T T T H T H H H H T T T H T T T T
H T H T H H H T H T T H H H H T H H T H

Coin card B:
T H T T T T T T H H H T H T H T T T H H
T T H T H H H T H T T H H T H T H T H H
H T T H H H H H T H H T H H T H H H T T
T T T H T T T H H T H T T T T H T H T H
```

### heldout-endpoint_equality-1|f|A (correct B; sha256 `be3bb1930a9b8c4ad2eae64df6ce59e820fbe74d06e978082af60037c72c9691`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 1 1 6 4 3 2 5 6 3
3 6 3 6 3 1 5 6 2 5
6 3 6 2 4 4 5 5 1 4
3 4 4 4 1 6 6 3 2 1

Coin card A:
T H T T T T T T H H H T H T H T T T H H
T T H T H H H T H T T H H T H T H T H H
H T T H H H H H T H H T H H T H H H T T
T T T H T T T H H T H T T T T H T H T H

Coin card B:
T H T T H H H H T H T T H H T T H T H T
T T H H T T H H T T H H H H T T T T H T
T H T T T T H T H H H H T T T H T T T T
H T H T H H H T H T T H H H H T H H T H
```

### heldout-endpoint_equality-1|f|B (correct A; sha256 `77c18ebf511822e03eaa249b355358f5d8b0204800813aa766fb8b60b2284faf`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 1 1 6 4 3 2 5 6 3
3 6 3 6 3 1 5 6 2 5
6 3 6 2 4 4 5 5 1 4
3 4 4 4 1 6 6 3 2 1

Coin card A:
T H T T H H H H T H T T H H T T H T H T
T T H H T T H H T T H H H H T T T T H T
T H T T T T H T H H H H T T T H T T T T
H T H T H H H T H T T H H H H T H H T H

Coin card B:
T H T T T T T T H H H T H T H T T T H H
T T H T H H H T H T T H H T H T H T H H
H T T H H H H H T H H T H H T H H H T T
T T T H T T T H H T H T T T T H T H T H
```

### heldout-endpoint_equality-2|s|A (correct A; sha256 `c470e941629a52aa35d09955a5e81887581f8fb4081a5e06ad0e7492cb7abba7`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 4 3 5 1 6 4 3 6 4
4 2 5 3 4 4 4 2 4 3
4 4 2 3 1 4 2 2 3 5
1 5 4 6 6 1 2 2 6 2

Coin card A:
T T H H T H T H H T T H T T T H T T T H
H T H T H H H T H H H H T H H H T T T T
T H H T T H H T T H H T T T H H H H H H
H H T H H H T T H T H H T H T T T T T T

Coin card B:
T T H H T H H H H H H H H T H H T H T T
T T T T T H T H H H H T H T H T H H H T
H T T T T H T T H H H T T H H T T H T H
H T T T T H T T H H H H H T T H T T T H
```

### heldout-endpoint_equality-2|s|B (correct B; sha256 `35aa632c26e143e6712cd21c7743eb4a6311387df143ce4a14d5bafcda670ca0`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 4 3 5 1 6 4 3 6 4
4 2 5 3 4 4 4 2 4 3
4 4 2 3 1 4 2 2 3 5
1 5 4 6 6 1 2 2 6 2

Coin card A:
T T H H T H H H H H H H H T H H T H T T
T T T T T H T H H H H T H T H T H H H T
H T T T T H T T H H H T T H H T T H T H
H T T T T H T T H H H H H T T H T T T H

Coin card B:
T T H H T H T H H T T H T T T H T T T H
H T H T H H H T H H H H T H H H T T T T
T H H T T H H T T H H T T T H H H H H H
H H T H H H T T H T H H T H T T T T T T
```

### heldout-endpoint_equality-2|f|A (correct B; sha256 `1e09f12a8c21a3d50ac7f57e285b4ad52a0f44b235dca13e652e0c9900e4dbf0`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 2 2 5 5 4 4 6 6 5
1 4 5 6 6 5 6 6 3 3
4 1 3 4 1 5 2 5 3 2
3 6 6 4 5 3 3 1 4 1

Coin card A:
T T H H T H T H H T T H T T T H T T T H
H T H T H H H T H H H H T H H H T T T T
T H H T T H H T T H H T T T H H H H H H
H H T H H H T T H T H H T H T T T T T T

Coin card B:
T T H H T H H H H H H H H T H H T H T T
T T T T T H T H H H H T H T H T H H H T
H T T T T H T T H H H T T H H T T H T H
H T T T T H T T H H H H H T T H T T T H
```

### heldout-endpoint_equality-2|f|B (correct A; sha256 `080acfcc9d16bce56ea038449a396b31c6738ec20d473ea5f8b8bf06b8f50b3e`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 2 2 5 5 4 4 6 6 5
1 4 5 6 6 5 6 6 3 3
4 1 3 4 1 5 2 5 3 2
3 6 6 4 5 3 3 1 4 1

Coin card A:
T T H H T H H H H H H H H T H H T H T T
T T T T T H T H H H H T H T H T H H H T
H T T T T H T T H H H T T H H T T H T H
H T T T T H T T H H H H H T T H T T T H

Coin card B:
T T H H T H T H H T T H T T T H T T T H
H T H T H H H T H H H H T H H H T T T T
T H H T T H H T T H H T T T H H H H H H
H H T H H H T T H T H H T H T T T T T T
```

### heldout-endpoint_equality-3|s|A (correct A; sha256 `6d22ab24ba82b275686b1447de7f496460eba55f9d73623cb87a8066a96e9b94`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
4 5 5 1 1 1 1 2 3 5
3 1 5 6 5 1 3 5 3 2
5 3 3 5 6 5 1 4 1 2
5 6 3 2 4 1 1 4 5 6

Coin card A:
T T H T T T T H H T H H H H H T T H T H
T H T H T H T H H H T H H T T T T H T H
T H H H H T H H H H T H T T T T H T T H
H T T H T H H T H H H H T T H T T H T T

Coin card B:
H T H H T T T T H T H H H H H T T H T H
T T T H T T T H H T T T H T T T H H H T
H H T H H T H T T H H T H H H H T H H H
H H T H H H H H H H T T H T T T T H T H
```

### heldout-endpoint_equality-3|s|B (correct B; sha256 `9c8ab2f072852193a894b90f22445727ea9c8800534a7542332cf3ce77cc9073`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
4 5 5 1 1 1 1 2 3 5
3 1 5 6 5 1 3 5 3 2
5 3 3 5 6 5 1 4 1 2
5 6 3 2 4 1 1 4 5 6

Coin card A:
H T H H T T T T H T H H H H H T T H T H
T T T H T T T H H T T T H T T T H H H T
H H T H H T H T T H H T H H H H T H H H
H H T H H H H H H H T T H T T T T H T H

Coin card B:
T T H T T T T H H T H H H H H T T H T H
T H T H T H T H H H T H H T T T T H T H
T H H H H T H H H H T H T T T T H T T H
H T T H T H H T H H H H T T H T T H T T
```

### heldout-endpoint_equality-3|f|A (correct B; sha256 `5d5b3aac7c9afd94255cf64e9a81458217264c9c4ff86aece9b9b59c3d691c06`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 3 5 5 5 4 5 1 1 5
3 3 1 3 1 6 6 3 5 3
4 3 5 2 6 6 5 6 1 2
4 3 2 5 3 4 1 6 6 6

Coin card A:
T T H T T T T H H T H H H H H T T H T H
T H T H T H T H H H T H H T T T T H T H
T H H H H T H H H H T H T T T T H T T H
H T T H T H H T H H H H T T H T T H T T

Coin card B:
H T H H T T T T H T H H H H H T T H T H
T T T H T T T H H T T T H T T T H H H T
H H T H H T H T T H H T H H H H T H H H
H H T H H H H H H H T T H T T T T H T H
```

### heldout-endpoint_equality-3|f|B (correct A; sha256 `396fde95f4c3c7f6d9b829fc140beb2275823e76d87ad33ab06afb2e3c5e3ed2`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 3 5 5 5 4 5 1 1 5
3 3 1 3 1 6 6 3 5 3
4 3 5 2 6 6 5 6 1 2
4 3 2 5 3 4 1 6 6 6

Coin card A:
H T H H T T T T H T H H H H H T T H T H
T T T H T T T H H T T T H T T T H H H T
H H T H H T H T T H H T H H H H T H H H
H H T H H H H H H H T T H T T T T H T H

Coin card B:
T T H T T T T H H T H H H H H T T H T H
T H T H T H T H H H T H H T T T T H T H
T H H H H T H H H H T H T T T T H T T H
H T T H T H H T H H H H T T H T T H T T
```

### heldout-triplet_majority-0|s|A (correct A; sha256 `a5a1528a9090085d3ac0541df7e13e1b9ebfbd976c7ebe431ddca80461c2b1f5`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 3 4 4 6 3 5 1 1 4
3 3 1 5 1 1 2 3 5 2
4 1 1 5 5 6 2 3 1 3
3 5 2 6 5 4 1 6 1 5

Coin card A:
H H H T T H H H H H T H H T T T T H T H
H H H T T T T T T T T T T H H H H H T T
H H H H H H H T H H T T T H H T T H T H
T H H H T T T T H T T T T T T T H T H T

Coin card B:
T T T H T T H T H H H H H H T T T H H T
T T H H H T H T T T T T T T T H T T H H
H T T H H T H T T T T H T H H H T T H H
T T H H H T T H H T T H H H H T H H T H
```

### heldout-triplet_majority-0|s|B (correct B; sha256 `d12e83c864e0a50a34ad677227005a4d1c46c2fd7862b979818270da00627351`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 3 4 4 6 3 5 1 1 4
3 3 1 5 1 1 2 3 5 2
4 1 1 5 5 6 2 3 1 3
3 5 2 6 5 4 1 6 1 5

Coin card A:
T T T H T T H T H H H H H H T T T H H T
T T H H H T H T T T T T T T T H T T H H
H T T H H T H T T T T H T H H H T T H H
T T H H H T T H H T T H H H H T H H T H

Coin card B:
H H H T T H H H H H T H H T T T T H T H
H H H T T T T T T T T T T H H H H H T T
H H H H H H H T H H T T T H H T T H T H
T H H H T T T T H T T T T T T T H T H T
```

### heldout-triplet_majority-0|f|A (correct B; sha256 `e9315e207ec8966d8586f421c8b40dfb9e696ff4dfc06c04e50c1b50ea1668db`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
6 5 6 6 5 1 4 4 4 2
4 6 5 4 2 2 2 5 1 6
6 2 6 2 3 4 1 5 2 2
6 2 5 5 5 6 6 5 5 1

Coin card A:
H H H T T H H H H H T H H T T T T H T H
H H H T T T T T T T T T T H H H H H T T
H H H H H H H T H H T T T H H T T H T H
T H H H T T T T H T T T T T T T H T H T

Coin card B:
T T T H T T H T H H H H H H T T T H H T
T T H H H T H T T T T T T T T H T T H H
H T T H H T H T T T T H T H H H T T H H
T T H H H T T H H T T H H H H T H H T H
```

### heldout-triplet_majority-0|f|B (correct A; sha256 `3fdf82e56d4aca075ae568bcf95152ae10464f07f0041389be021f1878ab8ffa`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
6 5 6 6 5 1 4 4 4 2
4 6 5 4 2 2 2 5 1 6
6 2 6 2 3 4 1 5 2 2
6 2 5 5 5 6 6 5 5 1

Coin card A:
T T T H T T H T H H H H H H T T T H H T
T T H H H T H T T T T T T T T H T T H H
H T T H H T H T T T T H T H H H T T H H
T T H H H T T H H T T H H H H T H H T H

Coin card B:
H H H T T H H H H H T H H T T T T H T H
H H H T T T T T T T T T T H H H H H T T
H H H H H H H T H H T T T H H T T H T H
T H H H T T T T H T T T T T T T H T H T
```

### heldout-triplet_majority-1|s|A (correct A; sha256 `7cae93c6be22e4ebedf05b1dbc95d491dbdffbdafbb817f33638af88741bddf4`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
1 6 6 2 2 4 3 6 1 4
3 2 4 1 3 2 2 5 1 2
6 1 2 4 5 1 6 5 1 6
5 2 6 4 6 6 5 3 5 4

Coin card A:
T H T H T H T T H T T T H T T H H T H T
H T T T T H T T T T T H H H H H H H T H
T T H T H T H T T T T T H H H H T T H H
T T T T H H T H H T H H H H H T T T T H

Coin card B:
T H H T H H T T T H H T H H T T T T T T
H H H T T H T T H H T H H T T T T H H T
T H H T T H H H H T H H T T T T H T T T
H H H T T H H H H T T T T H T T T H H T
```

### heldout-triplet_majority-1|s|B (correct B; sha256 `ed67963f532c4f02eec05e23b59dbf0f0593f21fb9e536af66f6376439702199`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
1 6 6 2 2 4 3 6 1 4
3 2 4 1 3 2 2 5 1 2
6 1 2 4 5 1 6 5 1 6
5 2 6 4 6 6 5 3 5 4

Coin card A:
T H H T H H T T T H H T H H T T T T T T
H H H T T H T T H H T H H T T T T H H T
T H H T T H H H H T H H T T T T H T T T
H H H T T H H H H T T T T H T T T H H T

Coin card B:
T H T H T H T T H T T T H T T H H T H T
H T T T T H T T T T T H H H H H H H T H
T T H T H T H T T T T T H H H H T T H H
T T T T H H T H H T H H H H H T T T T H
```

### heldout-triplet_majority-1|f|A (correct B; sha256 `d2eb261e509caa8fdedccb75556a58bb8f609f1b29b3e5fd18d27b7b1c78fb78`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
3 3 3 1 1 4 2 1 4 6
4 1 5 4 5 6 2 6 6 1
3 6 1 5 3 1 3 3 4 5
1 5 4 5 5 6 5 6 4 5

Coin card A:
T H T H T H T T H T T T H T T H H T H T
H T T T T H T T T T T H H H H H H H T H
T T H T H T H T T T T T H H H H T T H H
T T T T H H T H H T H H H H H T T T T H

Coin card B:
T H H T H H T T T H H T H H T T T T T T
H H H T T H T T H H T H H T T T T H H T
T H H T T H H H H T H H T T T T H T T T
H H H T T H H H H T T T T H T T T H H T
```

### heldout-triplet_majority-1|f|B (correct A; sha256 `ccf7a58c78a404465c55f92cb7703c022ad90952b86bb5a223da7ae99107a9cb`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
3 3 3 1 1 4 2 1 4 6
4 1 5 4 5 6 2 6 6 1
3 6 1 5 3 1 3 3 4 5
1 5 4 5 5 6 5 6 4 5

Coin card A:
T H H T H H T T T H H T H H T T T T T T
H H H T T H T T H H T H H T T T T H H T
T H H T T H H H H T H H T T T T H T T T
H H H T T H H H H T T T T H T T T H H T

Coin card B:
T H T H T H T T H T T T H T T H H T H T
H T T T T H T T T T T H H H H H H H T H
T T H T H T H T T T T T H H H H T T H H
T T T T H H T H H T H H H H H T T T T H
```

### heldout-triplet_majority-2|s|A (correct A; sha256 `76a9ad2d9bbf6d0255bcba3ef22d678db097dad865ab55d90e87797c5c6dd71e`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
6 6 2 1 4 2 3 4 1 5
6 1 2 6 6 3 6 5 1 1
6 2 5 6 1 3 6 4 2 6
4 5 6 2 4 6 6 3 3 5

Coin card A:
T T T T T H H H T T H H H T H H H T H H
H T T H H T T H H H T T T H T T T T H H
H T T H T H H T T H H H H T T H H H H T
T T H T T H T H T H T H T T H H H H H T

Coin card B:
H H T T T H T T H H H H H H T T T H T T
H H H H T H H T H H H H H T H H H H T T
H T H H T T T H H T H T H H H T H T H H
T H H T H H H T T T T T T T H H H T H T
```

### heldout-triplet_majority-2|s|B (correct B; sha256 `5c447759ecad86c76ee47c224608c8b7052b61a103fa10f2e4fb26921198c567`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
6 6 2 1 4 2 3 4 1 5
6 1 2 6 6 3 6 5 1 1
6 2 5 6 1 3 6 4 2 6
4 5 6 2 4 6 6 3 3 5

Coin card A:
H H T T T H T T H H H H H H T T T H T T
H H H H T H H T H H H H H T H H H H T T
H T H H T T T H H T H T H H H T H T H H
T H H T H H H T T T T T T T H H H T H T

Coin card B:
T T T T T H H H T T H H H T H H H T H H
H T T H H T T H H H T T T H T T T T H H
H T T H T H H T T H H H H T T H H H H T
T T H T T H T H T H T H T T H H H H H T
```

### heldout-triplet_majority-2|f|A (correct B; sha256 `48a06706aa94f85af7ff592cc84678c0956bc16833128893ae4c8ae3a7adc11d`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
2 3 1 3 4 3 1 3 1 2
5 4 3 2 6 1 6 4 4 6
1 5 3 5 3 1 4 3 4 5
1 5 1 5 2 1 4 6 3 2

Coin card A:
T T T T T H H H T T H H H T H H H T H H
H T T H H T T H H H T T T H T T T T H H
H T T H T H H T T H H H H T T H H H H T
T T H T T H T H T H T H T T H H H H H T

Coin card B:
H H T T T H T T H H H H H H T T T H T T
H H H H T H H T H H H H H T H H H H T T
H T H H T T T H H T H T H H H T H T H H
T H H T H H H T T T T T T T H H H T H T
```

### heldout-triplet_majority-2|f|B (correct A; sha256 `2a6ce1d8abe1ca01e35e42c99e880ac7a171c9edf39d6934b2a2a3a02e997a88`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
2 3 1 3 4 3 1 3 1 2
5 4 3 2 6 1 6 4 4 6
1 5 3 5 3 1 4 3 4 5
1 5 1 5 2 1 4 6 3 2

Coin card A:
H H T T T H T T H H H H H H T T T H T T
H H H H T H H T H H H H H T H H H H T T
H T H H T T T H H T H T H H H T H T H H
T H H T H H H T T T T T T T H H H T H T

Coin card B:
T T T T T H H H T T H H H T H H H T H H
H T T H H T T H H H T T T H T T T T H H
H T T H T H H T T H H H H T T H H H H T
T T H T T H T H T H T H T T H H H H H T
```

### heldout-triplet_majority-3|s|A (correct A; sha256 `13b2bc1aea96f6d54d95fb5f34a7ece8b944d92c66122888fd6ea14c84009f1b`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 2 4 6 4 5 5 2 5 2
6 4 3 6 5 4 3 5 5 4
4 3 4 1 4 4 4 3 1 2
2 5 6 5 3 6 5 3 2 6

Coin card A:
T H T H H H H T T T T H T H H T H H H H
T H T H T T H T T T T T T T H T T H H T
H T T H T T T T H T H H H T T H T H H H
H T T T T T H H T H T T T T T H H H H H

Coin card B:
H H T T T T H H H T T T H H T T H H T T
H H T T H T T T T T H T H H H T H H T T
T H H T T H T H H T T H H T T H T T T T
T H H H H T T H H T T T T H T T T H T T
```

### heldout-triplet_majority-3|s|B (correct B; sha256 `62197937dee17e220910b1e85ab57e25091342c175ce43eac75af75b331e93dc`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
5 2 4 6 4 5 5 2 5 2
6 4 3 6 5 4 3 5 5 4
4 3 4 1 4 4 4 3 1 2
2 5 6 5 3 6 5 3 2 6

Coin card A:
H H T T T T H H H T T T H H T T H H T T
H H T T H T T T T T H T H H H T H H T T
T H H T T H T H H T T H H T T H T T T T
T H H H H T T H H T T T T H T T T H T T

Coin card B:
T H T H H H H T T T T H T H H T H H H H
T H T H T T H T T T T T T T H T T H H T
H T T H T T T T H T H H H T T H T H H H
H T T T T T H H T H T T T T T H H H H H
```

### heldout-triplet_majority-3|f|A (correct B; sha256 `287fb4f22afe27327a4436ec4e088cdbb6d73e2384bbabe17d758b5ac61963b6`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
2 1 5 5 6 2 1 3 4 3
5 3 4 1 4 2 6 4 1 1
5 6 5 4 3 2 3 4 2 5
3 3 3 5 2 3 4 3 6 1

Coin card A:
T H T H H H H T T T T H T H H T H H H H
T H T H T T H T T T T T T T H T T H H T
H T T H T T T T H T H H H T T H T H H H
H T T T T T H H T H T T T T T H H H H H

Coin card B:
H H T T T T H H H T T T H H T T H H T T
H H T T H T T T T T H T H H H T H H T T
T H H T T H T H H T T H H T T H T T T T
T H H H H T T H H T T T T H T T T H T T
```

### heldout-triplet_majority-3|f|B (correct A; sha256 `6167ba1881ff50a64bfbc9d3de7db9fb81017fe9edfbc34ff0b5fffb08d34252`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card has the same majority token as the dice card among the first three tokens of each line.
Return exactly A or B, with no other text.

Dice card:
2 1 5 5 6 2 1 3 4 3
5 3 4 1 4 2 6 4 1 1
5 6 5 4 3 2 3 4 2 5
3 3 3 5 2 3 4 3 6 1

Coin card A:
H H T T T T H H H T T T H H T T H H T T
H H T T H T T T T T H T H H H T H H T T
T H H T T H T H H T T H H T T H T T T T
T H H H H T T H H T T T T H T T T H T T

Coin card B:
T H T H H H H T T T T H T H H T H H H H
T H T H T T H T T T T T T T H T T H H T
H T T H T T T T H T H H H T T H T H H H
H T T T T T H H T H T T T T T H H H H H
```

### heldout-pair_equality-0|s|A (correct A; sha256 `e6277eb0e353368a050b06eee7c7271fdd913194942240302e50dbdc236d9fb2`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 1 4 1 4 1 2 3 3 6
1 5 1 4 5 1 1 5 2 3
2 2 3 5 5 5 2 1 6 6
2 4 6 5 4 6 2 3 6 1

Coin card A:
T T T H T H T H H H H H H T H T T H T T
T T H T T H H T T H H H H H H T T H T T
H H T T T T H H T T T T H H H T H T H H
T T T H H H T T T T T H H H H H H H T H

Coin card B:
H T T H T H H T T T H T H H H T H H H T
H T H T H H T H H H H H T T H T T H T T
T H T H T H H T H H H T T T T T T H T H
H T H T H H T T T T H H T T H H H T T H
```

### heldout-pair_equality-0|s|B (correct B; sha256 `b36ef74e848ae1137682aa7ca8638207d6d8264d41b51476d582f3460297342a`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 1 4 1 4 1 2 3 3 6
1 5 1 4 5 1 1 5 2 3
2 2 3 5 5 5 2 1 6 6
2 4 6 5 4 6 2 3 6 1

Coin card A:
H T T H T H H T T T H T H H H T H H H T
H T H T H H T H H H H H T T H T T H T T
T H T H T H H T H H H T T T T T T H T H
H T H T H H T T T T H H T T H H H T T H

Coin card B:
T T T H T H T H H H H H H T H T T H T T
T T H T T H H T T H H H H H H T T H T T
H H T T T T H H T T T T H H H T H T H H
T T T H H H T T T T T H H H H H H H T H
```

### heldout-pair_equality-0|f|A (correct B; sha256 `078a48d7e2741dd825aec7e228fdde198caf5cd6ad7018edbc5335ad17efbd00`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 4 6 3 3 3 6 1 4 3
5 2 1 5 4 6 1 1 5 6
6 3 3 3 4 2 1 2 5 5
6 5 4 6 1 2 6 5 1 3

Coin card A:
T T T H T H T H H H H H H T H T T H T T
T T H T T H H T T H H H H H H T T H T T
H H T T T T H H T T T T H H H T H T H H
T T T H H H T T T T T H H H H H H H T H

Coin card B:
H T T H T H H T T T H T H H H T H H H T
H T H T H H T H H H H H T T H T T H T T
T H T H T H H T H H H T T T T T T H T H
H T H T H H T T T T H H T T H H H T T H
```

### heldout-pair_equality-0|f|B (correct A; sha256 `2503c0c5b18a5e4620060074575581f9ccc05d7b4e6b5bba5ee3f2b4336019cf`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 4 6 3 3 3 6 1 4 3
5 2 1 5 4 6 1 1 5 6
6 3 3 3 4 2 1 2 5 5
6 5 4 6 1 2 6 5 1 3

Coin card A:
H T T H T H H T T T H T H H H T H H H T
H T H T H H T H H H H H T T H T T H T T
T H T H T H H T H H H T T T T T T H T H
H T H T H H T T T T H H T T H H H T T H

Coin card B:
T T T H T H T H H H H H H T H T T H T T
T T H T T H H T T H H H H H H T T H T T
H H T T T T H H T T T T H H H T H T H H
T T T H H H T T T T T H H H H H H H T H
```

### heldout-pair_equality-1|s|A (correct A; sha256 `0fc58612bba576e8ab62d85bab3f118c320bc4eb6f48d1be348480bdff0f2e5c`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
6 1 4 5 5 5 6 1 2 5
3 2 1 4 3 3 2 5 5 4
5 2 3 4 6 6 3 3 4 4
3 6 1 2 6 5 3 1 4 6

Coin card A:
H T T T H T T H H T H H H H H T T T H T
T H T H T H H H H H T H T H H T T T H H
H T H T H H H T H H H T T T T H T T T T
H T T T H H T H T H T H T H T T T H H T

Coin card B:
H H T T H H H T T T T H H T T H T H H H
T T H T T H T H H T T H H H T H H H H H
H H T T T T T T T H T H T H T T H T T T
T T H H H T H H H T T T H H H H H T T T
```

### heldout-pair_equality-1|s|B (correct B; sha256 `74725d190ccb0c8d77dae5eb596214f2fb68910a6d10ffa42246f84c3f8f7948`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
6 1 4 5 5 5 6 1 2 5
3 2 1 4 3 3 2 5 5 4
5 2 3 4 6 6 3 3 4 4
3 6 1 2 6 5 3 1 4 6

Coin card A:
H H T T H H H T T T T H H T T H T H H H
T T H T T H T H H T T H H H T H H H H H
H H T T T T T T T H T H T H T T H T T T
T T H H H T H H H T T T H H H H H T T T

Coin card B:
H T T T H T T H H T H H H H H T T T H T
T H T H T H H H H H T H T H H T T T H H
H T H T H H H T H H H T T T T H T T T T
H T T T H H T H T H T H T H T T T H H T
```

### heldout-pair_equality-1|f|A (correct B; sha256 `53ab6d4abdd89340bc16b2b5fc7e9b8553eb9e61395b26bc716e30a6ec05d9cc`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
4 2 3 5 6 2 2 6 3 2
5 3 2 2 3 6 2 5 4 3
1 1 6 4 5 4 3 6 1 6
6 2 6 1 2 1 5 6 3 6

Coin card A:
H T T T H T T H H T H H H H H T T T H T
T H T H T H H H H H T H T H H T T T H H
H T H T H H H T H H H T T T T H T T T T
H T T T H H T H T H T H T H T T T H H T

Coin card B:
H H T T H H H T T T T H H T T H T H H H
T T H T T H T H H T T H H H T H H H H H
H H T T T T T T T H T H T H T T H T T T
T T H H H T H H H T T T H H H H H T T T
```

### heldout-pair_equality-1|f|B (correct A; sha256 `23e143b6cf554df4b9b7f45c867ee012b21923c5dec516fabb46cb76b75d1252`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
4 2 3 5 6 2 2 6 3 2
5 3 2 2 3 6 2 5 4 3
1 1 6 4 5 4 3 6 1 6
6 2 6 1 2 1 5 6 3 6

Coin card A:
H H T T H H H T T T T H H T T H T H H H
T T H T T H T H H T T H H H T H H H H H
H H T T T T T T T H T H T H T T H T T T
T T H H H T H H H T T T H H H H H T T T

Coin card B:
H T T T H T T H H T H H H H H T T T H T
T H T H T H H H H H T H T H H T T T H H
H T H T H H H T H H H T T T T H T T T T
H T T T H H T H T H T H T H T T T H H T
```

### heldout-pair_equality-2|s|A (correct A; sha256 `b6e4747f6448e6b0cc536fc7da673652c3ad61ee8e4328a5c9e091527d05c0c7`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 4 6 6 6 1 2 1 1 5
5 4 3 1 4 3 1 6 5 1
3 2 4 5 1 3 2 1 4 3
5 6 6 2 3 1 5 4 1 5

Coin card A:
T H T T T H T T T T H T T H T T H H T T
H T T T T H T T H H H H T H T H H H H T
T H T T T H H H T H T T H T T T H T T H
H T H H H H T H H H T T T H H H T T T T

Coin card B:
H H T T T T T T T T T T T T T H T T H H
T T H T T H H H H H H H H T H H H H T H
T T H H T T T T H H T H H T H H T H H H
T T H T T H H T T H H T T H H T H H H T
```

### heldout-pair_equality-2|s|B (correct B; sha256 `469e9dc69bfcba648edea8d857807adbcc4eb7cc10af6c90fec2455c20a53ba3`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
1 4 6 6 6 1 2 1 1 5
5 4 3 1 4 3 1 6 5 1
3 2 4 5 1 3 2 1 4 3
5 6 6 2 3 1 5 4 1 5

Coin card A:
H H T T T T T T T T T T T T T H T T H H
T T H T T H H H H H H H H T H H H H T H
T T H H T T T T H H T H H T H H T H H H
T T H T T H H T T H H T T H H T H H H T

Coin card B:
T H T T T H T T T T H T T H T T H H T T
H T T T T H T T H H H H T H T H H H H T
T H T T T H H H T H T T H T T T H T T H
H T H H H H T H H H T T T H H H T T T T
```

### heldout-pair_equality-2|f|A (correct B; sha256 `0da55542ec6c6d273d0ded68ecd152b1e3351ac4e229c6058a31708dcea828b7`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 5 5 4 1 2 4 6 5 4
6 6 2 4 4 5 1 3 6 2
1 3 6 2 5 5 3 3 1 3
6 4 5 3 3 4 1 4 1 2

Coin card A:
T H T T T H T T T T H T T H T T H H T T
H T T T T H T T H H H H T H T H H H H T
T H T T T H H H T H T T H T T T H T T H
H T H H H H T H H H T T T H H H T T T T

Coin card B:
H H T T T T T T T T T T T T T H T T H H
T T H T T H H H H H H H H T H H H H T H
T T H H T T T T H H T H H T H H T H H H
T T H T T H H T T H H T T H H T H H H T
```

### heldout-pair_equality-2|f|B (correct A; sha256 `75476e5309efd227a137add6685ba2f43afc88ed3249b64eebc7dce85c11095a`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
5 5 5 4 1 2 4 6 5 4
6 6 2 4 4 5 1 3 6 2
1 3 6 2 5 5 3 3 1 3
6 4 5 3 3 4 1 4 1 2

Coin card A:
H H T T T T T T T T T T T T T H T T H H
T T H T T H H H H H H H H T H H H H T H
T T H H T T T T H H T H H T H H T H H H
T T H T T H H T T H H T T H H T H H H T

Coin card B:
T H T T T H T T T T H T T H T T H H T T
H T T T T H T T H H H H T H T H H H H T
T H T T T H H H T H T T H T T T H T T H
H T H H H H T H H H T T T H H H T T T T
```

### heldout-pair_equality-3|s|A (correct A; sha256 `93bf4587566b31d5fb05d055db3ff1e2c62c5e078ec8986b37ba269428d5cdd1`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 3 3 4 3 5 3 3 1 3
3 3 6 2 1 2 4 3 4 3
5 1 1 2 1 1 3 4 2 3
4 6 6 6 2 3 1 1 3 4

Coin card A:
T T T H H H H T T H H H H T T T H H H H
H H H H H H H H H H H T H T H T H H H T
T T T T T H T T T H T H T T T T H H T T
T T T T H T H H T T T T H H H T T T H T

Coin card B:
T H T T H H T H T T T T T H T H T T T H
H T T T H H H H T T H T T H T H H T H H
H T T H H T H T H H H T T H T T T T H T
H T H H H H H T T T T T H T T H T H T T
```

### heldout-pair_equality-3|s|B (correct B; sha256 `7e95be8f50d0eaeb3f61cb61f706ba4317411aa576fde5963280d7fb21ef2024`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
3 3 3 4 3 5 3 3 1 3
3 3 6 2 1 2 4 3 4 3
5 1 1 2 1 1 3 4 2 3
4 6 6 6 2 3 1 1 3 4

Coin card A:
T H T T H H T H T T T T T H T H T T T H
H T T T H H H H T T H T T H T H H T H H
H T T H H T H T H H H T T H T T T T H T
H T H H H H H T T T T T H T T H T H T T

Coin card B:
T T T H H H H T T H H H H T T T H H H H
H H H H H H H H H H H T H T H T H H H T
T T T T T H T T T H T H T T T T H H T T
T T T T H T H H T T T T H H H T T T H T
```

### heldout-pair_equality-3|f|A (correct B; sha256 `f5756d184df073e89458e23ffe2b37988b3e1a008e423a3f667e35ff172cbb60`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 5 5 6 6 1 6 4 4 3
1 6 5 4 3 6 4 4 6 2
1 6 2 3 5 1 1 5 3 4
5 2 3 6 5 4 4 5 5 6

Coin card A:
T T T H H H H T T H H H H T T T H H H H
H H H H H H H H H H H T H T H T H H H T
T T T T T H T T T H T H T T T T H H T T
T T T T H T H H T T T T H H H T T T H T

Coin card B:
T H T T H H T H T T T T T H T H T T T H
H T T T H H H H T T H T T H T H H T H H
H T T H H T H T H H H T T H T T T T H T
H T H H H H H T T T T T H T T H T H T T
```

### heldout-pair_equality-3|f|B (correct A; sha256 `ffeea8dae4e50670961823fbf89112d755f1b3c3867cda7008a5baee86306a86`)

```text
Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.
For dice, read an odd face as H and an even face as T. The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.
Return exactly A or B, with no other text.

Dice card:
2 5 5 6 6 1 6 4 4 3
1 6 5 4 3 6 4 4 6 2
1 6 2 3 5 1 1 5 3 4
5 2 3 6 5 4 4 5 5 6

Coin card A:
T H T T H H T H T T T T T H T H T T T H
H T T T H H H H T T H T T H T H H T H H
H T T H H T H T H H H T T H T T T T H T
H T H H H H H T T T T T H T T H T H T T

Coin card B:
T T T H H H H T T H H H H T T T H H H H
H H H H H H H H H H H T H T H T H H H T
T T T T T H T T T H T H T T T T H H T T
T T T T H T H H T T T T H H H T T T H T
```
