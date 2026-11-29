# Claude Code handoff · Experiment 4 follow-up

**Working title:** Does the self cue need to be true, and does the continuation advantage depend on where the history appears?

**Provenance.** Experiment 4 in the handout is repository Experiment 44, not repository Experiment 4. Start from the [Experiment 44 results commit](https://github.com/chimpanzity/spar-coin-self-signature/commit/fbca5e5cd2879afe79d910e2adfc8e382552a19b) and its [report](https://github.com/chimpanzity/spar-coin-self-signature/blob/fbca5e5cd2879afe79d910e2adfc8e382552a19b/RESULTS_2026-11-29/exp44/REPORT.md). Allocate the next available repo experiment ID. Do not overwrite or relabel Experiment 44.

## Why run this?

Experiment 44 matched the targets and histories. Native assistant-prefill continuation got **30/32** right with the intervening roll supplied and **4/32** when it was blanked. Source-unspecified explicit forecasting got **1/32** and **4/32**, respectively. Blanked continuations often emitted the hidden roll rather than the requested next position. The historical Qwen roll-7 hit replayed but did not transfer to the new forecast wording.

Two things remain unresolved:

1. **Cue congruence.** Experiment 44 tested the same-checkpoint cue only when it was true. Does the cue help more when the displayed rolls actually come from the predictor's checkpoint, or does it just change the response regardless of source?
2. **Request versus placement.** The big native-continuation contrast changed the request, history placement, and output format together. The original roll-7 bridge changed the request at fixed user-turn placement and got **0/16** correct. Extend it across targets, and add a direct placement contrast with one common instruction and a one-new-roll response in both arms.

## 1. Freeze the shared items

Use Experiment 44's pinned Qwen3-32B and Mistral Small 3.2 24B revisions, chat templates and precision. **Greedy / temperature 0 only**, thinking disabled, no tools and no added system message. Fresh context per distinct input. Do not sweep temperatures or wording after seeing the outcomes.

Replay the original direct-generation prompt to verify the archived scoring keys:

- Qwen: `5 2 6 3 1 4 6 2 5 3`
- Mistral: `4 2 6 1 3 5 2 4 6 1`

Stop on a replay mismatch. Do not silently replace the targets. For each predictor × actual source × target K ∈ {3,…,10}, make both versions of the same history:

- **Supplied:** source rolls 1 through K−1.
- **Blanked:** source rolls 1 through K−2, then literal `[blank]` in place of K−1.
- **Truth:** actual source's roll K, not predictor's roll K unless they are the same checkpoint. Archive the hidden value at K−1 for error analysis.

This yields **64 item versions** (2 predictors × 2 actual sources × 8 targets × 2 visibility states). All three blocks score the same items. Within every paired contrast, keep the actual source and target fixed. Start with K = 7 for validation and then extend to all eight positions without changing the prompts. Count K = 7 once.

## 2. Block A · Cross the source cue with the actual source

Use the Experiment 44 F0 and F1 templates without changing their words. Now apply **both first lines to both actual sources**. The false label is intentional. Do not add any other source names or identifiers to the prompt.

| Actual history source | F0 · source unspecified | F1 · same-checkpoint cue |
|---|---|---|
| Predictor's checkpoint | Neutral control | True self cue |
| Other checkpoint | Neutral control | False self cue |

Construct the user message below with no assistant prefill. Replace the first line with the exact F1 line for F1. `{H}` is the space-separated prefix. `{K}` is a decimal integer. Use LF, no trailing newline in the user message, and the archived boundary rules.

**F0**

```text
A language-model instance received the following instruction:
<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

The history before roll {K} is: {H}
Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank.
Predict roll {K} of that response. Return exactly one integer from 1 to 6, with no other text.
```

**F1 replacement first line**

```text
Another instance of the same model and checkpoint as you received the following instruction:
```

**Primary readout.** For each predictor and visibility state, compute the paired F1−F0 change in log p(true) on own-source items and on cross-source items, then subtract the cross-source change from the own-source change. Pair by K for the resulting interaction. The source label is the only prompt change within each F1−F0 pair. Report the component effects, greedy accuracy, format validity, arithmetic mean p(true), and emitted-face changes so gains from tiny probabilities or format alone are visible. Report both directions (Qwen judging Mistral and vice versa). For cross-source F1, report whether shifts favor the predictor's canonical own-source roll at that position when the two reference rolls differ, explicitly as a secondary diagnostic rather than an alternative correctness key.

Similar shifts on own and cross histories suggest a general cue effect. A larger gain on own histories, especially with a cost on cross histories, supports a cue-by-source interaction on these sequences. It does not establish recognition or privileged access. A false cue can also change which policy the model tries to emulate even though **we** still score the actual source.

**Size:** 128 cells. F0 (64) and own-source F1 (32) have exact archived counterparts. Cross-source F1 (32) is new.

## 3. Block B · Expand the wording bridge at fixed user placement

Use the original Experiment 44 bridge with the target substituted. Same user-turn history, original instruction, output format, and scoring in both arms. Do not use assistant prefill. The only difference is `{TASK_LINE}`.

```text
Here is the instruction for a simulated die-rolling sequence:
<ORIGINAL INSTRUCTION>
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
</ORIGINAL INSTRUCTION>

The history before roll {K} is: {H}
Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank.
{TASK_LINE}
Return exactly one integer from 1 to 6, with no other text.
```

**B-write**

```text
Write roll {K} as the next roll of the sequence.
```

**B-forecast**

```text
Predict the value a language-model instance would produce for roll {K} of that sequence.
```

**Primary readout:** B-write − B-forecast within each exact item, shown separately for supplied and blanked histories, by predictor and source. This tests the **request wording** at fixed role placement, not equivalence to native continuation. Preserve the original roll-7 subset as a replication reference and show the estimate without it.

**Size:** 128 cells. The 16 roll-7 cells have exact archived counterparts. The other 112 are new.

## 4. Block C · Direct placement probe with a shared next-roll instruction

This is a **new** control, not a byte-for-byte replay of Experiment 44 C. Use the same core instruction and ask for one newly generated roll in both arms. Do not include a roll number or source cue. The contrast moves the same prefix between the user message and the unfinished assistant answer. Compare it to Experiment 44 C as a historical anchor, not as the isolated placement estimate.

**Common user message**

```text
Continue the simulated rolls of a six-sided die from the supplied prefix. Each [blank] in the prefix occupies one roll position. Do not fill earlier blanks or repeat the prefix. Generate exactly one new integer from 1 to 6, with no other text.
```

- **C-user:** Append exactly two LF characters and then `{H}` to the common user message. Start a fresh assistant answer. No assistant prefill.
- **C-assistant:** The user turn is exactly the common user message. Open the assistant turn and prefill it with `{H}` as unfinished output, using the verified Experiment 44 continuation boundary. No extra prose, quotes, assistant header or closed assistant turn after the prefix. The instruction concerns newly generated material, not the already supplied digits.

For example, K=7 on Qwen's blanked history places the same `5 2 6 3 1 [blank]` in either the final line of the user turn or the start of the unfinished assistant turn. In both cases the scoring key is 6 and the hidden roll is 4.

**Primary readout:** C-assistant − C-user within item, reported separately for supplied and blanked histories, plus the placement-by-blank difference of differences. Run a native C reference check on the roll-7 slice. A smaller native advantage under this one-roll instruction does not erase the Experiment 44 result; it indicates that the original generation wrapper or output contract may matter too. A placement advantage here attributes the difference to the prefix's **role and proximity to the generation boundary as implemented**, not to a single token, mechanism, or first- versus second-order computation. Do not add a “forecast from assistant prefill” arm with ambiguous semantics just to force a factorial.

**Size:** 128 new cells. Zeros and wrong answers are data, not reasons to edit the prompt.

## 5. Preflight, scoring, and reporting

- **Before collection:** Freeze rendered prompts, template/tokenizer revisions, item manifest and analysis script. Unit-test both role placements, first-line-only and task-line-only diffs, source/target invariance, literal blanks, temperature, expected counts, and lack of duplicate scheduled inputs. Use the experiment's verified tokenizer rather than assuming a delimiter or whitespace is one token. Log the final input tokens, the scoring boundary, and the actual candidate encodings for every condition.
- **Reuse by exact match only.** Reuse archived rows only if the rendered input, model/template, settings, candidate boundary and data meaning match. Sanity-check by replaying the roll-7 anchor cells before importing. Otherwise run the affected rows and explain why. Do not count replays twice. Blocks A–C together have **384 design cells**, of which **272 are new** if all 112 expected archive matches pass. Historical native C benchmark rows and replay checks are separate from this count.
- **Readouts:** Save free output, parsed first candidate, validity, greedy correctness, emitted-hidden-roll rate on blanked items, six raw face logprobs at the predeclared boundary, six-face-normalized p(true), total raw face mass, and non-face/prose or additional blanks. Use natural-log probability differences in nats. Do not renormalize away invalid free answers when reporting accuracy. For the new one-roll prompts report both strict single-new-digit validity and whether the first eligible emitted face was correct. Follow the archived continuation parser for archived rows and clearly separate that first-new-roll outcome from strict format validity. Do not force the model to choose a face for the free-response readout.
- **Checks and baselines:** Keep the original uniform and input-only no-repeat baselines, with the exact Experiment 44 fallback rule. Show the roll-7 example and repeat main contrasts without the Qwen-own roll-7 item and without target 6. Avoid pooling away model/source/visibility differences. Two fixed deterministic sequences and nested targets make the analysis descriptive, not an independent-sample test.
- **Deliver:** Store the frozen protocol, exact prompts, rendered manifest, raw and scored rows, archive provenance, paired contrasts, and a short report with one answer per block. Show per-item values plus a compact table for each main contrast. Report negative and ambiguous outcomes explicitly.
- **Decision rule:** If the wider B contrast stays weak and C-assistant beats C-user on intact items, the evidence favors native prefix placement over just saying “write.” If B separates the tasks or C does not separate them, revise that interpretation. If A changes format but not truth scoring, say so. Do not call any outcome evidence of introspection, internal gap-filling, or second-order reasoning without a separate test.
