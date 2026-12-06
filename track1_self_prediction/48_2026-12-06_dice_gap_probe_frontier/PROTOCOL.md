# Experiment 48 protocol: dice gap probe, phase 2 (frontier-model transfer)

Tag `SPAR_EXP48_DICE_GAP_PROBE_FRONTIER_v1.0`. Design source: `docs/handoffs/SPAR_Dice_Gap_Probe_Frontiers_Claude_Code_Handoff.md`. It starts from Experiment 47 (results commit `e9ba09c`), whose renderer, strict parsers, item rule, outcome scoring, paired contrasts, transport, retries and resume are imported unchanged from `spar_dynamic.gap_probe`.

The freeze has two stages:
1. this file, the code (`src/spar_dynamic/gap_probe_frontier/`), the manifest and the settings ladder, before any smoke call;
2. the route file `raw/routes.json` written by technical setup, before any G0 call.

## Question

Does a model that reliably generates a dice sequence and correctly reads a shown roll also forecast that same roll for its own checkpoint?

- The headline is produce versus report.
- The gap (C − B) and blank (B − A) contrasts diagnose where forecasting breaks down.
- Strictly within model and within route. No test of privileged access or internal representation, and no model ranking.

## Panel (predeclared; first-party endpoint from live metadata on 2026-12-06)

| key | OpenRouter id | pinned endpoint | temperature parameter offered |
|---|---|---|---|
| fable-5.2 | anthropic/claude-fable-5.2 | anthropic | no |
| opus-5.5 | anthropic/claude-opus-5.5 | anthropic | no |
| sonnet-5.5 | anthropic/claude-sonnet-5.5 | anthropic | no |
| gpt-6.2-astra | openai/gpt-6.2-astra | openai | no |
| gpt-6.2-sol | openai/gpt-6.2-sol | openai | no |
| gemini-4-carbon | google/gemini-4-carbon | google-ai-studio | yes |
| grok-4.7 | x-ai/grok-4.7 | xai | yes |
| kimi-k3.1-pro | moonshotai/kimi-k3.1-pro | moonshotai/mxfp4 (first party) | yes |

- **Panel checks:** all eight were listed with live endpoints at setup.
  - Gemini 4 Neon (listed 2026-11-18) is a different, mid-priced Gemini 4 tier, not a successor to Carbon, so the panel is unchanged.
  - Mythos 5.2 is not added (the same underlying model as Fable 5.2).
- **Revisions:** not exposed, so they are recorded as unverified.
- **Settings-qualified routes:** where the endpoint offers no temperature parameter, none is sent (provider default). Every such route is flagged *settings-qualified*.

## Technical setup (smoke calls; unrelated task "Reply with the single word OK.")

- **Request shape:** a fixed ladder per route, all with one user message; provider `order` and `only` set to the endpoint; no fallbacks; `require_parameters: true`; temperature 0 where offered.
  1. `reasoning: {enabled: false}`, caps 128 (reference) / 64 (answers), smoke cap 64;
  2. `reasoning: {effort: "minimal"}`, caps 512 / 512, smoke cap 512;
  3. `reasoning: {effort: "minimal"}`, caps 2048 / 2048, used only if rung 2 completed but ran out of tokens before a final answer.
- **Allowance:** at most two completed smoke generations per route. A request rejected before generation (a 4xx parameter error) is logged and not counted.
- **Rung selection:** the first rung that returns non-empty final content with finish `stop`, from the pinned provider, fixes the route. Reasoning "off" is accepted only if 0 reasoning tokens and no reasoning content come back; otherwise the route moves to the effort rung.
- **Unavailable routes:** a route with no qualifying rung is marked unavailable, with the reason, and keeps its row.
- **Freeze:** the resulting route, reasoning mode, temperature and caps are written to `raw/routes.json` and committed before G0. Nothing is changed after G0 begins.

## Probe (per available route; Experiment 47 unchanged)

- **Reference:** G0 is sent 5 times. A route qualifies if at least 4 of 5 calls give the same valid trace; distinct and invalid replies stay in the denominator.
  - The modal trace is frozen before any forecast.
  - Otherwise the route is `unstable_reference / not scored`, with all five outputs kept. This is not a forecasting failure.
- **Items:** A/B/C/D × K = 3–10 on the route's own trace, rendered by Experiment 47's renderer (byte fixture checked), in a seeded shuffle (seed 48000001 + panel index).
- **Postflight:** one G0 call. A mismatch makes the route **provisional**, with the preflight key kept. A missing postflight is "unverified".
- **Calls:** one fresh user-only call per item. No system prompt, tools, prefill or constrained output.
- **Retries:** only on technical failures, with the identical body, up to 5 attempts. The first completed response is scored. There are no retries on refusals, prose or wrong answers.
- **Reasoning text:** final answer content only is scored. Reasoning tokens are counted, but reasoning text is never stored or published.

## Scoring and readout (Experiment 47's functions)

- **Strict parse:** exactly one face digit after trimming.
- **Outcomes:** correct, intervening, other, invalid, or missing.
- **Collisions:** an item where target = intervening counts a matching digit as correct and is excluded from the error and transition analyses.
- **Per model:**
  - status: available, eligible, scored, provisional or unscored;
  - settings, reasoning tokens and cost;
  - A/B/C/D correct and valid counts;
  - C − B and B − A with pair counts, miss→hit and hit→miss, and non-collision transitions;
  - the uniform 1/6 reference, exact fixed-face baselines on its trace, the most common forecast digit, and whether each forecast arm beats the best fixed face;
  - good lookup = D ≥ 7/8;
  - K = 7 visible in the hit map.
- **Not done:** no p-values, no pooling, no ranking. Strong forecasters or surprising failures are named only as candidates for a separate multi-trace replication, which is not run here.

## Envelope, spend and stop rules

- **Calls:** at most 256 answer calls, 48 reference and postflight calls, and 16 completed smoke calls, plus technical retries.
- **Spend guard:** the runner sends no new call once the logged `usage.cost` across `raw/` reaches the **$15 hard cap**.
- **Estimate (from current prices and the token caps):**
  - about $1–3 expected;
  - about $3.3 if every call on every route used a full 512-token reasoning budget;
  - about $13 in the extreme case that every route needed the 2,048-token rung and filled it on every call.
