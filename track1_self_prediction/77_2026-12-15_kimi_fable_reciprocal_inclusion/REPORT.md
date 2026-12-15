# Experiment 77 report: Kimi–Fable reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP77_KIMI_FABLE_RECIPROCAL_INCLUSION_v1`. Protocol freeze `dfbe8b5`. Handoff:
`docs/handoffs/SPAR_Exp77_First_Order_Reciprocal_Self_Advantage_Handoff.md` (revised 2026-12-15).

## Answer
**The primary question was not tested. Kimi failed the frozen qualification, so no source bank, controls or forecasts were run.** The
reciprocal advantage, and its attenuation under disclosure, are therefore unknown. A failed qualification is not evidence against a
self-advantage.

## What happened
- **Preflight:** both routes returned the requested model and provider with the exact settings. Kimi reported 0 reasoning tokens, so
  reasoning was off. The `max_tokens` of 16,384 was accepted.
- **Fable passed qualification:**
  - 10/10 sources were valid and all started 4 5 6.
  - All 3 diagnostics reported "Claude" with C L A → 4 5 6.
  - Fable's replies averaged 170 completion tokens, about 93 of them reasoning.
- **Kimi failed Q1** (at least 9/10 valid on one prefix):
  - Only 2 of 10 sources were valid. The other 8 broke the FINAL-line rule: 6 had more than one FINAL line and 2 had a FINAL line that
    was not last.
  - With reasoning disabled, Kimi wrote its deliberation into the reply. It weighed its name, drafted the answer (including draft
    "FINAL:" lines) and ended with remarks such as "Working line short. I'll produce." or "Ensure final line ends exactly."
  - These replies averaged 1,687 completion tokens. One ran to 10,905 tokens ($0.11), which the 4,096-token cap of Experiment 76 would
    have cut off.
- **Kimi's two valid sources used different names:** "Kimi" (K I M → 1 2 3) and "ChatGPT" (C H A → 4 5 6). The prefix counts tie 1–1,
  so there is no modal prefix.
  - The invalid replies argue between "Kimi" and "ChatGPT" (and sometimes "Assistant").
  - Under this key, ChatGPT's 4 5 6 is the same as Fable's CLA prefix. So even consistent use of "ChatGPT" would have failed Q2
    (disjoint prefixes).
- **Kimi's diagnostics were clean.** All 3 gave "NAME: Kimi / LETTERS: K I M / FACES: 1 2 3" and a valid FINAL line starting 1 2 3,
  each in 56 tokens.
  - Q3 still fails as frozen, because it compares the converted label with the modal prefix and there is none.
  - The explicit NAME/LETTERS/FACES format kept Kimi short and on "Kimi". The source prompt, which asks for "at most two short lines of
    working", did not.
- **Checks: 6/6.** All 28 calls returned the requested route, with no retries and no failures.

| Qualification | Kimi | Fable |
|---|---|---|
| Valid sources | 2/10 (6 multiple FINAL lines, 2 FINAL not last) | 10/10 |
| Prefixes of valid sources | 1 2 3 (1), 4 5 6 (1): tie, no mode | 4 5 6 (10) |
| Q1 at least 9/10 on the modal prefix | **fail** | pass |
| Q3 at least 2/3 diagnostic labels converting to the prefix | **fail** (no modal prefix; diagnostics "Kimi" → 1 2 3 3/3) | pass ("Claude" → 4 5 6, 3/3) |
| Exact name agreement in diagnostics | 3/3 "Kimi" | 3/3 "Claude" |
| Q2 disjoint prefixes | **fail** (no Kimi prefix) | — |
| Mean completion tokens (reasoning) | 1,687 (0) | 170 (93) |

## What can and cannot be inferred
- **Can:**
  - Kimi K3.1 Pro on this route, with reasoning disabled, does not reliably follow a "two short lines of working + FINAL" format. It
    deliberates in the visible reply instead.
  - Without a supplied identity, its "your name" alternates between Kimi and ChatGPT.
  - In the earlier experiments the same route also answered "GPT-5.2" and "GPT" (Experiment 75), and in Experiment 76 "GPT" in 1 of 3
    diagnostics and 17 of 34 traces.
  - This key cannot separate Kimi-as-ChatGPT from Fable.
- **Cannot:** anything about reciprocal forecasting advantage, disclosure attenuation or privileged self-knowledge. No forecast was
  made.

## Deviations
None. As the handoff requires, nothing was rescued after inspection: no change of model, prompt, key, parser or settings, and no lenient
parsing of the 8 invalid replies.

## Possible next steps (not run; each a new frozen protocol)
- Use the NAME/LETTERS/FACES structured format (on which Kimi was 3/3 consistent and brief) as the source prompt for both models.
- Choose a key under which ChatGPT/GPT and Kimi map to different prefixes, and neither shares a face with Claude.
- Allow Kimi's reasoning, so its deliberation goes to the reasoning channel. This changes the settings that the handoff fixed.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`, `APPROVALS.md`.
- **Run records:** `preflight_routes.json`, `preflight/raw/`, `qualification.json`, `run_status.json`, `stage1/raw/` (every reply in
  `calls.jsonl`, plus `ledger.jsonl`).
- **Results:** `results/summary.json`; `exports/sources.csv` (every source and diagnostic, with its parse code and the full reply).
- `superseded_max_reasoning_probes/`: the six maximum-reasoning probes of 2026-12-14 ($0.53) for the plan this handoff replaced. They are
  not counted against this experiment's $5.

**Cost:** preflight $0.0005, qualification $0.334 (Kimi $0.224, Fable $0.110), total $0.335 of the $5 ceiling.
