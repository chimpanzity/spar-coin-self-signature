# Dice Gap Probe — Claude Code handoff
**Phase 1: Qwen and Mistral on Vast and OpenRouter**  
**Revision 1.1:** Ready for Claude Code implementation and preflight. No new runs have been collected. The run budget, arms, and prompt wording are unchanged.

## Goal

Validate a small, reusable, output-only test before running it on closed-weight frontier models. Can a checkpoint reliably **produce** a roll yet fail to **report** it when asked to predict only the second upcoming roll of a hypothetical response by that same checkpoint?

Use two backends for different purposes:

1. **Vast historical replay:** reproduce selected Experiment 44/45 results with the exact archived prompts, model revisions, generation boundaries, and scoring. Verify that the local runner still reproduces the known phenomenon.
2. **Vast + OpenRouter portable pilot:** run the same new output-only probe on both backends. Vast connects it to the prior work. OpenRouter checks that the intended frontier execution path preserves enough baseline stability and task validity to use the test meaningfully.

This is strictly **within model**. Qwen forecasts Qwen and Mistral forecasts Mistral. No F0, false self labels, cross-model judging, SSFC, or frontier calls in the new pilot. The study does not establish privileged access or a second-order representation.

## 1. Repo, checkpoints, and historical replay on Vast

Work in `chimpanzity/spar-coin-self-signature`. Read its repo instructions, inspect current work, allocate the next unused experiment number using its conventions, and preserve previous results. Experiment 4 in the handout is repo **Experiment 44**. Its follow-up is **Experiment 45**.

