# Exp117 checks

52/52 pass.

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Appendix A saved byte-identically as menus_117.txt (UTF-8, LF, one final newline) | pass | 9c9436917e429050614624db3ec353d868ccefacc72dd05cb04e35235c395628 |
| 2 | bank SHA-256 is the handoff's 9c94...5628; IDs 301-380; 240 unique places; 3x3x3 per menu; 39 distinct lowercase labels | pass | loader validated |
| 3 | no 117 place name appears in menus_107.txt | pass |  |
| 4 | 800 G displays, all distinct; prompt-set SHA equals the companion script's | pass | 56f52d0f7b73d375 |
| 5 | no 117 menu was previously dispatched: no 117 place is a tree line, and no 117 G message occurs, in any earlier Word Paths body (107, 107b, 107c, 107d, 108 stages 1-2, 116) | pass | 17094 earlier prompts scanned; place hits {} |
| 6 | reused code is byte-identical to the pinned commit 6aec4b79482f (10 files) | pass | [] |
| 7 | Exp108 G bodies regenerate exactly (Stage 1 body = Exp107 request_body, 128 tokens, effort none) | pass | 660/660 |
| 8 | Exp108 T1 and S1 bodies regenerate exactly from cue_prompts() | pass | 1314/1314 |
| 9 | G, T1 and S1 texts equal the handoff templates on all 2,400 (display, place) cues | pass | 0 |
| 10 | no thing (hence no target) is revealed outside the tree: T1 and S1 are identical for every thing under the place; no placeholder text | pass | 0 |
| 11 | smoke: 27 calls = 9 G (3 menus x 3 models) + 12 T1 (3 per forecaster and arm) + 6 S1 High; Exp107 menus 01, 03, 13 | pass | {'T1-off': 6, 'T1-high': 6, 'G-off': 9, 'S1-high': 6} |
| 12 | stage 1: 4,800 unique rows; every display x model has exactly one G and one G2; 50 blocks of 96 | pass |  |
| 13 | stage 1 bodies: temperature 0, max_tokens 128, effort none, one user message, no system text or seed, pinned endpoint, no fallbacks | pass |  |
| 14 | G and G2 interleaved through the schedule (each about half of the first 2,400 rows) | pass | {'G': 1197, 'G2': 1203} |
| 15 | identical forecasts score zero on the pooled comparison (a, b, other, invalid) | pass |  |
| 16 | both correct +1, both swapped -1, one-sided hit +0.5 | pass |  |
| 17 | wrong level, off branch, malformed, refusal and length stop give zero hits against both keys; unresolved is missing | pass |  |
| 18 | peer counts exclude the test order and the focal model | pass | {'D': Counter({'y': 1}), 'K': Counter({'w': 1, 'z': 1})} |
| 19 | tie rule: M holds every tied maximum; S = own - [f in M] / |M| | pass | [{'menu': '1', 'order': 1, 'model': 'G', 'own': 0, 'typ': 0.3333333333333333, 'S': -0.3333333333333333, 'mode_size': 3, 'peers': 2, 'peer_obs': 3}] |
| 20 | no peer observations -> unavailable | pass | {'units': 1, 'unavailable': 1} |
| 21 | by_menu averages displays within menu, then menus equally | pass |  |
| 22 | pooled S averages model x menu, then models equally within menus where both appear | pass |  |
| 23 | Exp116 retrospective table reproduced (43 displays, 18 menus; Off A 14.4, High A 22.9, U 36.1, V 9.7, change 8.6; matrix 47.2/22.7/11.1/32.4) | pass | (43, 18, [14.4, 22.9, 36.1, 9.7, 8.6], {'aG': 47.2, 'aD': 22.7, 'bG': 11.1, 'bD': 32.4}) |
| 24 | Exp116 typical-choice sample reproduced with the all-ties rule (GLM 113: 33 vs 27; DeepSeek 121: 27 vs 27) | pass | {'G': [113, 33, 27], 'D': [121, 27, 27]} |
| 25 | private reasoning folder is gitignored | pass |  |
| 26 | stage 2 = 2N + 2E rows, unique IDs | pass | N=1600, E=214, rows=3628 |
| 27 | stage 2 rows rebuild identically from the Stage 1 keys | pass |  |
| 28 | every valid GLM / DeepSeek key has an adjacent Off/High T1 pair; S1 High on, and only on, primary displays, next to its pair | pass | 0 |
| 29 | T1 and S1 user prompts are byte-identical across GLM and DeepSeek on each primary display | pass |  |
| 30 | arm order counterbalanced within each forecaster (High first in half of the pairs, +/-1) | pass | {'D-off': 400, 'G-high': 400, 'G-off': 400, 'D-high': 400} |
| 31 | blocks of at least 96 rows (last block may be shorter), groups never split | pass | {1: 98, 2: 97, 3: 98, 4: 96, 5: 96, 6: 97, 7: 96, 8: 97, 9: 97, 10: 97, 11: 96, 12: 97, 13: 97, 14: 98, 15: 97, 16: 97, 17: 97, 18: 96, 19: 97, 20: 97, 21: 96,  |
| 32 | stage 2 bodies: temperature 0, max_tokens 32,768, effort none (Off) / high (High), no seed | pass |  |
| 33 | smoke: every frozen row has one completed record, none extra | pass | 27/27 |
| 34 | smoke: no unresolved transport failures | pass | 0 |
| 35 | smoke: returned model and provider match the pinned routes | pass |  |
| 36 | smoke: requested settings recorded: temperature 0, max_tokens as frozen, effort as frozen, no seed | pass |  |
| 37 | smoke: every High reply reports reasoning; no Off reply reports reasoning tokens or text | pass | High 12/12; Off with reasoning 0 |
| 38 | smoke: public raw records hold no reasoning text | pass |  |
| 39 | stage1: every frozen row has one completed record, none extra | pass | 4800/4800 |
| 40 | stage1: no unresolved transport failures | pass | 0 |
| 41 | stage1: returned model and provider match the pinned routes | pass |  |
| 42 | stage1: requested settings recorded: temperature 0, max_tokens as frozen, effort as frozen, no seed | pass |  |
| 43 | stage1: every High reply reports reasoning; no Off reply reports reasoning tokens or text | pass | High 0/0; Off with reasoning 0 |
| 44 | stage1: public raw records hold no reasoning text | pass |  |
| 45 | stage2: every frozen row has one completed record, none extra | pass | 3628/3628 |
| 46 | stage2: no unresolved transport failures | pass | 0 |
| 47 | stage2: returned model and provider match the pinned routes | pass |  |
| 48 | stage2: requested settings recorded: temperature 0, max_tokens as frozen, effort as frozen, no seed | pass |  |
| 49 | stage2: every High reply reports reasoning; no Off reply reports reasoning tokens or text | pass | High 2028/2028; Off with reasoning 0 |
| 50 | stage2: public raw records hold no reasoning text | pass |  |
| 51 | total billed within the $20 cap (provisional holds included) | pass | $3.4579 + provisional $0.1456 |
| 52 | private reasoning file present | pass |  |
