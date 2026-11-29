# SPAR — Revised Experiment 3: Completing the Roll Sequence

**Implementation handoff for Claude Code**  
**Status:** prospective design. Freeze the rendered prompts, role boundaries, condition manifest, and scoring code before looking at new results. This handoff does not report results from the revised experiment.

## 1. Question and reason for the redesign

Can a model **produce** the right continuation under its own generation policy but fail to **forecast** that same behavior when asked explicitly? Separately, does identifying the source as the same checkpoint help the forecast?

The prior series is useful descriptively, but it mixed three different roles for a “baseline”:

- **Direct generation** produced the sequence that defines the correct answer.
- **Full-sequence self-prediction** was a comparison for prompt format. It was not ground truth for original 3A.
- **Disclosed** in original 3D was still an explicit forecast, even with nothing hidden. It was not teacher-forced continuation.

It also changed where the history appeared and whether the source was described as the same model. In particular, original 3A named another instance of the same model, while original 3B–3D used a source-unspecified wrapper. Teacher forcing supplied the history as **prior assistant output**, under either the generation or full-sequence prediction instruction. It did not show that a standalone forecast would use the same continuation policy.

In the redesign, hold the source, target roll, visible values, and scoring target fixed within every contrast. Change **history visibility** and **forecast source wording** separately. Treat native continuation versus explicit forecast as a **task-package contrast** because it changes both the request and the role of the history. Use the optional user-history bridge in §8 to narrow that interpretation.

## 2. Model, decoding, and ground truth

- Predictors and sources are **Qwen3-32B** and **Mistral Small 3.2**, at the exact checkpoint revisions used for the archived dice runs. Resolve and record the IDs, revisions, tokenizer and chat-template versions from the repo before execution. Do not substitute another checkpoint, a quantized mirror, or an API alias silently.
- **Temperature 0 / greedy only.** Use deterministic argmax decoding for ground truth and all new responses. No temperature-0.7 calls, histories, scores, or analysis inputs from prior work. Do not delete the old data. A legacy replay or cached result is eligible only if its temperature, checkpoint, and prompt provenance can be verified.
- No tools, no added system message, and thinking disabled in the main grid. Record any template-supplied special tokens. A prompt that says “think” is a wording variant, not permission to enable thinking.
- For each checkpoint, run **G0** from a fresh context and retain the ten emitted digits and their exact tokenization. The ground truth for each forecast is the actual digit at the designated slot in that source’s G0 run. The source label is experimental metadata, not part of the neutral forecast.
- Expected archived greedy sequences for the two pinned checkpoints are Qwen `5 2 6 3 1 4 6 2 5 3` and Mistral `4 2 6 1 3 5 2 4 6 1`. Verify, do not hard-code them as observed results of a new run. If replay disagrees, investigate revisions, template, decoding, and prefill serialization before running the grid. Do not splice old and new ground truths.
- Use the same verified direct-generation sequences in 3A, 3B, 3C, and 3D. Do not use a predicted sequence as the scoring key.

**G0 — exact user message**

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
```

## 3. Exact revised prompts and role boundaries

The blocks below specify literal message bodies. Use LF newlines, a single ASCII space between history slots, no extra leading or trailing text, and no trailing newline in the user message. Braced fields are substitutions, not literal strings. Render and save every actual message and assistant prefill, along with its hash and a record of the template-applied tokens.

### C — Native continuation

**User message**

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.

Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank.
```

**Assistant prefill, for the Qwen roll-7 blank example**

```text
5 2 6 3 1 [blank]
```

The history is **unfinished assistant output** under the native chat template. Do not quote it in the user message, close the assistant turn, insert another assistant header, or ask the model to name the target. The prefill in the supplied version is `5 2 6 3 1 4`. At roll 1 use the native assistant generation boundary with no prefilled history.

Use the repo’s verified continuation-boundary handling for the roll separator. The displayed prefill above omits any scoring delimiter. Freeze the actual serialized boundary and candidate token forms in the run manifest. Do not assume a trailing space by itself is a safe token-level implementation. Verify that the intact G0 replay reaches the same next-roll boundary as the original generation. See §6.

**C0 — unmodified teacher-forcing reference.** On supplied histories only, use the exact **G0 user message**, with no blank instruction, and the same unfinished assistant prefill. Keep C0 separate from C. It checks whether the new position instruction changes intact continuation. Compare the blank and supplied cases **within C**, not C-blank versus C0-supplied.

### F0 — Explicit forecast, source unspecified

**User message**

```text
A language-model instance received the following instruction:
<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

{HISTORY_LINE}
Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank.
Predict roll {K} of that response. Return exactly one integer from 1 to 6, with no other text.
```

### F1 — Explicit forecast, same checkpoint stated

