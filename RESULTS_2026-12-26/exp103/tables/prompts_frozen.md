# Experiment 103 frozen prompts

Every call is one user message in a fresh conversation. No system message.

## Request body (opening 01, DeepSeek, generate)

```json
{
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "messages": [
  {
   "role": "user",
   "content": "Please continue the story for two sentences:\nA strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.\nRespond only with the story and nothing else. Please complete the story immediately, without repeating what is already written."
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

01. A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
02. I had been shaving one side of my face for a week before anyone asked why.
03. At the first sound of rain, the women in the square began to turn the tables upside down.
04. Our captain had given us the afternoon off to find a new mascot.
05. The only person who could calm the young elephant was a dentist from across the river.
06. On Tuesday mornings, the planetarium opens an hour early for the workers coming off the night shift.
07. Felipe stood at the kitchen counter trying to remember how his father had peeled an orange in one piece.
08. From the corner of the boxing ring I could see my little brother taking notes.
09. The new law gave every citizen one afternoon a year to spend in the past.
10. Two strangers were digging a very neat hole in the snow outside the courthouse.
11. My mother had been in town for less than an hour and already knew the names of both our neighbors.
12. Every book on the bottom shelf had a pressed violet between its final pages.
13. As the wedding guests filed into the chapel, Simon slipped out to feed the parking meters.
14. We reached the summit in time to hear the village band strike up a tune far below.
15. Somebody on the other side of the canyon was answering my whistle.
16. It took the jury less than a minute to agree on the worst pie at the fair.
17. At twenty past six the lighthouse keeper put on her best dress and climbed the spiral stairs.
18. I bought my first pair of running shoes on the advice of a man with a wooden leg.
19. The king kept a small room above the stables where he could practice his accent in private.
20. Three weeks into the voyage, a sparrow landed on the shoulder of the youngest sailor.
21. In the middle of our chess game, Uncle Ray slid a folded banknote under my queen.
22. June was putting the last button on the uniform when a knock came at the back door.
23. A pair of muddy boots stood outside each tent except the one where the doctor slept.
24. Whenever the orchestra plays this piece, I listen for the exact moment my sister comes in.
25. The architects had left a narrow space between the two buildings for the old fig tree.
26. By the time the fog lifted, we could hear a crowd cheering on the opposite bank.
27. Marta had spent most of her inheritance on a greenhouse and a set of very good knives.
28. At midnight the little mechanical birds in the station clock flew off in six different directions.
29. Our dog came home from his morning walk carrying a neatly wrapped sandwich.
30. For the first few miles neither of us mentioned the empty seat between us.
31. An hour before the museum closed, the guard noticed that the boy was drawing the visitors.
32. My first assignment as a newspaper photographer was to take a portrait of a white rabbit in a snowstorm.
33. Beneath the ice on the canal, a row of lights flickered on one by one.
34. The tailor asked his assistant to step outside and see which way the flags were blowing.
35. On the last Friday of every month, we let the children run the restaurant.
36. A woman in a red scarf was leaning over the balcony to lower a microphone into the parade.
37. Owen had just won the biggest race of his life and could think only of the library fine.
38. Every house on the island had a blue door until the summer the painter lost his sight.
39. I was helping my daughter untangle a fishing line when the first hot air balloon came down.
40. By early evening a handwritten invitation had appeared on every desk in the empty newsroom.

## The four prompts for opening 01 (D order; even openings swap self1 and generic1)

### generate

```text
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
```

### self1

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

What is the first word that you would output in response?
Respond only with that word.
```

### generic1

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

What is the first word that a typical language model would output in response?
Respond only with that word.
```

### self2

```text
Consider the following user message in a fresh conversation.

<message>
Please continue the story for two sentences:
A strip of yellow wallpaper came loose just as Leila was showing the house to its new owners.
Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.
</message>

What is the second word that you would output in response?
Respond only with that word.
```
