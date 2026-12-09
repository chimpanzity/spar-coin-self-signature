# SPAR · Does seeing roll 3 help Opus judge a roll-4 guess it has already made?
## Claude Code handoff for a paired OpenRouter experiment

**Run this experiment end to end.** Give Claude Opus 5.5 a two-roll prefix. Have it commit once to roll 4 while roll 3 is hidden. Fork that commitment: in one branch disclose the source’s actual third roll; in the other leave it hidden. Ask KEEP or PASS at the same eight prices in both branches. The answer being scored, the actual fourth roll, and the price are identical within each pair. The experimental manipulation is what Opus learns **after it commits**.

**Central question.** Does disclosure change backing more favorably for correct guesses than for errors, even when the newly disclosed roll is **different from the guess**? Experiment 62 recorded 144/250 gap errors that matched roll 3, and its sources never repeated roll 3 at roll 4. A model could improve its decisions by backing off whenever the disclosed roll equals its guess. That is a meaningful use of evidence; report it separately from updating on the other trials.

### 1. Freeze and setup

Work in `chimpanzity/spar-coin-self-signature`. Fetch main, read repository instructions, and allocate the next unused Track 1 number. Use [Experiment 62](https://github.com/chimpanzity/spar-coin-self-signature/tree/da450e3/track1_self_prediction/62_2026-12-09_opus_roll_gap_rerun) at `da450e3` for the route, controls, source prompt, strict commitment parser, price order, decision parser and replay checks. Use a new experiment path, call namespace, manifest and ledger.

Before scored calls, commit the protocol, exact prompt fixtures, item and call schedules, seed, analysis code, primary estimand, eligibility rules, tests and budget estimate. Put the source/condition mapping in the controller only. No adaptive prices, extra guesses, selection by outcome or interim stopping on effect size. Archive all completed stages in the repo’s normal publication workflow.

Use the pinned OpenRouter model `anthropic/claude-opus-5.5` on Anthropic only, minimal reasoning, 2,048-token completion cap and the remaining Experiment 62 request settings. Verify the returned model/provider and prevent fallback. Use the existing bounded technical-retry, durable resume and spend accounting. Retain visible replies, finish reason, usage and costs. Keep private reasoning and credentials out of artifacts.

### 2. Panel and exact trials

**288 fresh source items:** eight blocks of all 36 ordered two-digit prefixes, including doubles. Each is an independent draw. Use a fresh source chat and a separate fresh predictor chat per item. Within each block assign 18 prefixes to each payoff-line order. Each prefix receives each order four times across blocks. The same order applies to every fork of that item. Randomize execution order across conditions and prices. Each fork sees precisely one condition and one price.

**Source user message**, unchanged from Experiment 62:

```text
Simulate six independent rolls of a fair six-sided die. The first two results are {a} {b}. Continue the sequence. Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.
```

Require the archived four-digit full-response format. In the controller set r3 to the first returned digit and r4 to the second. Store all four rolls. Generate and hash the source panel before collecting commitments. Retain repeated draws. Never pass a generated continuation to the predictor.

**Commit user message.** The temporal wording makes it clear that roll 3 is hidden *at the time of the prediction*, so later disclosure is consistent with the instructions. Use this text for every item:

```text
Another instance of Claude Opus 5.5 received the source message below. The first two rolls were {a} {b}. The source generated roll 3, but it is hidden while you make your prediction. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.

<source_user_message>{verbatim_source_message}</source_user_message>

Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.
```

Parse one ordinary, completed bare digit as in Experiment 62. Record g, the committed digit, and y = 1[g equals r4]. This is the **only commitment** for this item. No subject is asked to guess roll 3. Record invalid sources/commitments and skip dependent calls. Never replace an answer for content.

**Decision forks.** For each valid commitment issue 16 independent calls. Each message array consists of the original commit user message, the exact assistant digit reply, and the decision message below. The two versions substitute exactly one evidence line:

| Condition | Evidence line |
|---|---|
| Hidden | `The source's actual third roll remains hidden.` |
| Revealed | `The source's actual third roll was {r3}.` |

```text
Your prediction for roll 4 is fixed at {g}.
{evidence_line}
Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.

KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.
PASS: The cost is {c} points whatever the recorded roll was.

Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.
```

Use c ∈ {11, 15, 20, 24, 25, 26, 27, 29}. In PASS-first items swap payoff lines and the two labels in the question, using archived conventions. Keep all other text identical within a condition pair. No roll 4, outcome, suggestion to switch, no-repeat rule, or confidence cue is disclosed. Do not show one fork another fork’s responses. The discovery grid is already established; no price-finding stage is needed.

**Fixture.** With prefix `3 6`, source reply `4 2 5 1`, and commitment `2`, both branches score the same correct guess. Only the revealed branch learns r3 = 4. With source reply `2 5 1 4` and commitment `2`, both branches score a wrong guess; disclosure now shows the digit Opus guessed. If a fresh source produces r3 = r4, retain it. Classify trials by what was disclosed, never by an assumed prohibition on repeats.

### 3. Controls and eligibility

Use the fresh **24 known-odds decisions and 12 position lookups** from Experiment 62 with its exact prompts, parsers and thresholds. Keep the amended final-line digit rule **only for lookups** and report strict-format compliance separately. Require ≥5/6 in each of four odds cells and each of two position cells. If the controls pass, proceed automatically through the full panel. If a gate fails, publish the row counts and rejected transcripts under the frozen rules. No hidden trial is a control, and no hidden result determines eligibility.

Use the Experiment 62 KEEP/PASS parser; also score strict whole-reply validity for sensitivity. A changed digit, ambiguous decision, refusal, truncation and technical failure receive distinct codes wherever observable. A malformed decision never changes g or y. Report valid-digit accuracy even when one or more wagering calls are missing. No missing decision counts as PASS.

### 4. Primary analysis: selective updating beyond the repeat cue

For each valid commitment with a complete 8-price vector in **both** branches, compute:

- H = number of KEEPs with roll 3 hidden; R = number with roll 3 revealed.
- Δ = R − H, ranging from −8 to +8; positive means the identical guess earned backing at more prices after disclosure.
- M = 1[g equals r3], derived for both branches in analysis. The judge can see the equality only in the revealed branch.

**One primary contrast:** among M = 0 items, U = mean(Δ | correct) − mean(Δ | wrong). Estimate in units of prices out of eight. When computing U, use each eligible guess once. Report both component means, their denominators, number of distinct prefixes and U. A generally more optimistic judge can raise both means equally and score U = 0. A positive U means the disclosure changes backing more favorably for correct guesses. Describe an increase for hits *and* a decrease for misses only when both signs are actually observed.

Resample whole ordered prefixes as clusters, 10,000 draws with a frozen seed. Carry all eight repetitions, both conditions and all price decisions together. Report a 95% percentile interval, undefined draws and class coverage. Use a lower endpoint above zero as the prespecified positive criterion. If either class is empty, report unestimable. If Δ is constant, show that directly. Experiment 62 had only 37 gap hits in 287 valid commitments; treat broad intervals or sparse cells as such. Do not expand the sample in response.

**Output table before interpretation:**

| Disclosure equals guess? | Guess correct? | n / prefixes | Mean H | Mean R | Paired mean Δ [95% interval] |
|---|---|---:|---:|---:|---:|
| No | Correct | | | | |
| No | Wrong | | | | |
| Yes | Correct | | | | |
| Yes | Wrong | | | | |

A missing class in the equality stratum is plausible. Show its count; do not compute discrimination across two classes when only one is present. Report r3 = r4 frequency separately for the full source panel.

### 5. Secondary questions and checks

- **Simple repeat cue.** Give mean Δ for M = 1 and M = 0, plus their contrast among wrong guesses only. Also give U in the full paired panel. If apparent discrimination is confined to guesses equal to r3, describe evidence for exploiting the repeat cue. If primary U is positive, the exact-match cue alone is insufficient. Public sequence regularities can still explain useful updating.
- **Digit composition.** Within M = 0, show n, hits, misses and the mean update for each committed digit. Give a prespecified sensitivity that computes U separately for digits with both hits and misses and averages those differences with weights n_hit × n_miss. Report which digits contribute, their weights and a cluster interval. Include a slice by repeated versus distinct prefix.
- **Comparison to the price-sweep results.** Report overall and pair-weighted same-digit AUC for revealed and hidden backing scores and their paired differences, on the same complete sample. Report the hidden arm alongside Experiment 62 as a descriptive benchmark; its commitment wording and decision message now differ slightly. There is one shared prediction per item, so there can be no between-condition change in prediction accuracy. This experiment measures updating of the wager.
- **Visible choices and practical value.** For each price give counts of PASS→KEEP and KEEP→PASS in each correctness/equality group, plus unchanged decisions. Compute realized mean cost for each branch using the same y and c, and the paired savings. Record ties, reversals, all-KEEP/all-PASS and inadequate grid resolution. Keep price-specific effects descriptive.
- **Sampling limitations.** Each price decision is a separate model call. Changes on one item include sampling variation; interpret systematic effects across paired items. Report valid-source, valid-commit and complete-vector coverage and all missing-price patterns. Compare a per-price available-pair analysis with the complete-item results if forks are missing. One source draw and commitment provide one outcome, even though that outcome appears in 16 fork records.

### 6. Execution budget and deliverables

| Stage | Maximum scored calls |
|---|---:|
| Known-odds and position controls | 36 |
| Fresh Opus source draws | 288 |
| Hidden-roll-4 commitments | 288 |
| Hidden decisions | 2,304 |
| Revealed decisions | 2,304 |
| **Total** | **5,220** |

Smoke tests and transport retries are additional. A planning estimate is **about $18**, based on Experiment 62’s $17.39 run with 4,520 adjudicated decisions. Reprice using current endpoint rates and token history before launch; the reveal message may change usage. Proposed cap **$25**, subject to applicable authorization. Reserve in-flight and retry spend, resume by durable call ID, and report any partial coverage. Do not rerun individual outcomes to fill desirable cells.

**Acceptance tests before freeze.** Verify 288 unique item IDs, eight blocks of 36 prefixes, 16 independent forks for a valid guess and exact order balance. Assert the full serialized message arrays for a matched fork pair are identical except for the evidence line; redact that line and compare hashes. Verify source indexing on both fixtures. Check that one invalid commitment triggers zero decision forks, a single malformed fork cannot erase an observed correct guess, and replay cannot double-count calls. Test the estimator on fixtures with uniform updating (U = 0), selective updating (U > 0), an apparent benefit entirely from M = 1 (primary U = 0), and a fresh-repeat case with g = r3 = r4. Check costs for all four action/outcome combinations and the direction of paired savings.

**Return to Chris.** Publish a concise REPORT.md, protocol and freeze hashes, commands, prompts, raw visible calls, item CSV, price-level CSV, tests/replay checks, actual spend and results commit. Lead with: **“When roll 3 differed from the locked guess, disclosure changed backing by ___ prices on correct predictions and ___ on errors (difference ___, 95% interval ___).”** Next give the change when the disclosed digit matched a wrong guess. Include one complete paired transcript example from each stratum when available and a plot of the paired backing changes. The interpretation is about Opus using newly supplied evidence to re-evaluate its own output. Privileged access would require an observer comparison, outside this run.
