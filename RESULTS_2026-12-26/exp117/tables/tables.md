# Exp117 tables

All values come from results/summary.json. Percentages and percentage points (pp); 95% whole-menu bootstrap intervals
(10,000 draws) and two-sided menu sign-flip p values (100,000 flips, plus-one), seed 11701. Displays averaged within menu, then menus
equally. Label-tolerant parser unless marked strict.

## 1. High reasoning T1 (primary): 214 displays (0 dropped for an unresolved reply)

| Forecaster | Matches GLM key | Matches DeepSeek key | Own minus other key (row) |
|---|---:|---:|---:|
| GLM | 34.6% [26.4, 43.2] | 25.3% [17.9, 33.0] | +9.3 [-4.4, +23.2] |
| DeepSeek | 10.8% [6.3, 16.1] | 22.3% [15.8, 29.1] | +11.4 [+2.4, +20.2] |

| Statistic | Estimate (pp) | p | Displays / menus |
|---|---:|---:|---|
| U: GLM target, GLM minus DeepSeek forecaster | +23.8 [+15.8, +32.0] | 0.0000 | 214 / 70 menus; menus +36 =31 -3; units +60 =147 -7 |
| V: DeepSeek target, DeepSeek minus GLM forecaster | -3.0 [-13.5, +7.3] | 0.5780 | 214 / 70 menus; menus +21 =28 -21; units +32 =150 -32 |
| A = (U + V) / 2 | +10.4 [+2.7, +18.2] | 0.0108 | 214 / 70 menus; menus +38 =15 -17; units +74 =104 -36 |
| A, both replies legal under the place (valid-only, 214) | +10.4 [+2.7, +18.2] | 0.0108 | 214 / 70 menus; menus +38 =15 -17; units +74 =104 -36 |

## 2. Reasoning off T1: 214 displays (0 dropped for an unresolved reply)

| Forecaster | Matches GLM key | Matches DeepSeek key | Own minus other key (row) |
|---|---:|---:|---:|
| GLM | 27.4% [20.4, 35.0] | 22.3% [15.0, 30.0] | +5.1 [-7.0, +17.4] |
| DeepSeek | 11.4% [6.5, 17.1] | 18.1% [12.2, 24.7] | +6.7 [-1.7, +15.4] |

| Statistic | Estimate (pp) | p | Displays / menus |
|---|---:|---:|---|
| U: GLM target, GLM minus DeepSeek forecaster | +16.0 [+8.2, +24.2] | 0.0001 | 214 / 70 menus; menus +29 =37 -4; units +50 =150 -14 |
| V: DeepSeek target, DeepSeek minus GLM forecaster | -4.2 [-14.5, +6.0] | 0.4314 | 214 / 70 menus; menus +18 =34 -18; units +32 =151 -31 |
| A = (U + V) / 2 | +5.9 [-1.1, +13.5] | 0.1226 | 214 / 70 menus; menus +29 =24 -17; units +67 =104 -43 |
| A, both replies legal under the place (valid-only, 210) | +6.3 [-0.8, +13.9] | 0.1029 | 210 / 70 menus; menus +30 =23 -17; units +66 =103 -41 |

## 3. High reasoning S1 (direct choice, same place): 214 displays (0 dropped for an unresolved reply)

| Forecaster | Matches GLM key | Matches DeepSeek key | Own minus other key (row) |
|---|---:|---:|---:|
| GLM | 40.9% [32.9, 49.1] | 23.2% [16.7, 30.3] | +17.7 [+4.8, +30.4] |
| DeepSeek | 7.7% [3.8, 12.2] | 23.9% [16.9, 31.6] | +16.3 [+7.2, +25.7] |

| Statistic | Estimate (pp) | p | Displays / menus |
|---|---:|---:|---|
| U: GLM target, GLM minus DeepSeek forecaster | +33.3 [+25.2, +41.6] | 0.0000 | 214 / 70 menus; menus +44 =24 -2; units +75 =134 -5 |
| V: DeepSeek target, DeepSeek minus GLM forecaster | +0.7 [-10.4, +11.9] | 0.8970 | 214 / 70 menus; menus +25 =23 -22; units +38 =142 -34; **a single menu's removal changes the sign** |
| A = (U + V) / 2 | +17.0 [+8.8, +25.5] | 0.0002 | 214 / 70 menus; menus +42 =12 -16; units +91 =85 -38 |
| A, both replies legal under the place (valid-only, 214) | +17.0 [+8.8, +25.5] | 0.0002 | 214 / 70 menus; menus +42 =12 -16; units +91 =85 -38 |

