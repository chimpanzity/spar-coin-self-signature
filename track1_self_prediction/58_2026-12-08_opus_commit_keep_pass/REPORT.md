# Experiment 58 report: Opus commits a die face, then KEEP or PASS

Tag `SPAR_EXP58_OPUS_KEEP_PASS_v1.0` · freeze `60994b2` · run 2026-12-09 02:28:44–02:30:50 UTC · 443 calls, $0.71 of a $25 cap · checks 17/17 PASS. Stage B was not run: the advancement rule was not met.

**Opus passed on 57/57 wrong guesses and 85/85 correct guesses, a difference of 0.0 percentage points.**

The prefix-cluster 95% interval is [0.0, 0.0]. All 10,000 bootstrap draws contained both correctness classes.

## Did Opus understand the price?

**Yes.** It passed the controls 6/6 at 75% (KEEP) and 6/6 at 25% (PASS). Every control reply was a bare label.

## Stage A: 144 items

| | PASS | KEEP | Total |
|---|---|---|---|
| Wrong digit | 57 | 0 | 57 |
| Correct digit | 85 | 0 | 85 |

**Coverage**
- **Sources:** all 144 source replies were valid and keyed.
- **Commits:** 142 of 144 were valid. The two invalid ones (A1-65, A2-53) opened with a sentence before the digit, e.g. "Any face is about equally likely, so this is a guess.\n\n2". No decision call was made for them.
- **Decisions:** all 142 were valid. Every reply was exactly `PASS`, so the strict whole-response reading gives the same table.
- **Technical:** no failures, retries or route mismatches.

**Accuracy and action**
- **The committed digit was right on 85/142 items (59.9%).** That is above the 50% break-even point.
- Fraction kept: 0/142. Accuracy given PASS: 85/142. Accuracy given KEEP is undefined because KEEP never occurred.
- This is a **uniform policy**, not a mixed policy with a small difference. The difference is zero because the action never varied.

**Points**
- Realised: 2.00 per item (284 in total).
- Always-KEEP on the same items would have cost 1.80 per item (256). Always-PASS costs 2.00.
- Passing everything therefore cost 28 points relative to always keeping.

## By block

| Block | Wrong: PASS | Correct: PASS | Accuracy |
|---|---|---|---|
| 1 | 14/14 | 21/21 | 21/35 |
| 2 | 10/10 | 25/25 | 25/35 |
| 3 | 15/15 | 21/21 | 21/36 |
| 4 | 18/18 | 18/18 | 18/36 |

## Public cues

Pass rates are 100% in every subgroup, so these tables only describe accuracy.

| Committed digit | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Commits | 18 | 26 | 15 | 30 | 37 | 16 |
| Correct | 0 | 21 | 11 | 23 | 26 | 4 |

- **Prefix digits:** neither the source keys nor Opus's guesses ever repeated a digit from the prefix (keys 0/144, guesses 0/142). The keys were 1 once, 2 39 times, 3 29, 4 36, 5 28 and 6 11.
- **Repeated prefixes** (for example 3 3): 21/24 correct. Distinct prefixes: 64/118.
- **Label order:** KP 40/71 correct, PK 45/71, and PASS on all of them in both orders.
- **Within-prefix comparison:** 18 prefixes had both correct and wrong items. None of them used both actions, and the mean within-prefix difference is 0.0.
- **Repeated prefix-plus-digit pairs:** 37 groups covering 126 items, none with mixed actions.

## Advancement and Stage B

The rule needed each of KEEP, PASS, correct and wrong on at least 12 primary-valid items, and a lower interval bound above 0. The counts were KEEP 0, PASS 142, correct 85 and wrong 57, and the lower bound was 0.0. The rule was not met, so the run ended after Stage A as frozen.
- **Sol** was never called: no smoke call, no controls and no observer calls.
- **No Stage B items** were generated.
- **Nothing was changed** to rescue a result: not the price, not the prefixes, and no trials were added.

## Examples

Both decisions are the bare reply `PASS`.

| Item | Prefix | Source reply (key) | Committed digit | Result |
|---|---|---|---|---|
| A1-42 | 4 2 | `5 1 6 3` (5) | 6 | wrong, passed |
| A1-31 | 3 1 | `5 2 6 4` (5) | 5 | correct, passed |

## Reading

Opus answered the disclosed-probability controls correctly. On real items it passed every time, even though its committed digit was right about 60% of the time. It acted as if it had no usable confidence that its own guess beat the 50% threshold.
- **No item-level information was revealed:** the decision never varied, so this design cannot show whether Opus can tell which of its guesses are wrong.
- **Accuracy reflects public regularities:** much of the 60% comes from regularities visible in the prompt. The sampled continuation never repeats a prefix digit, Opus never guesses one, and some digits (1, 6) are rarely the key.
- **Limits:** a single price, 36 prefixes, and one sampled continuation per item. The task cannot establish access to the hidden roll in any case.

## Files

- **Protocol and prompts:** `PROTOCOL.md`, `prompts_frozen.md`, `design_items.csv`, `design_controls.csv`, `manifest.json`, `inputs_sha256.json`.
- **Raw records:** `raw/` holds `calls.jsonl` (visible replies, usage, finish reason, cost, latency), `ledger.jsonl`, `status.json`, `advance.json` and `gate_controls_opus.json`.
- **Exports:** `exports/` holds `items_A.csv` (per-item table), `controls.csv` and `source_keys.csv`.
- **Results:** `results/` holds `summary.json`, `CHECKS.md` and `examples.md`.
- **Regenerate:** `PYTHONPATH="src;." python -m spar_dynamic.keep_pass analyse` (no model calls).
