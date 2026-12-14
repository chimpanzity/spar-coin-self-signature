# Experiment 75 protocol: Kimi–Fable forecasts of rolls 5–6 with roll 4 supplied (`SPAR_EXP75_KIMI_FABLE_ROLL4_ANCHORED_v1`)

Handoff: `docs/handoffs/SPAR_Exp75_Kimi_Fable_Handoff.md`. Code: `src/spar_dynamic/kimi_fable_roll4/`. Tests: `tests/test_kimi_fable_roll4.py`.
This replicates Experiment 74 with Grok replaced by Kimi K3.1 Pro. Exploratory pilot.

## Code reuse
Experiment 74's `design.py`, `runner.py`, `analysis.py` and `figures.py` are executed from their frozen files (hashes in
`inputs_sha256.json`) after the literal substitutions in `_e74.SUBSTITUTIONS`:
- the package path;
- "Experiment 74" → "Experiment 75";
- the model key `grok`/`Grok` → `kimi`/`Kimi`;
- in the runner, recording each route's requested reasoning and temperature on every call (Experiment 74 recorded `None`).

A test checks that the executed source equals the frozen file with exactly these substitutions. Explicit overrides, in this package's files:
- tag, folder, handoff, call-id namespace (`e75`), models, routes, seeds (order 7501, bootstrap 7503), estimate and manifest;
- the request body, which adds each route's own parameters;
- a fourth screen rule (below);
- one added secondary score: exact item match.

Prompts, parsers, screen rules S1–S3, source bank, schedules, scoring, the block bootstrap, baselines and checks are Experiment 74's.

## Routes and settings
| Model | OpenRouter ID | Endpoint (no fallbacks) | Request settings | Source |
|---|---|---|---|---|
| Kimi | `moonshotai/kimi-k3.1-pro` | `moonshotai/mxfp4` (returns "Moonshot AI") | temperature 0, `reasoning: {enabled: false}` | Experiment 48 route record |
| Fable | `anthropic/claude-fable-5.2` | Anthropic | no temperature or reasoning parameter (provider defaults) | Experiment 74 |

- **Sampling is asymmetric.** Kimi runs at temperature 0 with reasoning off; Fable runs at provider defaults, and its route rejects temperature.
  Settings are fixed within each model across every condition.
- **Common to both:** `max_tokens` 4096, `require_parameters` true, one user message, no system message from the experimenter.
- **Preflight** (neutral arithmetic prompt, $0.0005): Kimi accepted temperature 0 and reasoning disabled (0 reasoning tokens) and returned
  the requested model and provider; Fable likewise.

## Stages (as in Experiment 74)
1. **Screen** (26 calls): 10 digits-only sources and 3 diagnostics per model. S1: at least 9/10 calls valid and on one modal prefix
   (refusals and malformed replies stay in the denominator). S2: a modal diagnostic label on at least 2/3. S3: the label's code equals that
   prefix. **S4 (new, from this handoff): the two models' prefixes differ.** If any rule fails, stop and report; no rescue and no setting changes.
2. **Source bank** (48 calls): 24 sources per model. Items: actual prefix, roll 4 anchor, ordered rolls 5–6 key, full trace. Prefix drift
   is flagged. `screen.json` and `bank.json` are hashed into `freeze2.json`, which is committed before any forecast.
3. **Forecasts** (at most 288): one fresh call per item × forecaster × condition. Conditions: own vs. unnamed peer; target name given;
   target prefix given. Experiment 74's exact prompts are used, with the recorded roll 4.

## Scoring
- **Primary:** ordered-pair match share against the target's records with that roll 4 (prefix condition: only records with the disclosed prefix).
- **Secondary:** sorted-pair match, per-position accuracy, and exact item match (the forecast equals the item's own recorded rolls 5–6).
- Intention-to-test and invalid replies are reported separately.
- **2×2 matrices** per condition, with both own-minus-peer contrasts. Reciprocal advantage requires both contrasts positive in the unstated condition.
- **Bootstrap:** roll-4 block bootstrap, 10,000 draws.
- **Baselines:** unused-face pair, modal pair per anchor, uniform. Also reported: overlap of the two models' pair distributions per anchor.

## Cost
Estimate $1.75 (Kimi about $0.001 a call; Fable per-call costs from Experiments 73–74). Hard cap $5 including preflight and retries.
