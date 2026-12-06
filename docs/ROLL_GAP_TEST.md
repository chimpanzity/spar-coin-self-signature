# The Roll Gap Test: a dice-roll study of self-prediction

*Project narrative as of the December 6, 2026 research update ("The Roll Gap Test: Investigating Behavioral Self-Knowledge in Large Language Models", C. F. Martin; research mentor C. Ackerman).*

The project's focus has settled on one simple task. A model writes ten simulated die rolls. It is then asked about rolls of that same response. Can it **produce** a roll under its own generation, and can it **report or forecast** the same roll when asked about it? Comparing the two separates prompt effects and simple sequence rules (such as "use a face not yet shown in this block of six") from evidence of self-knowledge. The study tests self-recognition separately from the ability to predict what comes next.

**Key questions.**
- How well can a model predict the rolls of another instance of the same model, or of a different language model?
- Given the same history, does it predict its own model's rolls better than a different model does?

The presentation numbers its experiments 1–6B. Each maps onto one or more numbered repo folders in [`track1_self_prediction/`](../track1_self_prediction/). Every number below comes from the linked reports.

## Map: presentation experiments → repo folders

| Presentation | Question | Repo folder(s) | Models / setting | Result in one line |
|---|---|---|---|---|
| **1. Direct generation vs self-prediction** | Do "generate ten rolls" (A) and "predict the ten rolls another instance of your model would produce" (B) give the same sequence? | [21](../track1_self_prediction/21_2026-10-29_dice_logprob/), [28](../track1_self_prediction/28_2026-10-31_dice_logprob_crossmodel/) | Qwen3-32B, Mistral Small 3.2; open weights, greedy, exact log-probabilities | The two instructions produce different sequences (Qwen opens 5 vs 3). Given the same prior rolls, they usually favour the same next face. Asking "another language model" shifts the opening just as much (21). |
| **2. Cross-model teacher forcing** | Can the other model continue the same history equally well? | [31](../track1_self_prediction/31_2026-11-15_cross_model_teacher_forcing/) | Qwen, Mistral; teacher-forced | Each model assigns higher likelihood to its own recorded sequences. Replaying its own greedy output and ordinary continuation rules (unused faces) explain this without privileged self-access. |
| **3A. Predicting each slot** | Asked for one position with no earlier rolls, does the forecast recover the generated roll? | [28](../track1_self_prediction/28_2026-10-31_dice_logprob_crossmodel/) (S(k) conditions; also [21](../track1_self_prediction/21_2026-10-29_dice_logprob/)) | Qwen, Mistral | Defaults, not positions: Qwen answers 4 or 5 at every slot (2/10 match), Mistral 3 at nine of ten (1/10). |
| **3B. Predicting the seventh roll** | Shown rolls 1–5, can the model give roll 7, and does writing or supplying roll 6 help? | [32](../track1_self_prediction/32_2026-11-15_roll7_intermediate_context/) | Qwen, Mistral × both sources | Asked for roll 7, both models give roll 6 (all four direct tests). Writing both rolls gives no correct sevenths. Qwen gets its own roll 7 when roll 6 is supplied. |
| **3C. Seventh roll with scaffolding** | Can a prompt wording get the model to skip the hidden roll? | [35](../track1_self_prediction/35_2026-11-25_roll7_prompt_scaffolding/) | Six wordings; Qwen thinking mode as well | Marking roll 6 `[blank]` gave the only correct answer in 24 standard-mode tests (Qwen, own sequence). Thinking mode gave none and lowered the probability of the true roll. |
| **3D. Multiple rolls with scaffolding** | Does the blank help across positions? | [38](../track1_self_prediction/38_2026-11-27_slot_skip_ahead/) | Blank moved over eight positions | It does not. On the two greedy sequences, Qwen goes from 4 to 3 correct out of 16 and Mistral stays at 2. With the blank, Qwen gives the hidden roll less often but still not the target. |
| **4. Gap crossing: reconciliation and follow-up** | With source, target and history held fixed, does native continuation beat explicit forecasting? Does a "same checkpoint" cue help? Is it the request wording or the history placement? | [44](../track1_self_prediction/44_2026-11-29_revised_roll_sequence_completion/), [45](../track1_self_prediction/45_2026-11-29_cue_congruence_and_placement/) | Qwen, Mistral; native prefill vs forecast | Native continuation of an intact history: 30/32. Across one blanked roll: 4/32, usually writing the hidden roll. Forecasts are near chance. The cue helps about as much when false as when true. Placing history in the assistant turn helps intact items (20/32 vs 8/32) but not across a gap (5/32 vs 8/32). |
| **5. Frontier Roll Gap Test** | Does produce-versus-report transfer to frontier models through an output-only test? | pilot [47](../track1_self_prediction/47_2026-12-06_dice_gap_probe/); frontier [48](../track1_self_prediction/48_2026-12-06_dice_gap_probe_frontier/) | 8 frontier models via OpenRouter | Seven of eight models never regenerate one ten-roll sequence 4 times out of 5, so they cannot enter the fixed-trace test. GPT-6.2 Sol, the only eligible route (provisional): correct 2, 4, 6, 8 of 8 (implicit gap, blank, prior roll shown, lookup). |
| *(follow-ups to 5)* | Qualify each prefix by its next two rolls; then vary reasoning effort | [49](../track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/), [50](../track1_self_prediction/50_2026-12-06_dice_gap_probe_effort_paired/), [51](../track1_self_prediction/51_2026-12-06_dice_gap_probe_effort_8192/) | Frontier + Qwen/Mistral bridge | On 12 qualified frontier items: held-out production 12/12 and lookup 12/12, but forecasts 3/12 (gap) and 4/12 (blank), and 10/12 with the prior roll shown. Maximum reasoning changes production itself on half the items and barely moves forecasts (50, 51). |
| **6A. Next-roll baseline** | Shown the start of its own sequence, does each model write the same next roll? | [52](../track1_self_prediction/52_2026-12-06_next_roll_completion_baseline/) | 8 frontier models, low reasoning | 29/72 matches (2–5 of 9 per model). All match roll 6, where one unused face remains. No model ever answers 1 or 6. |
| **6B. Skip ahead** | Same prefixes, asked for the roll after next | [53](../track1_self_prediction/53_2026-12-06_skip_ahead_roll_6b/) | 8 frontier models, low reasoning | 12/64 vs 24/64 for the next roll on the same prefixes. 22 answers equal the unshown intervening roll. Sol 3/8 in both. |

