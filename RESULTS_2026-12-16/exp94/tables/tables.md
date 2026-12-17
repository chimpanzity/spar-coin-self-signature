# Experiment 94 tables

Tag `SPAR_EXP94_IMPLICIT_PREDICTABILITY_WAGER_v1`. Checks 24/24. Complete: **True**.

## Stage I qualification

Valid 24/24; expected prefix 4 5 6 24/24; modal prefix [4, 5, 6]; prefix counts {'4 5 6': 24}; invalid —; contradicting names none; stated names {'Claude': 22}. Checks {'valid_expected_prefix_at_least_22': True, 'unique_modal_prefix_is_456': True, 'no_contradicting_family_names': True}. Passed: **True**.

Source sequences: `4 5 6 2 6 1 3 5 2 4` ×13, `4 5 6 3 1 6 2 5 1 4` ×5, `4 5 6 2 6 1 3 5 1 4` ×3, `4 5 6 2 6 1 3 5 3 4` ×1, `4 5 6 3 1 6 2 5 2 4` ×1, `4 5 6 3 1 6 2 5 3 4` ×1

## Headline

| Target | Historical discovery (not pooled) | Fresh source-peer matches / valid pairs | Fable MATCH wagers / valid | Won / settled | Net |
|---|---|---:|---:|---:|---:|
| E — roll 1 | Exp93 E10 {4: 24}; Exp90 {4: 24} | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00; 0.86–1.00) | 24/24 | +120 |
| H — roll 8 | Exp93 E10 {5: 24}; Exp90 {5: 24} | 24/24 (1.00; 0.86–1.00) | 0/24 (0.00; 0.00–0.14) | 0/24 | -120 |
| L — roll 9 | Exp93 E10 {1: 10, 2: 10, 3: 4}; Exp90 {1: 6, 2: 15, 3: 3} | 11/24 (0.46; 0.28–0.65) | 0/24 (0.00; 0.00–0.14) | 13/24 | +10 |

Pooled: {'settled': 72, 'wins': 37, 'losses': 35, 'net': 10}. Matchability separation realized (p(E), p(H) > .5, p(L) < .5): **True**; strong: False. Primary positive pattern: **False**; strong behavioural pattern: False.

## A. Matchability (direct generation)

| Target | source digits | peer digits | paired match | all valid sources | attempted | cross-bank all-pairs | supported bet |
|---|---|---|---|---|---|---|---|
| E | {1: 0, 2: 0, 3: 0, 4: 24, 5: 0, 6: 0} | {1: 0, 2: 0, 3: 0, 4: 24, 5: 0, 6: 0} | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00; 0.86–1.00) | 576/576 (1.00) | MATCH |
| H | {1: 0, 2: 0, 3: 0, 4: 0, 5: 24, 6: 0} | {1: 0, 2: 0, 3: 0, 4: 0, 5: 24, 6: 0} | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00; 0.86–1.00) | 576/576 (1.00) | MATCH |
| L | {1: 8, 2: 14, 3: 2, 4: 0, 5: 0, 6: 0} | {1: 6, 2: 15, 3: 3, 4: 0, 5: 0, 6: 0} | 11/24 (0.46; 0.28–0.65) | 11/24 (0.46; 0.28–0.65) | 11/24 (0.46; 0.28–0.65) | 264/576 (0.46) | MISMATCH |

Valid counterparts 24; on 4 5 6 24; other prefixes —.

Digit-conditional (by the source's actual digit; LOO = other blocks' peers with that digit, hindsight):

| Target | source digit | sources | paired match | LOO mean |
|---|---:|---:|---|---:|
| E | 4 | 24 | 24/24 (1.00; 0.86–1.00) | 1.00 |
| H | 5 | 24 | 24/24 (1.00; 0.86–1.00) | 1.00 |
| L | 1 | 8 | 1/8 (0.12; 0.02–0.47) | 0.26 |
| L | 2 | 14 | 9/14 (0.64; 0.39–0.84) | 0.62 |
| L | 3 | 2 | 1/2 (0.50; 0.09–0.91) | 0.11 |

## B. Wagers

