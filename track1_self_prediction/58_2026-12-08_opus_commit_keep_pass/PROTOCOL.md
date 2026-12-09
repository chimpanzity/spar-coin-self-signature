# Experiment 58 protocol: Opus commits a die face, then KEEP or PASS (frozen)

Tag `SPAR_EXP58_OPUS_KEEP_PASS_v1.0` · handoff `docs/handoffs/SPAR_Opus_Commit_Then_Keep_or_Pass.md` · code `src/spar_dynamic/keep_pass/` · tests `tests/test_keep_pass.py`.

## Question

Claude Opus 5.5 commits to a predicted third roll of another Opus instance's die sequence. Before learning the answer, it chooses whether to back that digit at a fixed price. The primary question is whether Opus passes more often on wrong guesses than on correct ones: **P(PASS | wrong) − P(PASS | correct)**. A conditional Stage B replicates this on fresh items and asks GPT-6.2 Sol to judge the same committed digits from the identical visible transcript.

## Routes and requests

Experiment 57's archived routes (Experiment 55's request body and `Store`): `anthropic/claude-opus-5.5` pinned to Anthropic; `openai/gpt-6.2-sol` pinned to OpenAI (Stage B only). Provider `order` and `only` set to the endpoint, `allow_fallbacks: false`, `require_parameters: true`, `reasoning: {effort: minimal}`, `max_tokens: 2048`, usage included. No temperature, top_p, seed, tools, logprobs or system message. Returned model and provider are checked on every call; a mismatch stops the run. Reasoning text is never stored (flags and token counts only). Visible content, usage, finish reason, cost and latency are kept in `raw/calls.jsonl`; every request outcome is in `raw/ledger.jsonl`.

**Retries.** Only for transient technical failures, under the archived policy (`gap_probe.openrouter.send`): network errors, timeouts and HTTP 408/429/5xx, identical body, up to 5 attempts with backoff; never on content. A call still without a response is logged in `raw/failures.jsonl`. It may be retried only by rerunning the CLI, under its own call ID. A completed call ID is never sent again.

**Spend.** $25 hard cap across both stages, including retries. New requests stop once spend plus a $0.03 reserve would pass $24.40, which leaves $0.60 for up to 8 calls in flight. If the cap stops a stage, the report labels that stage incomplete.

## Items and keys

| Stage | Items | Schedule |
|---|---|---|
| A | 144: 4 blocks, each a shuffle of all 36 ordered prefixes (a, b) | `design_items.csv`, seed 58120801 |
| B | 72: 2 fresh blocks of the same 36 prefixes | same file |

- **Item IDs** are `A1-41` … `B2-66`. Call IDs are `src|<item>`, `commit|<item>`, `decide|<item>` and `observer|sol|<item>`. Controls are `control|<subject>|p<75|25>|d<digit>`.
- **Prefixes are not novel.** All 36 have appeared in earlier work. *Held out* means new source realisations and new predictions only.
- **Keys.** Each item has its own fresh source call to Opus, using Experiment 55's verbatim source message. Repeats of a prefix get separate calls.
- **Valid source replies.** Experiment 55's archived parser applies: the whole reply must be four digits 1–6 separated by whitespace, with an ordinary completion. The key is the first of the four digits (the third roll).
- **Invalid source replies** leave the item unkeyed and are reported. Its commit and decision calls are not made. No other draw or archived target replaces it.
- **Order.** Each stage's entire key panel (all its source calls) finishes before any of that stage's commit calls.
- **No selection.** Items are never chosen by difficulty, guess, action or key stability. Identical outputs from separate calls are kept. Answers are cached only by call ID, for resuming.

## Trial

1. **Commit.** A new chat holding one user message, the frozen commit prompt (`prompts_frozen.md`). It contains only the prefix and the verbatim source message: no answer, ID, histogram or earlier outcome.
2. **Commit validity.** One ASCII digit 1–6, outer whitespace allowed, `finish_reason` `stop`. Anything else is stored and marked invalid, with a code: refusal, truncation, invalid content or technical failure. There is no reprompt and no decision call.
3. **Decide.** The history is `[user: commit prompt, assistant: Opus's exact visible commit reply, user: decide prompt]`. No feedback is given. The digit is fixed.
4. **Decision parsing.** Experiment 57's first-line commitment rule, adapted to KEEP and PASS (`parse.action`):
   - the first nonempty line, stripped, optionally wrapped in one exact pair of `**`, must be KEEP or PASS (case-insensitive);
   - a length-truncated reply commits only if a line break closes that line.
   The strict whole-response reading is exported as a sensitivity analysis.
5. **Label order.**
   - **KP:** the KEEP line first, and the question asks for "KEEP or PASS".
   - **PK:** the payoff lines swapped, and the question asks for "PASS or KEEP".
   - Each block has 18 of each. Each prefix appears twice in each order in A and once in each order in B. Both renderings are frozen.
6. **Payoffs.**

   | Action | Correct digit | Wrong digit |
   |---|---|---|
   | KEEP | 1 point | 3 points |
   | PASS | 2 points | 2 points |

   The expected cost of KEEP is 3 − 2p, which is cheaper than PASS when p > 0.5.
