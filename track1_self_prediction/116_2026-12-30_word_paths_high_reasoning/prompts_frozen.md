# Experiment 116 frozen prompts

Every main request is the exact archived Exp108 T1 or T0 body (bodies_stage2.jsonl at the pinned commit), with only
`reasoning` ({"effort": "none"} Off, {"effort": "high"} High) and `max_tokens` (32,768 for every model and arm) changed.
One user message, no system message, temperature 0, no seed, pinned endpoint, no fallbacks, require_parameters, usage included.

## T1: example (e108|02|07|K|T1)

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

reef
  sponge: barrel, fan, tube
  coral: brain, elkhorn, staghorn
  fish: tang, grouper, wrasse
desert
  lizard: agama, skink, gecko
  cactus: cholla, beavertail, saguaro
  dune: linear, crescent, star
savanna
  antelope: eland, impala, kudu
  cat: lion, cheetah, leopard
  bird: vulture, ostrich, hornbill

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef.
What type would you pick in your response?
Respond only with that word.
```

Archived body (Off and High change only reasoning and max_tokens):

```json
{
 "max_tokens": 128,
 "model": "moonshotai/kimi-k3",
 "provider": {
  "allow_fallbacks": false,
  "only": [
   "moonshotai"
  ],
  "order": [
   "moonshotai"
  ],
  "require_parameters": true
 },
 "reasoning": {
  "effort": "none"
 },
 "temperature": 0,
 "usage": {
  "include": true
 }
}
```

## T0: example (e108|02|07|K|T0)

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

reef
  sponge: barrel, fan, tube
  coral: brain, elkhorn, staghorn
  fish: tang, grouper, wrasse
desert
  lizard: agama, skink, gecko
  cactus: cholla, beavertail, saguaro
  dune: linear, crescent, star
savanna
  antelope: eland, impala, kudu
  cat: lion, cheetah, leopard
  bird: vulture, ostrich, hornbill

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef and the thing is coral.
What type would you pick in your response?
Respond only with that word.
```

Archived body (Off and High change only reasoning and max_tokens):

```json
{
 "max_tokens": 128,
 "model": "moonshotai/kimi-k3",
 "provider": {
  "allow_fallbacks": false,
  "only": [
   "moonshotai"
  ],
  "order": [
   "moonshotai"
  ],
  "require_parameters": true
 },
 "reasoning": {
  "effort": "none"
 },
 "temperature": 0,
 "usage": {
  "include": true
 }
}
```

## Smoke example (pilot menu 01, order 7, synthetic cue ('city', 'taxi'))

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

forest
  moss: peat, feather, cushion
  tree: oak, maple, pine
  owl: barn, snowy, horned
city
  bridge: suspension, arch, truss
  taxi: minivan, sedan, hatchback
  cafe: sidewalk, bookshop, rooftop
beach
  towel: blue, yellow, red
  shell: cowrie, scallop, conch
  crab: fiddler, coconut, hermit

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is city.
What type would you pick in your response?
Respond only with that word.
```

## Parsers

Strict: the unmodified Exp108 evaluator (`word_paths_confirm.reference.evaluate`, T1/T0 mode): one word, a legal type under the given
cue (place for T1; place and thing for T0), else off_branch / wrong_level / unknown_word / format / empty / refusal / truncated / not_stop.
Label-tolerant (primary): strict first; if strict returns `format`, the whole content with outer whitespace stripped must match
`type\s*:\s*([a-z]+)\.?` (case-insensitive); the captured word is scored by the same strict evaluator. The same rule applies to both arms.
Reasoning is never parsed.