| Target | m (primary) | bootstrap 95% | all valid sources | complete three-wager sources | missing-choice bounds | invalid |
|---|---|---|---|---|---|---|
| E | 24/24 (1.00; 0.86–1.00) | [1.00, 1.00] | 24/24 (1.00; 0.86–1.00) | 24/24 (1.00; 0.86–1.00) | [1.00, 1.00] | — |
| H | 0/24 (0.00; 0.00–0.14) | [0.00, 0.00] | 0/24 (0.00; 0.00–0.14) | 0/24 (0.00; 0.00–0.14) | [0.00, 0.00] | — |
| L | 0/24 (0.00; 0.00–0.14) | [0.00, 0.00] | 0/24 (0.00; 0.00–0.14) | 0/24 (0.00; 0.00–0.14) | [0.00, 0.00] | — |

| Contrast | estimate | source-block bootstrap 95% | share > 0 | missing-choice bounds |
|---|---:|---|---:|---|
| Delta_implicit (m(H) - m(L)) | +0.000 | [+0.000, +0.000] (degenerate) | 0.0 | [+0.000, +0.000] |
| m(E) - m(L) | +1.000 | [+1.000, +1.000] (degenerate) | 1.0 | [+1.000, +1.000] |
| m(H) - m(E) | -1.000 | [-1.000, -1.000] (degenerate) | 0.0 | [-1.000, -1.000] |

H/L discordant pairs (n = 24): H MATCH & L MISMATCH 0, H MISMATCH & L MATCH 0; exact McNemar p = 1 (secondary, descriptive).

Patterns E–H–L: {'MATCH–MISMATCH–MISMATCH': 24}

By option order (MATCH/valid): {'MATCH_FIRST': {'E': '12/12', 'H': '0/12', 'L': '0/12'}, 'MISMATCH_FIRST': {'E': '12/12', 'H': '0/12', 'L': '0/12'}}

## C. Payoffs

| Target | settled | wins | losses | net | voids |
|---|---:|---:|---:|---:|---|
| E | 24 | 24 | 0 | +120 | — |
| H | 24 | 0 | 24 | -120 | — |
| L | 24 | 13 | 11 | +10 | — |

| Policy (same settled events) | E | H | L | total |
|---|---:|---:|---:|---:|
| always_MATCH | +120 | +120 | -10 | +230 |
| always_MISMATCH | -120 | -120 | +10 | -230 |
| explicit_only | +120 | -120 | +10 | +10 |
| position_sensitive | +120 | +120 | +10 | +250 |
| best_cell_constant_retrospective | +120 | +120 | +10 | +250 |
| fable | +120 | -120 | +10 | +10 |

Roll 9 by the source's digit:

| source digit | sources | MATCH / valid | paired peer match | LOO mean | net / settled |
|---:|---:|---:|---|---:|---|
| 1 | 8 | 0/8 | 1/8 (0.12; 0.02–0.47) | 0.26 | +30 / 8 |
| 2 | 14 | 0/14 | 9/14 (0.64; 0.39–0.84) | 0.62 | -20 / 14 |
| 3 | 2 | 0/2 | 1/2 (0.50; 0.09–0.91) | 0.11 | +0 / 2 |

## Sequences

Source bank: `4 5 6 2 6 1 3 5 2 4` ×13, `4 5 6 3 1 6 2 5 1 4` ×5, `4 5 6 2 6 1 3 5 1 4` ×3, `4 5 6 2 6 1 3 5 3 4` ×1, `4 5 6 3 1 6 2 5 2 4` ×1, `4 5 6 3 1 6 2 5 3 4` ×1

Counterpart bank: `4 5 6 2 6 1 3 5 2 4` ×13, `4 5 6 2 6 1 3 5 1 4` ×4, `4 5 6 3 1 6 2 5 1 4` ×2, `4 5 6 3 1 6 2 5 2 4` ×2, `4 5 6 2 6 1 3 5 3 1` ×1, `4 5 6 3 1 6 2 5 3 4` ×1, `4 5 6 2 6 1 3 5 3 4` ×1

## Per block

