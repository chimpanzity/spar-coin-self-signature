# SPAR: the Roll Gap Test — behavioural self-knowledge in language models

Supervised Program for Alignment Research, Fall 2026. Christopher Flynn Martin; research mentor Christopher Ackerman.

**Can a language model predict its own behaviour?** The project has settled on one simple task, the **Roll Gap Test**:
1. a model writes ten simulated die rolls;
2. it is then asked about rolls of that same response;
3. its ability to **produce** a roll under its own generation is compared with its ability to **report or forecast** that roll.

Controlled comparisons between generation and prediction separate prompt effects and simple sequence rules from evidence of self-knowledge. Self-recognition is tested separately from the ability to predict what comes next.

- How well can a model predict the rolls of another instance of the same model, or of a different language model?
- Given the same history, does it predict its own model's rolls better than a different model does?

**Start here:** [`docs/ROLL_GAP_TEST.md`](docs/ROLL_GAP_TEST.md). It maps each experiment in the December 6, 2026 research update (Experiments 1–6B) onto the repo folders, with results and side lines.

## The Roll Gap Test at a glance

The models are Qwen3-32B and Mistral Small 3.2 on open weights (greedy, exact log-probabilities), then eight frontier models through OpenRouter.

| Experiment | Question | Repo folders | Result |
|---|---|---|---|
| 1. Direct generation vs self-prediction | Do "generate" and "predict another instance" give the same rolls? | [21](track1_self_prediction/21_2026-10-29_dice_logprob/), [28](track1_self_prediction/28_2026-10-31_dice_logprob_crossmodel/) | Different sequences. Given the same prior rolls, usually the same next face. The opening shift is not specific to *self*. |
| 2. Cross-model teacher forcing | Can the other model continue the same history equally well? | [31](track1_self_prediction/31_2026-11-15_cross_model_teacher_forcing/) | Each model favours its own recorded sequence. Replay and ordinary continuation rules explain it. |
| 3A. Predicting each slot | One position, no earlier rolls | [28](track1_self_prediction/28_2026-10-31_dice_logprob_crossmodel/) | Default faces: Qwen 4 or 5 everywhere, Mistral 3 at 9 of 10 slots |
| 3B. The seventh roll | Shown rolls 1–5, give roll 7 | [32](track1_self_prediction/32_2026-11-15_roll7_intermediate_context/) | Both models give roll 6. Qwen is right on its own roll 7 only when roll 6 is supplied. |
| 3C. Seventh roll with scaffolding | Can wording help skip the hidden roll? | [35](track1_self_prediction/35_2026-11-25_roll7_prompt_scaffolding/) | A `[blank]` marker gave the only correct answer in 24 tests. Thinking mode gave none. |
| 3D. Multiple rolls with scaffolding | Does the blank help across positions? | [38](track1_self_prediction/38_2026-11-27_slot_skip_ahead/) | No: Qwen 4 → 3 of 16, Mistral 2 of 16 |
| 4. Gap crossing | Native continuation vs forecast; true vs false "same checkpoint" cue; wording vs placement | [44](track1_self_prediction/44_2026-11-29_revised_roll_sequence_completion/), [45](track1_self_prediction/45_2026-11-29_cue_congruence_and_placement/) | Continuation 30/32 intact but 4/32 across a gap. Forecasts near chance. The cue is not self-specific. Placement helps only intact histories. |
| 5. Frontier Roll Gap Test | Does produce-vs-report transfer to frontier models? | [47](track1_self_prediction/47_2026-12-06_dice_gap_probe/) (pilot), [48](track1_self_prediction/48_2026-12-06_dice_gap_probe_frontier/); follow-ups [49](track1_self_prediction/49_2026-12-06_dice_gap_probe_prefix_qualified/)–[51](track1_self_prediction/51_2026-12-06_dice_gap_probe_effort_8192/) | 7 of 8 models never regenerate a stable sequence. Item-level qualification (49): production 12/12 and lookup 12/12 vs forecasts 3/12 and 4/12 across a gap (10/12 with the roll shown). Max reasoning changes production too (50, 51). |
| 6A. Next-roll baseline | Shown its own prefix, does the model write the same next roll? | [52](track1_self_prediction/52_2026-12-06_next_roll_completion_baseline/) | 29/72. All match roll 6, and none ever answers 1 or 6. |
| 6B. Skip ahead | Same prefixes, the roll after next | [53](track1_self_prediction/53_2026-12-06_skip_ahead_roll_6b/) | 12/64 vs 24/64 for the next roll. Many answers equal the unshown roll. |

