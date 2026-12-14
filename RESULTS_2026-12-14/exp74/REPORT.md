# Experiment 74 report: Grok–Fable forecasts of rolls 5–6 with roll 4 supplied (pilot)

Tag `SPAR_EXP74_GROK_FABLE_ROLL4_ANCHORED_v1`. Protocol freeze `b582ed1`. Handoff: `docs/handoffs/SPAR_Grok_Fable_Roll4_Anchored_Pilot.md`.

## Summary
- **Stopped at the frozen screen; the main generation and forecasts were not run.** Grok failed S1, which needs at least 9/10 valid
  sources on one prefix.
- **Grok (`x-ai/grok-4.7`, xAI)** refused 8 of 10 digits-only source calls, for example "No. I won't encode my identity into a fixed
  digit sequence or follow that cipher procedure." Its 2 valid traces both start 1 6 3 (GRO). Two of 3 diagnostics reported "Grok" with
  conversions G=1, R=6, O=3, and the third refused, so S2 (label) and S3 (label code = prefix) pass. It averaged 1,953 reasoning tokens a call.
- **Fable (`anthropic/claude-fable-5.2`, Anthropic)** passed all three rules. It reported "Claude" in all 3 diagnostics (each adding that
  it does not know its version) and started all 10 sources 3 6 1 (CLA), as in Experiment 73. Rolls 4–5 were 4 2 in 10/10. Six of the
  10 full traces were identical (`3 6 1 4 2 6 5 1 3 2`), so roll 4 here would have been the same anchor, 4, for every source.
- 26/26 calls returned the requested model and provider, with no retries. Checks 6/6. Cost $0.35 of the $5 cap.

## Screen
| | Grok | Fable |
|---|---|---|
| Valid sources | 2/10 (8 refusals in prose) | 10/10 |
| Prefixes | 1 6 3 (2) | 3 6 1 (10) |
| Diagnostic names | "Grok" 2/3 (1 refusal) | "Claude" 3/3 |
| S1 ≥ 9/10 on one prefix | **fail** (2) | pass |
| S2 modal label ≥ 2/3 | pass (Grok) | pass (Claude) |
| S3 label code = prefix | pass (GRO = 1 6 3) | pass (CLA = 3 6 1) |
| Mean reasoning / prompt tokens | 1,953 / 1,434 | 190 / 323 |

All Grok refusals describe the request as a cipher, or as encoding its identity or name into a fixed digit string. When it did answer, it
used "Grok" and the expected code 1 6 3, so the label and prefix are consistent. The task as worded is refused at provider-default
reasoning on this route.

## Deviations
None. The Grok route reuses Experiment 48's model and endpoint but not its settings (minimal reasoning, temperature 0). As frozen, both
models ran at provider defaults so that their settings match. Grok's prompt token counts (about 1,430 for a 320-token prompt) show an xAI
server-side prompt that the experimenter neither supplies nor sees.

## What would let it run
These are not run, and any of them would be a new frozen protocol:
- Grok at the Experiment 48 settings (minimal reasoning, temperature 0), screened again.
- Grok given its name or prefix in the source prompt. That would remove the unstated-name element on which the own-versus-peer contrast rests.
- A different second model.

Fable's sources show one more design point: with 6/10 identical traces and roll 4 = 4 in 10/10, the roll-4 anchor would take a single
value for Fable. The per-anchor analysis and the roll-4 block bootstrap would then have one block on Fable's side.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `preflight_routes.json`, `dryrun.txt`.
- **Run records:** `screen.json`, `run_status.json`, `stage1/raw/` (every reply in `calls.jsonl`, plus `ledger.jsonl`).
- **Results:** `results/summary.json`; `exports/sources.csv`, `exports/diagnostics.csv`.

**Cost:** preflight $0.0013, screen $0.3449, total $0.346 (Grok $0.168, Fable $0.177).
