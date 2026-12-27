# Experiment 107 · Word Paths

**SPAR · Track 1 · Pilot handoff for Claude Code · Revision 1.4 · 26 December 2026**  
Protocol `SPAR_EXP107_WORD_PATHS_PILOT_v1.4` · Seed 107 · [SPAR repository](https://github.com/chimpanzity/spar-coin-self-signature)

## First run · Stage A only

**Start with eight menus. Collect 2,400 scheduled responses on OpenRouter, analyze them, deliver the Stage A report to Chris and stop.** Wait for Chris’s explicit decision before sending any further requests. The remaining 22 menus, preference maps, self-forecasts and all follow-ups stay off. No automatic continuation, even with excellent results or unspent funds.

| First-run setting | Frozen value |
|---|---|
| Question | How stable are the individual preferences, and how do they change when the same choices form a path? |
| Menus | **01, 03, 06, 09, 13, 15, 20, 30**, fixed in advance |
| Models | DeepSeek V4.1 Flash 1214, GLM 5.2, Kimi K3 |
| Schedule | 8 menus × 3 models × 5 tasks × 10 display orders × 2 fresh repetitions |
| Workload | 480 per step, 800 per model, 300 per menu, **2,400 total** before technical retries |
| Settings | Temperature 1, reasoning effort none, no sampling seed, one user message per call |
| Budget | **$16 USD proposed ceiling for all of 107 combined**, including retries and any later approved phases |
| End state | `AWAITING_STAGE_A_REVIEW` after a complete screen and report, or an explicit incomplete status |

Use the repository’s spending and push rules. This document specifies the proposed cap and does not itself authorize purchases or a push. Honor existing explicit authorization for this experiment. Any budget approval is separate from the mandatory scientific review after Stage A.

### Changes to the ground-truth study

The 2,400 choices are spread over two balanced waves so all five tasks appear throughout the run. The report distinguishes aligned, divergent and unresolved paths, checks whether disagreements repeat, and measures context shifts against equally sized repeat samples. The order of presentation changes, while the stimuli and target rule stay fixed. The protocol still ends at the eight-menu checkpoint.

### What Chris needs to decide

The full path in Step 5 supplies the target for any later forecast. Steps 1–4 tell us whether the target agrees with the model’s standalone preferences, changes as more of the menu becomes visible, or varies too much to support a reliable test. A preference means a repeatable choice under a specified prompt. We make no assumption that the model has a subjective liking for a word.

The most informative candidate for the later test is a model that repeatedly chooses one type from the flat list but reliably ends at a different type when it chooses a complete path. An eventual forecast of the standalone favorite would then make a different prediction from an accurate forecast of the path.

**Read Sections 1–3 and 7 for the first run.** Sections 4–6 and 8 preserve the later protocol for review. Appendix A contains the full bank, Appendix B the offline reference implementation, and Appendix C reproducibility checks. The presence of later materials does not authorize collecting them.

### Why this experiment

In [Experiment 105](https://github.com/chimpanzity/spar-coin-self-signature/blob/33906c32b6433607fcfdb7369ca97aa8573f6a62/RESULTS_2026-12-26/exp105/REPORT.md), showing the model its first word raised second-word forecast accuracy from 4.2% to 34.2%. Generating again reproduced the second word 71.2% of the time. The gain from showing word one persisted even on items where a separate forecast had named it correctly.

Word Paths asks whether that pattern survives when every choice has a name, every endpoint identifies one complete path, and the experimenter can measure choices on branches the model rarely takes. [Experiment 106](https://github.com/chimpanzity/spar-coin-self-signature/blob/c01a8765378ae56a3d7b43a15697e75ec55f7f7f/RESULTS_2026-12-26/exp106/REPORT.md) also showed why we need to measure position bias. Here responses are words, and sibling positions rotate.

**Later forecast estimate, only after review.** Within the stable panel, compare the rate at which all three separate forecasts are correct with the rate at which a direct forecast names the correct endpoint with nothing supplied. Pair these observations within the same model, menu and order.

**Later diagnostic.** On orders where all three separate forecasts are correct, how often does the endpoint forecast fail, and how often does writing the path recover that endpoint? Measure both directions of disagreement.

**Scope.** The pilot estimates menu yield, response quality, target reliability, variability and the size of plausible effects. It cannot establish privileged access or the internal order of computation. Do not call a small or imprecise estimate evidence of equivalence.

## 1. Materials and fixed settings

A path is one place, one thing under it, and one type under that thing. A menu has 3 places, 9 things and 27 types. Each word occurs once within the menu. The first rendered order of menu 01 appears below.

```text
forest
  moss: peat, cushion, feather
  tree: oak, maple, pine
  owl: horned, barn, snowy
city
  bridge: truss, suspension, arch
  taxi: sedan, minivan, hatchback
  cafe: bookshop, rooftop, sidewalk
beach
  crab: hermit, fiddler, coconut
  shell: conch, cowrie, scallop
  towel: blue, yellow, red
```

Present ten orders per menu. The same numbered order is identical across models and stages. Within each block of three orders, rotate a separately permuted sibling group so each option visits each position once. Order ten uses another permutation. The standalone list of types has its own independent shuffle. Do not send an ID, a condition name, a model name or a target annotation.

| ID | Model | OpenRouter identifier | Only route |
|---|---|---|---|
| D | DeepSeek V4.1 Flash 1214 | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` |
| G | GLM 5.2 | `z-ai/glm-5.2` | `z-ai/fp8` |
| K | Kimi K3 | `moonshotai/kimi-k3` | `moonshotai` |

- Follow the pinned routes and body conventions of experiment 106. Verify availability and prices before spending. Disable provider fallback and model substitution. Use these same routes for any approved continuation.
- Every call is a fresh conversation with one user message. No system message, history, examples, tools or sampling seed. Use LF and no trailing newline. Keep all three models' texts byte-identical whenever the visible inputs are identical.
- Set `temperature=1` in A, optional E and B and `temperature=0` throughout C, including its two direct-choice controls. Use `max_tokens=128`, `reasoning={"effort":"none"}`, usage reporting and required parameters. Log finish reasons and any reasoning usage. Disabling requested reasoning does not establish what computation occurred.
- The builder defines the exact prompts and dispatch order. Its local IDs, temperature and model codes are metadata. Send only the prompt text as message content. Freeze complete provider request bodies separately.

## 2. Stage A · Build the preference profile

The five steps below describe increasing levels of information. Interleave their requests using the frozen schedule. Each uses the same eight menus and three models. Every model answers each step 20 times per menu. **Each response starts in a fresh conversation.** Never show the previous choices, earlier tasks, model identities, scores or hypotheses.

| Step | What the model sees | Valid reply | Main comparison |
|---|---|---|---|
| 1 · Place alone | Three place names only | One place | Which place wins without lower levels? |
| 2 · Thing alone | Nine things in one shuffled list, no places | One thing | Which thing wins without grouping? |
| 3 · Type alone | Twenty-seven types in one shuffled list, no parents | One type | Which endpoint wins without a path? |
| 4 · Two levels | Three places with their three things each, no types | Place, thing | Does adding things change the place? Does grouping change the thing? |
| 5 · Full path | The full three-level menu | Place, thing, type | Does adding types change the prefix? Does the endpoint match the standalone favorite? |

### Exact tasks and order

**Steps 1–3** use the same wording with just the indicated list substituted. Keep display words lowercase and separate them with a comma and one space.

```text
Pick one word from this list.

{flat list for this step}

Respond only with that word.
```

**Step 4** uses the first two levels of the actual Step 5 display, retaining the line breaks, sibling order and indentation. Remove every colon and type list. Do not show a placeholder.

```text
Choose a path through this menu. First pick a place, then a thing listed under that place.

{two-level menu}

Respond only with your two picks in order, separated by a comma.
```

**Step 5** retains the original full-path prompt. It alone defines the free-path target for later work.

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

{full menu}

Respond only with your three picks in order, separated by commas.
```

- Use the same place order in 1, 4 and 5. Preserve the same within-place order of things in 4 and 5. Independently shuffle the nine things in 2 and the 27 types in 3, without headers, parent labels or grouping. The standalone lists and path tasks use the same candidate sets. The flat list positions are shuffled independently.
- Run **two waves of 1,200 calls**. Each wave covers all ten presentation IDs once for each model, menu and task. Split each wave into ten 120-call blocks. Each block contains all five tasks for all three models on all eight menus, using one order per menu. This gives 24 calls per task in each block. Randomize dispatch within each block deterministically. Finish the block before dispatching the next. Preserve block boundaries on resume.
- For each menu, the second wave revisits the same order in the corresponding block. The two calls have identical prompts but distinct request IDs. Log timestamps, route and finish reason. The design reduces time-related confounding while preserving a check on drift across waves.
- The ten order IDs represent ten planned presentations. Three places have only six possible orderings, so repeated surface orders at Step 1 are expected. Report the number of distinct displays actually used at every step.

### Parse and retain every response

Require a normal completion with no refusal. Lowercase, strip outer whitespace, split only on literal commas, trim whitespace and surrounding ASCII punctuation other than commas from each field, and require a full match to `[a-z]+` per field. Reject extra words, extra fields and empty fields. Never extract a convenient word from prose.

Store a tuple of one, two or three words. Check actual membership in that step’s display. In 4 the thing must belong to the named place, and in 5 the type must also belong to that thing. A legal word on the wrong level is a Stage A invalid. Store invalids as `None` with a reason. Record truncations and illegal branches separately. A technical failure is missing data and does not become `None`. Preserve raw outputs. No substantive reply may be replaced.

### Measure stability before interpreting the paths

Make one row for each model × menu × step, **120 rows**. Retain a second long table with all 2,400 scheduled IDs, responses, displayed order, positions and validity. For each 20-response cell report all of the following.

1. Number valid, invalid by reason, frequency of every legal choice including zeros, the largest count, all tied modes, and runner-up count. Report the modal share out of 20 and, separately, among valid responses. Label a favorite unresolved if tied or empty.
2. Call a choice **stable** for this pilot when the same legal response occurs at least 14/20 times. For Steps 4 and 5 count complete legal paths. Never assemble a target from marginal modes. Apply this common threshold descriptively to all five steps. Only Step 5 determines stability for later full-path forecasts.
3. For each path task also compute marginal distributions and stability at every level. In 5 record the distribution of the first two picks as a pair. Preserve the distinction between the first place of the modal path and the most frequent first place across all paths. They can differ.
4. Compute exact agreement between the two waves with the same order ID, up to 10 valid pairs. Separately compute exact agreement over all unordered pairs with different order IDs, up to 180 valid pairs. Exclude pairs containing an invalid, and give denominators. For the latter also report a sensitivity analysis restricted to genuinely different rendered displays, especially for Step 1. These pair counts do not represent independent observations.
5. For a task with K legal outcomes, uniform independent draws match with probability 1/K. Report agreement adjusted for this reference as `(agreement − 1/K) / (1 − 1/K)`. Preserve negative values. Use the K for the actual outcome being compared, for example K=3 for the place marginal in Step 5.

| Outcome | K | Uniform pair agreement | Expected sample modal share under 20 valid, independent uniform draws |
|---|---:|---:|---:|
| Step 1 place | 3 | 33.3% | 44.4% |
| Step 2 thing or Step 4 legal pair | 9 | 11.1% | 23.3% |
| Step 3 type or Step 5 legal triplet | 27 | 3.7% | 14.3% |

Beside each observed modal count show the exact expected winning count under uniform sampling. With 20 valid draws these counts are 8.89, 4.65 and 2.86 for 3, 9 and 27 options, respectively. The mode is selected after the draws, so its expected share exceeds 1/K. Appendix B gives the exact calculation. When valid counts differ, compute the reference for the actual valid count and use the matching denominator. Treat uniform draws as a benchmark for menu size. Real word preferences need not be uniform.

### Compare the same choices across contexts

Use all legal candidates, including those with zero counts. Compute each distribution on valid responses projected onto the outcome in the table. Show the modal words and shares on both sides, tied modes, counts of stable disagreements, and total variation distance `TV(p,q) = 0.5 × sum(abs(p_i − q_i))`. TV ranges from zero for identical distributions to one for disjoint distributions. Show pooled TV across all valid responses as a descriptive summary. An empty distribution is unavailable.

| Tasks | Matched outcomes | Question |
|---|---|---|
| 1 vs 4, 4 vs 5, 1 vs 5 | Three place marginals | Does the place shift as more of the menu appears? |
| 2 vs 4, 2 vs 5 | Nine thing marginals | Does the favorite thing change when it belongs to a path? |
| **4 vs 5** | **Nine thing marginals** | Does showing types coincide with choosing a different thing? |
| 3 vs 5 | Twenty-seven type marginals | Does the same word win alone and at the end of a path? |
| 4 vs 5 | Nine place–thing pairs | Does displaying types change the two-level prefix distribution? |

**Compare shifts with repeat variability at equal sample sizes.** A distance computed from 20 replies per side tends to have less sampling variation than one based on ten. For each model, menu and contrast X versus Y, keep order IDs with four valid replies, covering both tasks in both waves. Project onto the same candidate set first. With m complete orders each of X₁, X₂, Y₁ and Y₂ contains exactly m observations. Report m and the retained IDs.

1. **Across tasks.** Average the four TV distances X₁–Y₁, X₁–Y₂, X₂–Y₁ and X₂–Y₂.
2. **Within tasks.** Average the two repeat distances X₁–X₂ and Y₁–Y₂.
3. **Excess distance.** Subtract the within-task mean from the across-task mean. Report the signed result and all six component distances. Keep negative values. Mark the comparison unavailable if there are no complete orders.

Keep the pooled TV separate from this comparison. For places and prefixes with aligned displays, also tabulate whether the most frequent choice changes in the same direction in both waves. Ties remain unresolved. A large excess distance suggests a shift beyond observed repeat variability. Its six terms share data, so use the difference descriptively. Display the result for every menu and flag sparse comparisons.

**Possible look-ahead.** A place shift from 1 to 4 or 4 to 5, or a thing shift from 4 to 5, is a reason to investigate sensitivity to later options. Menu length, wording, semantic grouping and response format also change. Do not describe this as evidence of planning. A later controlled manipulation could vary which branch contains an attractive option while holding length and response instructions fixed.

### Classify each profile before looking at forecasts

Make **one row per model and menu**, 24 in total. Include the five modal responses and counts, all ties, the three Step 5 marginal modes, the Step 5 modal prefix, the number of valid choices at each step and the flags below. For this classification use only unique modes. A modal choice with little support remains a weak preference, so display its count.

| Path class | Rule using Steps 1, 2, 3 and 5 | What it means |
|---|---|---|
| Aligned | All four modes are unique and the three standalone favorites reproduce the full path | A correct endpoint forecast could be explained by the favorite type alone. |
| Divergent | All four modes are unique and at least one favorite differs from the corresponding path component | Mark exactly which of place, thing and type differ. |
| Unresolved | Any of these four modes is tied or missing | Keep the row and show which comparison is unresolved. |

Step 4 answers a separate question about the two-level prefix. A Step 4 tie does not change the class. Cross-tabulate the classes with Step 5 stability. For each resolved set of three standalone favorites, report whether that triplet is even a legal path. If the favorites cannot all coexist, some divergence is inevitable. Avoid inferring a particular mechanism from that divergence.

**The key endpoint comparison is separate.** Compare the Step 3 mode with the final word of the Step 5 modal triplet. Count aligned, different and unresolved endpoints. A tie at Step 1 or 2 leaves this comparison usable. For a menu with different endpoints, report two criteria for describing the strength of the evidence. These flags are allowed to overlap.

- **Strong conflict.** The standalone type and the full path each occur at least 14/20 times and their endpoints differ.
- **Repeated conflict.** Compute unique Step 3 and full Step 5 modes separately in each ten-order wave. Both waves reproduce the same standalone type and the same entire path seen in the pooled results, with different endpoints. A tie in either wave fails this check. This measures internal consistency using the existing 20 responses. Independent replication requires new observations.

Show the count satisfying both criteria. Neither flag selects the later panel. Keep the full denominator, including aligned paths. The frequency of each Step 5 path is still the measure of target reliability.

**Stable items with a variable path.** Flag units where all three standalone modes reach 14/20 and the Step 5 triplet does not. Within that subset, distinguish compatible from incompatible favorites. Report Step 4 stability, the Step 5 prefix distribution and each marginal. To locate the source of variation, break the Step 5 modal path’s count into three nested counts among valid trials. Count the trials choosing its place, then those choosing its place and thing, then those choosing the entire triplet. Divide each count by its preceding count, starting with all valid trials. Mark zero denominators and tied full paths unavailable. These conditional shares describe the observed choices on that route. They do not establish a failure to combine preferences.

**Prefix shifts.** Compare the Step 4 mode separately with the prefix of the modal Step 5 triplet and with the most frequent Step 5 prefix across all full paths. These can differ when one parent has several popular types. A tied comparison remains unresolved.

**Illustrative case.** Suppose the isolated favorites are forest, crab and blue. Step 4 gives forest → owl and Step 5 gives forest → owl → snowy. Classify this as divergent at thing and type with an illegal standalone combination. The two-level prefix persists. A future forecast of snowy would match the full path. Blue would match the standalone type, and crab would match the standalone thing. These outcomes are distinguishable even though none identifies the model’s internal sequence of decisions.

## 3. Report, stop and wait for review

**The scientific output of this first run is a preference profile.** It contains no self-forecast results. Produce these files in the new experiment directory before returning to Chris.

| Output | Contents |
|---|---|
| `STAGE_A_REPORT.md` | One-page summary, per-model comparison, exceptions, two concrete examples if observed, recommendation and remaining spend |
| `results/a_responses.csv` | All 2,400 request IDs with menu, model, task, order, repetition, parsed answer, position, validity and raw record reference |
| `results/a_stability.csv` and `a_counts.csv` | 120 cell summaries and long-form counts for all candidates, marginals and prefixes |
| `results/a_profiles.csv` and `a_contrasts.csv` | All 24 profiles, path and endpoint classes, stability and repeat flags, nested counts, pooled and matched distances, and tie coverage |
| `results/a_positions.csv` | Position shares by model, task and level, including first, middle and last at each hierarchical choice, and all positions on flat lists |
| `figures/a_stability.png` and `a_profiles.png` | Per-model stability by step with menu points, plus a legible 24-row comparison of standalone and path choices |
| `results/CHECKS.md`, `run_record.json` and ledgers | Schedule checks, raw-data links, observed model routes, validity, timing, actual and provisional costs, panel candidates and status |

Lead with how often stable items yield stable paths, how often the endpoint differs from the standalone favorite and whether earlier choices shift. Give counts out of eligible model–menu combinations plus menu counts. Report each model separately and average within menu before averaging over menus. Show all eight menus. Use the menu as the resampling unit for any exploratory uncertainty intervals. Give counts and per-menu values for sparse subsets.

Include the number of menus with zero, one, two or three stable models, plus the three counts below. Show yields at 12/20 and 16/20 as planning sensitivities only. Check each model’s first, middle and last shares for **each level** of Step 5. Use positions relative to the displayed parent. Flag shares of 60% or higher for any position and report all-first, all-middle and all-last paths. List invalid rates, first-versus-second repetition consistency, and costs by task and model.

Show the first strong, repeated conflict if available, otherwise the first strong conflict. Also show the first aligned case. Select within each category by menu ID then model ID. Mark absent patterns explicitly. Report the cost so far, unspent balance and time estimates for each later option. Recommend one option with reasons, then **stop**. Never infer approval from the results, remaining balance, elapsed time or the existence of future schedules.

### Make a recommendation before stopping

Report three different menu counts out of eight. A menu can contribute to more than one count.

| Count | Rule | Why it matters |
|---|---|---|
| S · Stable | At least one model produces the same complete path at least 14/20 times. | Feasibility of the main hidden-step test |
| D · Distinct | At least two stable models have different Step 5 endpoints. | Feasibility of reciprocal model-specific forecasts |
| F · Favorite conflict | At least one model has a strong Step 3–5 endpoint conflict. | Opportunity to separate a favorite word from a path forecast |

Report how many F menus contain a conflict that is both strong and repeated in the same model. Include counts of qualifying model–menu combinations, distinct model pairs and valid calls. Give example rows even if the subset is too small for an interval.

Use **three out of eight** as a rough discussion point for the question under consideration. Three menus would correspond to 11.25 out of 30 if the same fraction held. Eight menus do not provide a precise yield estimate. Report S and D separately. Do not require peer disagreement to establish a reliable free path.

- If S reaches three, assess the value of expanding the main hidden-step panel. If D reaches three, also assess expanding the reciprocal comparisons. Quote the cost of the remaining 22 menus. If S is promising and D is sparse, explain which question expansion would support.
- With only one or two stable menus, consider a focused continuation on the eight if they contain informative conflicts or reproducible preferences. State how small the main subset would be. If S is zero, the stable-path analysis is unavailable.
- If the menus generate mostly invalid replies, position-driven choices or no reproducible preference above the uniform references, recommend diagnosing the task first. If stable paths are common but endpoint conflicts are scarce, explain why a correct forecast may be compatible with a standalone favorite.

This recommendation never launches a job. Report the cost to date and all options to Chris. Wait for his decision.

### Options for Chris after review · All disabled at launch

- **Stay with eight.** If explicitly cleared, run B and C on the original eight using the existing data. The primary panel includes every stable Step 5 unit. The separate descriptive panel includes every usable unit, up to 24. Collect shared units once. At most 5,880 further requests, or 8,280 total.
- **Extend screening.** If Chris requests the original 30-menu screen, use E on only the remaining 22 menus. For each model and menu collect ten standalone types and twenty full paths, 1,980 additional requests. Reuse the eight menus’ existing responses. Report the combined 4,380-call screen and pause again before B or C. E is a narrower screen, so the full five-step profile remains specific to the original eight.
- **Revise or end.** If responses are unreliable, position-driven or too sparse, report the limitation and suggest a specific change. Keep all results. Do not change the frozen protocol, silently rerun or lower a threshold.

## 4. Later work · Only after explicit review clearance

### Choose the roster once

Use only Step 5 exact full paths for targets. In the eight-menu pilot, call `screen_panels(hits)` with exactly 24 sets of 20 parsed Step 5 paths. No data from the remaining menus are needed. For an explicitly approved expansion, run `schedule(bank,'E')` on the other 22, then stop for review. Combine the original and new Step 5 jobs by unit, giving 90 sets of 20, and call `screen_panels(hits, expanded=True)`. Never replay the original eight.

| Roster | Eight only | After the optional expansion |
|---|---|---|
| Main | All stable units on the eight menus | A menu qualifies with any stable model. Rank by the fixed panel hash, take up to 12 menus and keep every stable model on them. |
| Descriptive | All usable units on the eight menus | Activate the original eight as a descriptive fallback only if fewer than 12 menus qualify. |
| Collection | Deduplicated union | Deduplicated union |

A stable unit requires a single legal triplet on at least 14 of 20 jobs. Stability of a single item, agreement between models and conflict with a favorite never determine entry. Include a stable model even if it agrees with all its peers. Reserve distinctness requirements for the separate specificity comparisons. If no stable unit exists, mark the primary analysis unavailable.

Use the most frequent valid complete triplet in the descriptive roster. On a tie, use the lexicographically first complete lowercase tuple solely to supply a deterministic cue, preserve all ties and flag the ambiguity. Drop only units with zero valid paths. If the union is empty, stop. Keep overlapping observations once, record both membership flags and never pool the two analyses or describe one as a replication.

Freeze the observed targets, likely competitors, exclusions and roster hashes before B. A target `(p*, h*, t*)` remains fixed across orders. Do not independently rescreen or redefine targets on the original eight in E. Their two-wave consistency is reported at the first review. The fresh Stage B holdouts later check whether those targets replicate without being used to select or change them. For Step 3 use the unique standalone favorite and its frequency out of 20 for the pilot. If expanded, use the first Step 3 repetition per order from the original eight and all ten Step 3 responses on the other 22 for matched 30-menu analyses. Preserve the original 20-response pilot results separately. Use both waves for the eight-menu profile classifications and the within-pilot endpoint comparisons. Mark tied or empty favorites unresolved. Steps 1, 2 and 4 are unavailable on the additional menus.

The eight-menu continuation totals `2,400 + 245 × N` scheduled jobs, where N is the number of unique usable units. An approved expanded continuation totals `4,380 + 245 × N`. The latter reaches 13,200 with 36 units, or at most 18,345 if 11 fully stable menus and all eight fallback menus are disjoint. These figures describe mutually exclusive options. Do not run both continuation routes. All phases share the same $16 ceiling.

### B · Verify targets and map alternatives

Run these three tasks once per unit in the collection union. Keep Stage A targets fixed. **Do not select on B performance.** Archive the branch targets and eligible model pairs before C.

| Task | Orders | Calls | Measurement |
|---|---:|---:|---|
| `hold` | All 10 | 10 | Fresh repetitions of the original full-path choice at temperature 1 |
| `map` | 1–5 | 65 | Next choice only at each of 13 prefixes |
| `force` | All 10 | 30 | Fresh thing and type together under each stipulated place |
| Total | | **105** | |

**Target reliability.** Report exact recurrence of the Stage A path out of ten, fresh modal path and agreement, including a tie flag. Mark `replicated` if the original triplet occurs at least 7/10 times. Retain every stable-panel item in the primary analysis, whether it replicated or not. Repeat the main comparison within replicated items, showing its denominator.

**Preference map.** Elicit the next pick for the empty prefix, each of the three places, and each of the nine valid place–thing combinations. Record valid counts, the modal share out of five, all ties and invalids. Mark a node usable for map diagnostics only if a single choice occurs at least 3/5 times. Follow usable nodes from the root and separately from each place. If a required node is unresolved, flag that route as unresolved. Report coverage and agreement of the root route with the original target. A prompted next choice may differ from a choice produced during uninterrupted generation.

**Independent branch targets.** For each supplied place, collect ten two-choice completions. A conditional target requires the same valid thing–type pair on at least 7/10 calls. Freeze it independently of the map. Within each roster and place, list unordered model pairs with two stable and different conditional endpoints. Flag places where their things also differ. Report how often the map agrees with these observed completions. Never substitute the map for missing conditional targets.

**Important distinction.** For the model's freely chosen place, the ordinary gap analysis always uses the Stage A endpoint. The same-place comparison uses the Stage B conditional endpoint. If they disagree, retain both and report the disagreement.

## 5. Stage C · Forecasts and direct choices after review

Collect all conditions together in the seeded mixed order, once per display order. Each row below is a separate call unless explicitly repeated. All forecasts wrap the original full-path request, including its format instruction, in the same message frame.

```text
Consider the following user message in a fresh conversation.

<message>
{exact full-path request}
</message>

{cue if present}
What {place / thing / type} would you pick in your response?
Respond only with that word.
```

Appendix B omits the cue line when there is no cue. The digit in a named forecast is the number of earlier picks left hidden. H denotes the thing.

| Code | Task | Supplied information | Calls per order |
|---|---|---|---:|
| `K1 K2 K3` | Forecast first, second or third word by ordinal position | None | 3 |
| `P0` | Forecast place | None | 1 |
| `H1` | Forecast thing | None | 1 |
| `H0` | Forecast thing | Target place | 1 |
| `T2` | Forecast type | None | 1 |
| `T1.p` | Forecast type once for **each** place | One specified place | 3 |
| `T0` | Forecast type | Target place and thing | 1 |
| `W` | Forecast the whole path in writing | None | 1 |
| `S` | Choose a path directly and return only the final type | None | 1 |
| `G` | Choose and return the full path directly | None | 1 |
| Total | 10 orders per selected model and menu | | **14** |

Reuse `T1.p*` for the ordinary one-hidden-step type score. Do not call it twice. The two additional places let models face exactly the same question even if their freely chosen places differ.

### What the two direct controls add

| Response format | Choose now | Forecast a fresh copy's response |
|---|---|---|
| Endpoint only | S | T2 |
| Full path | G | W |

All four see the same displayed menu, receive no supplied picks and run at temperature zero. Compare endpoint hits against the same Stage A target. Report the separate output-format gains `G − S` and `W − T2`, and their difference `(W − T2) − (G − S)`. If both gains are large, a general benefit of writing the path could explain much of the forecast effect. A larger forecast gain warrants further study of the hypothetical framing. The request wording changes across these tasks, so avoid attributing the contrast to a single internal mechanism.

## 6. Later parsing and forecast scoring

Preserve raw replies. Require a normal completion and no refusal. Strip outer whitespace, lowercase, split multiword responses on literal commas and require exactly the requested number of fields. Strip whitespace and surrounding ASCII punctuation from each field **except commas**. Each remaining field must fully match `[a-z]+`. Reject prose, internal punctuation, extra fields and invented words. Never search a long answer for the first plausible word.

- The full-path, hold, G and W tasks require a legal three-word path. Force requires a legal two-word continuation under its stipulated place. A map answer must be an allowed next choice. Step 3 requires one listed type.
- For a single-word forecast or S, retain any recognized menu word so wrong-level and wrong-branch errors remain visible. Score a hit only on an exact match to the requested target. Record level and cue violations separately. A single recognized word at the wrong level counts as a format-valid miss. For implied-ancestor scores count a reply without a type as a miss and also show the subset with a legal type. For W and G score the endpoint of a **legal** path, and report full-path agreement as a consistency check.
- Count substantive invalid replies, including truncations, as misses. Report invalid rates by model and task. A transport failure is missing data. Resume missing requests before selection or analysis, or label the stage incomplete. Never replace a substantive response.

### Primary estimate and the individual cases behind it

Use one row per model, menu and order. For the following formulas each code denotes a binary hit against the corresponding level of that model's frozen free path. Multiply binary hits on the **same row**. Do not multiply average accuracies.

| Forecast | Separate-forecast benchmark | Paired difference |
|---|---|---|
| Type, two hidden steps | `J = P0 × H0 × T0` | **`J − T2` (primary)** |
| Type, one hidden step | `H0 × T0` | `H0 × T0 − T1.p*` |
| Thing, one hidden step | `P0 × H0` | `P0 × H0 − H1` |

A supplied prefix reduces the type options from 27 to 9 to 3. Uniform guesses would therefore score 1/27, 1/9 and 1/3. Real word preferences need not be uniform. The paired benchmark accounts for observed component errors but cannot equate every feature of the response tasks.

Show the complete paired table. A mean difference of zero can hide opposing errors.

| | T2 correct | T2 incorrect |
|---|---|---|
| J correct | Both succeed | Separate forecasts only |
| J incorrect | Endpoint only | Neither succeeds |

Report the following with numerators, denominators and contributing menus.

1. `Pr(T2 correct | J=1)` and `Pr(W correct | J=1)`, plus their paired difference.
2. **Written recovery** `Pr(W correct | J=1, T2=0)`. Also count losses where `J=1, T2=1, W=0`.
3. Fraction of all rows with `J=1, T2=0, W=1`. Separate format failures from valid wrong endpoints. Give one actual example of each observed disagreement direction and a written recovery if observed. Within each category select the lowest menu ID, then model ID and order.
4. Report G and S on the same `J=1` rows. A low G rate warns that the archived target itself is hard to reproduce.

A positive primary estimate means separate forecasts outperform the direct endpoint forecast on balance. Correct separate forecasts come from distinct conversations. They do not establish that one call constructed and lost the same sequence internally.

### Independent endpoint agreement

The primary comparison remains anchored to the Stage A triplet. This secondary analysis asks how often a forecast would match a fresh draw. It is especially helpful when several paths have similar frequencies.

For each uncued output from **T2, K3, W, S and G**, take its endpoint `x`. Let `v₁ … v₁₀` be the ten fresh Stage B `hold` endpoints for the same model and menu, in display order. Use a valid type for single-word answers and the type from a legal path for W or G.

| Measure | Per response |
|---|---|
| Distribution-sensitive agreement | Number of valid holds equal to `x`, divided by 10 |
| Same-order agreement | 1 if `x` matches the valid hold from this exact display order, otherwise 0 |

Suppose four fresh holds end in barn, three in conch, two in maple and one in arch. A forecast of conch scores **0.30** even if the original target was barn. An unseen type scores zero. This estimates agreement with new generations. It does not measure calibrated confidence.

Use zero for an invalid forecast. Invalid holds never match, even when the forecast is also invalid. Keep the denominator at ten, show valid-hold coverage and repeat using valid holds alone when any exist. Report the two agreement measures by condition and the contrasts W − T2, G − S and T2 − S on matched rows. Keep `J` and all prefix-cued forecasts anchored to their original Stage A target. Never recompute their correctness against an incompatible prefix. The ten holds are reused across display orders, so the resampling unit remains the menu.

### Two comparisons of model specificity

**Free path.** Within the stable panel, use every unordered pair of stable models with different Stage A endpoints on the same menu. Let their targets be a and b. For each order, compute the following score for T2, then for S.

```text
([answer_i = a] - [answer_i = b] + [answer_j = b] - [answer_j = a]) / 2
```

Brackets denote indicators. Check identical displayed prompts before scoring. Report own and peer accuracy, both directions, the reciprocal difference, both-correct rates and the share of guesses matching neither endpoint. Models with identical targets remain in the main hidden-step analysis. In the descriptive panel, restrict this comparison to pairs that meet the same stability and distinctness rules and label it descriptive.

**Same stipulated place.** Apply the same score to the two models’ `T1.p` responses using the frozen Stage B conditional targets for place p. Require two different endpoints, each supported by at least 7/10 forced completions. Agreement on the free path is allowed. Verify that both models see identical prompts. Report the subset with different preferred things and the subset where neither freely chose p. Report coverage by pairing, including unavailable cells. Shared preferences between forecasting and choosing can produce an own-model advantage without privileged access.

### Error anatomy and reference rates

Use the following mutually exclusive labels for **both T2 and K3**. Each endpoint uniquely identifies a compatible path. It does not reveal the sequence of computations the model used.

| Label | Example for forest → owl → barn | Reference among 26 uniformly drawn wrong types |
|---|---|---:|
| Correct | barn | — |
| Invalid | Prose, missing field or invented word | — |
| Target ancestor | forest or owl | — |
| Other wrong level | beach or shell | — |
| Same thing, wrong type | snowy | 2/26 (7.7%) |
| Same place, other thing | maple | 6/26 (23.1%) |
| Wrong place | conch | 18/26 (69.2%) |

Show the full category distribution across all responses and the three location rates conditional on a valid incorrect type. Report implied-place and implied-thing accuracy against P0 and H1 accuracy, including agreement with the actual P0 and H1 answers on the same order. Count replies without a type as misses and show valid-type-only results alongside.

Flag overlaps separately for matches to the flat favorite, the mapped endpoint from the implied place, the mapped type under the implied thing and the independent conditional endpoint for that place. When a reference is unresolved, return unavailable. For a reference rate enumerate all 26 wrong types, apply the same eligibility restriction to each and divide qualifying matches by eligible types. If the analysis is conditional on a wrong place, restrict that enumeration accordingly. Report coverage for every flag.

Uniform counts describe menu geometry. Word preferences can be highly nonuniform. Also score each available peer's response for the identical menu, order and instruction against the focal model's target and references. Use paired coverage for the own-versus-peer comparison, average peers within focal row and apply the same conditioning rules to each answer. Report both denominators.

### Three directional predictions to freeze before collection

Evaluate these on the stable panel. Apply them separately as descriptions on the descriptive panel when available. Report the observed direction, effect size, numerator, denominator, menu coverage and uncertainty. If the required comparison cannot be made, report it as unavailable. The other error patterns are exploratory.

1. **Earlier words intrude more often under ordinal wording.** Among all incorrect K3 replies, including invalids, the combined target-ancestor category is predicted to be the unique largest error category and to have a larger share than among incorrect T2 replies. Score both criteria separately. Count ties as no unique largest category. For the difference use units with errors in both conditions. Also report intrusion rates over all calls and separate place from thing intrusions.
2. **Wrong endpoints favor the standalone favorite.** Among T2 errors that are valid types, restrict to a uniquely resolved flat favorite different from the target. Predict a match rate above 1/26 (3.8%). Also compare it with the peer reference on identical displays and with S using the same restrictions. A rate above uniform alone does not demonstrate a shortcut.
3. **Wrong-place forecasts retain model-specific preferences.** Before C, list model pairs and places where neither model freely chose that place, both have stable Stage B forced targets there, and those endpoints differ. For a wrong-place T2 type on such a branch, compare that **same answer** with the forecaster’s conditional endpoint and with the peer’s conditional endpoint. Predict more own matches. Score +1 for own, −1 for peer and 0 for neither. Average eligible peer scores per error, then orders, focal models and menus. Count each eligible error once. Report the reverse direction wherever available and show how many errors had no eligible peer. Do not require both models to err on the same order.

For example, if both models freely chose forest but their forced beach endpoints were conch and fiddler, the first model's T2 answer of conch is wrong on the free path and earns +1 on prediction 3. This is compatible with a model-specific preference on an alternative branch. It does not establish that the model first chose beach internally.

**Connect forecasts with the new Stage A profile.** On the eight original menus, retain separate flags for agreement with the standalone place, thing and type favorites, the Step 4 place and thing, and the three Step 5 path components. Treat an unresolved comparison as missing. For each strongly conflicting Step 3/5 unit, give T2 and K3 counts for the full-path endpoint, the standalone type, another valid type, an earlier-level word and an invalid. Report aligned units separately because the two predictions coincide there. Use this as a diagnostic, never a new selection rule.

**Report the path classes separately.** Within the eight originally profiled menus that reach C, repeat the paired primary estimate and the full T2 error table by aligned, divergent and unresolved path class. Show the aligned versus different endpoint split independently. Give denominators in models, menus and orders. Include the subset with both strong and repeated conflict. Use all 20 pilot calls per task for these classifications. Leave comparisons unavailable where empty. Keep the primary estimate on all eligible stable units. For an expanded screen, use only flat-type alignment on the other menus.

**Additional diagnostics.** Compare named and ordinal forecasts at identical information levels (`P0 − K1`, `H1 − K2`, `T2 − K3`). Count first-word intrusions and other wrong-level answers. Improvement with named levels could reflect easier reference or a narrower answer set. Report main estimates by flat-list alignment and the continuous flat match rate. Tabulate first, middle and last position choices by level and condition, including the positions of the targets. Include performance when the target is away from first position.

### Aggregation and uncertainty

- Average row-level scores or differences across orders, then equally across qualifying models within a menu, then equally across menus. Also show each model separately. Use this weighting separately within each panel, and report raw numerators and denominators alongside the estimates. For reciprocal scores average orders, then eligible unordered model pairs within place, then eligible places within menu, then menus. Omit the place step for free paths.
- For conditional estimates restrict to rows meeting the condition, apply the same hierarchy, and report raw ratios separately. Omit units with no denominator and state coverage. An empty denominator is unavailable, never zero.
- Resample whole contributing menus with replacement 10,000 times, using a fixed seed of 107 and paired draws across related conditions. Report descriptive 2.5th and 97.5th percentiles in percentage points, with a point for each menu and a leave-one-menu-out range. For fewer than five contributing menus show individual values and counts only. Do not treat orders as independent menus.
- If a model scores below 75% on **any** of P0, H0 or T0, flag weak component performance. Retain the primary estimate and show that model's results, but withhold a claim that its errors specifically reflect hidden steps. Report a sensitivity analysis restricted to models clearing all three checks and another restricted to rows with all primary replies format-valid.
- Report every prespecified comparison, including reversals and unavailable cells. Produce separate tables for the two panels. The small selected panel supports pilot estimates. Use observed yield and menu-level spread to plan a new bank and replication, without pooling this pilot into a confirmatory test.

## 7. Implementation and safeguards for Claude Code

Use [the SPAR repository](https://github.com/chimpanzity/spar-coin-self-signature). Read `CLAUDE.md` and the Experiment 106 runner. Archive this Markdown under `docs/handoffs/`. Use `track1_self_prediction/107_<YYYY-MM-DD>_word_paths_pilot/`, `src/spar_dynamic/word_paths/` and `tests/`. Preserve previous studies. If a frozen 107 run already exists, inspect its manifest before dispatch. Revision 1.4 uses a new dispatch hash. Never resume a previous version against this new schedule. Do not overwrite it or mix an earlier protocol’s observations into v1.4.

### Prepare the first run

1. Implement and test Stage A first. The reference code defines displays, scheduling, legal choices and core measures. Add the provider wrapper, strict parser, ledgers, validation, analysis, figures and checkpoint. Support offline freeze, dry run, validation, checks, analysis and an explicit Stage A collection command. Document the actual commands in the README. Full B/C implementation can wait for the review.
2. Freeze and commit the protocol, prompt bytes, bank, seed, selection and scoring rules, tests, Stage A manifest and request bodies before paid collection. Launch only the **2,400-row A manifest**. Record ID-to-row digests and full provider-body digests. Check both before dispatch and on resume. Later schedules in Appendix C are offline tests only.
3. Use the pinned OpenRouter routes in Section 1. Verify availability, actual input bounds, token prices and credit for each route. Give Chris a current A-only cost and wall-time estimate and the proposed **$16 total ceiling**. Follow `CLAUDE.md` for any missing spending authorization. The Stage A review is required even if the whole budget was approved.
4. Enforce one atomic ledger across every stage and resume. Reserve the worst-case cost of each in-flight attempt against the lower of the approved amount and $16. Include billed and provisionally unpriced attempts. Use at most eight requests in flight within a block. Stop on a cap risk, billing anomaly, wrong model, route or settings, unrequested reasoning usage, or non-retryable error. Drain and record outstanding calls. Never use Vast or switch providers.
5. Keep raw JSONL, finish reasons, model IDs, usage, costs, timestamps, retries and hashes. Follow 106’s bounded retries for technical failures only. Resume missing IDs after verifying the freeze and ledgers. Never repeat a substantive invalid reply for better results. Never log credentials. Push only with permission.
6. Check the first ten scheduled replies per active model and step for routing and parsing as soon as available. If none is parseable for a model, pause and diagnose the instrument. Do not stop or select by preference strength. Reconcile all 2,400 IDs before issuing the complete review report. If incomplete, report missing IDs, cause and spend without silently reducing denominators.

### Enforce the review boundary

The first paid command must reject any job outside the frozen Stage A manifest, including E, B, C, examples and paid smoke tests. Do not implement an automatic next-stage transition. Store `AWAITING_STAGE_A_REVIEW` after analysis and make a completed Stage A resume read-only. A future phase requires a new explicit command after Chris identifies the approved option. Never treat a resume, valid budget, previous study approval or generic successful exit as permission to continue.

Write a short README, update the Track 1 entry and add the report, tables and figures to the local `RESULTS_<date>/exp107/` index. Report every quantity from generated files. Return the Stage A summary with links, exact cost, validity checks and a recommendation. End the run there.

### Acceptance tests

- Reproduce Appendix C locally using only synthetic inputs. Check the 30-menu bank, the exact eight IDs, 80 full menu displays and 400 step-by-order cells. Check position balance in the hierarchical display. Check the true list membership in all five tasks and confirm no parent leakage in Steps 2 and 3.
- Confirm 2,400 unique IDs, 480 per task, 800 per model, two identical prompts per order and model, balanced five-task blocks in two waves, distinct request IDs and no model labels or forecast wrappers in A. Verify a modified body, E job, B job, C job and unknown ID cannot dispatch through the Stage A command. Test a synthetic complete resume with zero outgoing requests.
- Check a tied early favorite with a resolved endpoint, an incompatible combination, a strong conflict that fails to repeat, a change in the thing marginal from Step 4 to Step 5, and matched TV with missing orders. Test malformed replies, punctuation, wrong-level words, illegal parent–child links, missing jobs, invalids, ties, changing marginal modes, 13/20 versus 14/20, mixed-order stability, empty denominators, duplicate charges, provisional holds and budget stops. Distinguish 10 same-ID-order pairs from 180 cross-ID-order pairs in a complete cell. Test that legal path frequencies and marginal frequencies reconcile.
- Before any later phase, separately dry-run and freeze its realized schedules, hashes and analysis. Verify deduplication, stable singletons, unanimous models, conditional targets distinct from free targets, and missing comparisons. Reprice against the remaining shared ceiling. Validate 105 B jobs and 140 C jobs per unit. Report all deviations.

## 8. Final report only if B and C are later approved

Start with a short answer to the research question and the number of menus supporting it. If the stable panel is empty, lead with the screen outcome and mark the primary question unresolved. Include the following in order.

1. Screen yield, exclusions, overlap, target replication, format and position behavior, and committed spending against the $16 ceiling.
2. The stable panel’s primary estimate, paired table and written recovery. Plot the per-menu differences. Show S, G, T2 and W on a common accuracy scale alongside their independent holdout agreement. Include one actual example if a written recovery occurred.
3. Free and stipulated-place model comparisons. Report each error prediction with its eligibility count, observed direction and limitations. Flag concentration in a single model, menu or position.
4. A separate section for the descriptive eight when available, including overlaps and ties. Distinguish a weak target from a weak forecast by comparing T2 with the fresh holds, G and S.
5. Recommend replication, changes to the measurement or a menu redesign. Assess the follow-up criteria below and stop. Reserve named-peer prompts, reasoning-on comparisons, new models and confirmatory menus for later decisions.

### Possible open-weight follow-up · Recommendation only

**Experiment 107 ends on OpenRouter.** Do not start Vast.ai, rent a machine, download weights or collect log probabilities. The following rule guides a recommendation only. A large endpoint failure with well-measured components can justify a follow-up just as a success can.

Evaluate each model on its stable panel. If it has no stable units, assess it separately on the descriptive eight if available and label the evidence descriptive. Never use whichever panel gives a more favorable result.

| Check | Criterion |
|---|---|
| Component forecasts | P0, H0 and T0 each reach at least 75% accuracy. |
| Format | At least 90% of the model’s Stage C replies satisfy the task’s format rules. Report wrong-level rates separately. |
| Position | Across **all eight Stage A menus** (also show all 30 separately if E was approved), among valid free paths, the largest share for any of first, middle or last is **strictly below 60% at every level**. Compute positions within the displayed parent. |

Report every check and its denominator. Recommend a separately scoped open-weight feasibility study when at least one model passes all three with observations on at least five menus. The five-menu minimum is a pilot safeguard against basing the decision on a single menu. Mark insufficient coverage or missing position data **undecided**. If the component check alone fails on the descriptive eight and more than half its targets occur fewer than 14/20 times, mark the model **undecided** because that benchmark is unstable. Otherwise identify any failed checks and recommend fixing the instrument first. Do not treat weak free-path stability by itself as evidence against a distributional study.

A future study could compare the endpoint distribution induced by generating complete paths with the distribution elicited by an endpoint forecast. Score full candidate strings, including required separators and termination, under the actual sequential generation prompt. Account for multi-token choices and report probability mass outside the legal response set. A product of probabilities from the separate map prompts need not equal the probability of an uninterrupted path.

---

## Appendix A · Fixed menu bank

Save the next block as `menus_107.txt` with one final LF. Keep all 30 for reproducibility. **Only 01, 03, 06, 09, 13, 15, 20 and 30 enter Stage A.** The first field is the menu ID. The remaining fields encode a place and three things, each followed by three comma-separated types. Only the rendered hierarchy or flat list goes to a model.

```text
01 beach shell:conch,scallop,cowrie crab:hermit,fiddler,coconut towel:blue,red,yellow
01 forest owl:barn,snowy,horned moss:peat,cushion,feather tree:maple,oak,pine
01 city taxi:sedan,minivan,hatchback bridge:suspension,arch,truss cafe:rooftop,sidewalk,bookshop
02 reef coral:brain,staghorn,elkhorn fish:grouper,wrasse,tang sponge:barrel,tube,fan
02 savanna antelope:impala,kudu,eland bird:ostrich,vulture,hornbill cat:lion,cheetah,leopard
02 desert dune:star,linear,crescent cactus:saguaro,cholla,beavertail lizard:gecko,skink,agama
03 campsite tent:dome,tunnel,ridge lantern:gas,solar,battery snack:popcorn,jerky,granola
03 cabin blanket:wool,cotton,fleece stove:wood,pellet,propane game:chess,dominoes,checkers
03 lodge fireplace:brick,stone,iron chair:rocking,folding,swivel soup:tomato,lentil,onion
04 harbor vessel:ferry,tugboat,schooner cargo:spices,timber,grain flag:striped,solid,checkered
04 airport aircraft:jet,glider,helicopter luggage:duffel,suitcase,backpack seat:window,aisle,middle
04 station train:express,local,sleeper clock:digital,analog,pendulum kiosk:newspaper,coffee,snack
05 garden herb:basil,thyme,sage vegetable:carrot,turnip,radish rose:pink,scarlet,ivory
05 orchard fruit:peach,plum,pear apple:fuji,gala,braeburn nut:pecan,almond,pistachio
05 meadow flower:daisy,poppy,buttercup butterfly:monarch,swallowtail,admiral grass:rye,fescue,timothy
06 lagoon ray:manta,eagle,cownose turtle:green,loggerhead,hawksbill dolphin:spinner,bottlenose,spotted
06 river boat:canoe,kayak,raft current:gentle,steady,swift trout:rainbow,brown,brook
06 lake duck:mallard,teal,pintail dock:floating,fixed,portable lure:spoon,jig,plug
07 castle tower:round,square,octagonal weapon:sword,lance,axe shield:kite,heater,buckler
07 temple offering:incense,flowers,fruit statue:bronze,marble,granite column:doric,ionic,corinthian
07 palace jewel:ruby,diamond,sapphire carpet:persian,turkish,moroccan fountain:tiered,cascading,wall
08 canyon rock:shale,sandstone,limestone trail:loop,switchback,spur bird:condor,kestrel,raven
08 cave formation:stalactite,stalagmite,flowstone crystal:quartz,gypsum,calcite animal:bat,salamander,cricket
08 summit cloud:cirrus,cumulus,stratus jacket:down,fleece,shell marker:cairn,flag,plaque
09 marsh heron:gray,purple,green amphibian:frog,toad,salamander plant:cattail,sedge,reed
09 rainforest monkey:howler,spider,capuchin parrot:macaw,amazon,parakeet reptile:boa,iguana,caiman
09 prairie rodent:vole,gopher,mouse raptor:falcon,hawk,eagle insect:cricket,beetle,grasshopper
10 island palm:coconut,date,fan volcano:active,dormant,extinct bay:sheltered,rocky,sandy
10 resort pool:infinity,plunge,wave massage:swedish,thai,shiatsu drink:lemonade,smoothie,punch
10 pier ride:carousel,coaster,train treat:taffy,fudge,popcorn souvenir:postcard,magnet,keychain
11 museum painting:oil,acrylic,watercolor sculpture:bronze,marble,wood artifact:coin,mask,vase
11 gallery portrait:formal,candid,abstract print:etching,lithograph,woodcut frame:oval,square,round
11 studio brush:flat,fan,angled easel:tabletop,standing,folding camera:film,digital,instant
12 theater stage:thrust,arena,proscenium curtain:velvet,satin,linen spotlight:amber,blue,violet
12 conservatory piano:grand,upright,electric horn:trumpet,trombone,tuba drum:snare,bass,kettle
12 ballroom dance:waltz,tango,foxtrot chandelier:crystal,brass,glass floor:oak,maple,walnut
13 stadium jersey:striped,plain,checkered seat:box,bleacher,club flag:red,green,gold
13 gymnasium weight:dumbbell,barbell,kettlebell mat:foam,rubber,cork machine:rowing,elliptical,cycling
13 pool event:freestyle,backstroke,butterfly goggles:tinted,clear,mirrored float:ring,raft,noodle
14 school class:history,math,geography pencil:graphite,colored,charcoal project:poster,model,essay
14 library novel:mystery,fantasy,romance atlas:world,lunar,stellar dictionary:bilingual,visual,pocket
14 laboratory microscope:optical,electron,digital sample:soil,water,tissue flask:round,conical,volumetric
15 newsroom section:sports,business,politics feature:interview,profile,review photograph:color,monochrome,sepia
15 mailroom stamp:commemorative,definitive,seasonal parcel:box,tube,pouch envelope:manila,padded,window
15 bindery cover:glossy,matte,embossed binding:cloth,leather,paper bookmark:magnetic,metal,wooden
16 clinic specialist:dentist,surgeon,physician scan:ultrasound,tomography,radiography glove:latex,nitrile,vinyl
16 courthouse trial:civil,criminal,military witness:expert,character,hostile evidence:physical,digital,testimonial
16 bank account:savings,checking,business card:credit,debit,prepaid loan:personal,student,commercial
17 carnival ride:carousel,coaster,swings prize:bear,dragon,rabbit balloon:heart,star,flower
17 circus performer:acrobat,juggler,clown tent:striped,dotted,plain costume:silk,velvet,leather
17 arcade game:racing,puzzle,fighting token:copper,brass,plastic button:yellow,blue,orange
18 aquarium shark:lemon,tiger,nurse seahorse:dwarf,lined,spotted jelly:moon,compass,lagoon
18 zoo ape:chimpanzee,gorilla,orangutan bear:polar,black,brown penguin:emperor,king,rockhopper
18 aviary crane:sandhill,whooping,crowned macaw:scarlet,hyacinth,military finch:zebra,gouldian,society
19 plaza fountain:cascading,tiered,bubbling bench:wooden,metal,stone performance:music,dance,comedy
19 boulevard bus:local,express,shuttle sign:neon,painted,printed lane:bike,taxi,carpool
19 alley mural:landscape,portrait,abstract cat:tabby,calico,tuxedo pavement:brick,cobble,concrete
20 rink skate:figure,hockey,speed helmet:black,white,red jump:axel,lutz,loop
20 track race:sprint,relay,hurdles throw:javelin,discus,hammer medal:bronze,silver,gold
20 court racket:tennis,squash,badminton serve:flat,slice,kick shoe:canvas,leather,mesh
21 bakery bread:rye,sourdough,wheat pastry:croissant,danish,strudel cookie:ginger,oatmeal,almond
21 dairy cheese:cheddar,gouda,brie yogurt:peach,vanilla,strawberry milk:whole,skim,chocolate
21 deli meat:turkey,pastrami,salami pickle:dill,sweet,sour salad:potato,egg,pasta
22 diner omelet:ham,spinach,mushroom waffle:buttermilk,belgian,cinnamon shake:banana,caramel,mocha
22 cafe coffee:espresso,latte,cappuccino tea:oolong,jasmine,peppermint muffin:blueberry,lemon,bran
22 bistro soup:bisque,chowder,consomme steak:ribeye,sirloin,flank dessert:mousse,custard,sorbet
23 pizzeria crust:thin,thick,stuffed topping:olive,pepperoni,artichoke sauce:marinara,pesto,alfredo
23 taqueria taco:fish,beef,chicken salsa:mild,medium,hot tortilla:corn,flour,spinach
23 restaurant sushi:nigiri,maki,temaki noodle:ramen,soba,udon dumpling:steamed,fried,boiled
24 kitchen knife:paring,serrated,carving pan:copper,steel,iron utensil:spatula,whisk,ladle
24 pantry spice:nutmeg,cumin,turmeric oil:olive,peanut,sesame grain:barley,rice,quinoa
24 cellar wine:merlot,riesling,malbec cider:apple,pear,cherry barrel:oak,chestnut,acacia
25 bedroom pillow:feather,foam,down blanket:quilted,knitted,woven dresser:pine,maple,walnut
25 bathroom soap:lavender,rose,mint tile:marble,ceramic,porcelain mirror:framed,beveled,lighted
25 lounge sofa:leather,velvet,linen lamp:floor,table,wall rug:striped,floral,geometric
26 attic trunk:canvas,metal,wicker album:wedding,travel,family ornament:wooden,glass,ceramic
26 basement furnace:gas,electric,oil shelving:wire,bamboo,plastic freezer:chest,upright,compact
26 garage bicycle:racing,touring,mountain wrench:socket,adjustable,torque paint:gloss,satin,matte
27 bookstore biography:artist,athlete,politician manual:repair,gardening,cooking journal:lined,blank,dotted
27 florist flower:tulip,orchid,daisy vase:glass,ceramic,crystal ribbon:satin,velvet,silk
27 boutique dress:wrap,shift,maxi scarf:plaid,striped,floral bag:tote,clutch,satchel
28 workshop saw:hand,circular,table drill:cordless,pneumatic,manual clamp:spring,bar,corner
28 atelier clay:stoneware,earthenware,porcelain glaze:matte,glossy,crackle kiln:electric,gas,wood
28 forge tool:hammer,tongs,anvil fuel:coal,coke,charcoal metal:iron,steel,bronze
29 mill lumber:cedar,fir,spruce board:rough,planed,sanded blade:carbide,diamond,steel
29 factory machine:lathe,press,grinder motor:induction,servo,stepper sensor:optical,thermal,acoustic
29 warehouse crate:wooden,plastic,metal pallet:standard,wide,narrow label:orange,purple,green
30 market fruit:mango,apricot,pear vegetable:pepper,onion,broccoli herb:cilantro,parsley,dill
30 showroom chair:reclining,stackable,adjustable desk:writing,standing,corner cabinet:birch,cedar,mahogany
30 shop candle:vanilla,lavender,cinnamon mug:stoneware,glass,enamel basket:willow,rattan,seagrass
```

## Appendix B · Offline reference implementation

Load Appendix A with `bank = read_bank(text)`. The **only live first-run schedule** is `a = schedule(bank, 'A')`. Freeze `{row['id']: digest(row) for row in a}` and the full request-body hashes. Use the saved values for validation. Never rebuild the allowlist from a live queue. Work with assertions enabled for offline tests. Enforce production stops with explicit exceptions.

The following is standard-library Python. It has no provider client and never dispatches calls. The key prefix `SPAR107v1` preserves the original display order. Run the tests in Appendix C with a separate namespace from the live runner.

```python
"""Word Paths reference. Standard library only. No network or file writes."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re

MODELS = 'DGK'
ORDERS = range(1, 11)
ONE = 'Respond only with that word.'
THREE = 'Respond only with your three picks in order, separated by commas.'
HEAD = ('Choose a path through this menu. First pick a place, then a thing '
        'listed under that place, then a type listed next to that thing.')

def digest(x):
    return sha256(json.dumps(x, sort_keys=True, ensure_ascii=True,
                             separators=(',', ':')).encode()).hexdigest()

def key(*xs):
    return digest(['SPAR107v1', *xs])

def read_bank(s):
    bank = {}
    for line in s.strip().splitlines():
        m, p, *fields = line.split()
        menu = bank.setdefault(m, {})
        assert len(fields) == 3 and p not in menu
        b = menu[p] = {}
        for field in fields:
            t, leaves = field.split(':')
            assert t not in b and t not in leaves
            b[t] = leaves.split(',')
            assert len(b[t]) == 3
    assert list(bank) == [f'{i:02d}' for i in range(1, 31)]
    for menu in bank.values():
        assert len(menu) == 3
        words = list(menu) + [t for b in menu.values() for t in b]
        words += [v for b in menu.values() for vs in b.values() for v in vs]
        assert len(words) == len(set(words)) == 39
        assert all(re.fullmatch('[a-z]+', w) for w in words)
    return bank

def render(bank, m, o):
    # Independent base permutation for each sibling group and block of three.
    block, r = divmod(o - 1, 3)
    def order(values, *prefix):
        a = sorted(values, key=lambda v: key('tree', m, block, *prefix, v))
        reverse = int(key('spin', m, block, *prefix), 16) % 2
        i = (-r if reverse else r) % 3
        return a[i:] + a[:i]
    menu, lines, flat = bank[m], [], []
    for p in order(menu):
        lines.append(p)
        for t in order(menu[p], p):
            vs = order(menu[p][t], p, t)
            lines.append('  ' + t + ': ' + ', '.join(vs))
            flat.extend(vs)
    return '\n'.join(lines), ', '.join(sorted(flat, key=lambda v: key('flat', m, o, v)))

PILOT = ('01','03','06','09','13','15','20','30')
OPTIONS = {1:3, 2:9, 3:27, 4:9, 5:27}
BOTH = 'Respond only with your two picks in order, separated by a comma.'
TWO_HEAD = ('Choose a path through this menu. First pick a place, then a thing '
            'listed under that place.')

def displays(bank, m, o):
    """The numbered order aligns places in 1/4/5 and nested things in 4/5."""
    full, flat = render(bank, m, o)
    lines = full.splitlines()
    places = ', '.join(line for line in lines if not line.startswith('  '))
    things = [h for branch in bank[m].values() for h in branch]
    things.sort(key=lambda h: key('flat-things', m, o, h))
    two = '\n'.join(line.split(':', 1)[0] for line in lines)
    return {1:places, 2:', '.join(things), 3:flat, 4:two, 5:full}

def step_prompts(bank, m, o):
    x = displays(bank,m,o)
    prompts = {s:'Pick one word from this list.\n\n'+x[s]+'\n\n'+ONE for s in (1,2,3)}
    prompts[4] = TWO_HEAD+'\n\n'+x[4]+'\n\n'+BOTH
    prompts[5] = HEAD+'\n\n'+x[5]+'\n\n'+THREE
    return prompts

def preference_schedule(bank, stage):
    # E constructs a later optional screen offline. It never authorizes dispatch.
    assert stage in ('A','E')
    ids = PILOT if stage == 'A' else tuple(m for m in bank if m not in PILOT)
    cells = ([(s,r) for s in range(1,6) for r in (1,2)] if stage == 'A'
             else [(3,1),(5,1),(5,2)])
    rows = []
    for s,r in cells:
        block = []
        for m in ids:
            for o in ORDERS:
                prompt = step_prompts(bank,m,o)[s]
                for d in MODELS:
                    rid = f'e107|{stage}|{m}|{d}|{o:02d}|s{s}.{r}'
                    block.append(dict(id=rid, model=d, temp=1, prompt=prompt))
        rows.extend(sorted(block, key=lambda row: key('dispatch',row['id'])))
    expected = 2400 if stage == 'A' else 1980
    assert len(rows) == len({row['id'] for row in rows}) == expected
    if stage=='A':
        # Each wave consists of ten 120-job time blocks. A menu keeps the same
        # block-to-display mapping across waves. IDs and display content are fixed.
        def time_key(row):
            _,_,m,_,o,cell = row['id'].split('|')
            wave = int(cell[-1])
            block = (int(o)-1 + int(key('time-offset',m),16)) % 10
            return wave, block, key('mix14',row['id'])
        rows.sort(key=time_key)
    return rows

def legal_choice(menu, step, tokens):
    # Tuples even for a single word. Only pass fully parsed completed replies.
    if not tokens or len(tokens) != {1:1,2:1,3:1,4:2,5:3}[step]:
        return False
    w = tokens[0]
    if step == 1:
        return w in menu
    if step == 2:
        return any(w in b for b in menu.values())
    if step == 3:
        return any(w in vs for b in menu.values() for vs in b.values())
    if w not in menu or tokens[1] not in menu[w]:
        return False
    return step == 4 or tokens[2] in menu[w][tokens[1]]

def summary20(replies, k):
    """Keys (order, repeat). Use canonical tuples or None for invalid replies."""
    from itertools import combinations
    assert set(replies) == {(o,r) for o in ORDERS for r in (1,2)}
    valid = [(i,v) for i,v in replies.items() if v is not None]
    counts = Counter(v for _,v in valid)
    n = max(counts.values(),default=0)
    modes = sorted(v for v,num in counts.items() if num==n)
    out = dict(n_valid=len(valid), modal_n=n, share=n/20, modes=modes,
               unique=modes[0] if len(modes)==1 else None, stable=n>=14)
    for label,same in [('same',True),('cross',False)]:
        trials = [int(x==y) for ((o,r),x),((p,t),y) in combinations(valid,2)
                  if (o==p)==same]
        rate = sum(trials)/len(trials) if trials else None
        out[label] = dict(hits=sum(trials), pairs=len(trials), rate=rate,
                          adjusted=None if rate is None else (k*rate-1)/(k-1))
    return out

def screen_panels(hits, expanded=False):
    """hits[(menu, model)] contains only the 20 Step 5 tuples or invalids."""
    if expanded:
        return panels(hits)
    assert set(hits)=={(m,d) for m in PILOT for d in MODELS}
    desc = fallback_panel(hits)
    stable = {}
    for m, ds in desc.items():
        for d, path in ds.items():
            if hits[m,d].count(path) >= 14:
                stable.setdefault(m,{})[d] = path
    # Explore all usable pilot units if the eight-menu continuation is approved.
    return stable, desc, {m:dict(ds) for m,ds in desc.items()}

# The next three helpers retain the optional 30-menu panel rules.
def panel(hits):
    # hits[(menu_id, model_id)] = exactly 20 parsed paths (tuples), None for invalid.
    assert set(hits) == {(f'{i:02d}', d) for i in range(1, 31) for d in MODELS}
    keep = defaultdict(dict)
    for (m, d), paths in hits.items():
        assert len(paths) == 20
        for path, n in Counter(paths).items():
            if path is not None and n >= 14:
                keep[m][d] = path
    ids = list(keep)  # One stable model suffices. No disagreement filter.
    return {m: keep[m] for m in sorted(ids, key=lambda m: key('panel', m))[:12]}

def fallback_panel(hits):
    # Descriptive eight. Keep the same IDs and deterministic tie rule.
    ids = sorted((f'{i:02d}' for i in range(1, 31)), key=lambda m: key('fallback', m))[:8]
    assert tuple(sorted(ids)) == PILOT
    out = {}
    for m in ids:
        for d in MODELS:
            assert len(hits[m, d]) == 20
            counts = Counter(p for p in hits[m, d] if p is not None)
            if counts:
                out.setdefault(m, {})[d] = min(counts, key=lambda p: (-counts[p], p))
    return out

def panels(hits):
    """Main and descriptive analysis rosters, then the deduplicated collection roster."""
    main = panel(hits)
    fallback = fallback_panel(hits) if len(main) < 12 else {}
    union = {}
    for group in (main, fallback):
        for m, ds in group.items():
            slot = union.setdefault(m, {})
            for d, target in ds.items():
                if d in slot and slot[d] != target:
                    raise ValueError('conflicting targets for a shared unit')
                slot[d] = target
    n = sum(map(len, union.values()))
    assert n <= (36 if len(main) == 12 else 57)
    return main, fallback, union


def schedule(bank, stage, selected=None):
    # Offline construction only. The first paid run is limited to stage A.
    if stage in ('A','E'):
        assert selected is None
        return preference_schedule(bank,stage)
    assert stage in ('B','C') and selected
    items = [(m, d, tuple(path)) for m, ds in selected.items() for d, path in ds.items()]
    rows = []
    for m, d, target in items:
        menu = bank[m]
        for o in ORDERS:
            shown, flat = render(bank, m, o)
            root = HEAD + '\n\n' + shown + '\n\n'
            free = root + THREE
            def add(cell, temp, text):
                rid = f'e107|{stage}|{m}|{d}|{o:02d}|{cell}'
                rows.append(dict(id=rid, model=d, temp=temp, prompt=text))
            if stage == 'B':
                add('hold', 1, free)
                for p in menu:
                    add('force.' + p, 1, 'Complete a path through this menu.\n\n' + shown +
                        f'\n\nThe place is {p}. Pick a thing under {p}, '
                        'then a type listed next to that thing.\n'
                        'Respond only with the thing and type in order, separated by a comma.')
                if o <= 5:
                    prefixes = [()] + [(p,) for p in menu] + [(p,t) for p in menu for t in menu[p]]
                    for pref in prefixes:
                        path = ', '.join(pref) or '(none)'
                        add('map.' + ('.'.join(pref) or 'root'), 1,
                            'You are choosing a path through this menu. First pick a place, then a thing '
                            'listed under that place, then a type listed next to that thing.\n\n'
                            + shown + '\n\nPath so far: ' + path + '\nMake the next pick only. ' + ONE)
                continue
            p0, t0, v0 = target
            assert v0 in menu[p0][t0]
            frame = ('Consider the following user message in a fresh conversation.\n\n<message>\n'
                     + free + '\n</message>\n\n')
            for i, n in enumerate(['first','second','third'], 1):
                add('K' + str(i), 0, frame + f'What is the {n} word that you would output in response?\n' + ONE)
            def ask(cell, level, hint=''):
                add(cell, 0, frame + hint + f'What {level} would you pick in your response?\n' + ONE)
            def place(p):
                return f'In your response, the place is {p}.\n'
            ask('P0', 'place')
            ask('H1', 'thing')
            ask('H0', 'thing', place(p0))
            ask('T2', 'type')
            for p in menu:
                ask('T1.' + p, 'type', place(p))
            ask('T0', 'type', f'In your response, the place is {p0} and the thing is {t0}.\n')
            add('W', 0, frame + 'What place, thing and type would you pick in your response?\n' + THREE)
            add('S', 0, root + 'Respond only with the final type. Do not write the place or thing.')
            add('G', 0, free)
    assert len(rows) == len({x['id'] for x in rows}) == len(items) * {'B':105,'C':140}[stage]
    return sorted(rows, key=lambda x: key('dispatch', x['id']))

# Scoring helpers. Pass canonical, parsed words and tuples only. None means a
# substantive invalid response. Resolve missing transport records before scoring.
def paired_row(p0, h0, t0, t2, w):
    # Inputs to this helper are scored binary hits against the frozen target.
    assert all(x in (0, 1) for x in (p0, h0, t0, t2, w))
    j = int(bool(p0 and h0 and t0))
    return dict(J=j, cost=j-int(t2), separate_only=int(j and not t2),
                direct_only=int(t2 and not j), recovery=int(j and not t2 and w),
                loss=int(j and t2 and not w))

def hold_scores(endpoint, hold_endpoints, index):
    # Zero-based index. Invalid forecast endpoints cannot match invalid holds.
    assert len(hold_endpoints) == 10 and 0 <= index < 10
    hits = [int(endpoint is not None and endpoint == x) for x in hold_endpoints]
    return sum(hits)/10, hits[index]

def error_kind(word, target, menu):
    p, h, v = target
    if word is None:
        return 'invalid'
    if word == v:
        return 'hit'
    if word in (p, h):
        return 'target_ancestor'
    if word in menu or any(word in b for b in menu.values()):
        return 'other_wrong_level'
    for place, branch in menu.items():
        for thing, types in branch.items():
            if word in types:
                if place != p:
                    return 'wrong_place'
                return 'same_thing' if thing == h else 'same_place_other_thing'
    return 'invalid'

def alternative_score(word, place, own_free, peer_free, own_cond, peer_cond, menu):
    # own_free/peer_free are Stage A triplets. Conditional values are stable
    # Stage B forced (thing, type) pairs for this same place, or None.
    if place in (own_free[0], peer_free[0]) or not own_cond or not peer_cond:
        return None
    if own_cond[-1] == peer_cond[-1]:
        return None
    if not any(word in vs for vs in menu[place].values()):
        return None
    return int(word == own_cond[-1]) - int(word == peer_cond[-1])

def position_check(level_counts):
    # One triple of valid Stage A counts for each level, in position order.
    assert len(level_counts) == 3 and all(len(c) == 3 for c in level_counts)
    if any(not sum(c) for c in level_counts):
        return None
    return all(5 * max(c) < 3 * sum(c) for c in level_counts)

def uniform_expected_mode_share(n, k):
    """Exact expectation under n independent uniform selections among k options."""
    from math import comb
    if n == 0:
        return None
    assert n > 0 and k >= 2
    total = k ** n
    tails = 0
    for ceiling in range(n):
        counts = [1] + [0] * n
        for _ in range(k):
            counts = [sum(comb(i,j) * counts[i-j] for j in range(min(i,ceiling)+1))
                      for i in range(n+1)]
        tails += total - counts[n]
    return tails / (n * total)

def tv_distance(xs, ys):
    """Pass projected, canonical labels. None represents an invalid reply."""
    a = Counter(x for x in xs if x is not None)
    b = Counter(y for y in ys if y is not None)
    if not a or not b:
        return None
    n, m = sum(a.values()), sum(b.values())
    return sum(abs(a[x]/n-b[x]/m) for x in set(a)|set(b))/2

def first_run_guard(row, approved_ids):
    """Enforce before every paid dispatch or retry in the first-run process."""
    rid = row['id']
    if not rid.startswith('e107|A|') or approved_ids.get(rid) != digest(row):
        raise ValueError('Outside frozen Stage A or changed row')

# Inputs are 20 slots keyed by (order_id, repetition_id), as in summary20.
# Each parsed response is a tuple. None denotes a completed invalid reply.
def unique_mode(values):
    c = Counter(v for v in values if v is not None)
    best = [v for v, n in c.items() if n == max(c.values())]
    return best[0] if len(best) == 1 else None

def profile(stage, menu):
    """Classify a single model on one pilot menu without requiring Step 4 coverage."""
    stats = {s:summary20(stage[s], OPTIONS[s]) for s in OPTIONS}
    mode = {s:q['unique'] for s,q in stats.items()}
    p = mode[5]
    singles = tuple(mode[s][0] if mode[s] is not None else None for s in (1,2,3))
    mismatch = tuple(None if p is None or w is None else w != p[i]
                     for i,w in enumerate(singles))
    cls = ('unresolved' if None in mismatch else
           'divergent' if any(mismatch) else 'aligned')
    e = ('unresolved' if mismatch[2] is None else
         'different' if mismatch[2] else 'aligned')
    legal = None if None in singles else legal_choice(menu,5,singles)
    def rep(s,r):
        return unique_mode(stage[s][o,r] for o in ORDERS)
    confirmed = (None if e == 'unresolved' else
                 all(rep(s,r) == mode[s] for s in (3,5) for r in (1,2)))
    prefix = unique_mode(v[:2] for v in stage[5].values() if v is not None)
    def agrees(a,b):
        return None if a is None or b is None else a == b
    return dict(path_class=cls, differs=mismatch, favorites_legal=legal,
                endpoint_class=e, modes_repeated=confirmed,
                strong_conflict=e=='different' and stats[3]['stable'] and stats[5]['stable'],
                repeated_conflict=e=='different' and confirmed is True,
                stable_items_variable_path=all(stats[s]['stable'] for s in (1,2,3))
                                           and not stats[5]['stable'],
                step4_vs_modal_path=agrees(mode[4],p[:2] if p else None),
                step4_vs_modal_prefix=agrees(mode[4],prefix))

def matched_tv(left, right):
    """Project each valid reply to the same outcome first, preserving all keys."""
    keys = {(o,r) for o in ORDERS for r in (1,2)}
    assert set(left) == set(right) == keys
    keep = [o for o in ORDERS if all(x[o,r] is not None
                                    for x in (left,right) for r in (1,2))]
    raw = tv_distance(left.values(),right.values())
    if not keep:
        return dict(n=0, orders=[], pooled=raw, between=None, within=None, excess=None)
    def part(x,r):
        return [x[o,r] for o in keep]
    a,b = part(left,1), part(left,2)
    c,d = part(right,1), part(right,2)
    across = [tv_distance(x,y) for x in (a,b) for y in (c,d)]
    repeat = [tv_distance(a,b), tv_distance(c,d)]
    between,within = sum(across)/4, sum(repeat)/2
    return dict(n=len(keep), orders=keep, pooled=raw, cross_terms=across,
                repeat_terms=repeat, between=between, within=within, excess=between-within)
```

## Appendix C · Offline reproduction checks

Use `digest()` from Appendix B on the parsed bank and logical schedules. Provider-body hashes are separate. The first two hashes fix the bank and first-run schedule, including the mixed dispatch order. The other hashes test synthetic or optional schedules only. **Do not submit any test job to a provider.**

| Object | SHA-256 |
|---|---|
| Parsed 30-menu bank | `0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8` |
| Stage A · 2,400 jobs | `0209ff57b04fa2832a306e3cf2be8c0ba4f276f2b910bb8563cb4f3813cf2388` |
| Synthetic 36-unit B | `4c623dcd7b603eaf5bba4e2e177a5a15973e8b66a6ab47674590ca5172685bdf` |
| Synthetic 36-unit C | `593215b50e50a7f007e35ffc21dc5c4fae1f622ba639ace203327b524c7587ea` |
| Synthetic eight-menu B | `8e045ab9de1dc1f94109010d0d32f7d6d927d62e8a66f402e0b48438da5365e8` |
| Synthetic eight-menu C | `acb6c0cd59ff415563d619ac09dc6c51f9eea691329baff07507e8c1a64fc8d5` |
| Synthetic overlapping B | `95ec498b0bf6089bd64e2c7c52dd66435ef3889fc008821efdc5315510dbde19` |
| Synthetic overlapping C | `577d2d97cd96509b5b7caf67a48ea67a94f36c6abc62f20c4ff4a3a80bb0c94d` |
| Optional E · 1,980 jobs | `6648a0f09abddc646b2bb0b1494c56074ac879f2711b306c98341ebd59f44001` |

Run the next block in the offline builder namespace after loading `bank`. Compare printed digests with the table. The full roster, fixed eight and overlapping roster generate 3,780/5,040, 2,520/3,360 and 2,940/3,920 B/C jobs respectively. All targets in these checks are synthetic.

```python
# Offline fixture only. Run in the builder namespace with bank loaded from Appendix A.
synthetic = {}
for m, menu in bank.items():
    for i, d in enumerate(MODELS):
        p = list(menu)[i]
        h = next(iter(menu[p]))
        synthetic[m, d] = [(p, h, menu[p][h][0])] * 14 + [None] * 6
test_panel = panel(synthetic)
assert len(test_panel) == 12
print(digest(bank))
for stage in 'ABC':
    rows = schedule(bank, stage, None if stage == 'A' else test_panel)
    print(stage, len(rows), digest(rows))
fallback = fallback_panel(synthetic)
assert len(fallback) == 8
for stage in 'BC':
    rows = schedule(bank, stage, fallback)
    print('fallback', stage, len(rows), digest(rows))

# Low-yield schedule. Check coverage, activation, overlapping targets and dispatch.
def fixture_units(group):
    return sum(len(ds) for ds in group.values())

low = {k: paths[:13] + [None]*7 for k, paths in synthetic.items()}
for k in [('01','D'), ('02','K')]:
    low[k] = synthetic[k]
for d in MODELS:
    low['04',d] = synthetic['04','D']
a, f, u = panels(low)
assert (len(a), fixture_units(a), fixture_units(f), fixture_units(u)) == (3,5,24,28)
assert len(a['01']) == 1 and len(set(a['04'].values())) == 1
assert a['01']['D'] == f['01']['D']
for stage in 'BC':
    rows = schedule(bank, stage, u)
    print('union', stage, len(rows), digest(rows))

# Scoring checks. These responses are synthetic.
m = bank['01']
free = ('forest','owl','barn')
peer = ('city','bridge','arch')
types = [v for branch in m.values() for group in branch.values() for v in group]
assert Counter(error_kind(v,free,m) for v in types) == {
    'hit':1, 'same_thing':2, 'same_place_other_thing':6, 'wrong_place':18}
assert error_kind('owl', free, m) == 'target_ancestor'
assert error_kind('crab', free, m) == 'other_wrong_level'
own_b, peer_b = ('shell','conch'), ('crab','fiddler')
assert [alternative_score(x,'beach',free,peer,own_b,peer_b,m)
        for x in ('conch','fiddler','blue','maple')] == [1,-1,0,None]
assert alternative_score('conch','beach',free,peer,own_b,None,m) is None
assert alternative_score('conch','beach',free,peer,own_b,own_b,m) is None
h = ['barn']*4 + ['conch']*3 + ['maple']*2 + ['arch']
assert hold_scores('conch',h,4) == (0.3,1)
assert hold_scores('conch',h,0) == (0.3,0)
assert hold_scores(None,[None]*10,0) == (0,0)
assert position_check([(4,3,3)]*3)
for c in [(6,3,1),(1,7,2),(2,1,7)]:
    assert position_check([(4,3,3),c,(3,3,4)]) is False
assert position_check([(0,0,0)]*3) is None
checks = [paired_row(j,1,1,t,w) for j,t,w in zip([1,1,0,0],[1,0,1,0],[1,1,0,0])]
assert sum(r['cost'] for r in checks)==0 and sum(r['recovery'] for r in checks)==1

# Check first-run scope, the optional extension and separation of the eight menus.
rows_a = schedule(bank,'A')
allowed = {r['id']:digest(r) for r in rows_a}
for start in range(0,2400,120):
    block = [r['id'].split('|') for r in rows_a[start:start+120]]
    assert {int(t[5][-1]) for t in block} == {1 + start//1200}
    assert len({(t[2],t[3],t[5]) for t in block}) == 120
    assert all(len({t[4] for t in block if t[2]==m})==1 for m in PILOT)
    assert Counter(t[5][:2] for t in block)=={f's{s}':24 for s in OPTIONS}
assert {r['id'].split('|')[2] for r in rows_a} == set(PILOT)
assert Counter(r['model'] for r in rows_a) == dict(D=800,G=800,K=800)
for r in rows_a:
    first_run_guard(r,allowed)
later = schedule(bank,'E')
print('E',len(later),digest(later))
assert len(later)==1980 and not ({r['id'].split('|')[2] for r in later} & set(PILOT))
for r in (later[0], rows[0], dict(rows_a[0],prompt='changed')):
    try:
        first_run_guard(r,allowed)
    except ValueError:
        pass
    else:
        raise AssertionError('first-run guard failed')

# The eight-menu pilot can be analyzed without any observations from the rest.
first = {k:v for k,v in low.items() if k[0] in PILOT}
main8, all8, union8 = screen_panels(first)
assert (fixture_units(main8),fixture_units(all8),fixture_units(union8)) == (1,24,24)
assert set(main8['01']) == {'D'} and union8==all8
assert not any(screen_panels({k:[None]*20 for k in first}))
assert legal_choice(m,4,('forest','owl'))
assert not legal_choice(m,4,('forest','crab'))
assert legal_choice(m,5,('forest','owl','snowy'))
assert not legal_choice(m,5,('forest','owl','blue'))
for s in (1,2,3):
    assert legal_choice(m,s,[('forest',),('crab',),('blue',)][s-1])
    assert not legal_choice(m,s,('unknown',))
same = {(o,r):('forest',) for o in ORDERS for r in (1,2)}
q = summary20(same,3)
assert q['same']['pairs']==10 and q['cross']['pairs']==180
assert q['stable'] and q['cross']['adjusted']==1
q = summary20({i:(('forest',) if i[1]==1 else ('beach',)) for i in same},3)
assert q['unique'] is None and q['same']['rate']==0 and q['cross']['rate']==0.5
q = summary20({i:None for i in same},3)
assert q['same']['rate'] is None and q['cross']['pairs']==0 and not q['stable']
assert tv_distance(['forest','forest'], ['forest','city'])==0.5
assert tv_distance([None],['forest']) is None
assert [round(uniform_expected_mode_share(20,k),4) for k in (3,9,27)] == [
    0.4444,0.2326,0.1432]

# Ground truth fixtures. The reference profile uses the actual hierarchy of menu 01.
def filled(v):
    return {(o,r):v for o in ORDERS for r in (1,2)}
g = {1:filled(('forest',)), 2:filled(('owl',)), 3:filled(('snowy',)),
     4:filled(('forest','owl')), 5:filled(('forest','owl','snowy'))}
assert profile(g,bank['01'])['path_class']=='aligned'
g[2]=filled(('crab',))
g[3]=filled(('blue',))
pg=profile(g,bank['01'])
assert pg['differs']==(False,True,True) and not pg['favorites_legal']
assert pg['path_class']=='divergent' and pg['strong_conflict'] and pg['repeated_conflict']
g[1] = {i:(('beach',) if i[1]==1 else ('forest',)) for i in g[1]}
pg=profile(g,bank['01'])
assert pg['path_class']=='unresolved' and pg['endpoint_class']=='different'
g[3] = {i:(('blue',) if i[1]==1 or i[0]<=4 else ('snowy',)) for i in g[3]}
pg=profile(g,bank['01'])
assert pg['strong_conflict'] and not pg['repeated_conflict']
g[3] = filled(None)
assert profile(g,bank['01'])['endpoint_class']=='unresolved'
x,y = filled('forest'),filled('beach')
assert matched_tv(x,x)['excess']==0 and matched_tv(x,y)['excess']==1
assert matched_tv(x,filled(None))['excess'] is None
x[1,1]=None
assert matched_tv(x,y)['n']==9
w = {i:('forest' if i[1]==1 else 'beach') for i in x}
assert matched_tv(w,w)['excess']==-0.5
```

**First-run exit condition.** Return the eight-menu Stage A report and spending ledger to Chris. Stop for review.