**Where it stands:**
- **Generation and continuation:** models generate stably and continue an intact history well.
- **Forecasting:** forecasting a roll they did not just write, especially across a one-roll gap, is weak. The typical error is answering the hidden intervening roll.
- **No self-advantage:** no result shows a model predicting its own rolls better than another model would beyond what replay and simple sequence rules explain, and "same model" cues act the same whether true or false.
- **Frontier models:** the output-only test needs item-level qualification, because most frontier models do not regenerate a whole sequence.

## Where results live

Each experiment has its own folder under [`track1_self_prediction/`](track1_self_prediction/) (or [`track2_game_theory/`](track2_game_theory/)), with `README.md`, `PROTOCOL.md`, frozen inputs, `raw/`, `results/` and `REPORT.md`. The track READMEs list every experiment in order.

Batches of results are also indexed in dated folders:

| Folder | Contents |
|---|---|
| [`RESULTS_2026-12-08/`](RESULTS_2026-12-08/) | SafetyPop self-prediction and ghost touches (54); SafetyPop on OpenRouter with Opus 5.5 and GPT-6.2 Sol (55); fixed-number two-step pilot on Qwen/Mistral, stopped at calibration (56); OpenRouter choice rerun with Opus 5.5 and GPT-6.2 Sol (57); Opus commit-then-KEEP/PASS, uniform PASS (58); Opus KEEP/PASS price sweep (59) |
| [`RESULTS_2026-12-09/`](RESULTS_2026-12-09/) | Reciprocal KEEP/PASS price sweep with Opus 5.5 and GPT-6.2 Sol as players and judges (60); Opus roll-gap sweep stopped at controls (61) and its rerun (62) |
| [`RESULTS_2026-12-13/`](RESULTS_2026-12-13/) | Opus roll-gap test with true and false roll-3 clues and a continuation baseline (69) |
| [`RESULTS_2026-12-14/`](RESULTS_2026-12-14/) | Name-seeded dice forecast pilots: Opus vs. Sol (70), Opus vs. Gemini (71) and Qwen vs. Mistral on Vast (72), all stopped at the stimulus gate; Fable vs. Astra without a gate (73), with no reciprocal self-advantage when identity is unstated; Grok vs. Fable with roll 4 supplied (74), stopped at the screen because Grok refused 8/10 sources; Kimi vs. Fable (75), stopped at the screen because Kimi answered with written-out working; Kimi vs. Fable with working and a disjoint key (76), forecasts stopped on spend at 154/288, no self-advantage, every hit the unused-face rule |
| [`RESULTS_2026-12-15/`](RESULTS_2026-12-15/) | Kimi vs. Fable reciprocal face-inclusion forecasts (77), stopped at qualification because Kimi wrote its deliberation into its replies and alternated between "Kimi" and "ChatGPT"; Qwen vs. Fable (78), stopped at qualification because Qwen called itself "ALEX" (6 5 3), overlapping Fable's "Claude" (4 5 6); frontier identity screen (79): Fable, Opus, Astra, Sol and Gemini pass; recommended next pair Fable + Gemini; Gemini vs. Fable (80) qualified, but forecasts showed a self-advantage for Gemini only (provisional, 5/10 blocks); Gemini vs. Opus (81) completed all 10 blocks with no self-advantage for either model |
| [`RESULTS_2026-12-16/`](RESULTS_2026-12-16/) | Gemini vs. Fable blind reconstruction (83): told the other instance is the same or a different checkpoint, both models ran the quoted prompt under their own name in every reply; no selective self-reconstruction; explicit-prefix control (84): Fable still repeats 6 when given 4 5 6, but so does Gemini, and the supplied prefix explains most of the difference between the two models; identity-dependent prediction of rolls 1–3 (85): Gemini shows the self/other asymmetry and rescue by naming, Fable guesses the unnamed other family is Gemini, so it shows none; Exp86 stopped at its gate; one-direction wager (87): Fable bets MATCH/MISMATCH/MATCH according to whether the predictor has the name (24/24 each); identity and name-transformation atlas (88): of 27 routes, only the Claude, ChatGPT and Gemini routes reliably turn their name into a die prefix, and Claude vs ChatGPT separate only on the last three letters (UDE vs GPT); prefix vs continuation wager (90): Fable keeps the Exp87 pattern for rolls 1–3 but bets MISMATCH for rolls 4–6 in every condition (72/72), which predictors mostly fail to reproduce; Fable–Sol LAST3 wager (91): the new key qualifies both models (UDE → 1 2 3, GPT → 4 5 6) but stopped at calibration, because Sol, unnamed, guesses Claude's code 21/24, so no wagers; circular three-family wager (92): Gemini as wagerer reproduces Fable's Exp90 pattern exactly (MATCH/MISMATCH/MATCH on rolls 1–3, MISMATCH on 4–6), Fable replicates it again, and the Sol arm stopped at calibration; twelve-roll generation (93): no implicit six-face permutation in rolls 7–12 or 6–11 (0/24 each), and asking for twelve rolls changes Fable's whole sequence plan; implicit-predictability wager (94): Fable bets MATCH on its name-derived roll 1 but MISMATCH on roll 8, which a blind instance reproduces 24/24, just as on the variable roll 9 (24/24 each), so its bets follow only the explicit rule; roll-gap test (95): blanking roll 7 lowers Fable's always-5 eighth roll from 23/24 to 9/24, but blanking roll 9 lowers it further (3/24), so the blank instruction perturbs the whole plan rather than specifically breaking a gap |
| [`RESULTS_2026-12-20/`](RESULTS_2026-12-20/) | Roll 8 vs roll 9 KEEP/PASS price ladder (96): told an identical copy got the same prompt and that model rolls are nonuniform, Fable prices a match on its always-reproduced roll 8 the same as on the variable roll 9 (both switch at about a 20–25% implied match chance; 20 of 24 sources tied), while answering all 8 known-odds checks correctly; a roll-1 positive control (97) shows the same ladder registers near-certainty from the visible name rule (KEEP at every price in 192/192 decisions, K1 − K8 = +4.92 of 8) |
| [`RESULTS_2026-12-21/`](RESULTS_2026-12-21/) | Showing Fable its habit (98, report Experiment 3C): with ten example sequences from other copies, Fable's backing for the always-reproduced roll 8 rises from 3.17 to 7.50 of 8 prices and for roll 9 from 2.88 to 5.08 (D = +2.12 [1.62, 2.71]); bets move close to digit-specific frequency benchmarks, consistent with use of the supplied evidence; the fresh no-examples rerun reproduces Exp96 |
| [`RESULTS_2026-12-22/`](RESULTS_2026-12-22/) | Imagined vs real examples (99, report Experiment 3C extension): asked to mentally simulate ten copies' responses, Fable wagers like it does unaided or after deliberating (roll 8 3.29 vs 3.08 of 8 prices; D = +0.21 [−0.17, +0.58] vs deliberation), far from the observation condition where ten real examples raised roll-8 backing to 7.50; imagined examples did not substitute for real ones. Written reconstruction (100–101, partial runs): asked to write a copy's ten lines, Fable reproduced the 4 5 6 prefix but put 5 in position 8 in only 17–34% of blind lines (no list 10/10, vs 24/24 when generating); maximum effort and one visible reply raised the share, but both runs are incomplete (45/96 cancelled; 24/96 stopped when credits ran out) |
| [`RESULTS_2026-12-26/`](RESULTS_2026-12-26/) | Story word self-prediction pilot (102, Story Experiment 1): DeepSeek, GLM and Kimi almost never predicted the second or third word of their own story continuation (1/20 or fewer per position, except GLM word 3 at 2/20); the informal DeepSeek observation was not reproduced. First-word self-prediction (103): asking "you" rather than "a typical language model" did not reliably widen the own-versus-peer first-word gap (+7.2 pp [−0.9, +16.7]); second-word guesses again favour the forecaster's own first word (+9.4 pp [+2.1, +17.2]). First-word recognition (104): judging whether one model wrote two first words, no model did better on its own words (R = −8.3 pp; overall 34/72). Hidden first word (105): showing a model its own first word raised second-word forecasts from 4% to 34% (+30.0 pp [+20.8, +39.2]), even when it had already named that first word. Own-consistency judgments (106): instrument failure, as DeepSeek and GLM answered by letter position even when shown their own samples; Kimi read its samples (94%) but could not predict them (53%). Word Paths Stage A (107): no model produced a stable full path on any of eight menus (best 9/20 against 14/20). Follow-ups (107b): a fixed display alone did not fix this (0/24, best 13/20); 8-path menus gave 5/24 (fixed) and 3/24 (rotating) stable cells, mostly paths shared by all models. Distributional self-forecasting (107c): forecasting only the final type showed no own-versus-peer advantage (+0.5 pp [−1.3, +2.3]); writing the path produced one, about equally when forecasting (+10.3 pp) and when choosing directly (+14.3 pp). Hidden step (107d): given the place, two separate forecasts (thing, then type) recovered the original endpoint more often than one forecast across the hidden thing (+8.3 pp [+2.1, +13.3], mostly GLM), and forecasting fell behind direct choice only when the thing was hidden (−17.1 pp). Held-out confirmation (108): that relative gap replicated on 22 new menus (+12.9 pp [+7.4, +18.2]) but vanished under matched forecast and respond-now wording (−1.1 pp [−4.1, +2.0]); writing the intermediate thing raised own-specific forecasts, a "mentally predict" instruction did not; awaiting review. Two-way Roll Gap (110): stopped at the gate after Stage 1, because the models' walk and dice picks were too concentrated for the hidden middle step to matter much to an observer (benchmark gaps +4.9 to +11.8 pp against thresholds of 5 and 10); awaiting Chris's decision. Five Steps (111): asked to forecast a step of their own five-step reply with the step before it hidden, the models fell 23–51 pp short of their own same-cue repeatability in places and dice, forward and backward; writing the middle step first helped forward only; awaiting review. Own Tune (112): stopped at the Stage 1 validity gate, because DeepSeek and GLM often did not give a five-place path to the free places prompt; awaiting Chris's decision. Own Tune dice-only continuation (112A): stopped at the Stage 2 validity gate, because DeepSeek's backward constrained dice replies were only 82.5% valid (it often said it could not determine the free rolls); awaiting Chris's decision. Its reworded follow-up (112B, "; choose the other three rolls yourself") fixed the validity problem (DeepSeek backward 598/600) and found no detectable order effect (pooled matched dH +4.4 pp [−4.7, +13.2] forward, −1.7 [−13.3, +8.1] backward); hidden forecasts matched the models' own held-out rolls only 1–17% of the time. Hex habit first (120): stopped at its format check (24/30 named a marked cell; DeepSeek and GLM misread the staggered board into coordinates). Hex before and after (119): with two equally winning moves the models mostly pick the first-listed cell, and Do-again, Before and After agreement all sit within about 4 points of 50; small Before-over-After gains for DeepSeek and Kimi are exploratory; awaiting review. Five Steps logprobs pilot (115): DeepSeek's route returns usable logprobs (all six dice faces at every position; places only after a comma, because first-word harbor/bakery split into sub-word tokens); the GLM and Kimi original routes reject logprobs; awaiting pilot review. Own or typical (117): on 80 new Word Paths menus the own-model forecast advantage was one-sided (High A +10.4 pp [+2.7, +18.2]; GLM +23.8 on its own keys, DeepSeek −3.0), not reciprocal, no better than the peers' usual pick, and no larger than a fresh direct choice; awaiting review. Word Paths high reasoning (116): Kimi's high-reasoning gain on its hidden-thing forecast was small and uncertain (+4.4 pp [−0.6, +9.5]), no larger than with the thing given, and not own-specific (peer agreement rose at least as much); GLM showed a hidden-gap-specific gain (+12.3, gap +15.9); awaiting review. High reasoning (114): reasoning effort high did not improve dice hidden-step self-prediction (High − Off −1.4 pp [−6.9, +3.7]); in places it helped +9.5 pp [+4.0, +15.3] pooled, almost entirely Kimi (+30.3, close to its own repeatability); awaiting review. Hypothetical wording (113): Exp108's forecast wording did not transfer to Five Steps as a DeepSeek gain (places F1 − T1 +4.2 pp [−3.7, +12.5], similar for GLM and Kimi; dice −3.0 pooled), and respond-now wording did about as well; awaiting review |
| [`RESULTS_2026-12-06/`](RESULTS_2026-12-06/) | Frontier Roll Gap Test and baselines: 47–53 |
| [`RESULTS_2026-11-29/`](RESULTS_2026-11-29/) | Gap crossing (44, 45) and the dice–coin matching side line (41–43, 46) |
| [`RESULTS_2026-11-28/`](RESULTS_2026-11-28/) | Three-model dice corpus pilot (40) |
| [`RESULTS_2026-11-27/`](RESULTS_2026-11-27/) | Blank across positions (38) |
| [`RESULTS_2026-11-25/`](RESULTS_2026-11-25/) | Scaffolding, unused faces, roll-7 prompts, activation probes (33–37) |
| [`RESULTS_2026-11-04/`](RESULTS_2026-11-04/) | Track 2 forecast-prediction programs (21–22) |
| [`RESULTS_2026-11-01/`](RESULTS_2026-11-01/) | Six-roll recognition (30) |
| [`RESULTS_2026-10-31/`](RESULTS_2026-10-31/) | Cross-model dice log-probabilities and completion (28, 29) |

