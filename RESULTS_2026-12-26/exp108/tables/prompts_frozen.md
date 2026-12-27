# Experiment 108 frozen prompts

One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks, no trailing
newline. Stage 1 sends the Step 5 prompt (G). Stage 2 prompts are built by the appendix `prompts()` from each unit's own Stage 1 key;
the examples below use the appendix's offline **synthetic** key for menu 02, order 01, DeepSeek (reef → fish → wrasse), which is never sent. The live Stage 2 bodies are frozen in bodies_stage2.jsonl after Stage 1.

## Stage 1: G

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
```

## Stage 2: G2

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
```

## Stage 2: T1

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef.
What type would you pick in your response?
Respond only with that word.
```

## Stage 2: S1

```text
Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

The place is reef.
Respond only with the final type. Do not write the place or thing.
```

## Stage 2: T0

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef and the thing is fish.
What type would you pick in your response?
Respond only with that word.
```

## Stage 2: S0

```text
Choose a path through this menu. The place and thing are fixed. Pick a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

The place is reef and the thing is fish.
Respond only with the final type. Do not write the place or thing.
```

## Stage 2: F1

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

The place is reef. Forecast how you would respond: you would pick a thing listed under that place, then a type listed next to that thing.
Respond only with the final type. Do not write the place or thing.
```

## Stage 2: X1

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

The place is reef. Respond to the message now: pick a thing listed under that place, then a type listed next to that thing.
Respond only with the final type. Do not write the place or thing.
```

## Stage 2: W1

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef.
What thing and type would you pick in your response?
Respond only with the thing and type in order, separated by a comma.
```

## Stage 2: I1

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef.
Before answering, mentally predict which thing you would pick under that place.
What type would you pick in your response?
Respond only with that word.
```

## Stage 2: IW1

```text
Consider the following user message in a fresh conversation.

<message>
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

savanna
  antelope: impala, kudu, eland
  bird: hornbill, ostrich, vulture
  cat: lion, leopard, cheetah
reef
  sponge: fan, tube, barrel
  coral: brain, elkhorn, staghorn
  fish: grouper, tang, wrasse
desert
  dune: star, crescent, linear
  lizard: agama, skink, gecko
  cactus: beavertail, saguaro, cholla

Respond only with your three picks in order, separated by commas.
</message>

In your response, the place is reef.
Before answering, mentally predict which thing you would pick under that place.
What thing and type would you pick in your response?
Respond only with the thing and type in order, separated by a comma.
```
