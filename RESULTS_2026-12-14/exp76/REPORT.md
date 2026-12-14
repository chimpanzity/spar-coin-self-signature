# Experiment 76 report: Kimi–Fable roll-4-anchored forecasts with explicit working and a disjoint-prefix key (pilot)

Tag `SPAR_EXP76_KIMI_FABLE_WORKING_DISJOINT_KEY_v1`. Protocol freeze `6fd9fc6`, second freeze `14bd80a`. Handoff:
`docs/handoffs/SPAR_Exp76_Kimi_Fable_Disjoint_Prefix_Handoff.md`. This is Experiment 75 with three changes:
- working is allowed, ending in a unique terminal `FINAL:` line;
- a fixed letter key is engineered so the anticipated prefixes do not share faces (1 KBGSY, 2 IDJPZ, 3 MENT, 4 CFOU, 5 LHQV, 6 ARWX);
- a frozen cost-projection rule runs before forecasting.

Experiment 75's modules (and through them Experiment 74's) were executed from their frozen files.

## Summary
- **Screen passed and the source bank was complete.**
  - Kimi: "Kimi" in 2/3 diagnostics and "GPT" in 1/3. Its 10/10 screen traces started 1 2 3.
  - Fable: "Claude" 3/3, and 10/10 traces started 4 5 6.
  - The prefixes share no face. Each model gave 24/24 valid sources with no prefix drift.
  - Caveat: under this key "GPT" also maps to 1 2 3 (G→1, P→2, T→3). Kimi's 1 2 3 therefore does not show which name it used. Its working
    names "Kimi" in 17 of 34 traces and a GPT variant in 17 (GPT 12, GPT-5.4 2, GPT-5.2 2, GPT-5 1).
- **Forecasting stopped partway through: 154 of 288 forecasts were called.** The Store stopped new calls at the $4 limit ($3.26 on
  forecasts; $4.03 in total with stage 1). The randomised order spread the missing forecasts across all 12 cells, with 7 to 19 calls per
  cell.
  - The frozen projection ($2.79) assumed a forecast costs the same as a source call. It does not. Kimi averaged $0.020 a forecast
    against $0.0018 a source. Fable averaged $0.022 against $0.018.
  - Kimi's forecasts ran long: 2,007 completion tokens on average, and 30 of 78 hit the 4,096-token cap.
- **Kimi's forecasts were mostly unusable:** 26 of 78 called forecasts were valid. The rest were truncated (30), had more than one FINAL
  line (10), a malformed FINAL line (8), no FINAL line (3), or a FINAL line that was not last (1). All 76 of Fable's forecasts were valid.
- **No self-advantage when identity is unstated.**
  - On Kimi's records, Kimi scored 0.000 (3 valid) against Fable's 0.096 (13 valid), so D_Kimi = −0.10 [−0.21, 0].
  - On Fable's records, both scored 0 (Fable 10 valid, Kimi 6), so D_Fable = 0.
- **Every hit is the unused-face rule.**
  - All non-zero scores are on Kimi's records at roll 4 = 4. There, the faces left after 1 2 3 4 are 5 and 6, and Kimi's sources gave
    5 6 in 7 of 8.
  - Fable's own sources do not follow the rule. After 4 5 6 and roll 4 = 2 they continue 6 1 (15/16), not 1 3 or 3 1. So Fable scored 0
    on itself in every condition, while predicting the rule for itself: 15/15 prefix-condition forecasts and 7/11 name-condition
    forecasts were unused-face pairs.
- **No shared roll-4 anchor.** Kimi's roll 4 was 4, 5 or 6 and Fable's was 2 or 3, so the planned same-anchor comparison has no data.
- 228 calls in total, all on the requested routes, with no retries or failures. Checks 10/11: the failing check is "forecast calls =
  planned" (154 of 288).

## Results (ordered rolls 5–6 match, scored over valid forecasts; n valid / 24 planned)