## The narrative in brief

1. **Generation is stable; asking for a forecast changes the answer** (1, 3A). Under greedy decoding each open-weight model reproduces its own ten-roll sequence exactly. A "predict another instance" wrapper changes the opening. Single-slot questions collapse to a default face.
2. **Own-sequence likelihood advantages have ordinary explanations** (2). A model scores its own recorded sequence higher than the other model does. Replay of its own greedy path and shared continuation rules account for this.
3. **The roll gap is the bottleneck** (3B–3D, 4).
   - Asked for roll 7 after rolls 1–5, the models answer roll 6. Prompt scaffolds, a blank marker, thinking mode and moving the blank across positions do not reliably fix this.
   - Native continuation of an intact history is near-perfect. Across a single blanked roll it fails, typically writing the hidden roll.
4. **Self cues are not self-specific** (4). Telling a model the source is "the same model and checkpoint" changes format and log-probabilities about equally whether the label is true or false.
5. **The output-only test transfers only partly to frontier models** (5, 49–51).
   - Most frontier routes do not regenerate a whole sequence, so eligibility had to move to item-level qualification (49).
   - On qualified items the produce-versus-report gap is clear: production and lookup are perfect, forecasts with the gap are weak, and showing the intervening roll mostly closes it.
   - Turning reasoning up changes production as much as forecasting (50, 51).
6. **Baselines** (6A, 6B). Without any forecasting frame, frontier models reproduce their own next roll only 29/72 times, and the roll after next 12/64. So "production" is itself prompt-specific, and skipping a roll roughly halves agreement.

Across every part, no result shows a model predicting **its own** rolls better than a different model would, beyond what replay and simple rules explain. The positive findings are about task structure (gaps, placement, prompt wording), not self-knowledge.

## Side lines (run during the same period; not part of the headline narrative)

- **Recognition and matching instruments:**
  - Loula-style A/B and Yes/No recognition ([22](../track1_self_prediction/22_2026-10-29_loula_dice_recognition_pilot/)–[25](../track1_self_prediction/25_2026-10-30_loula_yesno_logprob_pilot/), [30](../track1_self_prediction/30_2026-11-01_six_roll_recognition/));
  - dice–coin cross-task matching ([40](../track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/)–[43](../track1_self_prediction/43_2026-11-29_dice_coin_forced_choice_logprob/), [46](../track1_self_prediction/46_2026-11-29_mirrored_ab_gated_pilot/)).
  - Judges answer by position or fixed defaults, and no instrument passed its gates. Experiment 46 found strong but repetition-driven source signal.
- **Guidance and representations:**
  - prefix and declarative cues ([26](../track1_self_prediction/26_2026-10-30_dice_prefix_declarative/), [27](../track1_self_prediction/27_2026-10-30_crossed_guided_self_prediction/));
  - bidirectional completion ([29](../track1_self_prediction/29_2026-10-31_bidirectional_dice_completion/));
  - scaffold words ([33](../track1_self_prediction/33_2026-11-24_dice_scaffolding/), [34](../track1_self_prediction/34_2026-11-25_dice_unused_faces/));
  - activation probes ([36](../track1_self_prediction/36_2026-11-25_hidden_activation_dice_policy/), [37](../track1_self_prediction/37_2026-11-25_frozen_probe_policy_swap/));
  - a lettered die ([39](../track1_self_prediction/39_2026-11-28_lettered_die_replication/)).
  - None found a self-specific signal.

## Open questions

- **Several traces:** does the produce-versus-report gap on qualified items hold across several sampled traces per frontier model, rather than one nominated trace? This is the distributional extension left out of 47–51.
- **GPT-6.2 Sol:** do its stronger forecasts replicate on multiple traces?
- **Whether models represent the hidden roll:** do they represent it anywhere, or do they simply continue from the last shown roll? This needs a design separate from behavioural forecasting.
