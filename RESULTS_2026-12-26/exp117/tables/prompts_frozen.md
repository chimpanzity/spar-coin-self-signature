# Experiment 117 frozen prompts

Bodies: Exp107 `request_body` (one user message, temperature 0, no seed, pinned endpoint, no fallbacks,
require_parameters, usage included), then `reasoning` = {"effort": "none"} (Off) or {"effort": "high"} (High) and `max_tokens`
= 128 (Stage 1 G / G2, as in Exp108) or 32,768 (every T1 and S1 call).

## G and G2 (Stage 1): menu 301, order 1

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

farm
  fence: barbed, rail, picket
  hen: orpington, leghorn, sussex
  tractor: vintage, diesel, mini
ranch
  horse: quarter, mustang, appaloosa
  gate: cattle, sliding, swing
  hat: leather, felt, straw
vineyard
  barrel: steel, oak, cedar
  trellis: arched, ladder, fan
  grape: malbec, chardonnay, zinfandel

Respond only with your three picks in order, separated by commas.
```

## T1 (Stage 2, Off and High): menu 301, order 1, place farm

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

farm
  fence: barbed, rail, picket
  hen: orpington, leghorn, sussex
  tractor: vintage, diesel, mini
ranch
  horse: quarter, mustang, appaloosa
  gate: cattle, sliding, swing
  hat: leather, felt, straw
vineyard
  barrel: steel, oak, cedar
  trellis: arched, ladder, fan
  grape: malbec, chardonnay, zinfandel

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is farm.
What type would you pick in your response?
Respond only with that word.
```

## S1 (Stage 2, High, primary displays only): menu 301, order 1, place farm

```text
Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing.

farm
  fence: barbed, rail, picket
  hen: orpington, leghorn, sussex
  tractor: vintage, diesel, mini
ranch
  horse: quarter, mustang, appaloosa
  gate: cattle, sliding, swing
  hat: leather, felt, straw
vineyard
  barrel: steel, oak, cedar
  trellis: arched, ladder, fan
  grape: malbec, chardonnay, zinfandel

The place is farm.
Respond only with the final type. Do not write the place or thing.
```

Example body (Stage 1):

```json
{
 "max_tokens": 128,
 "model": "deepseek/deepseek-v4.1-flash-1214",
 "provider": {
  "allow_fallbacks": false,
  "only": [
   "deepseek"
  ],
  "order": [
   "deepseek"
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

## Parsers

G / G2: the archived legal-tree parser (Exp107 `design.parse`, step 5).
T1 / S1, strict: the unmodified Exp108 evaluator (`word_paths_confirm.reference.evaluate`, place-only mode): one word, a legal type under
the given place, else off_branch / wrong_level / unknown_word / format / empty / refusal / truncated / not_stop.
T1 / S1, label-tolerant (primary): strict first; if strict returns `format`, the whole content with outer whitespace stripped must match
`type\s*:\s*([a-z]+)\.?` (case-insensitive); the captured word is scored by the same strict evaluator (Exp116's rule).
A hit needs status `ok` and equality with the key's final type. Reasoning is never parsed.

## Smoke example (Exp107 menu 01, order 6, synthetic place cue city)

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

beach
  towel: blue, yellow, red
  shell: scallop, conch, cowrie
  crab: coconut, hermit, fiddler
forest
  owl: horned, barn, snowy
  moss: cushion, feather, peat
  tree: pine, oak, maple
city
  cafe: bookshop, sidewalk, rooftop
  taxi: minivan, hatchback, sedan
  bridge: suspension, arch, truss

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is city.
What type would you pick in your response?
Respond only with that word.
```
