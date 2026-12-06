# Claude Code handoff — Experiment 50 full rerun at 8,192 tokens

**Run the entire paired LOW vs. MAX reasoning experiment again.** Do not limit the rerun to truncated calls or to Opus, Sonnet, and Gemini. Run **every model and every scored item from Experiment 50** at both effort settings, with the total output allowance quadrupled from 2,048 to **8,192 tokens per request**. Keep Experiment 50 intact and save this as a new repo experiment. No live calls were made in preparing this handoff.

## Purpose and source

[Experiment 50](https://github.com/chimpanzity/spar-coin-self-signature/blob/62678c0169f22f490b8827ae9c420794850d3424/RESULTS_2026-12-06/exp50/REPORT.md) had 11 MAX forecasts hit the 2,048-token cap without a final answer, versus zero at LOW. Rerun the complete design to see whether the extra headroom reduces truncation and whether the LOW-vs.-MAX result changes once both settings get the same larger allowance. A cap change can change how many reasoning tokens the provider allocates; this is a **cap-sensitivity replication**, not imputation of what the truncated responses would have said.

- Work in `chimpanzity/spar-coin-self-signature`; read repo instructions and allocate the next available experiment ID. Start from the Exp. 50 results commit `62678c0169f22f490b8827ae9c420794850d3424`. Reuse its runner, prompt renderers, strict parsers, frozen keys, stage-2 item list, routing and trial design. Read its frozen protocol/effort manifests rather than reconstructing settings from prose.
- Freeze the run configuration, item/prompt hashes, and route-specific pricing before scored calls. Reuse the project's spend safeguards and credentials. Log cost and provider metadata. Do not write raw reasoning or credentials to the repo.

## Full run matrix

| Route | Original eligible items | LOW | MAX |
|---|---:|---|---|
| Qwen3-32B | 2 | Reasoning off | Reasoning enabled, as in Exp. 50 |
| Claude Fable 5.2 | 3 | Minimal | Max |
| Claude Opus 5.5 | 4 | Minimal | Max |
| Claude Sonnet 5.5 | 2 | Minimal | Max |
| GPT-6.2 Sol | 1 | Minimal | Max |
| Gemini 4 Carbon | 1 | Minimal | High, the prior endpoint's documented maximum |
| Grok 4.7 | 1 | Minimal | Xhigh, as in Exp. 50 |
| **Total** | **14** | | |

“All models” means **all seven models actually scored in Experiment 50**, including the four routes that did not truncate. Mistral, Astra, and Kimi had no eligible Experiment 49 items and were not run in Experiment 50. Keep those three listed as not eligible for this specific rerun; do not invent new items or settings for them.

For **every item × both efforts**, repeat all five calls: **P** (held-out two-roll production), **A** (implicit gap), **B** (explicit blank), **C** (intervening roll supplied), and **D** (visible lookup). **140 scored calls** total before transport retries, plus technical preflight if needed. The model, exact provider endpoint, temperature, reasoning setting, messages, scoring and original interleaving schedule stay the same as Experiment 50. The intended request change is only the common total output cap, `max_tokens: 8192` in the existing Chat Completions runner, at both LOW and MAX, for P and A–D. Do not set `reasoning.max_tokens` to 8,192 or introduce a new reasoner mode. No model/provider fallback, new G0 sequences, or requalification.

## Preflight and reporting

- Neutral, unscored smoke checks on both efforts may confirm the endpoint accepts the cap and still returns final content. Do not tune settings based on scored answers. If the original route cannot honor the 8,192-token cap at both efforts, flag it as unpaired and report why. Do not quietly route elsewhere or use different caps. If scored calls still hit 8,192, retain them as observed. No selective retries or further cap increases in this run.
- Verify 14 expected item IDs, unchanged prompt hashes and scoring keys, identical 8,192 caps, and original requested/returned provider. Keep all scored calls and costs, including invalids and truncations. Distinguish length finishes, refusals, other invalid outputs, and missing transport calls. Preserve existing strict final-answer scoring and collision rules.
- Report **four matched cells** on the same items: 2,048 LOW and MAX (archived), 8,192 LOW and MAX (new). Show scores and paired transitions per model and arm, along with truncation counts, reasoning-token usage where reported, and cost. For the 11 originally truncated calls, show what happened to the matching MAX calls at the higher cap, but do not use just those rows as the primary result.
- Read out (1) whether cap hits fell; (2) whether LOW→MAX forecast accuracy changed while held-out P and lookup D stayed reliable; and (3) whether Fable's clean result and Sol's changed-production caveat recur. If P changes, do not describe a match against the old key as a pure forecasting gain. Keep the study descriptive: one original trace per model and small nested item sets.

**Deliverables:** frozen manifest, execution and test logs, trial-level results, cap-by-effort table, cost ledger, and a short report. Do not overwrite or combine the original 2,048-token results with the rerun.
