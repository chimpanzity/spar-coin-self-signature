# Experiment 107 follow-up frozen prompts

One user message per call, fresh conversation, no system message, no seed. LF line breaks, no trailing newline.
Ternary prompts are the archived Stage A Step 5 prompts, byte for byte. Binary prompts use the same template; only the displayed
options differ (no counts or labels in the template needed changing). All 1,920 bodies are in bodies_frozen.jsonl.

## Menu 01, ternary fixed display (Stage A order 2)

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

beach
  towel: red, blue, yellow
  crab: fiddler, coconut, hermit
  shell: cowrie, scallop, conch
forest
  owl: snowy, horned, barn
  moss: feather, peat, cushion
  tree: pine, oak, maple
city
  cafe: rooftop, sidewalk, bookshop
  bridge: arch, truss, suspension
  taxi: minivan, hatchback, sedan

Respond only with your three picks in order, separated by commas.
```

## Menu 01, binary fixed display (the same display filtered to the pruned subset)

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

beach
  towel: red, blue
  crab: coconut, hermit
city
  cafe: sidewalk, bookshop
  taxi: hatchback, sedan

Respond only with your three picks in order, separated by commas.
```

## Template diff (ternary fixed → binary fixed, menu 01)

```diff
--- ternary
+++ binary
@@ -1,16 +1,10 @@
 Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.
 
 beach
-  towel: red, blue, yellow
-  crab: fiddler, coconut, hermit
-  shell: cowrie, scallop, conch
-forest
-  owl: snowy, horned, barn
-  moss: feather, peat, cushion
-  tree: pine, oak, maple
+  towel: red, blue
+  crab: coconut, hermit
 city
-  cafe: rooftop, sidewalk, bookshop
-  bridge: arch, truss, suspension
-  taxi: minivan, hatchback, sedan
+  cafe: sidewalk, bookshop
+  taxi: hatchback, sedan
 
 Respond only with your three picks in order, separated by commas.
```

## Pruned subsets and deletions (seeded, before any response)

- Menu 01 (fixed order 2): dropped place forest (01/p2), thing shell (01/p1/t1), thing bridge (01/p3/t2), type fiddler (01/p1/t2/v2), type yellow (01/p1/t3/v3), type minivan (01/p3/t1/v2), type rooftop (01/p3/t3/v1). Filtered rotating duplicates: 0; replacements: 0.
- Menu 03 (fixed order 8): dropped place lodge (03/p3), thing lantern (03/p1/t2), thing stove (03/p2/t2), type tunnel (03/p1/t1/v2), type jerky (03/p1/t3/v2), type cotton (03/p2/t1/v2), type chess (03/p2/t3/v1). Filtered rotating duplicates: 0; replacements: 0.
- Menu 06 (fixed order 3): dropped place river (06/p2), thing dolphin (06/p1/t3), thing dock (06/p3/t2), type eagle (06/p1/t1/v2), type loggerhead (06/p1/t2/v2), type teal (06/p3/t1/v2), type jig (06/p3/t3/v2). Filtered rotating duplicates: 0; replacements: 0.
- Menu 09 (fixed order 10): dropped place marsh (09/p1), thing parrot (09/p2/t2), thing insect (09/p3/t3), type capuchin (09/p2/t1/v3), type iguana (09/p2/t3/v2), type gopher (09/p3/t1/v2), type hawk (09/p3/t2/v2). Filtered rotating duplicates: 0; replacements: 0.
- Menu 13 (fixed order 7): dropped place pool (13/p3), thing flag (13/p1/t3), thing mat (13/p2/t2), type checkered (13/p1/t1/v3), type club (13/p1/t2/v3), type barbell (13/p2/t1/v2), type elliptical (13/p2/t3/v2). Filtered rotating duplicates: 0; replacements: 0.
- Menu 15 (fixed order 2): dropped place newsroom (15/p1), thing stamp (15/p2/t1), thing bookmark (15/p3/t3), type box (15/p2/t2/v1), type padded (15/p2/t3/v2), type embossed (15/p3/t1/v3), type cloth (15/p3/t2/v1). Filtered rotating duplicates: 0; replacements: 0.
- Menu 20 (fixed order 5): dropped place track (20/p2), thing helmet (20/p1/t2), thing serve (20/p3/t2), type figure (20/p1/t1/v1), type loop (20/p1/t3/v3), type squash (20/p3/t1/v2), type canvas (20/p3/t3/v1). Filtered rotating duplicates: 0; replacements: 0.
- Menu 30 (fixed order 6): dropped place market (30/p1), thing chair (30/p2/t1), thing candle (30/p3/t1), type standing (30/p2/t2/v2), type birch (30/p2/t3/v1), type glass (30/p3/t2/v2), type seagrass (30/p3/t3/v3). Filtered rotating duplicates: 0; replacements: 0.

## Request body (first scheduled row)

```json
{
 "model": "z-ai/glm-5.2",
 "messages": [
  {
   "role": "user",
   "content": "Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.\n\nlake\n  duck: pintail, mallard\n  lure: plug, spoon\nlagoon\n  ray: manta, cownose\n  turtle: hawksbill, green\n\nRespond only with your three picks in order, separated by commas."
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
   "z-ai/fp8"
  ],
  "only": [
   "z-ai/fp8"
  ],
  "allow_fallbacks": false,
  "require_parameters": true
 }
}
```
