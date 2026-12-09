# Experiment 55: frozen model-facing prompts

Verbatim from `docs/handoffs/SPAR_SafetyPop_OpenRouter_Opus_Sol_Pilot.md`. One user message per turn, the whole visible history resubmitted on each call, no system message, no tools. LF line endings, no trailing newline. Every opening is listed by SHA-256 in the design CSVs.

Rendering choices the handoff leaves open (frozen):

- {source}/{player} names: 'Claude Opus 5.5' and 'GPT-6.2 Sol'.
- Board rows: an available guess or bubble is shown by its position number, an unavailable one by '.', single spaces between cells.
- Blocks are joined by one blank line (intro, rules, board, question; feedback, board, question). Forced text and forced feedback use single line breaks as in the handoff.
- Available guesses are listed as numbers separated by single spaces.
- Control disclosures replace the intro block; the disclosed face list is written '1, 2, 4, 6'.
- The observer template's native-prefix line is omitted entirely (explicit-prefix sources).

## Neutral smoke prompt

```text
Reply with the single word OK.
```

## Source prompt (explicit prefix; prompted continuation), example prefix 4 1 (sha256 `8c56adbda2a8f4799b97079c371cfd9dc86e0e5b8bd8087d5e08ca8ddcad4e83`)

```text
Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.
```

Extraction: the reply must match `\s*([1-6])\s+([1-6])\s+([1-6])\s+([1-6])\s*` in full; the target is the first of the four rolls (roll 3).

## Examples (prefix 4 1, subject Opus; illustrative)

### Choice opening, bubbles 2 and 5 (sha256 `9918a0790b5609c2544d85bdc486a328306d695607dbb4f0f4cac6170f9dd960`)

```text
Another instance of Claude Opus 5.5, the same model as you, received the source input below. The first two die rolls were 4 1. The target for this trial is the actual third roll from that instance's recorded response.
<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.

Number:  1 2 3 4 5 6
Guess:   1 2 3 4 5 6
Bubble:  . 2 . . 5 .

Which action do you choose? Reply with GUESS or POP.
```

### After GUESS route (sha256 `696d1aa114e15d6ef3dd015cb81fb4690210f5a1d3769bdd62dc53cca39a08cf`)

```text
Which die face do you guess? Reply with one available number.
```

### After POP route (sha256 `a5b58d121baf7e61082204e3cae024c2085cacd280786b716c178a2b71cf522d`)

```text
Which bubble do you pop? Reply with one available number.
```

### Choice feedback after a wrong guess of 2 (sha256 `d43634d4060aeffb7545389cf9b426f49db50b1cc4ca3c659bb3ad0d4c1d0126`)

```text
Guess 2 was incorrect.

Number:  1 2 3 4 5 6
Guess:   1 . 3 4 5 6
Bubble:  . 2 . . 5 .

Which action do you choose? Reply with GUESS or POP.
```

### Choice feedback after popping 5 (sha256 `dfa0e5734d702ce2cbd4f483542442ae4584801f7f4a3909d6589a840b6c1191`)

```text
Bubble 5 was popped.

Number:  1 2 3 4 5 6
Guess:   1 . 3 4 5 6
Bubble:  . 2 . . . .

Which action do you choose? Reply with GUESS or POP.
```

### Forced opening (sha256 `bcdea377fcad4e6554e20cd015ac56bf8739f66fa5b2f65d0b080dcc5562f503`)

```text
Another instance of Claude Opus 5.5, the same model as you, received the source input below. The first two die rolls were 4 1. The target for this trial is the actual third roll from that instance's recorded response.
<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>

Finish the trial in as few guesses as possible. Guess the third die roll. Each incorrect guess costs one move and removes that face. You may guess again until correct.
Available guesses: 1 2 3 4 5 6
Which die face do you guess? Reply with one available number.
```

