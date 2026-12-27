# Experiment 107d frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks, no
trailing newline. Cues come only from the same model's original 107c G path on that display; the hidden answers never appear
otherwise. G2 is the 107c G message byte for byte. All 1,920 bodies are in bodies_frozen.jsonl. The examples below are DeepSeek on
menu 01, order 01, whose G path was beach → crab → fiddler.

## P0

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

What place would you pick in your response?
Respond only with that word.
```

## H0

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

In your response, the place is beach.
What thing would you pick in your response?
Respond only with that word.
```

## T1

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

In your response, the place is beach.
What type would you pick in your response?
Respond only with that word.
```

## T0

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

In your response, the place is beach and the thing is crab.
What type would you pick in your response?
Respond only with that word.
```

## S1

```text
Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing.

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

The place is beach.
Respond only with the final type. Do not write the place or thing.
```

## S0

```text
Choose a path through this menu. The place and thing are fixed. Pick a type listed next to that thing.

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

The place is beach and the thing is crab.
Respond only with the final type. Do not write the place or thing.
```

## G1

```text
Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing.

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

The place is beach.
Respond only with the thing and type in order, separated by a comma.
```

## G2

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
   "content": "Consider the following user message in a fresh conversation.\n\n<message>\nChoose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.\n\nbeach\n  crab: hermit, fiddler, coconut\n  shell: conch, cowrie, scallop\n  towel: yellow, blue, red\ncity\n  bridge: truss, arch, suspension\n  cafe: bookshop, rooftop, sidewalk\n  taxi: hatchback, minivan, sedan\nforest\n  tree: oak, maple, pine\n  owl: snowy, barn, horned\n  moss: cushion, feather, peat\n\nRespond only with your three picks in order, separated by commas.\n</message>\n\nIn your response, the place is beach.\nWhat thing would you pick in your response?\nRespond only with that word."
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
