# Results, 2026-12-26

**Track 1, experiment 102 (SPAR Story Experiment 1, lightweight pilot): can a model predict the second and third words of its own story
continuation?**

- **Design:** 20 openings × DeepSeek V4.1 Flash 1214, GLM 5.2 and Kimi K3 × 3 fresh calls (generate; forecast word 2; forecast word 3),
  temperature 0, reasoning off.
- **Result: near zero for every model.** Word 2 / word 3 hits: DeepSeek 1/20 and 1/20, GLM 1/20 and 2/20, Kimi 0/19 and 0/19 (Kimi gave
  9 invalid, explanatory forecasts). The informal DeepSeek observation was not reproduced. Many misses were the reply's actual first
  word (exploratory).
- **Cost:** $0.073 of a $2 cap. [Report](exp102/REPORT.md).

**Track 1, experiment 103: does asking about itself help a model predict its first word?**

- **Design:** 40 new openings × DeepSeek, GLM and Kimi × 4 fresh calls: generate; first word "you would output"; first word "a typical
  language model would output"; second word "you would output". Each guess scored against all three writers.
- **Primary: inconclusive.** delta = gap(self) − gap(generic) = +7.2 pp [−0.9, +16.7] (37 openings). Own accuracy +3.6 pp and peer
  matches −3.6 pp, neither distinguishable from zero. Both prompts show an own-word advantage (+14.9 and +7.7 pp). The difference
  disappears on openings where no writer began with "the".
- **Replication: yes, smaller.** Second-word guesses matched the forecaster's own first word more than its peers' (+9.4 pp [+2.1, +17.2]),
  about half the post hoc Exp102 figure. Actual second-word accuracy stayed at 1–2 of 40 per model.
- **Cost:** $0.134 of a $2 cap. [Report](exp103/REPORT.md).

**Track 1, experiment 104: can a model recognize its own first words?**

- **Design:** six fixed pairs of Exp103 story openings × four writer crossings (24 items), each judged by DeepSeek, GLM and Kimi: shown two
  openings and the archived first word of each continuation, answer SAME or DIFFERENT model.
- **Result: no self-recognition.** Primary R (own minus other balanced accuracy, mean of judges) = −8.3 pp: DeepSeek −12.5, GLM +12.5,
  Kimi −25.0. Overall 34/72. Strong response biases (GLM SAME 22/24; DeepSeek DIFFERENT 19/24). GLM's positive R reflects its SAME habit.
  Five of six block contrasts are negative.
- **Cost:** $0.021 billed (plus at most $0.011 for one timed-out, retried attempt) of a $1 cap. [Report](exp104/REPORT.md).

**Track 1, experiment 105: does showing word one help a model forecast word two?**

- **Design:** the 117 archived Exp103 continuations. Each model forecasts the second word of its own continuation with its first word
  shown or blanked. These are compared with the archived `self2` answer (hidden) and a fresh regeneration.
- **Result: rescue.** shown − blank +30.0 pp [+20.8, +39.2] and shown − hidden +30.0 pp [+20.0, +40.0] (40 openings). Accuracy: shown
  34.2%, blank 4.2%, hidden 4.2%, regeneration 71.2%. Items where the model had already named its first word correctly gain as much
  (+33.3 pp). Two Kimi forecasts ran to the token limit (checks 14/15).
- **Cost:** $0.135 of a $1 cap. [Report](exp105/REPORT.md).

**Track 1, experiment 106: does a model know which first words it produces consistently?**

- **Design:** 200 story openings sampled 10 times per model at temperature 1. 48 crossover pairs were selected and 26 confirmed on fresh
  samples. Both models of each pair judged which story gives them the more consistent first word, in self, generic and evidence
  wording.
- **Result: instrument failure.** Only Kimi passed the evidence gate (94%; DeepSeek 56%, GLM 52%), so no pair is eligible.
  - Descriptive, all 26 pairs: above chance +1.9 pp [−2.9, +6.7], self cue benefit −1.0 pp [−8.7, +5.8].
  - GLM answered "A" to 119 of 120 questions.
  - Kimi was 94% with its samples shown but 53% when asked about itself.