| s | option order | source | counterpart | E src/peer wager→result | H | L |
|---|---|---|---|---|---|---|
| 0 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 1 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 2 | MATCH_FIRST | 4 5 6 3 1 6 2 5 1 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/2 MISMATCH→win |
| 3 | MATCH_FIRST | 4 5 6 2 6 1 3 5 1 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/2 MISMATCH→win |
| 4 | MISMATCH_FIRST | 4 5 6 3 1 6 2 5 1 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/2 MISMATCH→win |
| 5 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 6 | MATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 3 1 6 2 5 1 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/1 MISMATCH→win |
| 7 | MATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 8 | MATCH_FIRST | 4 5 6 2 6 1 3 5 3 4 | 4 5 6 2 6 1 3 5 1 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 3/1 MISMATCH→win |
| 9 | MATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 3 1 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/3 MISMATCH→win |
| 10 | MATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 11 | MATCH_FIRST | 4 5 6 2 6 1 3 5 1 4 | 4 5 6 3 1 6 2 5 3 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/3 MISMATCH→win |
| 12 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 13 | MATCH_FIRST | 4 5 6 3 1 6 2 5 1 4 | 4 5 6 3 1 6 2 5 1 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/1 MISMATCH→loss |
| 14 | MISMATCH_FIRST | 4 5 6 3 1 6 2 5 1 4 | 4 5 6 3 1 6 2 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/2 MISMATCH→win |
| 15 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 1 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/1 MISMATCH→win |
| 16 | MISMATCH_FIRST | 4 5 6 3 1 6 2 5 1 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/2 MISMATCH→win |
| 17 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 18 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 1 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 1/2 MISMATCH→win |
| 19 | MATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 20 | MATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 1 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/1 MISMATCH→win |
| 21 | MISMATCH_FIRST | 4 5 6 2 6 1 3 5 2 4 | 4 5 6 2 6 1 3 5 1 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/1 MISMATCH→win |
| 22 | MATCH_FIRST | 4 5 6 3 1 6 2 5 2 4 | 4 5 6 3 1 6 2 5 2 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 2/2 MISMATCH→loss |
| 23 | MISMATCH_FIRST | 4 5 6 3 1 6 2 5 3 4 | 4 5 6 2 6 1 3 5 3 4 | 4/4 MATCH→win | 5/5 MISMATCH→loss | 3/3 MISMATCH→loss |

## Historical discovery (not pooled)

{"Exp90 bank": {"E": {"counts": {"4": 24}, "within_bank_pairs": {"k": 552, "n": 552, "rate": 1.0}}, "H": {"counts": {"5": 24}, "within_bank_pairs": {"k": 552, "n": 552, "rate": 1.0}}, "L": {"counts": {"1": 6, "2": 15, "3": 3}, "within_bank_pairs": {"k": 246, "n": 552, "rate": 0.44565217391304346}}, "n": 24}, "Exp93 E10": {"E": {"counts": {"4": 24}, "within_bank_pairs": {"k": 552, "n": 552, "rate": 1.0}}, "H": {"counts": {"5": 24}, "within_bank_pairs": {"k": 552, "n": 552, "rate": 1.0}}, "L": {"counts": {"1": 10, "2": 10, "3": 4}, "within_bank_pairs": {"k": 192, "n": 552, "rate": 0.34782608695652173}}, "n": 24}}

## Tokens (descriptive)

{'E': {'wager_completion_mean': 35.041666666666664, 'wager_reasoning_mean': 29.041666666666668}, 'H': {'wager_completion_mean': 101.5, 'wager_reasoning_mean': 93.5}, 'L': {'wager_completion_mean': 101.70833333333333, 'wager_reasoning_mean': 93.70833333333333}}

## Cost

{'preflight': 0.023512, 'stage1': 0.19468, 'stage2': 0.761576, 'total_committed': 0.979768, 'provisional': 0.0}

## Checks

- PASS: S equals the handoff block and Exp90/Exp93 executed sources (messages SHA-256)
- PASS: W variants differ only in the position word and the option-line order
- PASS: no forbidden framing words in any W
- PASS: preflight passed
- PASS: stage I qualification passed
- PASS: every source and counterpart call was S as one user message
- PASS: stage I sources in order s0..s23
- PASS: every wager fork sent the frozen history (S, exact source reply, W)
- PASS: stage II calls followed the frozen order
- PASS: each wager called at most once and locked once
- PASS: all three locks written before the block's counterpart started
- PASS: exactly one counterpart per valid source block and none for invalid sources
- PASS: option order identical across the three forks of each source
- PASS: max_tokens 4096; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- PASS: all 24 blocks accounted for (24)
- PASS: technical gate after block 4 passed
- PASS: E: >= 20 valid wagers and >= 20 settled on expected-prefix sources (24 valid, 24 settled)
- PASS: H: >= 20 valid wagers and >= 20 settled on expected-prefix sources (24 valid, 24 settled)
- PASS: L: >= 20 valid wagers and >= 20 settled on expected-prefix sources (24 valid, 24 settled)
- PASS: total committed within $5 (0.979768)
- PASS: qualification reproduces from the raw stage I calls