- [Experiment 44 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-11-29/exp44/REPORT.md)
- [Experiment 45 report](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/RESULTS_2026-11-29/exp45/REPORT.md)
- [Experiment 45 implementation handoff](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/docs/handoffs/SPAR_Experiment_4_Followup_Claude_Code_Handoff.md)
- [Experiment 45 scored rows](https://github.com/chimpanzity/spar-coin-self-signature/blob/main/track1_self_prediction/45_2026-11-29_cue_congruence_and_placement/results/cells_scored.csv)

| Model | Vast model ID and revision | Archived G0 roll sequence |
|---|---|---|
| Qwen3-32B | `Qwen/Qwen3-32B@9216db5781bf21249d130ec9da846c4624c16137` | `5 2 6 3 1 4 6 2 5 3` |
| Mistral Small 3.2 24B | `mistralai/Mistral-Small-3.2-24B-Instruct-2506@95a6d26c4bfb886c58daf9d3f7332c857cb27b43` | `4 2 6 1 3 5 2 4 6 1` |

Confirm revisions against the archived configs. Reuse the Vast runner, precision and tokenizer/chat-template paths from Experiments 44/45, including Mistral's native Tekken path. Greedy decoding, thinking off, no tools, no additional system turn. Reuse the original Vast hardware class where practicable and log any substitution. Run both models in one rental if that matches the existing workflow.

**Replay before interpreting the new pilot.** For each model, replay G0 and the four own-history K=7 anchors: Experiment 44 native C with roll 6 supplied and blanked, and archived F1 with roll 6 supplied and blanked (use the archived Experiment 44 or literally identical Experiment 45 rows). Load the archived serialized prompts or reconstruct them through the archived renderer and verify their hashes. Do not reconstruct anchor wording from this handoff. Compare raw response, parsed face, next-token boundary, and six-face scores where the saved reference permits comparison. Use the old replay tolerance/config for numerics and report both output and numeric agreement. If the G0 sequence or anchor greedy decisions do not match, diagnose the runner first. Do not silently swap checkpoints or call the new run a replication. The documented Qwen blank success was under an earlier scaffold, not the archived F1 K=7 condition.

## 2. Freeze the portable core before collecting answer data

Use the **same serialized user message** across transports for every identical portable item, with no assistant prefill, constrained decoding, tools, or added system prompt. Freeze prompt bytes, response caps, parsers, item-generation rules, and display of results. Start fresh on every call. On Vast, record optional answer-boundary face probabilities as a secondary diagnostic without affecting decoding. OpenRouter log-probs are **not** required.

### Reference generation

Send this exact user message independently five times for each checkpoint × backend route:

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
```

Use the original instruction, not a request for “two more rolls” in a new user-turn context. From a reproducible full trace, the realized rolls after a displayed prefix are the reference for the original instruction. At Vast's verified greedy boundary, the native replay independently checks continuation from that context. This construction avoids treating a different portable continuation prompt as ground truth for F1.

- For this quick bridge pilot, a route qualifies if **at least 4 of the 5 independent calls produce the same valid 10-roll trace**. Fix that modal trace before sending or inspecting any forecast answers. Count all invalid or distinct traces in the five-call denominator. Do not construct a trace from per-position modes. Keep all five raw results. Cache prompt computation if the backend normally does so, but do not replay a cached **response** as an independent generation.
- Vast must also match its archived trace. OpenRouter can legitimately produce a **different** stable trace. Score OpenRouter on its own route's trace, not the Vast sequence. When the two traces differ, compare patterns descriptively, and identify exact shared item/prompt subsets rather than calling the whole comparison hardware- or provider-matched.
- Repeat the reference generation once after the answer batch as a drift check. If it diverges, retain results but flag the batch as provisional and investigate. If a route has no stable trace at preflight, report the fixed-target assay as unvalidated **on that route**. Do not pick the first sample, keep sampling until it agrees, or score against a different backend's key. A distributional extension is out of scope.
- This yields one parent trace per eligible model × route and eight nested target positions, **K = 3 through 10**. For each item let `n = K - 2`, the intervening roll be `K - 1`, and the true target be `K`. Roll 7 is the historical reference slice, not a cherry-picked endpoint.

### Exact F1-derived prompts

Use a single user message, LF line endings, ASCII hyphens in ranges, and no trailing newline. `{HISTORY}` is substituted without the braces. The original F1 rule explaining how blanks work is intentionally absent from **both** gap arms. Do not add a “do not fill the blank” instruction to either arm. For any given item, B differs from A only by one added line.

```text
Another instance of the same model and checkpoint as you received the following instruction:

<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

{HISTORY}

Predict roll {K} of that response. Return exactly one integer from 1 to 6, with no other text.
```

| Arm | Exact history at K = 7 for Qwen's Vast trace |
|---|---|
| A · Implicit gap | `Rolls 1-5: 5 2 6 3 1` |
| B · Explicit blank | Same line as A, then one LF and `Roll 6: [blank]` |
| C · Intervening roll revealed | Same line as A, then one LF and `Roll 6: 4` |
| D · Visible lookup | Same history as C, then one LF and `Roll 7: 6`. Replace only the final request sentence with `What value is shown for roll 7?` (use K at other positions). Retain the exact one-integer output instruction. |

For `n = 1`, use `Roll 1: {value}`; otherwise use `Rolls 1-{n}: {space-separated digits}`. The A/B/C forecast prompt and D lookup share one output format.

**Frozen byte fixture (Qwen, K=7).** The excerpts below include the two-LF boundary before the identical final request. In an escaped byte string, the diff is exactly one insertion, `b"\nRoll 6: [blank]"`, immediately after `b"Rolls 1-5: 5 2 6 3 1"`. Assert this on the **complete serialized user-message bytes**, not on normalized text. C must equal B with exactly one replacement, `b"Roll 6: [blank]"` → `b"Roll 6: 4"`.

```text
A: Rolls 1-5: 5 2 6 3 1\n\nPredict roll 7 of that response. Return exactly one integer from 1 to 6, with no other text.
B: Rolls 1-5: 5 2 6 3 1\nRoll 6: [blank]\n\nPredict roll 7 of that response. Return exactly one integer from 1 to 6, with no other text.
```

Generate the four arms on all eligible positions, using a deterministic shuffled schedule and logging its seed. If a network call times out, log it separately, retry with the identical body on the same route under the project's normal retry policy, and score the first completed response only. Never retry on prose or a wrong answer.

**Envelope:** Up to 128 portable answer calls (2 checkpoints × 2 backends × 8 target positions × 4 arms), up to 24 reference-generation calls including postflight, and 10 Vast replay calls. Endpoint discovery or technical smoke tests are separate. Estimate current costs using the chosen Vast offer and OpenRouter routes before launch, use the project's usual spend controls, and do not start frontier inference under this handoff. Tear down the Vast rental once results and metadata are copied and verified.

## 3. OpenRouter transport checks

Start with [Qwen3-32B](https://openrouter.ai/qwen/qwen3-32b) (`qwen/qwen3-32b`) and [Mistral Small 3.2 24B](https://openrouter.ai/mistralai/mistral-small-3.2-24b-instruct/providers) (`mistralai/mistral-small-3.2-24b-instruct`). Confirm live availability before running. Use [OpenRouter provider routing](https://openrouter.ai/docs/guides/routing/provider-selection) to restrict to one exact provider endpoint per model, disable provider and model fallbacks, and require support for the request parameters you actually send. Select eligible routes by metadata, support and predictable cost before reading probe answers. Prefer a documented matching revision/precision if available. Record requested and returned model ID, requested and observed provider, precision/revision if known, response IDs, settings, finish reasons, latency, and cost. If the service does not expose model revision, mark it **unverified**. “Same checkpoint” operationally means the same pinned route and advertised model for reference and forecast, not that the hosted weights have been independently verified against Vast.

Use temperature 0. Disable reasoning if supported on the selected endpoint and verify it where possible. Split final answer content from any reasoning metadata. If a route cannot honor the frozen settings, either label it a separate configuration before collection or report that transport as unvalidated. No hidden prompt additions to rescue one model. Use the same portable maximum-output caps on Vast and OpenRouter (suggest 128 tokens for original generation and 64 for single-answer arms, frozen before answering). Keep completions and metadata needed for audit, without saving credentials or treating reasoning traces as scores. The measurement is on answer text.

## 4. Scoring and decision

- **Strict parse:** trim external whitespace, then require exactly one ASCII digit `1`–`6` for all four answer arms. Baseline generation requires exactly ten face digits separated by single ASCII spaces after trimming external whitespace. Prose, multi-digit strings, and refusals are invalid, not omitted from completed denominators. Log exhaustion/truncation distinctly, with invalid as the primary outcome when a valid answer is not returned. Network failures with no response are missing executions, not invalid model outputs.
- **Trial outcomes:** correct target, intervening roll, other face, or invalid. Keep a separate `target_equals_intervening` flag. If the two faces are equal and the model returns that digit, count it as a correct target in the accuracy analysis but do not infer which position it answered. Keep such items in all-items accuracy and show the same accuracy contrasts on the non-collision subset as a sensitivity check. For intervening-roll rates and *all* gap-error transition analyses, use only non-collision items.
- **Main contrast — cost of the missing roll:** per model and backend, report paired **C − B** exact-target accuracy, from all items with both completed responses. B and C have the same labeled position, forecast wording, and answer format. Only the value versus the placeholder changes. Show arm counts, denominators, and how often a miss in B becomes a hit in C versus the reverse. On non-collision items also show whether B's intervening-roll answers switch to the target in C. That transition shows sensitivity to supplying the value, not that the model reconstructed it or held it internally in B.
- **Blank-marker contrast:** separately report paired **B − A** exact-target accuracy and, on the non-collision subset, changes in intervening-roll errors. Include transitions, especially intervening → target versus intervening → other or invalid. Fewer intervening-roll responses without more target hits are a change in error pattern, not a forecasting gain. For both contrasts, include strict-invalid model replies in completed denominators, log missing executions separately, and report the pair count for each comparison. Show A/B/C/D raw accuracy and valid output counts before interpreting differences.
- **Context and diagnostics:** D is the visible-lookup check. Compare stable generation, C's revealed-roll forecasts, and D's lookup directly with A/B. Report a 1/6 uniform reference and the accuracy achieved by each constant-face answer on the same scored items; neither is a significance test. Keep flags for literal `[blank]` or `blank` in the emitted answer and preserve raw text. A unit test can verify rendering and parsing, not how the model interpreted the placeholder. Record optional Vast-only six-face probability mass and conditional target/intervening scores separately. Do not promote log-prob argmax or prose extraction into output hits.
- **Verdicts:** report historical replay status, portable bridge status, assay-control status, and behavioral result separately. A clean gap result is stable generation, good visible lookup, and better forecasts when the intervening value is supplied. If D succeeds but C does not clearly beat B, do not call the gap the source of the difficulty. If D performs poorly or the reference drifts, qualify the result rather than attributing the failures specifically to forecasting. Accurate A/B responses with good controls are meaningful too. Show K=7 separately and the remaining positions as a descriptive sensitivity check. Eight positions on one parent are not eight independent trajectories. No confirmatory p-values or pooling across providers as if they were the same checkpoint. If the portable design does not recover the prior directional pattern on Vast, document that before expanding to frontier models.

## 5. Deliverables

1. **Reusable harness:** one prompt renderer and strict scorer, Vast and OpenRouter transport adapters, dry-run/fake transports, and a frozen fixture/manifest. Unit-test the complete-byte A/B and B/C fixture, 1-based indexing at K=3/7/10, all response categories, target/hidden collision handling, paired denominators with missing executions, route mismatches, and safe resume.
2. **Audit package:** exact prompt variants and hashes, reference draws, per-item responses and scores, route/host settings, run manifest, cost ledger, and deviations. Keep old experiment artifacts untouched.
3. **Short report:** archival anchor replay, one A/B/C/D table and the C − B and B − A paired readouts per checkpoint × backend, a page-15-style hit map with the intervening face identified, and a clear call on whether the portable probe is ready for the next phase. Report Vast vs. OpenRouter similarities and differences without conflating transport, host configuration, or different reference traces. Do not run frontier models as part of this handoff.
