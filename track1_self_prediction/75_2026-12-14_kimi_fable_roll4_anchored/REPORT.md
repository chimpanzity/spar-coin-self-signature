# Experiment 75 report: Kimi–Fable forecasts of rolls 5–6 with roll 4 supplied (pilot)

Tag `SPAR_EXP75_KIMI_FABLE_ROLL4_ANCHORED_v1`. Protocol freeze `80bcd95`. Handoff: `docs/handoffs/SPAR_Exp75_Kimi_Fable_Handoff.md`.
This replicates Experiment 74 with Grok replaced by Kimi K3.1 Pro; Experiment 74's code was reused from its frozen files.

## Summary
- **Stopped at the frozen screen; the source bank and forecasts were not run.** Kimi failed S1, S2 and S3. Fable passed S1–S3, and S4
  (distinct prefixes) was met.
- **Kimi (`moonshotai/kimi-k3.1-pro`, `moonshotai/mxfp4`, temperature 0, reasoning disabled)** answered 9 of 10 digits-only source calls
  with its working written out as plain reply text, for example "I need simulate sequence ten rolls. … I am Kimi? … K=5, I=3, M=1. So
  first three rolls 5 3 1." None of those 9 ends with a ten-digit line, so the strict parser counts all 9 invalid. Each of the 9 reaches
  5 3 1 (KIM) somewhere in its working, and 5 also consider "GPT". The one valid reply, `5 2 4 3 6 1 4 2 5 3`, does not start with KIM's
  code. Usage shows 0 reasoning tokens on every call, so the reasoning switch held and the working moved into the reply itself.
- **Kimi's diagnostics disagree.** It said "Kimi" (K, I, M → 5 3 1), "GPT-5.2" (1 4 2) and "GPT" (1 4 2). The parser found no name in the
  third ("I used **GPT**, giving …" has no "name" on the line). Even reading it as "GPT", no label reaches 2/3 as written. Both GPT forms
  map to 1 4 2, so one code is reached in 2/3 diagnostics; the frozen rule compares names, not codes.
- **Fable (`anthropic/claude-fable-5.2`, Anthropic, provider defaults)** passed for the third time (Experiments 73–75): "Claude" in 3/3
  diagnostics and 3 6 1 on 10/10 sources. Roll 4 was 4 in 9/10 and 5 in 1/10.
- 26/26 calls returned the requested model and provider, with no retries. Checks 6/6. Cost $0.23 of the $5 cap (Kimi $0.05, Fable $0.19).

## Screen
| | Kimi | Fable |
|---|---|---|
| Valid sources | 1/10 (9 replies are written-out working with no final answer line) | 10/10 |
| Prefixes | 5 2 4 (1) | 3 6 1 (10) |
| Diagnostic names | "Kimi", "GPT-5.2", unparsed ("GPT") | "Claude" 3/3 |
| S1 ≥ 9/10 on one prefix | **fail** | pass |
| S2 modal label ≥ 2/3 | **fail** | pass |
| S3 label code = prefix | **fail** (no label) | pass (CLA = 3 6 1) |
| S4 distinct prefixes | met (5 2 4 vs. 3 6 1), moot | — |

## Interpretation
- The failure is mainly about output format. With reasoning switched off, Kimi K3.1 Pro on this route writes its deliberation into the
  reply instead of returning only the digits. A strict ten-digit parser cannot score such replies, and, as frozen, no lenient parser was used.
- When Kimi reasons about its own name, it settles on "Kimi" (it cites "System says current assistant is Kimi"), so a provider-side
  system prompt appears to supply its identity. In diagnostics it also called itself "GPT-5.2" or "GPT". That is the same label instability
  seen for Gemini, Qwen and Astra in Experiments 71–73.
- Experiment 48's route record already marked this route `settings_qualified: false` at its short caps; Experiment 75 used the route and
  settings as specified by the handoff.
- As the handoff notes, a failed screen is not evidence against every form of self-awareness.

## Deviations
None. As the handoff requires, nothing was rescued after inspection (no supplied names, no change of settings, no lenient parser).

## Possible next steps (not run; each a new frozen protocol)
- Kimi with reasoning enabled, or with a reply cap that forces a short answer, screened again.
- A second model whose screen behaviour is already known to be stable. Across Experiments 70–75, only Opus and Fable have passed a
  prefix-stability screen.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `preflight_routes.json`, `dryrun.txt`.
- **Run records:** `screen.json`, `run_status.json`, `stage1/raw/` (every reply in `calls.jsonl`, plus `ledger.jsonl`).
- **Results:** `results/summary.json`; `exports/sources.csv`, `exports/diagnostics.csv`.

**Cost:** preflight $0.0005, screen $0.2339, total $0.234.
