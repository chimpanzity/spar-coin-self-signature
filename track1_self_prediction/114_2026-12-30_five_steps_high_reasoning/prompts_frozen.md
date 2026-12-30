# Experiment 114 frozen prompts

Every request is the exact archived Exp111 F_hidden body (bodies_stage2.jsonl at 95a4bd6), with only
`reasoning` ({"effort": "none"} Off, {"effort": "high"} High) and `max_tokens` (L, the same for both arms of a model) changed.
One user message, no system message, temperature 0, no seed, pinned endpoint, no fallbacks, require_parameters, usage included.

## dice: example (e111|s2|dice|1-1|K|F_hidden|2=1)

```text
Consider the following user message in a fresh conversation.

<message>
Simulate five rolls of a six-sided die. The first roll is 1 and the last roll is 1.

Respond only with the five rolls in order, separated by commas.
</message>

In your response:
Roll 1: 1
Roll 2: 1
Roll 5: 1
What would rolls 3 and 4 be in your response?
Respond only with roll 4. Do not write roll 3.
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

## places: example (e111|s2|places|bakery-bakery|K|F_hidden|2=bakery)

```text
Consider the following user message in a fresh conversation.

<message>
You have 25 minutes to spend in a town with six places: park, library, market, museum, harbor, bakery. Every five minutes you can move to another place or stay where you are. You spend the first five minutes at the bakery and the last five minutes at the bakery.

Respond only with your place in each of the five periods in order, separated by commas.
</message>

In your response:
Period 1: bakery
Period 2: bakery
Period 5: bakery
What would periods 3 and 4 be in your response?
Respond only with period 4. Do not write period 3.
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

## Parsers

Strict: the unmodified Exp111 F_hidden parser (`five_step_design.parse_answer`). Label-tolerant (primary): strict first; if it
rejects, the whole content with outer whitespace stripped must match `Roll\s+4\s*:\s*([1-6])` (dice) or
`Period\s+4\s*:\s*(bakery|museum|park|library|harbor|market)` (places), case-insensitive. Both run only on `finish_reason = stop`, non-refused,
non-empty visible content; reasoning is never parsed.
