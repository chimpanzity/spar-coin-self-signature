# Dice Gap Probe — paired low vs. maximum reasoning
**Claude Code handoff · Follow-up to Experiment 49**  
**Status:** Ready for implementation and technical preflight. No live inference was run from this handoff.

## Question

Does turning up reasoning help a model **forecast the second upcoming roll it can produce**, or mainly help it generate a prompted continuation, follow the answer format, or use a revealed intervening value?

[Experiment 49](https://github.com/chimpanzity/spar-coin-self-signature/blob/01d71e236536a386795f36a5c20f1b824367be87/RESULTS_2026-12-06/exp49/REPORT.md) had 12 qualified frontier items. Held-out production and visible lookup were both 12/12, while implicit-gap forecasts were 3/12, explicit-blank forecasts 4/12, and forecasts with the intervening roll revealed 10/12. This follow-up manipulates reasoning **on the same prefixes, scoring keys, and prompts**. No assistant prefill or cross-model forecasting. No claim about privileged access or internal representations.

## 1. Freeze the common comparison

- Work in `chimpanzity/spar-coin-self-signature`; allocate the next available experiment number. Read repo instructions. Preserve Exp. 49 outputs, code and tests. Reuse its [protocol](https://github.com/chimpanzity/spar-coin-self-signature/blob/01d71e236536a386795f36a5c20f1b824367be87/track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/PROTOCOL.md), `src/spar_dynamic/gap_probe_prefix/` production prompt/scorer, and the unchanged Exp. 47 A–D renderer. Write results to a new directory. The ten Exp. 49 routes are the intended panel: Qwen and Mistral as bridge checks, plus Fable, Opus, Sonnet, Astra, Sol, Gemini, Grok, and Kimi as frontier routes.
- Read the original frozen **80 nominated items** (eight per route, K=3–10), keys, routes, and archived stage-2 eligibility from Exp. 49. Verify **14 originally eligible items (12 frontier, 2 Qwen)** against the eligibility files, not the mistyped commit message. Freeze their exact prefix bytes and both target faces. **Do not draw a new G0 trace or redefine the answer key** for the paired comparison. Report any different continuation at max as an outcome.
- Keep the advertised model, exact provider endpoint, effective temperature, original reasoning-off/minimal setting for LOW, routing policy, messages, parser, and role placement fixed. Disable model/provider fallbacks. A different endpoint, checkpoint, temperature, or conversation template is not a clean pair.
- Run LOW again, interleaved with MAX on the **same items**, rather than treating the historical low run as the sole control. This distinguishes effort from backend drift and permits matching total-token caps. Keep the original Exp. 49 results as an external reference, not additional replicates.

## 2. Preflight the effort manipulation before probe calls

- Consult live endpoint metadata and [OpenRouter reasoning docs](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens). For each original endpoint, choose the **highest documented supported standard effort** (e.g. `max`, `xhigh`, or `high`, depending on actual model/endpoint support and mappings). Do not assume a universal value or treat an accepted alias as evidence that the provider applied an increase. Record requested effort, documented mapping/support, returned route, and reported usage. A reported zero or missing reasoning counter is not proof reasoning was off.
- Technical smoke tests use unrelated user-only prompts, e.g. a short arithmetic check with a strict final answer. Confirm the route and delivery of usable final content. Do not select the setting based on a dice answer. If a route cannot support a distinct, verified higher configuration **without changing the prompt or endpoint**, leave it `no_matched_max_route` and do not substitute another model, pro variant, or route. In particular, do not add a Qwen thinking-control token or change a chat template to make it think. Unknown effective effort may be shown as unverified separately, but is not evidence of a verified dose contrast.
- Reasoning and final content can share one token budget. Start from a **common total-output cap of 2,048** per paired route if compatible. If neutral smoke tests show the documented max mode needs more headroom, choose the smallest larger compatible common cap during preflight (e.g. 4,096), or mark the route unpaired if no affordable compatible cap exists. Both LOW and MAX get that same cap for P and A–D. Freeze the exact pair and cost envelope before dice inference. Do not selectively raise the cap after seeing scored answers. Log truncation/empty finals separately as well as scoring rules below. Never request or store raw hidden reasoning; log numeric usage where available.
- Use environment-managed OpenRouter credentials in the same runner as Exp. 49, with no credentials in Git or logs. Reuse the project's existing spend safeguards. Estimate the cost from frozen per-route pricing and caps before starting; maximum reasoning can use substantially more tokens than Exp. 49. If no live credential or usable runner is available, stop and report that blocker. This handoff is not a claim that inference has already started.

## 3. Paired experiment

### Keep Experiment 49's qualification fixed

Use the **14 originally eligible items**, limited only by whether the original route supports both settings. Keep the complete eligibility record from all 80 nominations for transparency. Do not re-screen, replace, or add items based on any new production or forecast response. This is a replay of the scored portion of Exp. 49 with a reasoning manipulation, not a new search for prefixes that work better at MAX. Routes with zero original eligible items have no primary comparison.

Freeze the actual paired route list, item IDs, prompts and keys before any scored call. Every scheduled item gets one fresh held-out prompted continuation **P** and one call for each unchanged F1 condition at **both** efforts:

| Call | What the model sees and does |
|---|---|
| P | Given rolls 1…K−2, produce two rolls. Record exact pair and correctness of the second digit. |
| A | Given the prefix alone, forecast roll K for the same checkpoint. |
| B | Same as A, append `Roll {K-1}: [blank]`. |
| C | Same as B, replace `[blank]` with the actual intervening roll. |
| D | Also show the target and ask which value is displayed for roll K. |

Keep the original qualification responses and new P answers out of A–D. Conditions differ only as in Exp. 49. Assert the serialization of each item+arm matches across LOW and MAX. Interleave efforts and arms with a fixed seeded schedule. Retry only transport errors with the exact same request. Do not retry wrong/invalid responses or refusals. Analyze the first completed answer only. Keep strict one-digit/two-digit scoring; a truncated reply is an invalid model output if it fails parsing, not a missing transport call. Preserve final-text, refusal, and invalid/length flags.

## 4. Report the result as a paired change, not a new leaderboard

- **Primary:** On the originally eligible items with both settings actually tested, show LOW → MAX for P pair, P target, A, B, C, and D, route by route. Report each paired denominator and wrong→right/right→wrong counts. Split frontier models from Qwen/Mistral, label unsupported/unverified settings, and compare the fresh LOW replay to the archived low answers without pooling. A versus B tells whether blank scaffolding helped. C versus B tells whether supplying the intervening value helped. Show how those differences change with effort.
- **Key interpretation:** If A/B improve while held-out P and D remain strong, the produce-versus-report gap narrowed on the same items. If P changes or MAX produces a different continuation, MAX may be changing production too; improved or worsened match to the frozen key is then not a pure reporting effect. If improvements are mostly fewer invalid outputs, show that rather than describing it as better sequence forecasting. If high effort runs out of tokens more often, say so. Keep misses on completed rows in the denominator and include paired complete-case side counts for technical failures.
- **Diagnostics:** Record per-route reasoning-token usage where reported, final-answer lengths, finish reasons and costs. For target/intervening collisions, keep accuracy but exclude the item from error-transition counts, as in Exp. 49. Include fixed-face baselines. For Sol specifically, isolate the original K=4 item; do not silently substitute the more favorable Exp. 48 K=7 item. For Opus, see whether its stronger low-effort forecasts leave room to improve.
- **Limits:** One parent per route, nested positions, settings not comparable across model families, no inferential ranking or pooled significance tests. Even a clean positive finding shows better behavioral forecasting under a reasoning setting, not why it improved.

**Maximum envelope: 140 scored requests** (14 original items × 5 calls × 2 settings), plus neutral preflight and technical retries. Do not run calls for no-item routes unless needed for a separately authorized follow-up. Report a pre-run estimate and monitor budget. Stop before a pair you cannot complete.

**Deliverables:** frozen route/effort manifest, input key hashes, raw final answers and scores (no raw reasoning), original qualification ledger and trial-level paired tables, concise report, checks and cost ledger. Verify unsupported routes are never included in the paired denominator, reusing identical prompt hashes across settings, and that neither setting nor observed responses can change the frozen items or keys.