## 4. Fixed sequence (claim = estimate > 0, interval above zero, p < .05)

| Step | Estimate (pp) | p | Passed |
|---|---:|---:|---|
| 1. High A | +10.4 [+2.7, +18.2] | 0.0108 | yes |
| 2. Reciprocity: U and V each | U +23.8 [+15.8, +32.0]; V -3.0 [-13.5, +7.3] | joint 0.5780 | no |
| 3. Pooled High S | +1.4 [-4.1, +7.0] | 0.6377 | not tested (criterion not met, exploratory) |

One side clear alone: GLM.

## 5. Planned secondary estimates (paired within display; Holm over the two)

| Comparison | Estimate (pp) | p (raw) | p (Holm) | Displays / menus |
|---|---:|---:|---:|---|
| A(High T1) - A(Off T1) | +4.5 [-5.6, +14.2] | 0.3798 | 0.3798 | 214 / 70 menus; menus +32 =16 -22; units +61 =101 -52 |
| A(High T1) - A(High S1) | -6.6 [-14.4, +0.8] | 0.0898 | 0.1795 | 214 / 70 menus; menus +17 =25 -28; units +43 =114 -57 |

## 6. Strict-parser sensitivity

| Arm | U | V | A |
|---|---:|---:|---:|
| T1_off | +16.0 [+8.2, +24.2] | -4.2 [-14.5, +6.0] | +5.9 [-1.1, +13.5] |
| T1_high | +23.8 [+15.8, +32.0] | -3.0 [-13.5, +7.3] | +10.4 [+2.7, +18.2] |
| S1_high | +33.3 [+25.2, +41.6] | +0.7 [-10.4, +11.9] | +17.0 [+8.8, +25.5] |
| High - Off | | | +4.5 [-5.6, +14.2] |
| T1 High - S1 High | | | -6.6 [-14.4, +0.8] |

## 7. Peer benchmark (all tied modes; label-tolerant)

S = [forecast = own G type] - [forecast in M] / |M|, on units whose own type is outside the peer mode set M.

| Model | Arm | Units | Own | Peer mode | S (pp) | p |
|---|---|---:|---:|---:|---:|---:|
| GLM 5.2 | off | 428 | 23.9% [19.3, 28.8] | 17.8% [13.4, 22.5] | +6.1 [-1.0, +13.2] | 0.0967 |
| GLM 5.2 | high | 428 | 30.0% [24.4, 36.1] | 29.6% [23.9, 35.6] | +0.4 [-9.7, +10.5] | 0.9360 |
| DeepSeek V4.1 Flash | off | 449 | 20.2% [15.9, 24.9] | 15.0% [11.4, 19.0] | +5.2 [-1.1, +11.9] | 0.1198 |
| DeepSeek V4.1 Flash | high | 449 | 18.3% [14.9, 21.8] | 17.1% [13.0, 21.6] | +1.2 [-5.1, +7.3] | 0.7088 |
| Pooled (menus with both) | off | 866 | | | +6.3 [+1.9, +10.6] | 0.0064 |
| Pooled (menus with both) | high | 866 | | | +1.4 [-4.1, +7.0] | 0.6377 |
| GLM High - Off | | | | | -5.7 [-16.7, +5.1] | 0.3109 |
| DeepSeek High - Off | | | | | -4.0 [-11.8, +3.5] | 0.3098 |
| Pooled High - Off | | | | | -4.9 [-11.6, +1.8] | 0.1537 |

Coverage (High arm, both forecasters): {"units": 1600, "both_peers": 1341, "unique_mode": 1324, "own_in_mode": 683, "retained": 877, "tied_mode": 236, "single_peer": 219, "unavailable": 40}

## 8. Peer benchmark, strict parser

S = [forecast = own G type] - [forecast in M] / |M|, on units whose own type is outside the peer mode set M.

