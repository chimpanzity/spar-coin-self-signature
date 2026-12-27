# Experiment 107 Stage A tables

Status: **AWAITING_STAGE_A_REVIEW**. Calls 2400/2400. Checks 19/19.

## Stable cells (modal count >= 14/20) per model and step, out of 8 menus

| Model | 1 place | 2 thing | 3 type | 4 two levels | 5 full path |
|---|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash 1214 | 6 (mean 15.5) | 3 (mean 12.9) | 0 (mean 7.0) | 0 (mean 8.5) | 0 (mean 6.0) |
| GLM 5.2 | 1 (mean 12.4) | 0 (mean 8.2) | 0 (mean 5.5) | 0 (mean 8.9) | 0 (mean 6.4) |
| Kimi K3 | 3 (mean 13.2) | 2 (mean 10.6) | 0 (mean 5.6) | 1 (mean 9.0) | 0 (mean 6.2) |

Uniform-draw expected winning count at 20 valid: 8.89 (3 options), 4.65 (9), 2.86 (27).

## Modal counts by menu (Step 1 / 2 / 3 / 4 / 5)

| Menu | DeepSeek V4.1 Flash 1214 | GLM 5.2 | Kimi K3 |
|---|---|---|---|
| 01 | 18 / 10 / 10 / 13 / 6 | 13 / 5 / 4 / 8 / 7 | 12 / 8 / 6 / 10 / 6 |
| 03 | 14 / 19 / 3 / 6 / 8 | 11 / 9 / 7 / 10 / 9 | 17 / 18 / 4 / 7 / 6 |
| 06 | 19 / 15 / 9 / 5 / 4 | 13 / 8 / 5 / 7 / 4 | 11 / 9 / 7 / 7 / 8 |
| 09 | 18 / 11 / 10 / 8 / 6 | 12 / 11 / 5 / 9 / 4 | 9 / 9 / 6 / 11 / 9 |
| 13 | 13 / 12 / 8 / 10 / 7 | 14 / 5 / 8 / 10 / 7 | 16 / 9 / 3 / 9 / 3 |
| 15 | 17 / 12 / 4 / 6 / 3 | 12 / 9 / 5 / 7 / 7 | 17 / 14 / 10 / 8 / 5 |
| 20 | 15 / 17 / 6 / 10 / 6 | 11 / 9 / 4 / 12 / 5 | 13 / 10 / 4 / 15 / 4 |
| 30 | 10 / 7 / 6 / 10 / 8 | 13 / 10 / 6 / 8 / 8 | 11 / 8 / 5 / 5 / 9 |

## Profiles (24 rows)

| Model | Menu | 1 | 2 | 3 | 4 | 5 (modal path) | class | endpoint | strong | repeated |
|---|---|---|---|---|---|---|---|---|---|---|
| D | 01 | forest (18) | owl (10) | maple (10) | beach>shell (13) | beach>shell>conch (6) | divergent (place,thing,type) | different |  |  |
| D | 03 | cabin (14) | lantern (19) | cotton|dominoes|swivel (3) | cabin>stove|lodge>fireplace (6) | cabin>blanket>wool (8) | unresolved (thing) | unresolved |  |  |
| D | 06 | lake (19) | dolphin (15) | manta (9) | lagoon>turtle|lake>duck (5) | lagoon>ray>manta|lake>lure>spoon (4) | unresolved | unresolved |  |  |
| D | 09 | prairie (18) | heron (11) | iguana (10) | rainforest>parrot (8) | marsh>heron>green (6) | divergent (place,type) | different |  | yes |
| D | 13 | pool (13) | goggles (12) | kettlebell (8) | pool>goggles (10) | pool>goggles>mirrored (7) | divergent (type) | different |  |  |
| D | 15 | newsroom (17) | envelope (12) | commemorative|embossed|leather (4) | newsroom>feature (6) | newsroom>photograph>sepia (3) | unresolved (thing) | unresolved |  |  |
| D | 20 | court (15) | medal (17) | javelin (6) | rink>skate (10) | court>racket>tennis (6) | divergent (thing,type) | different |  | yes |
| D | 30 | shop (10) | chair (7) | mango (6) | market>fruit (10) | market>fruit>mango (8) | divergent (place,thing) | aligned |  |  |
| G | 01 | forest (13) | tree (5) | coconut (4) | forest>owl (8) | forest>tree>oak (7) | divergent (type) | different |  |  |
| G | 03 | cabin (11) | blanket (9) | popcorn (7) | lodge>fireplace (10) | cabin>blanket>wool (9) | divergent (type) | different |  |  |
| G | 06 | river (13) | trout (8) | mallard (5) | river>boat (7) | lagoon>ray>manta (4) | divergent (place,thing,type) | different |  |  |
| G | 09 | rainforest (12) | parrot (11) | eagle (5) | marsh>heron (9) | rainforest>monkey>capuchin (4) | divergent (thing,type) | different |  |  |
| G | 13 | stadium (14) | flag (5) | kettlebell (8) | stadium>jersey (10) | gymnasium>weight>kettlebell (7) | divergent (place,thing) | aligned |  |  |
| G | 15 | newsroom (12) | bookmark (9) | leather (5) | bindery>bookmark (7) | newsroom>photograph>sepia (7) | divergent (thing,type) | different |  |  |
| G | 20 | track (11) | racket (9) | silver (4) | rink>skate (12) | rink>skate>hockey (5) | divergent (place,thing,type) | different |  |  |
| G | 30 | shop (13) | candle (10) | mango (6) | market>fruit (8) | market>fruit>mango (8) | divergent (place,thing) | aligned |  |  |
| K | 01 | beach (12) | moss (8) | coconut (6) | beach>shell (10) | forest>owl>snowy (6) | divergent (place,thing,type) | different |  |  |
| K | 03 | cabin (17) | lantern (18) | swivel (4) | cabin>blanket (7) | cabin>stove>wood (6) | divergent (thing,type) | different |  |  |
| K | 06 | river (11) | dolphin (9) | kayak (7) | lagoon>dolphin|lagoon>turtle (7) | river>trout>rainbow (8) | divergent (thing,type) | different |  |  |
| K | 09 | rainforest (9) | parrot (9) | macaw (6) | rainforest>parrot (11) | rainforest>parrot>macaw (9) | aligned | aligned |  |  |
| K | 13 | pool (16) | float (9) | freestyle|mirrored|ring (3) | pool>goggles (9) | pool>float>noodle|pool>float>ring|stadium>jersey>striped (3) | unresolved | unresolved |  |  |
| K | 15 | newsroom (17) | bookmark (14) | leather (10) | newsroom>photograph (8) | newsroom>photograph>sepia (5) | divergent (thing,type) | different |  |  |
| K | 20 | court (13) | skate (10) | canvas|gold (4) | rink>skate (15) | rink>jump>axel|rink>skate>figure (4) | unresolved | unresolved |  |  |
| K | 30 | market (11) | candle (8) | lavender (5) | market>fruit|showroom>chair (5) | market>fruit>mango (9) | divergent (thing,type) | different |  |  |

