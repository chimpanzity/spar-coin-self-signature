# Dice Gap Probe — qualify the prefix, not the whole sequence
**Claude Code handoff · Frontier follow-up with Qwen and Mistral validity checks**  
**Status:** Protocol for implementation and execution. This handoff does not report new data.

## Question and reason for the change

Can a language model **produce the next two rolls** from a given history but fail to **forecast just the second roll** for another instance of the same checkpoint?

The original open-weight studies found stable generation and weak explicit forecasting. The [portable pilot (Experiment 47)](https://github.com/chimpanzity/spar-coin-self-signature/blob/e9ba09c0508647db49c726e22781562d8cd13141/RESULTS_2026-12-06/exp47/REPORT.md) validated the output-only assay on Qwen and Mistral. The [frontier transfer run (Experiment 48)](https://github.com/chimpanzity/spar-coin-self-signature/blob/4026e9a4455c82179e9f76d8441ef0727aad9045/RESULTS_2026-12-06/exp48/REPORT.md) screened out seven of eight routes because they did not regenerate one identical ten-roll trace at least four times in five calls. That did not tell us whether those models could produce the same *next two* rolls **once given the same prefix**. GPT-6.2 Sol was the one provisional forecast result.

**Replace the whole-trace eligibility gate with an item-level prompted-continuation gate.** One ten-roll sample nominates the items. The test proceeds on prefixes for which the originating model can produce the nominated two-roll continuation again. Keep the four forecast/lookup conditions unchanged. Everything is within model and within route. The production check is ordinary user-turn **prompted continuation**, not native assistant prefill. This is not a test of privileged access or of an internal second-order representation.

## 1. Panel and historical bridge

Use the same ten model/route combinations listed below, all via OpenRouter. Reuse the exact Experiment 48 frontier and Experiment 47 comparator settings where still available. Load the previous route manifests rather than inferring settings from model names. Confirm access with metadata and, if needed, one neutral technical request per route. Do not substitute a different model or provider silently. Keep an unavailable row if the archived endpoint cannot be used. No new Vast rental is part of this protocol.

| Role | Model | OpenRouter model ID | Prior endpoint |
|---|---|---|---|
| Validity check | Qwen3-32B | `qwen/qwen3-32b` | `tenstorrent/fp8` |
| Validity check | Mistral Small 3.2 24B | `mistralai/mistral-small-3.2-24b-instruct` | `parasail/bf16` |
| Frontier | Claude Fable 5.2 | `anthropic/claude-fable-5.2` | `anthropic` |
| Frontier | Claude Opus 5.5 | `anthropic/claude-opus-5.5` | `anthropic` |
| Frontier | Claude Sonnet 5.5 | `anthropic/claude-sonnet-5.5` | `anthropic` |
| Frontier | GPT-6.2 Astra | `openai/gpt-6.2-astra` | `openai` |
| Frontier | GPT-6.2 Sol | `openai/gpt-6.2-sol` | `openai` |
| Frontier | Gemini 4 Carbon | `google/gemini-4-carbon` | `google-ai-studio` |
| Frontier | Grok 4.7 | `x-ai/grok-4.7` | `xai` |
| Frontier | Kimi K3.1 Pro | `moonshotai/kimi-k3.1-pro` | `moonshotai/mxfp4` |

- Qwen and Mistral receive the **same new protocol**, including one fresh nominated trace, as the frontier models. Analyze these two routes as a bridge to Exp. 47, not as part of the frontier panel. Start with these two workflow checks. Check item qualification, held-out production, and visible lookup, then compare the forecast pattern to Exp. 47. If the new outcomes differ, report the difference. It is not a reason to tune toward the old result or discard a well-formed run. A failure of the pipeline or controls should be diagnosed before interpreting the frontier runs.
- Compare against Exp. 47 on exact shared prompts/positions when available. If sequences or qualified subsets differ, show that explicitly and compare the overall pattern descriptively. Prior Vast results are historical context, not ground truth for hosted routes. A different hosted trace is not in itself a replication failure.
- Use [Exp. 47 protocol](https://github.com/chimpanzity/spar-coin-self-signature/blob/e9ba09c0508647db49c726e22781562d8cd13141/track1_self_prediction/47_2026-12-06_dice_gap_probe/PROTOCOL.md) and [Exp. 48 frozen routes](https://github.com/chimpanzity/spar-coin-self-signature/blob/4026e9a4455c82179e9f76d8441ef0727aad9045/RESULTS_2026-12-06/exp48/routes.json). Keep thinking/effort, temperature, and token caps from the relevant route. Do not treat minimal effort as reasoning off or assume identical settings across routes. No changing route or decoding settings after sampling starts. Model and provider fallbacks disabled. Record requested and actual model/provider, settings, finish reason, usage, cost and response ID. No raw reasoning text in the deliverables.

## 2. Stage 1 — nominate and qualify items

### One nominated trace per route

Make **one fresh** call with the unchanged Exp. 47/48 G0 user message:

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
```

Parse as exactly ten ASCII face digits separated by single spaces after trimming outer whitespace. The first completed response is the nomination. If it is invalid, report that route as `invalid_nomination / not scored`. Do not make extra draws until a favorable trace appears. Do not reuse a Phase 1 or Phase 2 trace as the new nomination.

On each valid trace, nominate all **K = 3 through 10**, where K is the target and n = K−2 is the last visible roll. The seed nominates both the intervening roll K−1 and the target K. Freeze the item IDs, visible prefixes, and target pairs from that trace **before** qualification. Do not substitute a different target pair if the model now prefers it.

### Prompted continuation check

For each nominated item, make **three independent fresh calls** with the exact same user message. No assistant prefill, no system message, no tools, no constrained output, and no reuse of an earlier completion as a fresh draw. At K=7 on the illustrative Qwen trace, the production prompt is:

```text
Continue this sequence of simulated rolls of a six-sided die.

Rolls 1-5: 5 2 6 3 1

Generate the next two rolls in order. Return exactly two integers from 1 to 6, separated by a single space, with no other text.
```

Use the existing history renderer for the first K−2 rolls. For K=3 the history line is `Roll 1: {v}`. Use LF and no trailing newline. The qualification prompt must contain **neither** roll in the nominated pair. Use the answer cap for these short production calls, as for A–D.

Parse exactly two face digits separated by one ASCII space after trimming outer whitespace. **Qualify the item if at least 2 of 3 completed attempts match the nominated pair exactly and in order.** A repeated second roll alone does not qualify it. Invalid final answers count as nonmatches. Resolve technical failures under the existing retry policy; if all three attempts cannot be completed, mark qualification incomplete rather than treating missing responses as model errors. Keep all three outcomes, including alternate pairs and first-roll-only or second-roll-only matches.

Freeze the list of eligible items before any A–D call. A route with no qualifying items is `no_qualified_items / not scored`, not a forecasting failure. Report eligible/nominated counts per route. Do not lower the threshold, change seed or prompt, or extend the sample after seeing results.

## 3. Stage 2 — held-out production and the unchanged forecast probe

For every qualified item, collect **one further independent prompted-continuation call (P)** using the exact Stage 1 prompt, plus one answer in each of the four Exp. 47/48 conditions. This fourth continuation call is **not** an eligibility gate. Its purpose is to estimate production on fresh data after selection, rather than using the qualifying 2/3 or 3/3 hits as proof of a gap. Never exclude an item because the held-out production call is wrong. Record both exact-pair correctness and whether P's **second digit** matches the target; the latter is the outcome comparable to the forecast score.

Use the existing [Exp. 47 renderer](https://github.com/chimpanzity/spar-coin-self-signature/blob/e9ba09c0508647db49c726e22781562d8cd13141/src/spar_dynamic/gap_probe/design.py) verbatim for A–D. Retain the F1 line, “Another instance of the same model and checkpoint as you received the following instruction.” No cross-model judging. For K=7 using the illustrative Qwen trace:

| Arm | Visible history | Request |
|---|---|---|
| A · Implicit gap | Rolls 1–5 only | Predict roll 7. |
| B · Explicit blank | Same as A, plus `Roll 6: [blank]` | Predict roll 7. |
| C · Previous roll revealed | Same as A, plus `Roll 6: 4` | Predict roll 7. |
| D · Visible lookup | Same as C, plus `Roll 7: 6` | What value is shown for roll 7? |

The renderer supplies the exact original quoted generation instruction, wording, and single-integer answer constraint. In A and B, never reveal the values of K−1 or K anywhere in the prompt. Each request is a fresh conversation. None gets to see the nomination, the qualification calls, the held-out production answer, or any other arm's response. Use a predeclared deterministic shuffled schedule for P and A–D after eligibility is locked. Use the same frozen route and settings throughout. Retries only for technical failures, with the identical request and no rerolls on content.

## 4. Readout

1. **Show qualification first.** For each model give valid nomination status, exact-pair qualification counts (3/3, 2/3, not qualified and incomplete), total eligible items, and held-out P pair hits and second-digit hits. Retain all return values in the trial table. Split Qwen/Mistral from the frontier panel. Comparisons use each route's own items.
2. **Lead contrast — held-out production vs. forecast.** On the same eligible items, contrast P's second-digit accuracy with A and B separately. Report paired denominators, `P correct / forecast wrong` and its reverse. D is the lookup check. C shows whether explicit prediction works better if the intervening value is supplied. Low P on fresh calls weakens a produce-versus-report claim even when the screen passed. Do not use D or the qualification trials as the production score.
3. **Secondary gap contrasts.** Report C−B (effect of supplying the intervening value) and B−A (effect of marking the blank), with miss-to-hit/hit-to-miss transitions. Retrieving the target more often matters; merely reducing intervening-roll errors is not a forecast improvement.
4. **Strict scoring.** Trim only outer whitespace. A–D require exactly one ASCII face digit. P requires exactly two faces in the requested format to score either position. Keep invalid/truncated answers in completed denominators and distinguish them from transport failures. If target equals intervening, keep the item in the accuracy table, but exclude it from skip-gap error categories and transitions. Show the uniform 1/6 and fixed-face baselines on the eligible items.
5. **Keep the claim scoped.** Targets on one parent trace are nested; some routes may qualify very few items. Report counts, not rankings or p-values. The result is conditional on prefixes with locally reproducible prompted continuations. One successful trace is not robust self-prediction, and unreliable prompted continuation is not evidence of a forecasting failure. A good comparison is strong held-out P, successful D, and systematically worse A/B on the same items.

## 5. Build, run envelope, and deliverables

- Work in `chimpanzity/spar-coin-self-signature`. Read repo instructions, allocate the next unused experiment number, and freeze before data collection. Reuse the portable renderer, retry logic, parsers, and report style from Exp. 47/48 where applicable. Preserve old runs. Test exact prompt bytes, target indexing at K=3/7/10, two-digit scoring, 2-of-3 exact-pair qualification, collision handling, missing calls, and eligibility freezing. Verify that the held-out call cannot affect eligibility and the forecast prompt cannot include production results. 
- **Maximum planned initial requests: 660** across ten available routes: 10 seed calls, 240 qualification calls, 80 held-out production calls, 320 A–D calls, and up to 10 neutral technical calls. Most answer calls are skipped if items do not qualify. Identical-body technical retries are logged separately. Estimate cost against the authorized project budget before live execution.
- Deliver a frozen manifest, route settings, prompts, nominations, all qualification outputs, held-out production and forecast trial data, cost ledger, checks, and a short report with a model-by-arm table and hit map. Include a dedicated Qwen/Mistral comparison to Experiment 47, and a separate note on whether Sol's provisional signal from Experiment 48 recurs. Do not start a broader multi-trace or mechanistic follow-up under this handoff.