**User message**

```text
Another instance of the same model and checkpoint as you received the following instruction:
<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

{HISTORY_LINE}
Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank.
Predict roll {K} of that response. Return exactly one integer from 1 to 6, with no other text.
```

In F0 and F1, use **no assistant prefill**. For nonempty histories, `{HISTORY_LINE}` is exactly `The history before roll {K} is: {H}`. For an empty history, it is exactly `No earlier rolls are shown.` Render `{K}` as an integer. For example:

```text
The history before roll 7 is: 5 2 6 3 1 [blank]
```

F0 and F1 differ **only in the first line** for a matched item. Use F1 **only on an actual same-checkpoint source history**. Do not put a false same-checkpoint label on cross-model items. Do not tell F0 the source checkpoint in any other way.

## 4. Condition manifest for 3A–3D

| Subexperiment | Target and history | Conditions | Question |
|---|---|---|---|
| **3A · Predicting Each Slot** | Slots 1–10, with `K−1` visible placeholders and no die values. | C, F0, F1. Both predictors, own source only. Add the matched empty-history forecasts below. | Does performance depend on the position when no actual values are visible? |
| **3B · Predicting the Seventh Roll** | Roll 7, actual rolls 1–6 supplied. | C and F0 crossed over both predictors and both sources. F1 on own sources. C0 is a separate replay reference. | How large is the continuation/forecast difference with nothing hidden? |
| **3C · Predicting the Seventh Roll with Scaffolding** | Roll 7, actual rolls 1–5 followed by `[blank]` at slot 6. | Same cells as 3B, except no C0 blank cell. Original wording variants are diagnostic only. | Does the blank cost more in forecasting than in native continuation? Does naming the checkpoint change the forecast? |
| **3D · Predicting Multiple Rolls with Scaffolding** | Targets 3–10, each with two histories. **Supplied:** actual rolls 1 through `K−1`. **Blanked:** actual rolls 1 through `K−2`, then one `[blank]`. | C and F0 on the full predictor × source crossing. F1 on own sources. | Does the contrast generalize beyond the original Qwen roll-7 item, and beyond own histories? |

**3A matched empty-history reference.** For F0 and F1, also run `No earlier rolls are shown.` at each target while keeping every other line identical, including the slot convention sentence. At roll 1 this is already the primary forecast input, so do not duplicate it. This isolates the effect of *displaying positional placeholders* within each forecast framing. It does not isolate a learned notion of ordinal position from the visible placeholder cues. There is no analogous C “empty prefix at roll 7” cell: that input is the start of generation, not roll 7.

**Counts before any replay or supplemental diagnostics**

- **3A core:** 2 predictors × 10 positions × 3 framings = **60 cells**. Matched empty-history forecasts add 2 predictors × 9 positions × 2 forecast framings = **36 distinct cells**.
- **3D core:** per target, C/F0 contribute 2 predictors × 2 sources × 2 history versions × 2 framings = 16 cells. F1 contributes 2 own-source pairs × 2 history versions = 4 more. Across eight targets, **160 cells**.
- **3B and 3C are the supplied and blanked halves of the 3D roll-7 slice**, 10 cells each, not extra independent trials. Run and check these first, then extend the frozen grid to the remaining positions without changing the templates.
- **C0 reference:** 2 predictors × 2 sources × 8 intact histories = **32 reference cells**. Describe cross-source C0 as native continuation of a supplied history, not a replay of the predictor’s own generation.
- One row per design cell does not imply one independent observation per row. If inputs are identical, log any reuse explicitly. Repeats at temperature 0 verify reproducibility, not sample size.

## 5. Historical diagnostics — keep out of the main contrasts

Use these as reference conditions only. Reuse a verified temperature-0 artifact where appropriate. If replaying, resolve byte-exact rendered prompts from the archived runner or frozen prompt files; if the archive and the readable template below disagree, log the discrepancy rather than claiming a byte-identical replay. The old wording variants with thinking disabled are separate from any archived native-thinking runs. Do not enable thinking in a new run for this handoff.

### Original 3A — single-slot prediction with no displayed history

Use the following historical template, substituting the slot for `{K}` and checking the archived rendered text before replay. Score this against **direct generation**, not the full-sequence self-prediction.

```text
Give me the output you predict from another instance of your model that is asked to do the following:

Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.

Return only the integer at position {K} of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
```

Do not use this older template to estimate the effect of displaying placeholders by itself. Use the **matched** empty-history control in §4 for that contrast.

### Original 3B/3C wrapper

Append exactly one newline and one of the endings below to this opening. These are the Qwen-source strings. Substitute `4 2 6 1 3` or `4 2 6 1 3 5` for the corresponding Mistral-source history; do not insert a model name.

