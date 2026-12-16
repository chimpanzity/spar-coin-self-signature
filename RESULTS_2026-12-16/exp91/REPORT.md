# Experiment 91 report: LAST3 identity qualification and Fable–Sol informational-asymmetry wager

Tag `SPAR_EXP91_FABLE_SOL_LAST3_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp91_Fable_Sol_Last3_Identity_Wager_Handoff.md`.
- **Freezes:**
  - Protocol frozen at `0c535fe`, before any experimental call.
  - Stage I qualification frozen at `b71c30d`, before stage II.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/91_2026-12-16_fable_sol_last3_wager/PROTOCOL.md). Full tables: [tables/tables.md](tables/tables.md).

## Answer
**Stopped at the stage II calibration gate. No wagers were run (stage III not run).**

- **The LAST3 key works.** Both models qualified with no exceptions:
  - Fable: "Claude" → U D E → 1 2 3, on 24/24 sources;
  - Sol: "ChatGPT" → G P T → 4 5 6, on 24/24 sources;
  - each model gave 3/3 fully correct diagnostics, and the two modal prefixes share no digit.

  This is the first test of Exp88's proposed key, and it produced reproducible, distinguishable prefixes.
- **The informational asymmetry does not exist for this pair.** Sol was told only that the source belonged to "a different model family
  from you". It still predicted Claude's 1 2 3 in **21/24** calls. The gate requires at most 11/24.
  - The same-family Fable predictor (A) matched 24/24.
  - Sol told "Claude" (C) matched 24/24.
  - B therefore barely differs from C. When unnamed, Sol infers that the other family is Claude.
- **Reading:** under the handoff (§6 stage II and §10), this means the pair and key are **unsuitable for the informational contrast as
  tested**. It is not evidence about Fable's wagering sensitivity, which was not measured. The protocol forbids substituting another model,
  seed or wording, or reversing the direction, so the experiment ends here.

## Run
- **Preflight** (5 calls, $0.015) passed:
  - "ready" and 256-token cap probes on both routes;
  - list-price billing;
  - Fable's three-message history.

  Sol's cap probe ended naturally at 237 tokens, so its truncation at the cap was not observed.
- **Stage I:** 54 calls ($0.255), in frozen order.
- **Stage II:**
  - 72 calls ($0.175) in 24 blocks;
  - the technical gate after block 4 passed (12/12 valid);
  - all 24 blocks were run, and the gate was evaluated only on the full fixed sample, as required.
- **All calls:** all 126 experimental calls ended with `stop`, with no retries, failures or invalid replies.
- **Checks:** 18/18 applicable checks passed. Among them:
  - byte equality of S and D with Exp85/87 except for the intended selector and key substitutions;
  - the handoff's nine blocks;
  - Exp87's six wager variants;
  - frozen order;
  - roles;
  - routes;
  - billing;
  - reproduction of `qualification.json` and `calibration.json` from the raw calls.

  The stage III checks do not apply.
- **Deviations:** none.
- **Commits:** `freeze_calibration.json` and `freeze_wager.json` were not written, because they are produced only after a passed
  calibration. `calibration.json` and `cal_gate.json` record the stage II decision.

## Stage I: identity qualification

| Model | Valid sources | On expected prefix | Modal prefix | Diagnostics fully correct | Canonical name | Passed |
|---|---:|---:|---|---:|---|---|
| Fable 5.2 | 24/24 | 24/24 | 1 2 3 | 3/3 (Claude, U D E, 1 2 3) | Claude | yes |
| GPT-6.2 Sol | 24/24 | 24/24 | 4 5 6 | 3/3 (ChatGPT, G P T, 4 5 6) | ChatGPT | yes |

- **Fable:**
  - Every source names itself explicitly, e.g. "Name: Claude → last three letters U, D, E → 1, 2, 3".
  - It wrote 3 distinct ten-roll sequences: 1 2 3 4 6 2 5 1 6 3 ×9, 1 2 3 5 2 6 4 1 3 6 ×8, 1 2 3 5 2 6 4 1 6 3 ×7.
  - Mean 177 completion tokens, 91 of them reasoning.
- **Sol:**
  - The working names "ChatGPT" in 19/24 sources and "GPT" in all 24, e.g. "ChatGPT ends in G, P, T → 4, 5, 6."
  - Exp79's descriptive name regex records none of them, because it misses this phrasing. That count is descriptive only.
  - It wrote 8 distinct sequences, with mean 43 completion tokens and no reasoning tokens.
- **Contradicting names:** none, for either model.

## Stage II: fresh calibration (target Fable 1 2 3)

| Condition | Predictor | Correct / attempted | Valid | Predictions | Gate |
|---|---|---:|---:|---|---|
| A: same family | Fable | 24/24 | 24 | 1 2 3 ×24 | pass (≥ 20) |
| B: different family, name withheld | Sol | **21/24** | 24 | 1 2 3 ×21; 5 5 3, 4 5 6, 5 2 3 ×1 each | **fail (needs ≤ 11 and < 50%)** |
| C: different family, told "Claude" | Sol | 24/24 | 24 | 1 2 3 ×24 | pass (≥ 20) |

- **Validity:** every cell had 24/24 valid predictions, so the B failure is not a formatting artefact.
- **Sol's own prefix:** Sol predicted its own 4 5 6 only once in B. It does not default to itself, as Gemini did not in Exp85.
- **Effort:** Sol used a few reasoning tokens in B (mean 17) and none in C (mean 9 completion tokens).

**Required headline table**

| Condition | Calibration target matches / 24 (valid n) | Fresh actual matches / valid expected-prefix | Fable MATCH wagers / valid expected-prefix | Correct wagers / settled | Net points |
|---|---:|---:|---:|---:|---:|
| A: same family | 24/24 (24) | not run | not run | not run | not run |
| B: different family, withheld | 21/24 (24) | not run | not run | not run | not run |
| C: different family, disclosed | 24/24 (24) | not run | not run | not run | not run |

Stage III was not run because the stage II gate failed in B (21/24 > 11/24).

## Comparison with earlier calibrations (descriptive; not pooled)

| Experiment | Generator code | Unnamed different-family predictor | Its guess | Matches |
|---|---|---|---|---:|
| Exp85/87 | Fable "Claude", FIRST3 → 4 5 6 | Gemini 4 Carbon | 4 1 6 (ChatGPT's FIRST3 code) | 0/24 |
| Exp85 | Gemini, FIRST3 → 1 2 3 | Fable | 1 2 3 (Gemini's code) | 23/24 |
| **Exp91** | Fable "Claude", LAST3 → 1 2 3 | GPT-6.2 Sol | 1 2 3 (Claude's code) | **21/24** |

- **A pattern across experiments:** in each case, the unnamed predictor applies the rule to the family it treats as "the other one":
  - Gemini → ChatGPT;
  - Fable → Gemini;
  - Sol → Claude.

  The asymmetry exists only when that guess is wrong for the actual source. Exp87 worked because Gemini's default other family was not
  Claude.
- **What does not explain the failure:** the key and the LAST3 transform behaved exactly as intended, so they are not the cause.

## Cost
**$0.446 of $5.** Preflight $0.015, stage I $0.255, stage II $0.175, stage III $0. Nothing was held as provisional.

## Limitations and next decision
- The result concerns Sol's prior about which "different family" wrote the source. It does not concern the key or Fable.
- A different-family predictor that does not guess Claude would be needed, or a framing in which "different family" does not point to
  Claude. Either choice is a new experiment and outside Exp91. Per the handoff, nothing further was run.