- **Cost:** $1.686 committed ($1.663 billed) of a $5 cap. [Report](exp106/REPORT.md).

**Track 1, experiment 107: Word Paths pilot, Stage A (awaiting review).**

- **Design:** eight fixed menus (3 places, 9 things, 27 types). DeepSeek, GLM and Kimi each made 20 fresh choices per menu in five tasks:
  place alone, thing alone, type alone, two levels, full path. Temperature 1, with rotating display orders.
- **Result: no stable full paths.** S = D = F = 0 of 8 menus. The best Step 5 path recurred 9/20 against the 14/20 rule. Standalone
  places were often stable, types never.
  - Favorites shift strongly once embedded in a path (type 3→5 excess TV +0.29 in 24/24 units).
  - Adding types barely moves the place (−0.02).
  - 2/2,400 invalid replies; no position share ≥ 60%.
- **Next:** the recommendation is to revise the target definition, for example temperature-0 targets, before any B/C or E. Nothing
  further runs without Chris's decision.
- **Cost:** $0.424 of a $16 ceiling. [Report](exp107/STAGE_A_REPORT.md).

**Track 1, experiment 107 follow-ups: do a fixed display or a smaller menu give stable full paths? (awaiting review)**

- **Design:** Step 5 only on the same eight menus. DeepSeek, GLM and Kimi each made 20 fresh calls per menu in four conditions: 27-path
  or 8-path (seeded pruned) menus, each with one fixed display or ten rotating orders. Temperature 1, 1,920 calls.
- **Fixed display alone: no.** 0 of 24 ternary cells reached 14/20 (best 13/20), although a fixed display concentrated choices
  (+11.9 pp [+3.8, +19.8] on the modal share).
- **Smaller menus: modestly.** With 8 paths, 5 of 24 cells were stable with a fixed display and 3 of 24 with rotating displays, against a
  uniform probability of essentially zero.
  - Most stable binary paths are shared by all three models (menus 01 and 20).
  - Binary thing and type choices favor the first-listed option (65% against 50%).
  - 1/1,920 invalid replies; checks 27/27.
- **Next:** the recommendation is distributional scoring rather than single stable targets. Nothing further runs without Chris's decision.
- **Cost:** $0.497 (107 total $0.921 of $16). [Report](exp107b/REPORT.md).

**Track 1, experiment 107c: can models forecast their own Word Paths endpoints? (awaiting review)**

- **Design:** the 80 Stage A Step 5 displays, three models, four conditions at temperature 0 (960 calls). Conditions: forecast the
  final type (T2), forecast the whole path (W), choose only the type (S), choose the path (G). Each reply's type is scored against
  the 959 archived temperature-1 paths: agreement with the model's own archive minus its peers'.
- **Endpoint-only forecasts: no self-specific signal.** Δ(T2) = +0.5 pp [−1.3, +2.3] (own 8.5%, peer 8.0%).
- **Writing the path: a clear one, in forecasting and direct choice alike.** Δ(W) +10.3 pp [+6.2, +14.3], Δ(G) +14.3 pp
  [+12.4, +16.1]; the writing gain is similar in both (interaction −0.9 pp [−4.5, +3.0]) and mostly raises own agreement.
  - The forecast frame did not help: T2 − S −3.1 pp [−5.5, −0.5].
  - W names the model's own G endpoint 31% of the time, T2 13%.
  - Endpoint-only replies lean on the first-listed place (82%) and often name types no model chose in the archive (54%).
  - 1/960 invalid replies; checks 33/33.
- **Next:** end the self-forecasting line here, or test cued forecasts between T2 and W. Nothing further runs without Chris's decision.
- **Cost:** $0.308 (107 total $1.230 of $16). [Report](exp107c/REPORT.md).
