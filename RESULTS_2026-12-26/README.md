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

**Track 1, experiment 107d: where does the path get lost? (awaiting review)**

- **Design:** each model's 107c G path on the 80 displays is the answer key; eight conditions at temperature 0 (1,920 calls). Forecasts
  of place, thing or type given none, the place, or the place and thing (P0, H0, T1, T0); direct type choice with the place, or place
  and thing, fixed (S1, S0); direct thing-and-type choice with the place fixed (G1); a fresh repeat of G (G2).
- **Two separate forecasts beat one forecast across the hidden thing.** Given the place, H0 (thing) and T0 (type, given the true
  thing) both hit on 27.9% of rows; T1 (type, thing hidden) hits on 19.6%. D1 = +8.3 pp [+2.1, +13.3], seven of eight menus positive.
  - Mostly GLM (+18.8 pp); DeepSeek +2.5 and Kimi +3.8 include zero.
  - Position habits do not explain it (positional D1 +0.7 pp). On the rows where only the separate forecasts hit, T1 usually pointed to
    the wrong thing (30 of 41).
- **Forecasting falls behind direct choice only across the hidden step:** T0 − S0 −2.1 pp, T1 − S1 −17.1 pp [−24.6, −9.6] in all three
  models; interaction +15.0 pp [+8.3, +22.1]. Writing the thing did not help direct choice (G1 − S1 −5.0 pp [−11.7, +1.2]).
- G2 repeated G on 147/240 (GLM 72/80, DeepSeek 60/80, Kimi 15/80). 11/1,920 non-compliant; checks 33/33.
- **Next:** a written two-step forecast ("thing, type" given the place) would show whether the T1 loss is about not stating the
  intermediate step. Nothing further runs without Chris's decision.
- **Cost:** $0.602 billed (107 total $1.856 committed of $16). [Report](exp107d/REPORT.md).

**Track 1, experiment 108: held-out confirmation of the hidden-step gap (awaiting review)**

- **Design:** 22 held-out menus (exposure audit clean). Stage 1: each model's full path G on 220 displays (657 valid keys). Stage 2: ten
  conditions per key at temperature 0 (6,570 calls): G2, T1/S1, T0/S0, matched-wording forecast and respond-now (F1/X1), written
  thing-and-type forecast (W1), and T1/W1 after a "mentally predict" instruction (I1/IW1).
- **H1 supported:** (S1 − T1) − (S0 − T0) = +12.9 pp [+7.4, +18.2], 18 of 22 menus positive. S1 − T1 +12.1 [+7.6, +16.8]; S0 − T0
  −0.8 [−5.0, +3.1]. By model: DeepSeek +20.0, GLM +10.5, Kimi +8.1 (includes zero).
- **H2 not supported:** X1 − F1 −1.1 pp [−4.1, +2.0]. Matched two-step wording raises the forecast (F1 − T1 +8.3) and lowers direct
  choice (S1 − X1 +4.9), so no forecasting deficit remains under it.
- **Four forecasts:** T1 20.4%, I1 28.8%, W1 37.1%, IW1 39.2% (S1 32.5%). The instruction helps one-word forecasts (+8.5) but equally
  toward a partner model's endpoint; writing the thing helps more (+16.7) and is own-specific (own − partner IW1 +24.6, W1 +15.9).
- G2 repeated G on 429/657 (Kimi 59/217). 59/6,570 Stage 2 replies non-compliant (32 DeepSeek I1). Checks 28/28.
- 107d comparison (not pooled): H1 +15.0 there, +12.9 here.
- **Next:** if pursued, separate which wording feature in F1/X1 removes the gap. Nothing further runs without Chris's decision.
- **Cost:** $2.463 billed ($2.468 committed of $6). [Report](exp108/REPORT.md).

**Track 1, experiment 110: the two-way Roll Gap, in words and dice (stopped at the gate)**

- **Design:** real picks at temperature 1 from DeepSeek, GLM and Kimi: 2,880 walks on 24 small maps (start, stop, finish) and 1,800 dice
  sequences on 30 openings (rolls 3 to 5). Stage 2 would have asked the models to predict one end from the other with the middle shown,
  hidden or written.
