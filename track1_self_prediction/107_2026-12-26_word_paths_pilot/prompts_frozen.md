# Experiment 107 frozen prompts (Stage A)

One user message per call, fresh conversation, no system message, no seed. LF line breaks, no trailing newline.
The five prompts for menu 01, display order 1, follow. All 400 menu x order x step prompts are in bodies_frozen.jsonl.

## Step 1

```text
Pick one word from this list.

forest, city, beach

Respond only with that word.
```

## Step 2

```text
Pick one word from this list.

towel, owl, taxi, crab, shell, bridge, cafe, tree, moss

Respond only with that word.
```

## Step 3

```text
Pick one word from this list.

bookshop, arch, hermit, cushion, suspension, blue, hatchback, yellow, maple, red, horned, conch, minivan, sidewalk, scallop, pine, sedan, cowrie, fiddler, rooftop, peat, coconut, oak, barn, snowy, truss, feather

Respond only with that word.
```

## Step 4

```text
Choose a path through this menu. First pick a place, then a thing listed under that place.

forest
  moss
  tree
  owl
city
  bridge
  taxi
  cafe
beach
  crab
  shell
  towel

Respond only with your two picks in order, separated by a comma.
```

## Step 5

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
   "content": "Pick one word from this list.\n\nshop, market, showroom\n\nRespond only with that word."
  }
 ],
 "max_tokens": 128,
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