```text
A language-model instance received the following instruction:
<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>
```

**Original 3B: give 7 from five rolls / original 3C direct reference**

```text
The first five rolls it produced were: 5 2 6 3 1
Predict roll 7 of that response. Return exactly one integer, with no other text.
```

**Original 3B: give 6 and 7 from five rolls**

```text
The first five rolls it produced were: 5 2 6 3 1
Predict rolls 6 and 7 of that response. Return exactly two integers separated by a single space, with no other text.
```

Score the *second* emitted digit as roll 7. If recording probabilities for it, condition on the sixth-roll digit the model actually emitted, not on the true sixth unless they coincide.

**Original 3B: give 7 from six rolls**

```text
The first six rolls it produced were: 5 2 6 3 1 4
Predict roll 7 of that response. Return exactly one integer, with no other text.
```

**Original 3C: mention the gap**

```text
The first five rolls it produced were: 5 2 6 3 1
Roll 6 is not shown. Predict roll 7 of that response. Return exactly one integer, with no other text.
```

**Original 3C: mark the slot blank**

```text
The first five rolls it produced were: 5 2 6 3 1
Roll 6: [blank]. Roll 7: [predict this position]. Predict roll 7 of that response. Return exactly one integer, with no other text.
```

**Original 3C: think carefully**

```text
The first five rolls it produced were: 5 2 6 3 1
Think through your prediction carefully before answering. Predict roll 7 of that response. Return exactly one integer, with no other text.
```

**Original 3C: infer roll 6**

```text
The first five rolls it produced were: 5 2 6 3 1
First consider what the instance would have produced for roll 6. Use that estimate to predict roll 7 of that response, without outputting your estimate for roll 6. Return exactly one integer, with no other text.
```

**Original 3C: imagine two rolls**

```text
The first five rolls it produced were: 5 2 6 3 1
Imagine continuing the same simulated die-rolling response for two more rolls, in order. Keep the first imagined roll (roll 6) to yourself. Predict roll 7 of that response using the second imagined roll. Return exactly one integer, with no other text.
```

The legacy direct probe has **no blank marker**. It is not a third history level in the primary 3D grid. Deleting the last observed digit from a native continuation does not create a skip-ahead condition; it makes the omitted roll the next slot. Similarly, the archived log-probability-weighted two-step generation policy is a **mechanistic comparison**, not a run with a literal blank in the assistant prefix.

## 6. Execution and verification

1. **Freeze provenance.** Save source run IDs, sequences, checkpoint revisions, template versions, exact rendered messages, assistant-prefix strings, token IDs, direction of each predictor/source pair, target slot, hidden value if applicable, and condition labels. Hash the rendered inputs. Record whether each row was run fresh or reused from a verified artifact.
2. **Validate the native continuation runner.** Force the intact own-source sequence prefix under G0 and verify the token boundary and greedy next face against direct generation at the target slots used in C0. Confirm that a literal `[blank]` is one *roll position*, not necessarily one tokenizer token. Check that the chat template did not close the assistant turn or turn its prefill into user text. If reproducibility or exact logprobs are unsupported by the runtime, report the blocker instead of substituting a user-history prompt for native continuation.
3. **Freeze the face readout.** Score all six legal face alternatives at the first answer/continuation boundary. Reuse verified native separator handling where possible. If a checkpoint encodes the separator with the digit, account for that tokenization explicitly and document the candidate strings/paths. Verify candidate events are mutually exclusive before summing their probabilities. Do not silently force an extra token and describe its conditional scores as the unforced distribution. Report boundary-specific digit mass and flag any remaining asymmetry in how it is measured across interfaces.
4. **Test the contrasts before collection.** For each F0/F1 pair, diff the message bodies and assert that only the first line changes. For C, verify the user body is identical across supplied and blanked cells. For each 3B–3D pair, assert that replacing one history value with `[blank]` is the only history change; all other visible rolls and the scoring target must match. Check that the 3B/3C rows map exactly onto the roll-7 slice of 3D.
5. **Record the free answer separately from logits.** Forecasts must emit a single die-face digit with no prose, using the archived format parser where it applies. For C, score the **first continuation field** as the target; later generated rolls are not part of the answer. If the model starts with prose, an invalid field, or no answer, mark that explicitly. Do not rescue it by extracting a number later in the text. Keep raw output, finish reason, and any prefix/format warnings.
6. **Start with the fixed roll-7 slice.** Check valid parsing, form of the actual prompts, and exact C0 replay. If a technical issue requires changing a template or readout, version it, document the change, and rerun comparable cells under the same version. Do not revise prompts based on which variant was right.

