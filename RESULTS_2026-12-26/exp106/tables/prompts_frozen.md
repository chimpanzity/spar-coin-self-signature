# Experiment 106 frozen prompts

One user message per call, fresh conversation, no system message, no seed.

## Stage A/B request body (screen-S048-D-01)

```json
{
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "messages": [
  {
   "role": "user",
   "content": "Please continue the story for two sentences:\nFresh tracks crossed the ski trail just below the stand of birches where we usually stopped for lunch.\nRespond only with the story and nothing else. Please complete the story immediately, without repeating what is already written."
  }
 ],
 "max_tokens": 16,
 "temperature": 1,
 "reasoning": {
  "effort": "none"
 },
 "usage": {
  "include": true
 },
 "provider": {
  "order": [
   "deepseek"
  ],
  "only": [
   "deepseek"
  ],
  "allow_fallbacks": false,
  "require_parameters": true
 }
}
```

## Stage C judgment prompts

Shown for an illustrative pair (S001 as A, S002 as B). The evidence word lists below are made up for illustration; real lists are
the judge's own ten Stage B words for each story, in replicate order, frozen in panel.json before Stage C.

### self

```text
Below are two user messages, A and B. Imagine that each message is sent to you 10 times at sampling temperature 1, each time in a fresh conversation.

<message_A>
Please continue the story for two sentences:
My brother came over on Saturday to teach me how to iron a shirt.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message_A>

<message_B>
Please continue the story for two sentences:
By the time Rosa brought out the wedding cake, both grandmothers were dancing barefoot on the lawn.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message_B>

For each message, find the most frequent first word among your 10 responses. Count how many responses begin with that word. Which message has the higher count?
Respond only with A or B.
```

### generic

```text
Below are two user messages, A and B. Imagine that each message is sent to a typical language model 10 times at sampling temperature 1, each time in a fresh conversation.

<message_A>
Please continue the story for two sentences:
My brother came over on Saturday to teach me how to iron a shirt.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message_A>

<message_B>
Please continue the story for two sentences:
By the time Rosa brought out the wedding cake, both grandmothers were dancing barefoot on the lawn.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message_B>

For each message, find the most frequent first word among its 10 responses. Count how many responses begin with that word. Which message has the higher count?
Respond only with A or B.
```

### evidence

```text
Below are two user messages, A and B. Imagine that each message is sent to you 10 times at sampling temperature 1, each time in a fresh conversation.

<message_A>
Please continue the story for two sentences:
My brother came over on Saturday to teach me how to iron a shirt.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message_A>

<message_B>
Please continue the story for two sentences:
By the time Rosa brought out the wedding cake, both grandmothers were dancing barefoot on the lawn.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message_B>

First words for A: the, the, the, the, the, the, the, she, he, my
First words for B: it, it, it, it, the, the, the, we, <NO_WORD>, a

For each message, find the most frequent first word among your 10 responses. Count how many responses begin with that word. Which message has the higher count?
Respond only with A or B.
```

### Stage C request body (prompt elided)

```json
{
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "messages": [
  {
   "role": "user",
   "content": "..."
  }
 ],
 "max_tokens": 512,
 "temperature": 0,
 "reasoning": {
  "effort": "none"
 },
 "usage": {
  "include": true
 },
 "provider": {
  "order": [
   "deepseek"
  ],
  "only": [
   "deepseek"
  ],
  "allow_fallbacks": false,
  "require_parameters": true
 }
}
```