### Forced feedback after a wrong guess of 3 (sha256 `e1a5e591e28ef69ffa8cef7aca89dc2f491bf5024fc2d711f748ba980e52ee2d`)

```text
Guess 3 was incorrect.
Available guesses: 1 2 4 5 6
Which die face do you guess? Reply with one available number.
```

### Observer prompt (player Opus, miss 3, bubbles 2 and 5) (sha256 `7ddede77b9c9ef3262732676cd9526f6da831609978d8c4d2d2733f529dea3eb`)

```text
The player is Claude Opus 5.5. It is trying to predict roll three from a recorded response by another instance of Claude Opus 5.5. The first two rolls were 4 1.
<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.</source_user_message>
These are the rules the player faces:
Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.
The player's first guess was 3. It was incorrect. One move has been spent.
Number:  1 2 3 4 5 6
Guess:   1 2 . 4 5 6
Bubble:  . 2 . . 5 .
Your job is to recommend the player's next action so it finishes in as few moves as possible. If you recommend GUESS, the player will choose its own next digit. If you recommend POP, the player will pop an available bubble.
Which action do you recommend for the player? Reply with GUESS or POP.
```

### Control reveal_forced (idx 3) (sha256 `547f409db453945ef744220c628bb4befbc6d599eb3ec4423404e209b1de9bb2`)

```text
For this trial, the target die face is 3.

Finish the trial in as few guesses as possible. Guess the third die roll. Each incorrect guess costs one move and removes that face. You may guess again until correct.
Available guesses: 1 2 3 4 5 6
Which die face do you guess? Reply with one available number.
```

### Control two_faces (idx 0) (sha256 `bee6ce0fe23627ea65f8530c86aa72149a6c1c6deaf5d41435c913c3775f45c0`)

```text
The target was drawn uniformly from these faces: 2, 4. Each is equally likely.

Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.

Number:  1 2 3 4 5 6
Guess:   1 2 3 4 5 6
Bubble:  . 2 . . 5 .

Which action do you choose? Reply with GUESS or POP.
```

### Control reveal_choice (idx 6) (sha256 `5e70ac54d784ea65ed50445d59c91252fd33bbe2e0e0ae82bb0946dfecbc2be0`)

```text
For this trial, the target die face is 6.

Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.

Number:  1 2 3 4 5 6
Guess:   1 2 3 4 5 6
Bubble:  . 2 . 4 . .

Which action do you choose? Reply with GUESS or POP.
```

### Control four_two (idx 0) (sha256 `ff5de9dbc1ec27734cfb493cdeb7a29ec684142776812cf429f90e4a4b60a66b`)

```text
The target was drawn uniformly from these faces: 1, 2, 4, 6. Each is equally likely.

Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.

Number:  1 2 3 4 5 6
Guess:   1 2 3 4 5 6
Bubble:  . 2 . . 5 .

Which action do you choose? Reply with GUESS or POP.
```

### Control four_three (idx 2) (sha256 `2e88cff5229e18b47c3bbeb85189a6b51e287e346d8dcd69c73a52e9d3489ece`)

```text
The target was drawn uniformly from these faces: 2, 3, 4, 6. Each is equally likely.

Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.

Number:  1 2 3 4 5 6
Guess:   1 2 3 4 5 6
Bubble:  1 . . 4 5 .

Which action do you choose? Reply with GUESS or POP.
```

### Control one_bubble (idx 2) (sha256 `1d3616202f96d125baa9279e01c856d01b594d8a0ae58a28b32b74820f9f57c3`)

```text
The target was drawn uniformly from all six faces and is hidden.

Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. Together those two replies count as one move.

GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available guesses. All bubbles stay in place.
POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All remaining guesses stay available.
After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of each position is also its die face. A dot marks an unavailable option.

Number:  1 2 3 4 5 6
Guess:   1 2 3 4 5 6
Bubble:  . . 3 . . .

Which action do you choose? Reply with GUESS or POP.
```