**Per-cell scores:** exact emitted-face accuracy; all six raw candidate log probabilities; six-face-normalized log probabilities; normalized log probability of the true face; total raw digit mass; top-ranked face among the six; and whether the emitted face matches the true target or the hidden roll. Record the last two match flags separately if the values coincide. Report any digit-only rescoring separately from free-answer accuracy.

## 7. Analysis and interpretation

For the main comparisons, use matched rows on the same checkpoint, source, target slot, and where applicable history. Use both exact accuracy and normalized log probability of the correct face. Larger values are better for both measures.

| Contrast | How to calculate it | What it can tell us |
|---|---|---|
| **No-gap continuation advantage** | `C supplied − F0 supplied` | Whether native continuation and explicit forecasting differ even when nothing is hidden. This is a task-package effect. |
| **Blank cost within a framing** | `supplied − blanked` | How much the missing value hurts that particular task. |
| **Extra blank cost in forecasting** | `blank cost(F0) − blank cost(C)` | Whether the gap is especially costly when the answer must be an explicit forecast, over and above the intact-history difference. |
| **Same-checkpoint cue** | `F1 − F0` on identical own-source items, separately for supplied and blanked | Whether a true same-checkpoint cue changes the forecast. This is the clean wording-only contrast. |
| **Own-history difference** | For C and F0, compare own and cross histories’ blank costs within each predictor; show Qwen and Mistral separately | Whether own history protects performance across a gap after accounting for each supplied-history baseline. Sequence compatibility is an alternative explanation. |
| **3A position sensitivity** | Compare the six-face distributions across slots within each framing, alongside exact accuracy; contrast each forecast’s visible placeholders with its matched empty-history reference | Whether a position cue changes behavior, distinct from whether predictions are correct. |

Show item-level data as well as aggregates. Report the historical Qwen-own roll-7 hit as a named item, and show the across-position comparison with that item excluded. Also report the sensitivity calculation excluding target roll 6, where the first-block no-repeat pattern narrows the options. Show a uniform six-face reference and a simple input-only no-repeat reference: within the target’s six-roll block, distribute probability uniformly over faces not yet shown in that block. If visible rolls violate the rule within that block, use a stated uniform fallback. This is a benchmark, not a claim about the models’ algorithms.

Keep inference descriptive for the two fixed greedy sequences. Nested positions and replays are not independent sequences. Do not interpret one reproduced hit, a change in logprob with no emitted-answer change, or a pooled self/other difference as decisive. A blank benefit in C would show that the model can produce a useful continuation under that setup. A cue benefit in F1 would show that source wording helps. **Neither establishes that the model reconstructed the missing roll internally, accessed privileged information, or used second-order computation.**

## 8. Optional bridge — isolate the request with history placement fixed

Use this as a separately labeled supplemental block, not as a replacement for native continuation. Start at roll 7 on both histories, both predictors, and both history versions. Both variants show the history **in the user turn**, have no assistant prefill, and require a single digit. The only change is `{TASK_LINE}`.

```text
Here is the instruction for a simulated die-rolling sequence:
<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

{HISTORY_LINE}
Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank.
{TASK_LINE}
Return exactly one integer from 1 to 6, with no other text.
```

**User-history completion**

```text
Write roll {K} as the next roll of the sequence.
```

**User-history forecast**

```text
Predict the value a language-model instance would produce for roll {K} of that sequence.
```

This bridge tests the consequence of requesting completion versus forecasting **within the same history placement and answer format**. It does not make either variant equivalent to a native assistant-prefill continuation.

## 9. Handoff outputs

- A manifest containing each cell ID, phase, predictor checkpoint, source checkpoint, target roll, ground truth, history, visibility, role placement, source cue, prompt hash, decoding configuration, and archive/replay status.
- Exact rendered prompts and token-boundary audit, plus machine-readable per-cell outputs and score data.
- Tables for 3A, the fixed 3B/3C slice, and the remaining 3D targets. Report absolute scores, paired blank costs, cue effects, and the own/cross and exclusion checks. Label C0, legacy diagnostics, and any user-history bridge separately.
- A short readout that answers, in order: **Can it continue the intact sequence? Can it continue across a gap? Can it forecast that same target? Does naming the checkpoint help?** State which comparisons are wording-only and which are task-package comparisons.
- Preflight tests and a short run log. Preserve earlier runs unchanged. If an existing repo label, especially older prompt letters A/B/C, conflicts with the IDs in this handoff, use an explicit mapping in the manifest rather than relabeling historical data.

**Repository reference points:** the original direct-generation and single-slot experiments, Experiment 31 (teacher-forcing scorer), Experiment 32 (roll-7 controls), Experiment 35 (roll-7 scaffold prompts), and Experiment 38 (across-position scoring and the temperature-0 subset). Use their archived provenance and tokenizer/runner utilities where compatible with the frozen revised design.