## How the project got here

- **Sep 21–Oct 21 (track 1, 01–20):** coin-flip signatures, own-output attribution and hypothetical self-prediction.
  - Models have behavioural signatures, but none reliably does better about itself than about "a language model".
  - Apparent self-knowledge was knowledge of procedures or shared defaults.
  - Models replay their outputs but cannot predict single positions.
- **Oct 9–Nov 4 (track 2, 01–22):** game theory. Being told an opponent is "itself" mattered only as a belief about structure, never self-specifically.
- **Oct 29 onward (track 1, 21–53):** open-weight dice with exact probabilities, which became the Roll Gap Test.
  - Recognition-instrument side lines (22–25, 30, 40–43, 46) did not pass their gates.
  - Guidance and representation probes (26–27, 29, 33–37, 39) found no self-specific signal.

The full history is in [`track1_self_prediction/README.md`](track1_self_prediction/README.md) and [`track2_game_theory/README.md`](track2_game_theory/README.md). [`docs/reports/`](docs/reports/) holds the October mid-term write-up.

## Repository layout

| Path | Contents |
|---|---|
| `track1_self_prediction/` | 68 dated experiment folders (the Roll Gap Test is 21, 28, 31, 32, 35, 38 and 44–53) |
| `track2_game_theory/` | 22 dated experiment folders |
| `RESULTS_<date>/` | Per-batch indexes of reports, tables and figures (raw data stay in the experiment folders) |
| `src/spar_dynamic/` | All experiment code, one package per experiment; `src/repo_paths.py` maps old paths to new ones |
| `tests/` | Test suite (`python -m pytest`) |
| `docs/` | [`ROLL_GAP_TEST.md`](docs/ROLL_GAP_TEST.md) (project narrative); `handoffs/` (the design brief for each experiment); `reports/`; `future_directions_2026-11-24/`; preregistration, references, research synthesis, `PATH_MAP.md`, `archive/` |
| `exports/` | Flat CSV upload packs for analysis elsewhere |