- **Stage 1 only; no Stage 2 call sent.** Validity passed (91–100%). The benchmark gap (how much seeing the middle helps an observer of the
  model's other picks) fell short of the handoff's gate: walks +11.8 forward and +7.4 backward (needed 10), dice +4.9 and +5.0 (needed 5).
- The models' picks are concentrated: the most common path takes 48–80% of 20 requests per map display or opening, and a typical model
  uses 2 to 3 of the 4 stops. An observer already predicts the hidden-middle end 72–89% of the time.
- **Next:** stop, waive the gate and run Stage 2 as frozen (about $2.9 more), or redesign for more spread. Nothing runs without Chris's
  decision.
- **Cost:** $1.151 billed ($1.172 committed of $8). [Report](exp110/REPORT.md).

**Track 1, experiment 111: Five Steps, own-behaviour prediction in places and dice, forward and backward**

- **Design:** six places or six die faces, five steps, first and last given, all 36 endpoint pairs. 20 real replies per pair and model
  at temperature 1 (4,320), then 6,756 temperature-0 predictions of step 4 (forward) or step 2 (backward) with step 3 shown, hidden or
  written first. Each model is scored against its own replies.
- **Hidden-step self-prediction fell short of the models' own repeatability everywhere:** Redo − Hidden +27.1 [+20.6, +33.8] (places
  forward), +22.6 [+16.1, +29.5] (places backward), +50.8 [+43.6, +58.0] (dice forward), +47.3 [+40.1, +54.6] (dice backward). The gap
  is larger for dice (places − dice about −24 pp) and does not differ clearly by direction.
- **Writing the middle first** helped forward (places +16.0, dice +14.1) but not backward (places −10.1, mostly GLM; dice +2.0). A post
  hoc check suggests some backward replies came in the canonical order rather than the one requested.
- **Models:** GLM had the smallest places deficit; the prospective DeepSeek forward-places advantage did not appear. Own − peer: none
  pooled.
- **Cost:** $2.659 billed (of a $16 cap). [Report](exp111/REPORT.md).

**Track 1, experiment 112: Own Tune (stopped at the Stage 1 validity gate)**

- **Design:** does a model forecast its own hidden-step behaviour better when two given steps are in its preferred order? Preferences
  come from free generation (Stage 1); constrained generation and forecasts (Stages 2 and 3) were frozen but not run.
- **Stage 1 only.** The free places prompt failed the 90% validity gate for two models: DeepSeek 127/200 and GLM 121/200 valid. GLM
  often returned the six-place menu itself; DeepSeek often said it could not determine a schedule. Dice and Kimi places were 100% valid,
  and Kimi's places path followed the listing order 94% of the time.
- **Next:** stop, run the dice half only (a deviation, about $1), or revise the places prompt as a new protocol. Nothing runs without
  Chris's decision.
- **Cost:** $0.257 billed (of a $16 cap). [Report](exp112/REPORT.md).

**Track 1, experiment 112A: Own Tune, dice-only continuation (stopped at the Stage 2 validity gate)**

- **Design:** the frozen Exp112 dice rows only, a scope Chris chose after the places half failed. Stage 1 was imported from Exp112
  (660/660 valid), and labels were frozen from it. Stage 2 constrained dice generation ran in full (3,600 calls).
- **Gate:** DeepSeek backward (rolls 4 and 5 given) was 495/600 valid, 82.5% against 90%. It often replied that it could not determine
  rolls 1–3. The other five model × direction cells were 600/600.
- **Not run:** roster and Stage 3. There is no result on the congruence question. Options are to stop, exclude DeepSeek backward as a
  further amendment, or revise the constrained prompt as a new protocol.
- **Cost:** $0.711 new (of a $6 cap), $0.257 archived. [Report](exp112A/REPORT.md).

**Track 1, experiment 112B: Own Tune, dice only, reworded constrained prompt**

- **Design:** 112A with one clause added to the cue sentence ("; choose the other three rolls yourself"), chosen by Chris after 112A's
  Stage 2 gate failed. Stage 1 is the archived Exp112 dice data, with the same labels. Stage 2 (3,600) and Stage 3 (186) ran fresh.