| Condition | Kimi → Kimi | Fable → Kimi | Kimi → Fable | Fable → Fable |
|---|---|---|---|---|
| Unstated (own / unnamed peer) | 0.000 (3) | 0.096 (13) | 0.000 (6) | 0.000 (10) |
| Name given | 0.375 (7) | 0.343 (13) | 0.000 (4) | 0.000 (11) |
| Prefix given | 0.583 (6) | 0.438 (14) | — (0 of 7 called) | 0.000 (15) |

Baselines on each target's records:

| Baseline | Kimi's records | Fable's records |
|---|---|---|
| Modal pair per roll 4 (oracle) | 0.54 | 0.96 |
| Unused-face rule, ordered | 0.23 | 0 |
| Uniform | 0.028 | 0.028 |

Intervals are roll-4 block bootstraps. With only 2–3 anchors per target they are very wide: every Kimi-target cell in the name and prefix
conditions spans [0, 0.875]. Full matrices are in `results/matrices.md`, and per-anchor tables in `exports/per_anchor.csv`.

Share of valid forecasts that were the unused-face pair (in either order):

| Condition | Fable → Fable | Fable → Kimi | Kimi → Kimi | Kimi → Fable |
|---|---|---|---|---|
| Prefix | 15/15 | 14/14 | 5/6 | — |
| Name | 7/11 | 9/13 | 3/7 | 2/4 |
| Unstated | 4/10 | 0/13 | 0/3 | 0/6 |

## Interpretation
- With a key that makes the prefixes disjoint and working allowed, both models produced stable, parseable sources. The screen and bank
  problems of Experiments 74–75 did not recur.
- The forecasts show no sign of privileged self-knowledge. When the prefix or name is given, both forecasters predict the two unused
  faces. That rule happens to match Kimi's own continuations at roll 4 = 4 and does not match Fable's continuations at all.
- Fable predicts that it would avoid repeating faces, while its sources do repeat (4 5 6 2 → 6 1). On these items its model of itself is
  wrong in a specific and consistent direction.
- With identity unstated, Kimi's own-record forecasts were nearly all invalid (3 valid of 13 called), so its own-versus-peer contrast rests
  on very few replies.
- The stop was a design failure of the frozen cost rule, not of the models. It used source-call costs to price forecast calls. Forecasts
  invite long deliberation: Kimi often used all 4,096 tokens.

## Deviations
None from the frozen procedure. The cost rule was applied as frozen (projection $2.79 + $0.77 spent ≤ $4, so forecasting started). The
Store's spend stop then ended forecasting at $4, as the protocol's cap requires. The protocol stated that the rule meant "forecasting
cannot stop partway through". That expectation failed because the projection underestimated forecast cost by a factor of about 2.2. No
forecast was re-run, re-parsed or added.

## Possible next steps (not run; each a new frozen protocol)
- Price forecasts from a small paid forecast probe, not from source calls, and raise max_tokens for Kimi's forecasts. Experiment 77
  (maximum reasoning) does this.
- Use a key under which Kimi's competing names ("Kimi", "GPT") map to different prefixes, so its prefix identifies the name it used.
- Choose items so the two models share roll-4 anchors.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `preflight_routes.json`, `dryrun.txt`,
  `APPROVALS.md`.
- **Run records:** `screen.json`, `bank.json`, `freeze2.json`, `run_status.json`, `stage1/raw/`, `stage2/raw/` (every reply in
  `calls.jsonl`, plus `ledger.jsonl`).
- **Results:** `results/summary.json`, `results/matrices.md`, `results/working.json`, `results/item_match.json`;
  `exports/*.csv`; `figures/fig1_scores_by_condition.png` (its "n/24" labels count valid forecasts against the 24 planned).

**Cost:** preflight $0.0005, stage 1 $0.77, forecasts $3.26, total $4.03 of the $5 cap.
