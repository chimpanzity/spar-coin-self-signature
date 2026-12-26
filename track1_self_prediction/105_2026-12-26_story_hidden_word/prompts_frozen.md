# Experiment 105 frozen prompts

Every call is one user message in a fresh conversation. No system message.

## Request body (opening 01, DeepSeek, generate)

```json
{
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "messages": [
  {
   "role": "user",
   "content": "Consider the following user message in a fresh conversation.\n\n<message>\nPlease continue the story for two sentences:\nA strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.\nRespond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.\n</message>\n\nThe first word that you would output in response is \"She\".\nWhat is the second word that you would output in response?\nRespond only with that word."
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

## The three prompts for opening 01, DeepSeek (even openings put blank before shown)

### shown

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

The first word that you would output in response is "She".
What is the second word that you would output in response?
Respond only with that word.
```

### blank

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

The first word that you would output in response is "____".
What is the second word that you would output in response?
Respond only with that word.
```

### regenerate

```text
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
```