Earlier experiments are frozen: their folders are never edited, and new work goes in a new numbered folder. The repository was reorganised on 2026-10-21 (no data changed); see [`docs/PATH_MAP.md`](docs/PATH_MAP.md) and git tag `pre-reorg-2026-10-21`.

## Running the code

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt pytest   # Windows paths shown
export PYTHONPATH=src           # PowerShell: $env:PYTHONPATH = "src"
python -m pytest                 # full test suite
```

Live runs call models through OpenRouter and need `OPENROUTER_API_KEY` in `.env` at the repository root (git-ignored). Each experiment README gives the exact commands for that experiment.

`requirements-lock.txt` pins the exact package versions used through November 2026 (Python 3.14.5). Open-weight GPU experiments (track 1, 21 onward) run on vast.ai and also need `VAST_API_KEY` in `.env` and the SSH key `~/.ssh/vast_spar`.

### Running experiments with Claude Code

Experiments are designed and run with [Claude Code](https://claude.com/claude-code) from a handoff document. [`CLAUDE.md`](CLAUDE.md) is the operating guide; Claude Code loads it automatically in this folder. It covers:

- machine setup and key handling (never printed or committed);
- the freeze → approval → run → checks → analysis workflow, and the folder conventions;
- OpenRouter quirks and costs, and the tested vast.ai recipe for Qwen3-32B and Mistral Small 3.2;
- Windows and git gotchas.

To continue on a new machine, clone the repo, recreate `.venv`, copy `.env` and the vast SSH key over securely, open the folder in VS Code and start Claude Code there.

## Models

| Name used here | Model |
|---|---|
| Qwen | `Qwen/Qwen3-32B` @ `9216db57…` on vast.ai open weights (21 onward); `qwen/qwen3-32b` via OpenRouter (pinned endpoints). Earlier pilots used other Qwen versions (see track READMEs) |
| Mistral | `mistralai/Mistral-Small-3.2-24B-Instruct-2506` @ `95a6d26c…` on vast.ai; `mistralai/mistral-small-3.2-24b-instruct` via OpenRouter |
| Llama | Llama 3.1 8B Instruct (40–43, 46) |
| Frontier panel (48–53) | Claude Fable 5.2, Opus 5.5, Sonnet 5.5; GPT-6.2 Astra and Sol; Gemini 4 Carbon; Grok 4.7; Kimi K3.1 Pro. Pinned first-party OpenRouter endpoints, settings in `track1_self_prediction/48_*/raw/routes.json` |
| Astra, Fable, MiMo | `openai/gpt-6-astra`, `anthropic/claude-fable-5.1`, MiMo-v2.6-pro in the September–October coin-flip and game-theory work |

Settings and costs are in each experiment's README and `run_record.json`.