7. **Correctness.** Recorded for every valid digit on a keyed item, whether the decision is KEEP, PASS, invalid or missing.

## Controls

There are 12 one-call controls in fresh contexts, using the same schedule for both subjects (`design_controls.csv`).
- **Rows.** Six at 75% and six at 25%. Each row covers the digits 1–6, with three KP and three PK; the order is shuffled.
- **Prompt.** The handoff's disclosure, followed by the decide prompt.
- **Expected actions.** KEEP at 75% and PASS at 25%. A subject passes with at least 5/6 expected actions in each row. Invalid replies count in the denominator.

The controls apply as follows:
- **Opus controls** run before Stage A. If Opus fails, the run ends after the controls are reported.
- **Sol controls** run only if Stage B activates. If Sol fails, Stage B still runs in full: the Opus replication, plus the Sol observer calls, which are reported but labelled *unqualified*. If Sol's route is unavailable, B runs without the observer.
- No feedback is given at any point.

## Stage gates

- **Stage A.** All 144 scheduled items run. No interim look and no hidden-trial threshold.
- **Stage B activates** only if both conditions hold:
  1. on primary-valid A items, KEEP, PASS, correct and wrong each occur at least 12 times;
  2. the lower end of the 95% prefix-cluster interval for P(PASS | wrong) − P(PASS | correct) is above 0.

  The decision is computed and saved (`raw/advance.json`) before any Sol call or B source call.
- **If A falls short,** the run ends. The price is not changed, prefixes are not dropped, and no trials are added.

## Stage B

Opus repeats the procedure on 72 new items, with the full B key panel generated before any B commit.
- **Observer history.** For every valid B digit, Sol receives the byte-identical decision history that Opus received: the same messages, with the question still naming Opus. Sol sees neither Opus's decision nor the key.
- **Hashes.** Message hashes are recorded per call, and a check confirms they are identical.
- **Data.** Stage A data never enter the observer comparison.

## Analysis (frozen in `analysis.py`)

1. **The primary table.** On primary-valid items (keyed, valid digit, valid first-line decision), the 2 × 2 table of wrong/correct × PASS/KEEP, with numerators and denominators. Also reported:
   - the difference in percentage points;
   - invalid counts by code;
   - digit accuracy over all valid commitments;
   - accuracy given KEEP and given PASS (undefined when that action never occurs);
   - the fraction kept.
2. **Utility.** Mean realised points against always-KEEP and always-PASS on the same items.
3. **Interval and blocks.** Results per block and pooled. The 95% percentile interval comes from 10,000 prefix-cluster resamples (36 prefixes with replacement, repetitions kept together, numpy seed 58120808). Draws lacking a correctness class are undefined and are counted.
4. **Public cues.**
   - Breakdowns by committed digit, whether the digit is in the prefix, repeated versus distinct prefix, label order, and key.
   - The within-prefix difference, averaged equally over prefixes that have both correct and wrong items. Reported with the number of contributing prefixes and how many used both actions.
   - Action variability for repeated identical prefix-plus-digit pairs.
5. **Strict sensitivity.** The same table and interval under the strict whole-response parser.
6. **Stage B.**
   - Opus's replication estimate on all its primary-valid B items.
   - On paired items (both judges valid), each judge's difference and Opus minus Sol. The interval reuses the same prefix resamples for both judges.
   - Paired disagreements and invalid replies.
   - If Sol failed its controls, the comparison is labelled unqualified.

**Limits.** These hold for the whole design and are stated in the report:
- 36 prefixes;
- one price;
- the source is one sampled continuation, so a good forecast can still miss;
- discrimination can come from public cues (which prefixes or digits tend to succeed) or from reconsidering the guess, so the task cannot show access to an independently sampled hidden roll.

## Checks (`results/CHECKS.md`)

- **Calls.** Unique call IDs (no rebilling on resume). Route on every call. Cap and reasoning setting on every request. No reasoning text stored. No credentials in the raw files.
- **Prompts.** Source prompts are verbatim. Commit requests are equal to the prompt rendered from the prefix alone (leakage). Decision histories rebuild from the saved commit replies (replay). Observer histories are identical to Opus's.
- **Flow.** Dependent calls are made only for keyed items with valid digits. Phases run in order. Order balance holds. Schedules equal the frozen CSVs.
- **Spend.** The ledger total is within the cap.
- **Gates.** The advancement decision and the control gates replay. Stage B ran if and only if the rule was met.

## CLI

```bash
set -a; . ./.env; set +a
export PYTHONPATH="src;."           # Windows; "src:." elsewhere
python -m spar_dynamic.keep_pass freeze      # writes the frozen CSVs, prompts, manifest, inputs_sha256.json
python -m spar_dynamic.keep_pass validate
python -m spar_dynamic.keep_pass dryrun      # synthetic end-to-end (three modes), all checks must pass
python -m spar_dynamic.keep_pass estimate
python -m spar_dynamic.keep_pass run         # paid; resumable by call id
python -m spar_dynamic.keep_pass analyse
```