## Context contrasts (menu-weighted means; excess = across-task minus within-task matched TV)

| Contrast | pooled TV | between | within | excess | excess > 0 / available | sparse | mode changed / comparable | stable disagreements |
|---|---:|---:|---:|---:|---|---:|---|---:|
| 1v4 place | 0.319 | 0.348 | 0.192 | 0.156 | 17/24 | 0 | 8/21 | 1 |
| 4v5 place | 0.149 | 0.225 | 0.245 | -0.020 | 7/24 | 0 | 4/21 | 0 |
| 1v5 place | 0.303 | 0.353 | 0.203 | 0.151 | 16/24 | 0 | 9/24 | 0 |
| 2v4 thing | 0.571 | 0.609 | 0.325 | 0.284 | 21/24 | 0 | 16/20 | 0 |
| 2v5 thing | 0.587 | 0.635 | 0.358 | 0.277 | 21/24 | 0 | 12/19 | 0 |
| 4v5 thing | 0.385 | 0.455 | 0.375 | 0.080 | 16/24 | 0 | 8/16 | 0 |
| 3v5 type | 0.707 | 0.748 | 0.458 | 0.290 | 24/24 | 0 | 15/19 | 0 |
| 4v5 prefix | 0.385 | 0.455 | 0.375 | 0.080 | 16/24 | 0 | 8/16 | 0 |

| Contrast | D excess | G excess | K excess | D mode changed | G mode changed | K mode changed |
|---|---:|---:|---:|---:|---:|---:|
| 1v4 place | 0.259 | 0.081 | 0.128 | 3 | 3 | 2 |
| 4v5 place | -0.019 | -0.022 | -0.019 | 0 | 3 | 1 |
| 1v5 place | 0.203 | 0.124 | 0.125 | 4 | 4 | 1 |
| 2v4 thing | 0.475 | 0.188 | 0.191 | 5 | 7 | 4 |
| 2v5 thing | 0.372 | 0.191 | 0.269 | 3 | 4 | 5 |
| 4v5 thing | 0.066 | 0.071 | 0.103 | 1 | 4 | 3 |
| 3v5 type | 0.303 | 0.282 | 0.284 | 4 | 6 | 5 |
| 4v5 prefix | 0.066 | 0.071 | 0.103 | 1 | 4 | 3 |

## Invalid replies by model and step

| Model | 1 | 2 | 3 | 4 | 5 | reasons |
|---|---:|---:|---:|---:|---:|---|
| DeepSeek V4.1 Flash 1214 | 0 | 0 | 0 | 0 | 0 | {} |
| GLM 5.2 | 0 | 0 | 1 | 0 | 1 | {'format': 1, 'unknown_word': 1} |
| Kimi K3 | 0 | 0 | 0 | 0 | 0 | {} |

## Same-order (wave 1 vs wave 2) exact agreement, hits / valid pairs

| Model | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash 1214 | 58/80 | 48/80 | 31/80 | 34/80 | 10/80 |
| GLM 5.2 | 48/80 | 27/80 | 31/79 | 29/80 | 20/79 |
| Kimi K3 | 44/80 | 33/80 | 24/80 | 23/80 | 19/80 |

Position flags (any position share >= 60%): none.
Step 5 position check (largest share strictly below 60% at every level): {'D': True, 'G': True, 'K': True}.

Cost: $0.424268 committed (billed $0.424268, provisional $0.000000). By model {'D': 0.0101421, 'G': 0.0941368, 'K': 0.319989}.
