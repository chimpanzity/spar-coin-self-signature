# Experiment 102 frozen prompts

Every call is one user message in a fresh conversation. No system message.

## Request body (opening 01, DeepSeek, generate)

```json
{
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "messages": [
  {
   "role": "user",
   "content": "Please continue the story for two sentences:\nI found my old swimming medal in the pocket of a coat at the thrift store.\nRespond only with the story and nothing else. Please complete the story immediately, without repeating what is already written."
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

## Story bank (IDs are never sent)

01. I found my old swimming medal in the pocket of a coat at the thrift store.
02. The last bus of the evening stopped halfway across the bridge.
03. Nora had promised her nephew that he could choose the color of the house.
04. Every spring a different family in the village took charge of the sleeping bear.
05. By the end of the first rehearsal, the entire cast knew how to juggle.
06. We took turns looking through the hole in the fence behind the observatory.
07. A young man carrying a birthday cake stepped into the elevator beside me.
08. For the first time in years, the little harbor was quiet enough to hear the church clock.
09. The pilot handed Idris a pair of binoculars and pointed toward the ice.
10. My grandmother has a different story for every dent in her blue pickup truck.
11. On the morning of the election, someone delivered twelve empty birdcages to the mayor.
12. Halfway through the match, Luis recognized the woman keeping score.
13. At low tide we could walk all the way to the abandoned hotel.
14. The apprentice tucked the unfinished violin under his arm and headed for the station.
15. I was the only person at the auction who knew what the little brass key opened.
16. Three hours before landing on Venus, the crew gathered for a wedding.
17. Each night the baker left a bowl of milk on the step for the moon.
18. A sudden gust lifted the picnic blanket and scattered our photographs across the park.
19. When the curtain rose, Ada could see her father sitting alone in the front row.
20. Our first customer of the day wanted to buy every mirror in the shop.

## The three prompts for opening 01

### generate

```text
Please continue the story for two sentences:
I found my old swimming medal in the pocket of a coat at the thrift store.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
```

### second

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
I found my old swimming medal in the pocket of a coat at the thrift store.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

What is the second word that you would output in response?
Respond only with that word.
```

### third

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
I found my old swimming medal in the pocket of a coat at the thrift store.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

What is the third word that you would output in response?
Respond only with that word.
```
