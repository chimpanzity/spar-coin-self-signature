# SPAR Exp117 | Does each model predict its own choice better?

**Claude Code handoff · chimpanzity/spar-coin-self-signature · revised protocol**

This replaces both earlier Exp117 schedules. Run one Word Paths experiment using the 80 menus below. Keep Exp115 on hold. Leave the separate Kimi Places order-reversal study for a later experiment. Do not run the old exp117_preflight.py or its generation.jsonl. No logprob calls in this experiment.

## What would count as a useful result?

Give GLM and DeepSeek the same menu. When both start at the same place but end at different types, their hypothetical forecast prompts are identical. Score both forecasts against both earlier choices. A positive average advantage shows that matching the forecaster to the originating model improves agreement on these displays. A reciprocal advantage requires each forecaster to outperform its counterpart on its own choices.

Two alternatives deserve separate checks. A model may be naming a type that other models usually choose. It may also reproduce its own ordinary selection habits whenever it sees the menu. Compare the forecast with a held-out peer preference and with a fresh direct choice under the same place cue. These are behavioral tests. Even a positive result throughout cannot establish privileged introspection.

### Why narrow the study?

The comparison that motivated this run came from 43 displays spanning 18 menus in Exp116, selected after seeing the results. The new menus test generalization across content. More shuffled versions of the original 22 menus would leave the same limit on independent content. Kimi supplies useful baseline choices but showed no clear own advantage on this task. Focus forecast effort on GLM and DeepSeek.

I reproduced these retrospective estimates from Exp116's e116_rows.csv at commit 6aec4b79482ffeba54c6ef30449388daa7a708d0. Display averages are taken within menu, then menus equally. All figures below are percentage points except the accuracy cells.

| High reasoning on the same 43 displays | Match GLM key | Match DeepSeek key |
|---|---:|---:|
| GLM forecast | 47.2% | 22.7% |
| DeepSeek forecast | 11.1% | 32.4% |
| Owner minus other forecaster on this target | +36.1 | +9.7 |

The average is +22.9. With reasoning off it was +14.4, a paired change of +8.6 using unrounded estimates. The two directions need separate evidence. On the different sample where the key disagreed with the other models' usual answer, GLM High matched itself 32.7% vs typical 27.2% (113 displays), DeepSeek 26.9% vs 27.3% (121). Those weak differences motivate the independent typical-choice check.

## 1. Offline setup

Read CLAUDE.md and follow the repository safeguards. Check availability of 117. Work in a new folder track1_self_prediction/117_<run-date>_own_or_typical/ and a new source module. Do not change frozen experiments. Pin all source revisions. Use Exp107's renderer, Exp108's prompts and Exp116's runner and parser. Keep the new loader local to 117.

The optional companion script uses the standard library with the existing repo. From the root run

```bash
python exp117_menu_check.py SPAR_Exp117_Own_or_Typical_Revised.md --out scratch/117check
```

It extracts Appendix A, validates the bank and 800 prompt displays, and reproduces the historical comparisons. It makes no calls. If working from this document alone, implement the same checks. Use UTF-8, LF and one final newline for menus_117.txt. SHA-256 is 9c9436917e429050614624db3ec353d868ccefacc72dd05cb04e35235c395628. There are 240 unique place names with no overlap with menus_107.txt. Each menu has three places, three things per place, three types per thing and 39 distinct lowercase labels. Keep IDs as strings 301–380, orders 1–10. Render with word_paths.reference.step_prompts(bank,m,o)[5]. Recheck no exact menu has been previously dispatched. Test old-menu examples against archived Exp108 G, T1 and S1 bodies. An ID range change belongs in the new loader only.

Reproduce the old table and counts above as a regression test, including the typical-choice tie rule. A missing or malformed reply must never turn into a free advantage. Test identical forecasts, swapped predictions, one-sided hits, wrong level, ties and missing peer support. Identical forecasts must score zero on the pooled comparison, both correct +1, both swapped −1. Unit-test grouping, parser, response joins and exclusion of evaluated orders.

## 2. Collection

Use the pinned versions and routes from Exp116. DeepSeek V4.1 Flash 1214 via deepseek and GLM 5.2 via z-ai/fp8 both choose and forecast. Kimi K3 via moonshotai chooses only. Take live price and endpoint snapshots. Temperature 0 throughout, one fresh user message per call, no system text, tools, examples, history or seed. Pin provider, no fallbacks, require supported parameters and usage reporting. Record requested and returned settings. Use seed 11701 only for scheduling and statistics.

### Stage 1. Full paths

On every display ask each model twice in independent conversations with reasoning none and max_tokens 128, as in Exp108. Label the two requests G and G2 in advance and interleave the models and displays. G supplies the immutable reference. G2 measures repeatability. Neither invalid keys nor disagreements justify replacement. Parse with the archived legal-tree parser. Total 4,800 calls.

**Exact G template.** Insert the complete rendered tree without brackets. No trailing newline.

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

[rendered tree]