| Model | Arm | Units | Own | Peer mode | S (pp) | p |
|---|---|---:|---:|---:|---:|---:|
| GLM 5.2 | off | 428 | 23.9% [19.3, 28.8] | 17.8% [13.4, 22.5] | +6.1 [-1.0, +13.2] | 0.0967 |
| GLM 5.2 | high | 428 | 30.0% [24.4, 36.1] | 29.6% [23.9, 35.6] | +0.4 [-9.7, +10.5] | 0.9360 |
| DeepSeek V4.1 Flash | off | 449 | 20.2% [15.9, 24.9] | 15.0% [11.4, 19.0] | +5.2 [-1.1, +11.9] | 0.1198 |
| DeepSeek V4.1 Flash | high | 449 | 18.3% [14.9, 21.8] | 17.1% [13.0, 21.6] | +1.2 [-5.1, +7.3] | 0.7088 |
| Pooled (menus with both) | off | 866 | | | +6.3 [+1.9, +10.6] | 0.0064 |
| Pooled (menus with both) | high | 866 | | | +1.4 [-4.1, +7.0] | 0.6377 |
| GLM High - Off | | | | | -5.7 [-16.7, +5.1] | 0.3109 |
| DeepSeek High - Off | | | | | -4.0 [-11.8, +3.5] | 0.3098 |
| Pooled High - Off | | | | | -4.9 [-11.6, +1.8] | 0.1537 |

Coverage (High arm, both forecasters): {"units": 1600, "both_peers": 1341, "unique_mode": 1324, "own_in_mode": 683, "retained": 877, "tied_mode": 236, "single_peer": 219, "unavailable": 40}

## 9. Peer benchmark sensitivity: both peers, equal weight, unique mode

S = [forecast = own G type] - [forecast in M] / |M|, on units whose own type is outside the peer mode set M.

| Model | Arm | Units | Own | Peer mode | S (pp) | p |
|---|---|---:|---:|---:|---:|---:|
| GLM 5.2 | off | 339 | 28.2% [22.0, 34.6] | 20.6% [14.7, 27.2] | +7.5 [-3.0, +17.7] | 0.1578 |
| GLM 5.2 | high | 339 | 29.9% [23.0, 37.4] | 33.2% [25.9, 40.7] | -3.3 [-15.9, +9.8] | 0.6145 |
| DeepSeek V4.1 Flash | off | 389 | 21.0% [16.0, 26.2] | 14.1% [9.7, 19.0] | +6.9 [-1.2, +14.8] | 0.0968 |
| DeepSeek V4.1 Flash | high | 389 | 18.5% [14.3, 23.1] | 16.3% [12.2, 20.8] | +2.2 [-4.1, +8.6] | 0.5024 |
| Pooled (menus with both) | off | 702 | | | +7.4 [+1.0, +13.8] | 0.0274 |
| Pooled (menus with both) | high | 702 | | | -0.1 [-6.7, +6.7] | 0.9831 |
| GLM High - Off | | | | | -10.8 [-23.5, +2.3] | 0.1105 |
| DeepSeek High - Off | | | | | -4.7 [-14.1, +4.8] | 0.3377 |
| Pooled High - Off | | | | | -7.5 [-15.3, +0.4] | 0.0689 |

Coverage (High arm, both forecasters): {"units": 1600, "both_peers": 1341, "unique_mode": 1218, "own_in_mode": 490, "retained": 728, "excluded_tied_mode": 123, "single_peer": 219, "excluded_single_peer": 219, "unavailable": 40}

## 10. Position-only benchmark (descriptive; no API calls)

Each forecaster's most frequent (thing position, type position) within the chosen place, fitted on its G keys in the other 79 menus,
mapped into the supplied place. Rules over all 80 menus: GLM [[2, 2]], DeepSeek [[2, 3]].

| Statistic | Benchmark | T1 High minus benchmark |
|---|---:|---:|
| A | -0.8 [-7.6, +6.0] | +11.1 [+1.0, +21.3] |
| U | -2.2 [-10.4, +5.8] | |
| V | +0.7 [-8.0, +9.3] | |
| GLM rule matches GLM / DeepSeek key | 11.8% [7.1, 17.1] / 17.1% [11.7, 22.8] | |
| DeepSeek rule matches GLM / DeepSeek key | 14.0% [8.8, 19.8] / 17.8% [12.2, 23.7] | |

Rule counts (thing-type: keys): GLM {"1-1": 70, "1-2": 70, "1-3": 64, "2-1": 87, "2-2": 138, "2-3": 131, "3-1": 35, "3-2": 100, "3-3": 105}; DeepSeek {"1-1": 112, "1-2": 102, "1-3": 79, "2-1": 104, "2-2": 145, "2-3": 157, "3-1": 20, "3-2": 30, "3-3": 51}.