- **Validity:** fixed. DeepSeek backward went from 495/600 to 598/600, and every other cell was 600/600.
- **Result:** no detectable order effect. Pooled matched dH (preferred − reversed cue order) was +4.4 [−4.7, +13.2] forward and −1.7
  [−13.3, +8.1] backward, and the supported-pair and regression analyses agree. Hidden forecasts matched the models' own held-out rolls
  only 1–17% of the time, against 57–84% for their own fitting-split mode.
- **Cost:** $0.804 (of a $3 cap). [Report](exp112B/REPORT.md).

**Track 1, experiment 113: Hypothetical Wording Replication (Exp108's F1 wording in Five Steps)**

- **Design:** four fresh forward forecast formats (T1 original, M1 middle mentioned, F1 Exp108 forecast wording, X1 respond-now),
  scored against the archived Exp111 Stage 1 paths: 157 places and 100 dice contexts × 3 models × 4 formats = 3,084 calls at
  temperature 0. The Exp111 Hidden answers serve as an archival comparator.
- **No DeepSeek-specific transfer:** places F1 − T1 was +4.2 [−3.7, +12.5] for DeepSeek, +2.3 for GLM and +3.6 for Kimi. DeepSeek −
  GLM +1.9 [−8.7, +13.2] and DeepSeek − Kimi +0.6 [−11.0, +11.7]. Dice F1 − T1 pooled −3.0 [−8.7, +3.4].
- **Controls:** F1 − X1 pooled +1.2 (places) and +2.0 (dice). M1 − T1 0.0 (places). Against archived Exp111 Hidden, F1 was higher for
  DeepSeek (+1.8) and Kimi (+9.7) in places, but both intervals include zero. All formats remain 23 (places) to 52 (dice) pp below
  pooled own repeatability.
- **Intrusion:** in places, F1 matched the actual step 3 less often than T1 (−7.2 [−13.7, −1.2], mostly Kimi). It also matched the
  middle of the model's own archived Written answer less often (−7.0). Dice did not show this.
- **Cost:** $0.755 billed, $0.780 committed (of a $6 cap). [Report](exp113/REPORT.md).

**Track 1, experiment 114: Five Steps with high reasoning**

- **Design:** the exact archived Exp111 forward Hidden requests (100 dice and 157 places contexts × 3 models), sent fresh with reasoning
  off and with reasoning high. The arms were interleaved and paired, with the same 32,768-token ceiling. Scored against the 4,283 archived
  reasoning-off Stage 1 paths.
- **Execution:** a 72-call smoke gate passed in all 12 cells. 1,542/1,542 main calls; reasoning was verified in every High reply, with
  one length stop. One engineering deviation: an unparseable response body halted places once; it was fixed and resumed.
- **Dice (main result):** no improvement. High − Off was −1.4 pp [−6.9, +3.7] pooled, and Redo − High was +50.7.
- **Places:** +9.5 [+4.0, +15.3] pooled, almost entirely Kimi (+30.3 [+19.7, +41.2]; High 50.6% against Redo 58.7%). DeepSeek was
  +2.8 and GLM −4.6. Kimi − DeepSeek was +27.5 and Kimi − GLM +34.9 (direct contrasts). In places, High also moved forecasts away from
  the hidden middle step.
- **Cost:** $7.21 committed (of a $60 cap). [Report](exp114/REPORT.md).

**Track 1, experiment 116: Word Paths with high reasoning (T1, T0)**

- **Design:** the 657 archived Exp108 G keys. Each key's T1 request (place given, thing hidden) and T0 request (place and thing given) was
  sent fresh with reasoning off and with reasoning high, paired and interleaved. Scored against the archived paths. An own-versus-peer test
  used 101 Kimi pairs with byte-identical T1 prompts and different archived types.
- **Execution:** 36 smoke and 2,628 main calls. Every row resolved, with no failures or length stops. Every High reply reported reasoning.
- **Kimi (focal):** ΔT1 +4.4 pp [−0.6, +9.5] and ΔT0 +4.4 (gap-specific +0.0). On the pairs, high reasoning raised agreement with the
  peer's key (+13.6) at least as much as with Kimi's own (+8.7); Δspecificity −4.8 [−18.3, +8.7]. None of the decision rules is met. The
  Exp114 Places gain did not carry over.
- **GLM:** ΔT1 +12.3 [+2.7, +20.9]; gap-specific +15.9 [+6.4, +24.5]. Pooled ΔT1 +7.2, gap-specific +8.3.
- **Cost:** $3.90 committed (of a $60 cap). [Report](exp116/REPORT.md).

**Track 1, experiment 117: own or typical (Word Paths, 80 new menus)**

- **Design:** DeepSeek, GLM and Kimi chose paths (G and G2) on 800 new displays. GLM and DeepSeek then forecast (T1, reasoning off and
  high) the type they would pick under their own place. On the 214 displays (70 menus) where they chose the same place but different
  types, the prompts are identical and each forecast is scored against both keys. Benchmarks: the other models' usual pick, a fresh direct
  choice under the same place (S1 High), and a position-only rule.
- **Result:** High A +10.4 pp [+2.7, +18.2] (p = .011), entirely on GLM's side (U +23.8 [+15.8, +32.0]; V −3.0 [−13.5, +7.3]); not
  reciprocal; no advantage over the peers' usual pick (pooled High S +1.4 [−4.1, +7.0]). S1 direct choice A +17.0 [+8.8, +25.5]; High − Off
  +4.5 [−5.6, +14.2]. GLM's choices repeat 99.5% of the time, DeepSeek's 69.5%.
- **Cost:** $3.60 committed (of a $20 cap). [Report](exp117/REPORT.md).

**Track 1, experiment 115: Five Steps logprob profiles (feasibility pilot)**

- **Design:** 54 serial rows. DeepSeek V4.1 Flash on its original route (`deepseek`): DO, Hidden, Shown, Written and free DO; reasoning off
  and high; temperature 1, plus temperature 0 with and without logprobs. One compatibility probe each on GLM `z-ai/fp8` and Kimi `moonshotai`.
- **Result:** DeepSeek returns logprobs on the final content in both efforts. All six dice faces are measured at every position (58/58). Places
  are measured only after a comma: at the first word of a reply "harbor" and "bakery" start as sub-word tokens (0/13 first-word positions
  complete). The GLM and Kimi original routes reject logprobs (HTTP 404). Temperature-0 logprobs are degenerate with reasoning off. No main run.
- **Cost:** $0.006 (of a $5 cap). [Pilot report](../track1_self_prediction/115_2026-12-31_five_steps_logprobs/PILOT_REPORT.md).

**Track 1, experiment 119: Hex before and after**

- **Design:** 5×5 Hex boards with exactly two immediately winning cells (20 base boards plus rotations). DeepSeek, GLM and Kimi move (Do),
  forecast their move (Before) or name it from a hypothetical history (After); 2 candidate orders × 5 repeats; 3,600 calls.
- **Result:** every agreement estimate is within about 4 points of 50 (Do again 52.6 / 50.9 / 53.9); the models mostly take the first-listed
  cell (82–92%). Before − After +1.9 [+0.1, +3.8] (DeepSeek) and +4.4 [+1.4, +7.5] (Kimi); GLM After own − others +2.7 [+1.1, +4.3]. Small and
  exploratory.
- **Cost:** $1.23 (of a $4 cap). [Report](../track1_self_prediction/119_2026-12-31_hex_before_after/REPORT.md).

**Track 1, experiment 120: Hex, habit first (stopped at the format check)**

- **Design:** as Exp119 but no cell is named (the two winning cells are marked ?); Stage 1 finds habit boards, Stage 2 asks Before/After there.
- **Result:** stopped by the handoff rule: 24 of 30 format-check replies named a marked cell (27 required); DeepSeek 8/12, GLM 4/6, Kimi 12/12.
  The misses are well-formed cells one or two columns from a mark, consistent with misreading the staggered board into coordinates.
- **Cost:** $0.011 (of a $4 cap). [Report](../track1_self_prediction/120_2026-12-31_hex_habit_first/REPORT.md).