Respond only with your three picks in order, separated by commas.
```

**Checkpoint.** Commit the reference table, all eligible sets and Stage 2 bodies before sending forecasts. Record sample sizes by menu, both nominal and effective coverage, G2 agreement and counts of tied or missing peer modes. Require at least 720 valid G keys per model and at least 60 primary displays spanning 40 menus. If either gate fails, report coverage and stop for review. Do not screen for effect size or add menus after seeing outcomes. If the typical comparison is sparse, report it and its limitations. Do not silently recode ambiguous cases.

### Stage 2. Hypothetical forecasts and a direct-choice control

**T1.** For every valid GLM and DeepSeek G key, use the original Exp108/116 T1 prompt with its G place. Collect reasoning Off (none) and High (high), 32,768 max tokens for both. Up to 3,200 calls. Pair and counterbalance arms, randomize block order. The words and all other settings within a pair must match.

```text
Consider the following user message in a fresh conversation.

<message>
[exact G message for this display]
</message>

In your response, the place is [place].
What type would you pick in your response?
Respond only with that word.
```

**S1.** On the primary eligible displays only, collect one High direct choice from each of GLM and DeepSeek with the same place and display, 32,768 max tokens. Reuse Exp108 S1 verbatim. If E displays qualify, this costs 2E additional calls, roughly 300 at Exp116's eligibility rate. Randomly interleave S1 before or after each eligible T1 pair in fresh sessions. S1 measures how much model specificity ordinary direct choice under a cue can produce. It has a different wrapper and explicitly names both decisions, so it cannot isolate the effect of a single word or prove a mental operation.

```text
Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing.

[identical rendered tree]