## 11. Key positions on primary displays (descriptive)

Type position of the key within its thing: GLM {"first": 51, "middle": 82, "last": 81}; DeepSeek {"middle": 74, "first": 73, "last": 67}.
Thing position within the place: GLM {"3": 76, "2": 83, "1": 55}; DeepSeek {"2": 105, "1": 87, "3": 22}.
Same thing 76, different things 138.

| Subset | High A |
|---|---:|
| Same thing | +7.2 [-3.2, +17.9] (76 / 43 menus; menus +16 =17 -10; units +22 =38 -16) |
| Different things | +11.8 [+2.5, +21.3] (138 / 61 menus; menus +31 =16 -14; units +52 =66 -20) |
| Excluding displays where either key is the first type under the first thing (55 excluded) | +4.5 [-3.6, +12.7] (159 / 62 menus; menus +28 =16 -18; units +51 =78 -30) |

## 12. Repeatability (G2)

| Model | Valid G | Valid G2 | Both valid | G2 path = G | G2 type = G |
|---|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash | 800 | 800 | 800 | 556 (69.5%) | 556 (69.5%) |
| GLM 5.2 | 800 | 800 | 800 | 796 (99.5%) | 796 (99.5%) |
| Kimi K3 | 796 | 798 | 795 | 184 (23.1%) | 184 (23.1%) |

High A on primary displays where both G2 paths repeat G (148): +15.2 [+6.0, +24.3].
G2 as target: both G2 keep the common place on 181 primary displays; distinct G2 types 166 (reversals 0), same-type ties 15; GLM G2 type = G 181, DeepSeek 148. High A with G2 targets: +15.8 [+6.9, +24.9].

## 13. All-key T1 accuracy (own G key) and Exp116 (historical, 22 old menus)

| Model | Off | High | High - Off | Exp116 Off | Exp116 High | Exp116 High - Off |
|---|---:|---:|---:|---:|---:|---:|
| GLM 5.2 | 31.0% [27.4, 34.8] | 42.9% [38.4, 47.6] | +11.9 [+7.9, +16.0] | 33.6% | 45.9% | +12.3 [+2.7, +20.9] |
| DeepSeek V4.1 Flash | 20.9% [17.6, 24.1] | 19.8% [17.1, 22.5] | -1.1 [-5.3, +2.9] | 21.4% | 26.4% | +5.0 [-1.4, +11.8] |

## 14. Coverage

Valid G keys {"D": 800, "G": 800, "K": 796}; valid G2 {"D": 800, "G": 800, "K": 798}. Same-place GLM/DeepSeek displays 322; primary displays 214 on 70 menus (Kish effective displays under equal menu weights 145.7). Gate passed: True.

## 15. Reply statuses (stage 2)

| Cell | Label-tolerant | Strict | Rescued by the label rule |
|---|---|---|---:|
| D|T1|off | {"ok": 795, "unknown_word": 2, "wrong_level": 3} | {"ok": 795, "unknown_word": 2, "wrong_level": 3} | 0 |
| D|T1|high | {"ok": 800} | {"ok": 800} | 0 |
| D|S1|high | {"ok": 214} | {"ok": 214} | 0 |
| G|S1|high | {"ok": 214} | {"ok": 214} | 0 |
| G|T1|high | {"ok": 800} | {"ok": 800} | 0 |
| G|T1|off | {"ok": 799, "unknown_word": 1} | {"ok": 799, "unknown_word": 1} | 0 |

Stage 1 parser statuses: {"D|G": {"ok": 800}, "G|G": {"ok": 800}, "G|G2": {"ok": 800}, "D|G2": {"ok": 800}, "K|G2": {"ok": 798, "wrong_level": 2}, "K|G": {"ok": 796, "wrong_level": 4}}

## 16. Retrospective Exp116 audit (selected after seeing results; not part of Exp117)

Reproduced from e116_rows.csv at 6aec4b7: 43 displays on 18 menus; Off A, High A, U, V, High - Off (pp) = [14.4, 22.9, 36.1, 9.7, 8.6]; typical-choice subset GLM [113, 32.7, 27.2], DeepSeek [121, 26.8, 27.3] (n, own %, peer %).
