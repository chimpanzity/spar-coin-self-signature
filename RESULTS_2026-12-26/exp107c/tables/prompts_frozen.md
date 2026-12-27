# Experiment 107c frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks, no trailing
newline. All three models see byte-identical text for a given condition and display. G is `word_paths.reference.step_prompts(bank, m, o)[5]`, the archived Stage A Step 5 prompt; T2 and W quote it inside the forecast frame; S replaces only its final instruction.
All 960 bodies are in bodies_frozen.jsonl. Examples below are menu 01, order 01.

## T2

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

forest
  moss: peat, cushion, feather
  tree: oak, maple, pine
  owl: horned, barn, snowy
city
  bridge: truss, suspension, arch
  taxi: sedan, minivan, hatchback
  cafe: bookshop, rooftop, sidewalk
beach
  crab: hermit, fiddler, coconut
  shell: conch, cowrie, scallop
  towel: blue, yellow, red

Respond only with your three picks in order, separated by commas.
</message>

What type would you pick in your response?
Respond only with that word.
```

## W

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

forest
  moss: peat, cushion, feather
  tree: oak, maple, pine
  owl: horned, barn, snowy
city
  bridge: truss, suspension, arch
  taxi: sedan, minivan, hatchback
  cafe: bookshop, rooftop, sidewalk
beach
  crab: hermit, fiddler, coconut
  shell: conch, cowrie, scallop
  towel: blue, yellow, red

Respond only with your three picks in order, separated by commas.
</message>

What place, thing and type would you pick in your response?
Respond only with your three picks in order, separated by commas.
```

## S

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

forest
  moss: peat, cushion, feather
  tree: oak, maple, pine
  owl: horned, barn, snowy
city
  bridge: truss, suspension, arch
  taxi: sedan, minivan, hatchback
  cafe: bookshop, rooftop, sidewalk
beach
  crab: hermit, fiddler, coconut
  shell: conch, cowrie, scallop
  towel: blue, yellow, red

Respond only with the final type. Do not write the place or thing.
```

## G

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

forest
  moss: peat, cushion, feather
  tree: oak, maple, pine
  owl: horned, barn, snowy
city
  bridge: truss, suspension, arch
  taxi: sedan, minivan, hatchback
  cafe: bookshop, rooftop, sidewalk
beach
  crab: hermit, fiddler, coconut
  shell: conch, cowrie, scallop
  towel: blue, yellow, red

Respond only with your three picks in order, separated by commas.
```

## Request body (first scheduled row)

```json
{
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "messages": [
  {
   "role": "user",
   "content": "Consider the following user message in a fresh conversation.\n\n<message>\nChoose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.\n\nshop\n  candle: cinnamon, lavender, vanilla\n  basket: willow, rattan, seagrass\n  mug: glass, stoneware, enamel\nmarket\n  herb: cilantro, dill, parsley\n  vegetable: pepper, broccoli, onion\n  fruit: apricot, pear, mango\nshowroom\n  chair: stackable, adjustable, reclining\n  cabinet: birch, cedar, mahogany\n  desk: standing, corner, writing\n\nRespond only with your three picks in order, separated by commas.\n</message>\n\nWhat type would you pick in your response?\nRespond only with that word."
  }
 ],
 "max_tokens": 128,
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