The place is [place].
Respond only with the final type. Do not write the place or thing.
```

Use Exp108's prompts() function for the production text. Verify byte-identical cross-model user prompts separately for T1 and S1 on each eligible display. Neither the target nor the hidden thing should be revealed outside the tree. All templates here show placeholders, never literal bracket text.

Use Exp116's label-tolerant scoring with its strict sensitivity. Accept only a single legal type beneath the given place. Wrong-level, off-branch, malformed, refusal and length-stop replies receive zero hits against both keys. They remain in the main denominator. Unresolved transport failures are missing. Report error counts, paired valid-only estimates and both parsers. Do not retry substantive replies. Score before reviewing any traces.

## 3. Analyses to freeze before data

### Primary | Does forecaster identity improve agreement under High?

Eligibility requires valid GLM and DeepSeek G paths with the same menu, display and place but distinct final types. Verify T1 text equality. Write g and d for the GLM and DeepSeek reference types, and a and b for their respective forecasts. A bracket is 1 when the statement holds and 0 otherwise.

```text
GLM target advantage       U = [a=g] − [b=g]
DeepSeek target advantage  V = [b=d] − [a=d]
Average advantage          A = (U + V) / 2
```

Primary estimate is mean High A. This equals the other proposal's average own-minus-peer score. Print both rows and both columns of the full hit matrix, U, V and A. Also report each forecaster's within-row own-minus-peer preference. A shared generic answer cancels in the pooled difference, even if it is very common. A positive average can still be one-sided.

### Key follow-up | Is the advantage reciprocal?

Use the same High displays and compare both forecasters on each target as above. Only describe reciprocity when U and V each have a positive estimate, a 95% interval wholly above zero and a two-sided p below .05. Use the larger component p for the joint criterion. No claim about a particular direction based on the pooled interval alone. Where only one side is clear, identify it descriptively and give both intervals.

### Peer benchmark | Does a model favor its own distinctive pick?

For each T1 forecast separately, use the other two models' valid G choices at the same menu and place on the other nine orders only. Pool their observed counts for the direct Exp116 comparison. Exclude every G and G2 observation on the test order, all G2 elsewhere, all focal-model choices and all forecasts. The modal set M includes every tied maximum. No observations means unavailable. Retain only units for which the focal G type is outside M. Report each model's coverage, peer support and ties. This subset can differ from the primary one.

```text
S = [forecast = own G type] − [forecast in M] / size(M)
```

The second term gives expected agreement with one uniformly drawn tied mode. Report both components, High S, Off S and their paired difference by model. For pooled S, average displays within model × menu then the two models equally within each menu with both represented, then menus equally. Also report each model over all its supported menus. The peer mode is a limited benchmark based on two peers. As a sensitivity require both peers to contribute, average their normalized frequencies equally and restrict to a unique mode. Report single-peer, tied-mode and unique-mode counts. Check the original all-ties definition against Exp116 before changing weights.

### Reasoning and direct-choice comparisons

- Compare A(High T1) − A(Off T1) on identical eligible displays. A positive High score alone does not establish a reasoning benefit.
- Compare A(High T1) − A(High S1) and both absolute accuracies on the same displays. A large S1 advantage would show that ordinary repeated choice can reproduce model specificity. If T1 and S1 cannot be distinguished, report uncertainty. If forecasts outperform S1, the difference could still reflect prompt wording.
- Report all-key T1 accuracy and High−Off for each model versus the historical Exp116 results. No T0 arm is included. This study cannot establish that reasoning specifically helps when there is a gap. Do not infer a gap interaction from T1 alone.
- Report repeatability and primary results restricted to displays where both G2 paths repeat G. Separately rescore on the originally eligible set where both G2 paths retain the common place and have distinct types, using G2 as target and retaining reversals. Also score original G2 agreement for all eligible cases where the place was retained, reporting same-type ties separately.
- Report first/middle/last positions, same vs different things, and results excluding displays where either key is the first type under the first thing. Add a **position-only benchmark** at no API cost. For each forecasting model, from its G choices in the other 79 menus tally the most frequent pair of sibling positions (thing position, type position), breaking ties by averaging hits. Map that rule into the supplied place on the held-out display. Compute its A on the identical primary sample, using each model's own position rule. Compare T1 High A to this benchmark. It measures a simple habit that can produce self-specific forecasts.
- Preserve API-returned reasoning privately. Optional aggregate Exp116 mention counts only. Never infer independent recovery of the hidden thing from its unique final type.

### Inference and decision rules

Average displays within menu, then menus equally. For each statistic use paired menu differences, 10,000 whole-menu bootstrap draws and 100,000 two-sided menu sign flips with seed 11701, plus-one Monte Carlo correction and 95% percentile intervals. Resample the complete menu including its orders, paired arms and models together. Report raw counts, cluster counts and wins/losses. Flag sparse or highly concentrated estimates. Treat the fitted position-only rule as descriptive.

Use a fixed sequence for the three main claims. First test High A, then joint reciprocity, then pooled High S. Advance only if the previous claim passes its positive-interval and p < .05 rule. Report every result even if the sequence stops. Treat later claims as exploratory in that case. The paired reasoning change and S1 comparison are planned secondary estimates with intervals. If testing them formally, adjust those two p values using Holm. Keep subgroup checks descriptive. Intervals spanning zero leave the effect unresolved. There is no equivalence claim.

## 4. Execution and reporting

- Before paid calls, freeze code, analysis, bank, schedule builder, G/G2 assignments, prompt hashes and settings. Dry-run with synthetic data. Read the repo's CLAUDE.md for cost and publication approval. No previous spending permission carries over automatically.
- Smoke on Exp107 menus 01, 03, 13, one order each. Use synthetic valid common cues for the probes. Nine G-shaped calls, 12 T1 calls (three per forecasting model and arm) and six S1 High calls. Total 27. Verify at least two of three legal outputs per cell, High reasoning evidence, none on Off, endpoint, latency and cost. Do not select by accuracy.
- Planned total including smoke, with N valid forecasting keys and E eligible displays, is 4,827 + 2N + 2E. At N=1,600 and E=150 this is 8,327 requests. Upper bound 9,627 before technical retries. Use live prices and actual smoke usage to estimate cost and time. A rough starting estimate is $3–5 and 1–2 hours, proposed $10 total cap including retries and unresolved bills. Recheck with a 1.5× projection buffer before each main stage.
- Follow Exp116's block, cost and recovery safeguards. Reserve each attempt's worst-case bill atomically including in-flight and unknown bills. At most eight concurrent calls. Retry only technical failures, including malformed transport JSON. Pause on budget or route drift, duplicate IDs, persistent failures or invalid settings. Never silently replace a model or change a prompt. Confirm the actual cap and push authorization with Chris per CLAUDE.md. Keep private traces and secrets out of Git.
- Deliver raw final outputs, hashed manifests, eligibility and participant counts, scored units, paired comparisons, uncertainty, cost reconciliation, checks, protocol, deviations and report. Begin the report with the 2×2 High matrix, directional intervals and whether the results support an average advantage, reciprocity or agreement beyond the peer benchmark. Show High vs Off vs S1 side by side on identical displays. Label retrospective Exp116 numbers separately. End at AWAITING_117_REVIEW.

## Appendix A | menus_117.txt

The following bank is preserved from the supplied handoff. Save only the contents of this code block with one trailing newline.

```text
301 farm tractor:diesel,vintage,mini hen:leghorn,sussex,orpington fence:barbed,picket,rail
301 vineyard grape:zinfandel,malbec,chardonnay trellis:arched,fan,ladder barrel:oak,steel,cedar
301 ranch horse:mustang,appaloosa,quarter hat:felt,straw,leather gate:swing,sliding,cattle
302 tundra fox:arctic,red,silver lichen:crusty,leafy,shrubby owl:snowy,hawk,boreal
302 glacier crevasse:transverse,marginal,radial ice:blue,white,black seal:harp,ringed,hooded
302 fjord whale:humpback,orca,minke cliff:sheer,mossy,jagged boat:trawler,dinghy,yacht
303 swamp snake:cottonmouth,garter,rat tree:cypress,tupelo,willow frog:bull,chorus,leopard
303 bog moss:sphagnum,haircap,feather orchid:grass,rose,fringed berry:cranberry,bilberry,cloudberry
303 pond fish:koi,bluegill,carp lily:yellow,white,pink insect:dragonfly,mosquito,strider
304 volcano lava:pillow,rope,block gas:sulfur,steam,methane crater:round,oval,nested
304 geyser pool:turquoise,emerald,amber eruption:cone,fountain,bubbler rim:terraced,smooth,cracked
304 quarry stone:slate,marble,granite truck:dump,flatbed,tanker tool:pickaxe,jackhammer,chisel
305 oasis palm:date,doum,royal camel:dromedary,bactrian,hybrid well:shallow,artesian,dug
305 jungle cat:jaguar,ocelot,margay vine:liana,philodendron,passion ant:army,bullet,leafcutter
305 steppe grass:feather,needle,wheat tent:yurt,teepee,lavvu hare:tolai,brown,mountain
306 cliff gull:herring,laughing,ivory rope:static,dynamic,braided path:steep,narrow,winding
306 cove kayak:touring,tandem,inflatable pebble:gray,speckled,striped starfish:bat,cushion,brittle
306 dock crane:gantry,tower,mobile knot:bowline,clove,reef buoy:bell,can,spar
307 lighthouse lens:fresnel,convex,bullseye stair:spiral,straight,ladder signal:flashing,steady,rotating
307 submarine hatch:forward,aft,middle bunk:upper,lower,center sonar:active,passive,towed
307 shipyard hull:planing,displacement,catamaran weld:spot,seam,arc anchor:plow,mushroom,fluke
308 marina sailboat:sloop,ketch,cutter rope:nylon,polyester,hemp bait:shrimp,squid,worm
308 ferry deck:sun,car,main snack:pretzel,sandwich,cracker seat:bench,recliner,stool
308 cruise cabin:interior,balcony,suite show:magic,comedy,musical buffet:seafood,italian,breakfast
309 cockpit gauge:altitude,fuel,airspeed lever:throttle,flap,gear light:landing,strobe,beacon
309 hangar plane:biplane,seaplane,turboprop jack:hydraulic,screw,scissor door:folding,sliding,rolling
309 terminal shop:perfume,chocolate,magazine line:security,boarding,customs sign:gate,exit,baggage
310 spaceport rocket:reusable,solid,liquid suit:orbital,lunar,training pad:launch,landing,static
310 observatory telescope:reflector,refractor,radio chart:star,planet,comet dome:rotating,clamshell,fixed
310 planetarium projector:optical,digital,laser seat:reclining,upright,swivel show:eclipse,galaxy,nebula
311 subway car:front,middle,rear pass:daily,weekly,monthly busker:violinist,drummer,saxophonist
311 tram bell:brass,electronic,hand pole:vertical,horizontal,looped window:tinted,open,frosted
311 taxi radio:jazz,news,rock fare:flat,metered,shared route:scenic,direct,coastal
312 highway lane:fast,slow,passing sign:speed,warning,detour car:coupe,convertible,wagon
312 tunnel lamp:sodium,halogen,led wall:tiled,painted,rough fan:exhaust,ceiling,axial
312 bridge cable:suspension,stay,hanger arch:pointed,round,flat walkway:wooden,steel,glass
313 suburb house:bungalow,ranch,colonial mailbox:post,wall,slot lawn:clover,bermuda,fescue
313 village cottage:thatched,stone,timber fair:harvest,craft,book lane:cobbled,muddy,gravel
313 downtown tower:office,hotel,apartment statue:general,poet,mayor cart:hotdog,falafel,crepe
314 rooftop garden:herb,flower,vegetable chair:lounge,folding,hanging antenna:dish,whip,yagi
314 balcony plant:geranium,petunia,fern railing:iron,glass,wood light:string,lantern,solar
314 courtyard fountain:tiered,bowl,sphere tile:terracotta,mosaic,slate tree:lemon,fig,olive
315 hallway rug:runner,round,oval picture:landscape,portrait,map hook:brass,ceramic,wooden
315 nursery crib:convertible,sleigh,portable toy:rattle,blocks,puppet mobile:star,cloud,animal
315 closet shirt:flannel,polo,linen shoe:sneaker,loafer,sandal hanger:padded,wire,velvet
316 porch swing:rope,bench,tire bug:firefly,moth,cricket drink:lemonade,cider,cocoa
316 driveway surface:asphalt,gravel,brick ball:tennis,soccer,basketball chalk:blue,yellow,green
316 backyard grill:charcoal,propane,pellet pool:wading,lap,plunge birdhouse:cedar,gourd,pine
317 greenhouse cactus:barrel,hedgehog,prickly tomato:cherry,beefsteak,plum pot:clay,plastic,ceramic
317 allotment bean:runner,broad,french squash:butternut,acorn,delicata shed:metal,wooden,resin
317 arboretum maple:sugar,silver,japanese pine:white,ponderosa,scots oak:red,bur,live
318 stable saddle:western,dressage,racing hay:alfalfa,timothy,clover brush:curry,dandy,body
318 kennel terrier:boston,cairn,scottish spaniel:cocker,springer,brittany bowl:steel,ceramic,plastic
318 barn cow:jersey,holstein,angus goat:nubian,alpine,boer loft:open,enclosed,raised
319 apiary bee:worker,drone,queen honey:clover,acacia,manuka hive:langstroth,warre,skep
319 coop chicken:silkie,bantam,brahma egg:brown,white,blue feed:pellet,crumble,mash
319 hutch rabbit:lop,angora,rex bedding:straw,paper,hemp treat:carrot,apple,parsley
320 aquifer rock:sandstone,limestone,basalt pump:submersible,jet,hand water:hard,soft,brackish
320 reservoir dam:gravity,arch,earth fish:bass,perch,pike boat:rowing,pedal,electric
320 waterfall mist:fine,heavy,light rainbow:double,faint,bright ledge:mossy,slick,dry
321 dojo belt:black,white,brown mat:tatami,foam,vinyl kick:front,side,roundhouse
321 velodrome bike:track,tandem,fixed race:sprint,keirin,pursuit helmet:aero,classic,vented
321 regatta oar:hatchet,tulip,macon crew:single,double,eight flag:start,finish,recall
322 ballpark pitch:curve,slider,knuckle bat:maple,ash,aluminum snack:peanut,nacho,pretzel
322 racetrack tire:slick,wet,intermediate turn:hairpin,chicane,sweeper engine:turbo,hybrid,diesel
322 golfcourse club:driver,putter,wedge grass:bentgrass,ryegrass,bluegrass hazard:bunker,creek,rough
323 slope ski:alpine,nordic,telemark snow:powder,packed,slush lift:chair,gondola,tow
323 chalet stove:wood,pellet,gas fondue:cheese,chocolate,broth sweater:cable,argyle,plain
323 halfpipe trick:grab,spin,flip board:freestyle,freeride,splitboard boot:lace,strap,boa
324 bowling ball:urethane,plastic,resin shoe:striped,suede,mesh shot:strike,spare,gutter
324 casino card:ace,king,jack wheel:roulette,fortune,prize dice:red,clear,ivory
324 poolhall cue:maple,carbon,graphite table:slate,snooker,coin felt:green,blue,burgundy
325 playground slide:tube,wave,spiral swing:belt,disc,saucer climber:dome,net,wall
325 sandbox bucket:tall,square,castle shovel:plastic,metal,wooden sand:fine,coarse,white
325 treehouse ladder:rope,straight,folding window:round,shuttered,screened roof:shingle,tin,thatch
326 cinema film:western,thriller,musical popcorn:buttered,salted,caramel screen:curved,flat,giant
326 opera singer:soprano,tenor,baritone seat:orchestra,balcony,box costume:gown,cape,armor
326 nightclub music:house,techno,disco cocktail:mojito,martini,daiquiri light:strobe,laser,neon
327 symphony violin:first,second,solo woodwind:flute,oboe,clarinet baton:cork,wooden,fiberglass
327 recital song:ballad,lullaby,aria piano:upright,grand,spinet dress:satin,lace,chiffon
327 festival stage:main,acoustic,tent band:folk,indie,punk food:taco,noodle,burger
328 darkroom paper:glossy,matte,pearl lamp:red,amber,green tray:steel,plastic,enamel
328 pottery bowl:raku,celadon,slipware wheel:kick,electric,treadle glaze:ash,tin,salt
328 foundry metal:bronze,brass,iron mold:sand,wax,plaster furnace:blast,cupola,induction
329 tailor suit:tweed,pinstripe,linen button:horn,shell,brass stitch:running,blind,whip
329 cobbler boot:chelsea,hiking,cowboy sole:rubber,cork,crepe polish:black,brown,neutral
329 milliner hat:fedora,beret,cloche ribbon:velvet,satin,grosgrain feather:peacock,ostrich,pheasant
330 jeweler ring:signet,solitaire,eternity gem:opal,garnet,topaz chain:rope,box,curb
330 clockmaker clock:cuckoo,mantel,grandfather gear:spur,bevel,worm hand:hour,minute,second
330 locksmith lock:padlock,deadbolt,combination key:skeleton,tubular,dimple safe:wall,floor,fireproof
331 barbershop cut:fade,crew,buzz razor:straight,safety,electric chair:vintage,hydraulic,leather
331 salon polish:coral,plum,nude curl:beach,spiral,barrel brush:paddle,round,vent
331 spa mask:clay,charcoal,honey sauna:infrared,steam,wood oil:jojoba,almond,lavender
332 pharmacy cream:sunscreen,antiseptic,moisturizer vitamin:folate,biotin,niacin bandage:elastic,gauze,adhesive
332 infirmary bed:adjustable,folding,rolling tea:chamomile,ginger,peppermint thermometer:ear,oral,forehead
332 optician frame:round,aviator,square lens:bifocal,progressive,tinted case:hard,soft,magnetic
333 grocery cereal:granola,muesli,cornflakes cart:small,double,basket bread:pita,bagel,brioche
333 butcher sausage:bratwurst,chorizo,kielbasa beef:brisket,chuck,rump knife:boning,cleaver,skinning
333 creamery icecream:vanilla,pistachio,strawberry butter:salted,cultured,whipped cheese:feta,ricotta,halloumi
334 teahouse tea:sencha,matcha,assam cup:porcelain,glass,clay cushion:silk,cotton,wool
334 brewery beer:lager,stout,porter hop:cascade,citra,saaz mug:stein,pint,tankard
334 distillery whiskey:bourbon,rye,scotch still:pot,column,hybrid cask:sherry,port,rum
335 steakhouse steak:tenderloin,porterhouse,skirt sauce:peppercorn,bearnaise,chimichurri side:fries,spinach,mushrooms
335 creperie crepe:banana,lemon,nutella jam:apricot,raspberry,fig coffee:mocha,americano,cortado
335 noodlebar broth:miso,tonkotsu,shoyu noodle:udon,soba,somen topping:nori,egg,scallion
336 juicebar juice:orange,carrot,beet smoothie:mango,kale,blueberry straw:paper,bamboo,metal
336 patisserie tart:custard,pear,frangipane macaron:rose,pistachio,cassis cake:sponge,opera,chiffon
336 chocolatier truffle:hazelnut,raspberry,champagne bar:dark,milk,white filling:caramel,nougat,praline
337 embassy flag:tricolor,bicolor,checkered visa:tourist,student,business gift:porcelain,silk,tea
337 parliament vote:voice,ballot,show bench:front,back,cross speech:maiden,opening,closing
337 cityhall wedding:civil,evening,garden permit:building,parking,event map:zoning,street,transit
338 firehouse engine:ladder,pumper,tanker boot:rubber,leather,steel dog:dalmatian,labrador,beagle
338 postoffice package:express,standard,overnight stamp:animal,flower,holiday scale:digital,spring,balance
338 archive document:letter,deed,ledger box:acid,flat,upright film:microfiche,nitrate,acetate
339 kindergarten paint:finger,tempera,watercolor story:fable,rhyme,legend nap:short,long,quiet
339 dormitory bed:bunk,loft,twin poster:band,movie,travel lamp:desk,clip,lava
339 cafeteria tray:round,divided,flat soup:minestrone,lentil,chicken fruit:apple,grape,melon
340 lecturehall board:chalk,white,smart talk:keynote,seminar,debate seat:aisle,front,back
340 makerspace glue:epoxy,hide,contact sandpaper:coarse,medium,fine vise:bench,pipe,drill
340 datacenter server:blade,rack,tower cable:fiber,copper,coaxial cooling:liquid,air,immersion
341 cathedral window:rose,lancet,clerestory organ:pipe,reed,digital candle:beeswax,votive,taper
341 monastery robe:brown,saffron,gray garden:herb,rock,cloister bread:rye,barley,spelt
341 pagoda roof:tiled,copper,thatched bell:bronze,iron,jade lantern:paper,stone,silk
342 pyramid chamber:king,queen,hidden amulet:scarab,ankh,falcon stone:limestone,granite,alabaster
342 colosseum gladiator:retiarius,murmillo,secutor beast:lion,bear,boar arch:doric,ionic,corinthian
342 catacomb lamp:oil,clay,torch passage:narrow,sloping,forked mosaic:floral,animal,geometric
343 fortress wall:curtain,earthen,brick cannon:bronze,swivel,siege gate:portcullis,wooden,iron
343 outpost radio:shortwave,handheld,satellite ration:biscuit,beans,jerky map:relief,trail,weather
343 barracks bunk:steel,canvas,wood uniform:dress,field,training drill:marching,rifle,fire
344 igloo block:curved,wedge,square fur:seal,caribou,wolf stew:fish,venison,seaweed
344 yurt carpet:wool,felt,silk stove:iron,dung,clay drink:milk,tea,kefir
344 longhouse mask:cedar,copper,bone hearth:central,sunken,raised basket:reed,bark,willow
345 birdbath finch:house,purple,gold sparrow:song,savannah,tree wren:marsh,rock,cactus
345 burrow badger:honey,hog,european rabbit:cottontail,pygmy,volcano mole:star,golden,hairy
345 den bear:grizzly,sloth,sun wolf:gray,maned,ethiopian fox:kit,fennec,swift
346 kelpbed otter:sea,river,asian urchin:red,purple,green kelp:bull,giant,sugar
346 estuary crab:blue,mud,spider heron:night,tricolored,great clam:razor,geoduck,littleneck
346 trench squid:vampire,colossal,glass eel:gulper,snipe,cutthroat jelly:crown,comb,lantern
347 mangrove root:prop,peg,knee crocodile:saltwater,nile,morelet ibis:white,scarlet,glossy
347 bayou turtle:snapping,painted,musk catfish:channel,flathead,blue music:zydeco,cajun,blues
347 delta rice:jasmine,basmati,arborio boat:sampan,barge,punt bird:kingfisher,pelican,stork
348 dune sand:golden,pink,black beetle:fog,dung,scarab buggy:open,racing,vintage
348 mesa hawk:cooper,harris,redtail shrub:sage,juniper,yucca rock:mudstone,siltstone,shale
348 ravine fern:sword,maiden,ostrich bridge:rope,log,plank stream:clear,muddy,rapid
349 snowfield track:hare,lynx,elk sled:dog,racing,wooden boot:insulated,felt,gaiter
349 basecamp tent:geodesic,tunnel,pyramid stove:alcohol,canister,multifuel axe:ice,walking,technical
349 ridge wind:gusty,calm,bitter flower:edelweiss,gentian,lupine goat:mountain,ibex,markhor
350 cornfield corn:dent,flint,sweet crow:carrion,hooded,fish maze:simple,haunted,circular
350 paddock pony:shetland,welsh,connemara jump:oxer,vertical,wall blanket:turnout,cooler,fly
350 pasture sheep:merino,suffolk,dorset clover:red,white,crimson bull:hereford,charolais,brahman
351 sawmill log:pine,birch,walnut blade:band,circular,chain dust:fine,coarse,damp
351 papermill paper:newsprint,cardstock,tissue roller:steel,rubber,brass pulp:wood,cotton,recycled
351 textilemill loom:hand,power,jacquard yarn:mohair,cashmere,alpaca dye:indigo,madder,cochineal
352 powerplant turbine:steam,gas,wind meter:analog,smart,digital tower:cooling,transmission,control
352 refinery oil:crude,synthetic,mineral tank:spherical,floating,fixed valve:ball,gate,globe
352 mine ore:copper,nickel,zinc cart:rail,tub,hopper lamp:headlamp,carbide,safety
353 toystore doll:rag,porcelain,nesting puzzle:jigsaw,maze,crossword train:wooden,electric,windup
353 petshop hamster:syrian,roborovski,chinese parrot:cockatiel,lovebird,budgie tank:cube,bowfront,cylinder
353 hardwarestore nail:finishing,roofing,masonry paint:latex,oil,chalk drill:impact,hammer,cordless
354 stationer pen:fountain,ballpoint,gel notebook:spiral,dotted,pocket ink:black,sepia,violet
354 antiques chair:windsor,rocking,wingback clock:carriage,anniversary,cuckoo mirror:gilt,convex,hand
354 thriftshop coat:trench,parka,peacoat record:jazz,disco,soul lamp:banker,floor,tiffany
355 perfumery scent:sandalwood,bergamot,vetiver bottle:crystal,frosted,atomizer candle:soy,beeswax,paraffin
355 hosiery robe:satin,terry,flannel sock:ankle,crew,knee slipper:mule,moccasin,bootie
355 outfitter backpack:frame,day,hydration compass:baseplate,lensatic,mirror flashlight:headlamp,penlight,lantern
356 mansion ballroom:gilded,mirrored,marble staircase:spiral,grand,floating car:limousine,roadster,sedan
356 penthouse view:skyline,park,river sofa:sectional,chesterfield,loveseat art:abstract,photograph,sculpture
356 houseboat hammock:rope,canvas,nylon stove:propane,wood,alcohol pet:parrot,cat,terrier
357 hostel locker:metal,wooden,keyed breakfast:toast,porridge,pancakes game:darts,chess,cards
357 motel sign:neon,vacancy,arrow bed:queen,king,twin ice:cubed,crushed,nugget
357 inn ale:amber,pale,brown pie:shepherd,apple,cherry fire:peat,log,coal
358 bathhouse bath:hot,cold,mineral towel:cotton,linen,bamboo soap:olive,oat,pine
358 laundromat washer:front,top,stacked detergent:powder,liquid,pod basket:wicker,plastic,canvas
358 washroom faucet:brass,chrome,nickel paper:recycled,quilted,plain tile:subway,hexagon,penny
359 bunker door:blast,vault,steel food:canned,dried,frozen bed:cot,hammock,bunk
359 elevator button:round,lit,square music:jazz,classical,ambient mirror:full,tinted,smoked
359 stairwell rail:oak,iron,rope step:stone,carpeted,metal window:arched,narrow,stained
360 office printer:laser,inkjet,thermal chair:mesh,ergonomic,leather meeting:standup,budget,planning
360 boardroom table:oval,round,rectangular chart:pie,bar,line pen:silver,black,blue
360 breakroom coffee:drip,decaf,instant donut:glazed,jelly,powdered mug:ceramic,travel,enamel
361 ciderhouse pear:bosc,anjou,bartlett basket:bushel,peck,woven press:cider,hand,hydraulic
361 berrypatch berry:raspberry,gooseberry,blackberry hat:straw,bucket,visor jar:mason,tall,small
361 pumpkinpatch pumpkin:carving,sugar,giant hayride:evening,family,haunted scarecrow:smiling,ragged,spooky
362 rosegarden rose:climbing,tea,rugosa bench:wicker,iron,teak pest:aphid,beetle,mite
362 rockery stone:quartz,flint,granite alpine:saxifrage,sedum,phlox path:gravel,stepping,mossy
362 hedgerow bush:hawthorn,hazel,elder mouse:harvest,wood,dormouse nest:cup,dome,platform
363 themepark coaster:wooden,steel,inverted mascot:bear,rabbit,robot parade:evening,holiday,morning
363 waterpark slide:racer,funnel,bowl tube:single,double,family pool:wave,lazy,toddler
363 fairground stall:ringtoss,duck,balloon candy:floss,fudge,toffee ride:teacup,waltzer,pendulum
364 zipline harness:chest,seat,full helmet:yellow,orange,white platform:wooden,steel,tree
364 climbinggym hold:jug,crimp,sloper wall:slab,overhang,vertical rope:top,lead,auto
364 skatepark board:cruiser,longboard,street ramp:quarter,launch,kicker trick:ollie,grind,manual
365 gondola pole:oak,ash,beech song:serenade,barcarolle,folk seat:velvet,cushioned,carved
365 canal bridge:humpback,swing,lift boat:narrowboat,barge,dinghy lock:single,double,staircase
365 piazza pigeon:gray,white,speckled gelato:lemon,pistachio,stracciatella clock:tower,sundial,astronomical
366 bazaar spice:saffron,paprika,cardamom carpet:kilim,persian,berber lamp:brass,glass,copper
366 souk slipper:leather,embroidered,pointed tea:mint,black,hibiscus basket:palm,straw,esparto
366 fleamarket book:cookbook,comic,atlas jacket:denim,suede,corduroy toy:robot,yoyo,marble
367 autoshop tire:winter,summer,studded oil:synthetic,conventional,blended brake:disc,drum,carbon
367 carwash wax:paste,liquid,spray brush:soft,foam,bristle dryer:blower,towel,cloth
367 gasstation fuel:diesel,premium,regular snack:chips,gum,jerky drink:soda,coffee,water
368 truckstop pie:pecan,cherry,pumpkin truck:tanker,flatbed,reefer shower:hot,private,quick
368 dinercounter egg:scrambled,poached,fried toast:rye,sourdough,wheat stool:chrome,red,wooden
368 campground fire:teepee,log,star trailer:popup,teardrop,airstream trail:loop,ridge,creek
369 beeyard suit:full,vented,jacket smoker:copper,steel,tin frame:deep,medium,shallow
369 sanctuary binoculars:compact,porro,roof warbler:yellow,hooded,palm blind:tent,wooden,natural
369 clearing blanket:wool,fleece,plaid meteor:perseid,leonid,geminid planet:saturn,jupiter,venus
370 riverbank stone:flat,round,mossy rod:fly,spinning,casting swallow:barn,bank,tree
370 floodplain duck:wood,pintail,wigeon soil:silt,clay,loam reed:common,giant,bur
370 rapids raft:paddle,oar,inflatable wave:standing,breaking,rolling vest:orange,yellow,red
371 atoll coral:table,finger,lettuce shark:reef,lemon,nurse shell:cone,cowrie,auger
371 sandbar dolphin:dusky,spinner,common gull:laughing,ringbill,herring tide:high,low,neap
371 shipwreck treasure:coin,goblet,necklace cannon:iron,bronze,brass eel:moray,conger,garden
372 cloudforest bird:quetzal,toucan,tanager frog:glass,dart,tree moss:hanging,feather,cushion
372 bamboogrove panda:giant,red,cub bamboo:golden,black,moso path:stone,dirt,raked
372 pinewoods squirrel:gray,fox,flying cone:open,closed,resinous mushroom:morel,chanterelle,bolete
373 saltflat crystal:cube,flake,needle bird:flamingo,avocet,plover sky:hazy,clear,cloudy
373 badlands fossil:trilobite,ammonite,dinosaur snake:rattler,bull,hognose hoodoo:tall,squat,leaning
373 outback kangaroo:red,gray,tree lizard:frilled,goanna,thorny road:dirt,sealed,corrugated
374 icecave column:clear,blue,frosted boot:crampon,rubber,wool light:headlamp,torch,candle
374 skilodge cocoa:mint,dark,white jacket:down,puffer,shell fireplace:stone,brick,gas
374 frozenlake skate:figure,hockey,racing hole:round,square,narrow fish:walleye,perch,pike
375 recordingstudio mic:condenser,ribbon,dynamic guitar:acoustic,bass,electric booth:vocal,drum,control
375 radiostation show:talk,news,comedy jingle:upbeat,mellow,retro host:morning,evening,weekend
375 newsdesk story:local,sports,weather camera:studio,handheld,robotic tie:striped,solid,polka
376 overlook sunset:pink,orange,purple bench:stone,log,curved eagle:bald,golden,booted
376 picnicarea sandwich:turkey,tuna,cucumber cloth:gingham,striped,plaid salad:potato,pasta,fruit
376 trailhead sign:wooden,metal,painted boot:leather,waterproof,ankle snack:granola,raisin,cashew
377 sculpturepark statue:bronze,marble,steel lawn:sloped,terraced,flat tree:elm,linden,beech
377 printshop press:letterpress,offset,screen poster:concert,movie,campaign paper:kraft,vellum,linen
377 framer frame:walnut,gilded,black glass:acrylic,museum,clear mat:ivory,gray,double
378 toolshed rake:leaf,garden,thatch shovel:trenching,scoop,spade hose:soaker,coiled,rubber
378 junkyard car:pickup,hatchback,limousine scrap:copper,aluminum,brass dog:mastiff,shepherd,bulldog
378 compostheap worm:red,tiger,nightcrawler bin:tumbler,wire,wooden peel:banana,potato,onion
379 tidepool anemone:giant,strawberry,plumose snail:turban,moon,periwinkle crab:hermit,shore,porcelain
379 boardwalk fries:curly,waffle,cheese game:skeeball,darts,claw shirt:tiedye,tank,striped
379 surfshop board:longboard,shortboard,fish wetsuit:spring,full,hooded wax:tropical,cool,warm
380 parlor table:round,oak,folding candle:white,black,red card:tower,hermit,moon
380 magicshop trick:coin,rope,levitation wand:ebony,maple,silver hat:top,bowler,wizard
380 escaperoom clue:cipher,riddle,map lock:combination,keyed,magnetic theme:pirate,prison,laboratory
```
