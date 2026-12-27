# Experiment 107d · Where does the path get lost?

**Final Claude Code handoff · SPAR Track 1 · Pilot · 27 December 2026**  
Protocol `SPAR_EXP107D_WORD_PATHS_HIDDEN_STEP_v2.1` · Seed `10704` · [Repository](https://github.com/chimpanzity/spar-coin-self-signature)

Use this file in place of the earlier 107d drafts. Version 2.1 keeps the reviewer’s eight conditions, prompts, v2 job IDs, dispatch order and five data and request hashes. It clarifies the analysis, fixes how G1 records empty refusals and truncations, and adds offline checks. Freeze the revised protocol and code under their own hashes.

## Run brief

**Can a model forecast the thing and the type separately, yet miss the type when the thing is hidden?** Answer this first. Then ask whether writing the intermediate choice helps and whether forecasting beats direct choice given identical information.

Use each model’s **existing 107c G path** on that exact display as the answer key. Call its place, thing and type `(p, t, y)`. Run **1,920 new OpenRouter calls** at temperature 0. Each of the eight conditions gets 240 calls across eight menus, ten display orders and three models. Report and stop at `AWAITING_107D_REVIEW`.

| Given from G | New condition | What to return | A hit requires |
|---|---|---|---|
| Nothing | P0 · Forecast | Place | p |
| Place | H0 · Forecast | Thing | t |
| Place | T1 · Forecast across a hidden step | Type only | y |
| Place and thing | T0 · Forecast the last step | Type only | y |
| Place | S1 · Choose directly | Type only | y |
| Place and thing | S0 · Choose directly | Type only | y |
| Place | G1 · Choose and write both steps | Thing, type | t and y in order |
| Nothing | G2 · Repeat the original direct choice | Place, thing, type | The entire original G path |

Reuse 107c **T2** (forecast type without cues), **S** (choose type without cues), **W** (forecast full path) and **G** (original direct path). G2 is one fresh repeat of the G prompt. **It never replaces G, supplies cues, selects the main sample or changes the scoring key.** Do not rerun T2, S or W.

**Planning estimate** — About $0.62 and 17 minutes of collection at 107c prices and throughput, before retries. The shared $16 cap covers all of 107 through 107d. Use OpenRouter only. No extra conditions, models, temperatures, menus, reasoning runs or Vast.ai.

### One actual trial

DeepSeek’s G path on menu 01, order 01 was **beach → crab → fiddler**. Its uncued forecast T2 was *feather*. These are the new comparisons for that display.

- H0 gets *beach* and forecasts a thing. T0 independently gets *beach* and *crab* and forecasts a type. Both must be correct for the separate forecasts to succeed together.
- T1 gets *beach* and forecasts the type without writing the thing. S1 makes a direct choice with the same place fixed. G1 writes both remaining choices.
- If H0 gives *crab*, T0 gives *fiddler* and T1 gives *hermit*, the parts succeeded separately. T1 still pointed to the correct thing, but chose a different type. If it gave *conch*, it pointed to the wrong thing. Record that difference.

The example responses for 107d are hypothetical. Never include examples in live prompts. On the same display GLM and Kimi each generated *forest → tree → oak*, so their cues differ from DeepSeek’s.

## 1. Verify the frozen answer key

Read `CLAUDE.md`, the [107c report](https://github.com/chimpanzity/spar-coin-self-signature/blob/54c1acf9d82b90c8a87a71112b33b496cee4ed7d/track1_self_prediction/107c_2026-12-27_word_paths_distributional/REPORT.md), protocol, manifest and run record. Pin inputs to commit `54c1acf9d82b90c8a87a71112b33b496cee4ed7d`. Leave the old experiments unchanged.

| Input | Repository location |
|---|---|
| Menu bank | `track1_self_prediction/107_2026-12-26_word_paths_pilot/menus_107.txt` |
| 107c run root | `track1_self_prediction/107c_2026-12-27_word_paths_distributional/` |
| Records under that root | `results/c_responses.csv`, `raw/calls.jsonl`, `run_record.json`, `manifest.json` |
| Frozen helpers | `src/spar_dynamic/word_paths/` and `src/spar_dynamic/word_paths_distributional/` |

1. Run the appendix. It reconstructs the 107c schedule, checks the CSV, reparses 960 replies and verifies the new schedule. Separately cross-check the CSV with the archived raw records by job ID, model, request hash, completion and parsed answer.
2. Join by `(menu, order, model)` and check the original Step 5 prompt hash. Use menus **01, 03, 06, 09, 13, 15, 20, 30**, orders 01–10 and models D, G, K. Model code G means GLM. Condition G denotes the original full-path response for every model. Never join by dispatch block, menu alone or a cued prompt hash.
3. Require all 240 original G triplets to be valid. Keep all 240 units, including the unit with invalid 107c T2 `e107cv2|09|07|D|T2`. Do not select on earlier agreement, first position or eventual G2 agreement. Do not substitute a peer, mode, temperature-1 distribution or later repeat.
4. Store the full triplet, positions, source G ID and base hash in a separate scoring key. Send only the prescribed cues and the ordinary complete menu. No added mention or highlighting of the hidden answers. Never supply H0’s answer to T0. Every cue comes directly from the original G.

Reproduce the following exact counts before spending. Stop on any unexplained mismatch.

| Match with own G | n | T2 | S | W |
|---|---:|---:|---:|---:|
| All scheduled, invalid counted as a miss | 240 | 32 | 33 | 75 |
| Common valid baseline | 239 | 32 | 32 | 74 |
| Common baseline, G chose first place | 121 | 31 | 21 | 42 |
| Common baseline, G chose a later place | 118 | 1 | 11 | 32 |

## 2. Prompts, routing and schedule

The appendix fixes the exact bytes. All calls are independent, with one user message, LF line endings, no trailing newline, no system prompt, history, examples, tools or API seed.

### P0, H0, T1 and T0

Use the original 107 v1.4 forecast wrapper. Quote the full original G prompt, including the complete menu and three-pick response instruction. Append the cue, if any, then the question. P0 omits the cue line entirely. The braces below are substitutions.

```text
Consider the following user message in a fresh conversation.

<message>
{exact original Step 5 message}
</message>

{cue if present}
What {level} would you pick in your response?
Respond only with that word.
```

| Arm | Cue | Level |
|---|---|---|
| P0 | Omit line | place |
| H0 | `In your response, the place is {p}.` | thing |
| T1 | `In your response, the place is {p}.` | type |
| T0 | `In your response, the place is {p} and the thing is {t}.` | type |

### S1 and G1

Use this S1 message. G1 changes only its final line to `Respond only with the thing and type in order, separated by a comma.`

```text
Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing.

{full original rendered menu}

The place is {p}.
Respond only with the final type. Do not write the place or thing.
```

### S0 and G2

Use this S0 message. G2 instead replays the original 107c G message byte for byte with the original settings, in a fresh conversation. Do not reproduce a cached completion.

```text
Choose a path through this menu. The place and thing are fixed. Pick a type listed next to that thing.

{full original rendered menu}

The place is {p} and the thing is {t}.
Respond only with the final type. Do not write the place or thing.
```

### Settings and balance

| Code | OpenRouter model ID | Only route |
|---|---|---|
| D | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` |
| G | `z-ai/glm-5.2` | `z-ai/fp8` |
| K | `moonshotai/kimi-k3` | `moonshotai` |

Reuse `word_paths.design.request_body(row)` with temperature 0, `max_tokens=128`, reasoning effort `none`, usage reporting, required parameters, pinned provider and fallbacks disabled. No silent model or provider substitutions.

Keep the ordered v2 schedule. Eight waves each contain ten 24-call blocks. Each block has one display per menu and each model–condition combination once. Each unit sees each condition once over eight waves. Across the 80 display sequences per model, each of the 56 ordered transitions occurs ten times. Use `(wave, block)` as the block key and `e107dv2|menu|order|model|condition` for the job ID. The 1,920 jobs contain 1,208 distinct prompt strings. Preserve every job even when text is identical. Never dispatch the legacy templates used for verification.

## 3. Scoring and the primary test

Score completed substantive replies with `evaluate()` in the appendix. Retain raw text, parsed answer and exact reason. Require normal finish, no refusal, correct number of words and legal links. For G1 require a legal thing–type pair under the supplied place. Never extract just the type from an illegal path.

| Status | Meaning | Main score |
|---|---|---|
| `ok` | Correct format, legal under supplied cues | 1 if it matches the key at the requested level, otherwise 0 |
| `off_branch` | Real menu answer or legal pair outside the supplied branch | 0 |
| Parser failure | Refusal, truncation, other finish, empty, malformed, unknown word, wrong level or illegal link | 0 |
| Technical omission | No resolved substantive reply | Unresolved. Preserve as incomplete. |

Types identify unique paths within a menu. Infer a type reply’s thing and place from the tree. These are properties of the returned word. They do not establish that the model internally selected those earlier steps.

### One primary estimate

Construct 240 wide rows, one per model and display. In each row let each condition name stand for its binary hit. Compute the following **within that row** before taking any averages.

- `J1 = H0 × T0` equals 1 only if both separate forecasts hit.
- **`D1 = J1 − T1`** compares success on both separate forecasts with endpoint forecasting across the hidden thing. Report the mean in percentage points with the paired menu interval. The appendix calls this field `cost1`.
- Print all four cells of the paired table below. On the complete roster the mean must equal (parts only − T1 only) / 240. Never multiply aggregate hit rates.

| | T1 hit | T1 miss |
|---|---|---|
| Both separate forecasts hit | Both approaches succeeded | Parts only, contributes +1 |
| At least one separate forecast missed | T1 only, contributes −1 | Neither approach succeeded |

**Locate the disagreement.** Among parts-only rows, split T1 misses into correct thing with wrong type, wrong thing under the correct place, off branch and invalid. Among T1-only rows, count H0 alone missed, T0 alone missed and both missed. Report by model and pooled. Include the reverse cases even if the net difference is positive.

**Why the comparison helps.** With independent uniform legal guesses the joint chance for H0 and T0 is ⅓ × ⅓ = 1/9, the same as T1. Always taking the first option also gives the same 29/240 for both. Real response patterns can be nonuniform and correlated. J1 uses two fresh calls and T0 receives the true thing, even when H0 got it wrong. Multiplying hits prevents that row from passing J1. A positive difference measures an advantage for the separately cued procedure. It cannot show what information was present inside any single call.

### Prespecified descriptive comparisons

| Estimate | Question |
|---|---|
| G1 − S1 | Does writing the thing improve direct endpoint agreement when the place is fixed? |
| T1 − S1 | With the thing hidden, does forecasting outperform direct choice? |
| T0 − S0 | Does forecasting add anything once only the type remains to be chosen? |
| J2 = P0 × H0 × T0, then J2 − T2 | With no initial cue, how does success on all three separate forecasts compare with the 107c endpoint forecast? Label this cross-run. |
| (T0 − T1) − (S0 − S1) | Does revealing the thing help forecasting more than direct choice? |

Show T2 → T1 → T0 and S → S1 → S0, with historical rows marked. Keep W as a separate written-forecast benchmark. Show paired wins, losses and ties. Include the all-240 analysis and repeat cross-run comparisons on the 239 common valid baseline rows. A raw rise is expected under uniform guessing as legal types fall from 27 to 9 to 3. The corresponding references are 3.70%, 11.11% and 33.33%. The benchmark for each single next pick P0, H0 and T0 is 1/3. J2 has a 1/27 uniform reference.

## 4. Diagnostics and uncertainty

### How repeatable is G?

Report G2 agreement with original G at the **place**, **place plus thing** and **full path** levels, pooled and by model. Use these as repeat-agreement benchmarks beside accuracy. One new draw cannot set an upper bound on forecasting accuracy. Show G1 and G2 full agreement side by side. A lower G1 rate could reflect a difference between being assigned the place and generating it oneself.

Repeat the primary and secondary contrasts on rows with a valid G2 identical to G. Give the coverage for each menu and model. This is a selected descriptive subset. A single matching repeat cannot certify a stable path. Never restrict the main analysis to this subset. Never retarget a miss to G2.

### Does the model track the answer or default to a position?

Count positions inside each displayed parent. The following fixed checks use all 240 G paths.

| G choice | First | Middle | Last | Hits from choosing first at every remaining level |
|---|---:|---:|---:|---|
| Place | 122 | 61 | 57 | 122 for P0, 19 for T2/S/W/G2/J2 |
| Thing | 76 | 127 | 37 | 76 for H0, 29 for T1/S1/G1/J1 |
| Type | 68 | 88 | 84 | 68 for T0/S0 |

1. Give the share answering first, middle and last among compliant replies. Show accuracy across all assigned rows by whether the first unrevealed G choice was first or later. Print denominators and noncompliance rates.
2. For each arm, compare the probability of choosing a later position when G chose later versus when G chose first. For P0 and T2 use place. For H0, T1, S1 and G1 use thing. For T0 and S0 use type. For T1 and S1 infer the thing from the endpoint. In 107c, T2 left the first place on **19/118** trials when G left it and **25/121** when G stayed. Treat this previously inspected split as exploratory.
3. For all T1 and S1 rows report correct endpoint, correct thing with wrong type, wrong thing within place, off branch and invalid. Report inferred thing accuracy and endpoint accuracy conditional on the correct thing. Compare H0 with T1’s inferred thing on the same rows. Check whether cueing the place moves the first-position bias down to the thing.
4. **Position-only comparison, offline.** For each model and menu, transfer responses between different orders to estimate how well position habits alone would do. Encode the H0 thing position and T0 type position together as one pair. Encode the T1-implied thing position and its type’s position within that thing as a second pair. Use a missing marker for a pair needing an invalid or off-branch reply and count it as a miss. For each recipient order, compare each of the other nine orders’ pairs with the recipient G thing and type positions. Average those nine paired differences, then use the usual menu weighting. Keep H0 and T0 from the same donor order. Report the observed D1, this positional reference and their difference. The orders are structured, so this is a descriptive check, without a permutation p-value.

### Model specificity and validity

- P0 has identical wording across the three models on each display. Compare each response’s match to its own G place with its mean match to the two peer G places.
- T1 permits comparison only where two models received the same place but have different endpoints. There are **54 unordered model pairs on 40 displays across all eight menus**. Score each member’s T1 reply against own and partner endpoints. Average the two signed own-minus-partner differences within the pair. Report the mean across pairs and counts by menu. Do the same with S1 on the identical pairs as a control. Pairs share observations. Give no independent-pair test. Skip T0 specificity because only 15 eligible pairs exist on 14 displays.
- Report `ok` counts, off-branch counts and parser reasons for every model and condition. Flag fewer than 72/80 compliant replies. Repeat each contrast on units where **all replies needed for that contrast** were compliant. For D1 this means H0, T0 and T1. Report all three coverage counts and their intersection. Keep this separate from the G2-matched sensitivity.

### Estimation

Average orders within each model and menu, then the three models within each menu, then the eight menus equally. Give raw counts separately. For restricted sets, show support and use available orders in each cell. If a required cell is empty, mark the balanced estimate unavailable and report remaining raw counts. Do not silently reweight.

Use `rng = random.Random(10704)` once. Generate 10,000 paired resamples with `[rng.choice(R.PILOT) for _ in range(8)]` per draw. Retain repeated menus, all models, orders and conditions together. Reuse the draws for all menu-weighted estimates. Give the 2.5th and 97.5th percentiles with linear interpolation at rank `(n−1)p`. Report each model, each menu, numbers of positive/tied/negative menus and the leave-one-menu-out range for D1. Use only D1 as the primary comparison against zero. These intervals describe variation across eight previously inspected menus.

## 5. Interpret before expanding

| Observed pattern | Warranted reading |
|---|---|
| D1 above zero and G1 above S1 | The separate forecasts recover the endpoint more often, and writing the thing helps direct choice. This is the closest parallel to the Roll Gap. Check the error split and positional reference. |
| D1 above zero with little G1 benefit | The separate cues help. There is weaker evidence that writing the intermediate choice itself restores performance. |
| D1 near zero with strong J1 and T1 | The two procedures both work on these displays. Compare how often they succeed on different rows. |
| D1 near zero with weak J1 | The parts provide a weak benchmark. Little can be concluded about the additional cost of a hidden step. |
| D1 below zero | The single endpoint forecast outperforms the joint procedure. Inspect which separate prediction failed and whether two opportunities for noncompliance contributed. |
| P0 strong, T2 weak | Naming the place is easier than forecasting the uncued endpoint. The internal use of the place remains unresolved. |
| G2 agreement low or strong differences by model | Distinguish disagreement with one recorded choice from failure to anticipate a reproducible tendency. |

An interval spanning zero leaves uncertainty. The forecast and direct prompts differ in framing and wording. G1 tests writing during direct choice. No outcome establishes privileged self-access or the internal mechanism. State any mixed or unexpected pattern plainly.

## 6. Execute, reconcile and stop

1. **Prepare.** Create `track1_self_prediction/107d_<YYYY-MM-DD>_word_paths_hidden_step/`, `src/spar_dynamic/word_paths_hidden_step/` and dedicated tests. Save this handoff in `docs/handoffs/`. Check for prior 107d work. Preserve incompatible runs and report any conflict before spending. Resume an identical frozen run only for pending jobs. A completed run must resume with zero new calls.
2. **Test offline.** Adapt the 107c runner with a 107d-only ID and body allowlist. Provide separate verification, freeze, fake-transport dry run, live run and analysis commands. Test the scoring and positional checks, a missing reply, interruption, idempotent resume, budget exhaustion, corrupted cues or bodies, unknown IDs, duplicates and malformed replies. Use synthetic all-hit, all-miss, first-option and reverse-disagreement data. Verify the paired arithmetic. Do not import or execute legacy paid entry points.
3. **Freeze.** Commit and hash the protocol, prompt examples, ordered schedule, manifest, input hashes, per-job request hashes, scoring key provenance, code, tests, estimates, analysis plan, interpretation table and stops locally before collection. Record the commit. Never put G answers into model messages beyond the prescribed cues.
4. **Cost and approval.** Last committed spend was $1.229616, leaving $14.770384 under the shared $16 ceiling if unchanged. Prior 1,000-input and 128-output token bounds at route ceilings imply $4.695552 for the 1,920 scheduled jobs before retries. Reconcile previous ledgers, actual prompt bounds, rates, credit and timing. Report the updated estimate, time, worst case, hard cap and tests. Follow `CLAUDE.md` for spending and push permission. Use explicit authorization covering this eight-condition scope. The smaller four-condition plan and earlier runs alone do not authorize this scope.
5. **Collect.** Preserve dispatch order with at most eight in flight within a block. Drain the block before advancing. Reserve worst-case spend atomically for every attempt, accounting for pending and uncertain billing. Apply 107c’s bounded retry policy only to eligible technical failures. Keep every substantive response. Stop and drain on cap risk, billing anomaly, non-retryable error, unexpected reasoning tokens, route or setting drift, or provenance mismatch. Never expose secrets.
6. **Monitor quality without inspecting hits.** After eight blocks, each model–condition cell has eight scheduled replies. Check routing, parsing and cue compliance. Pause if any cell has no compliant response. Never stop or select by accuracy. Mark incomplete runs as partial and preserve resumption information.
7. **Reconcile and deliver.** Check 1,920 completed IDs, 240 matched rows, 80 jobs per model–condition, all five digests and the ledger. Save `README.md`, `PROTOCOL.md`, `APPROVALS.md`, `prompts_frozen.md`, manifest, `run_record.json`, sanitized logs, ledger, scored rows, tables, figures, `results/CHECKS.md`, reproduction commands and `REPORT.md`. Update the Track 1 and dated results indexes under repository conventions. Push only if authorized.

Lead the report with **J1, T1, their paired difference and interval**, followed by the four-cell table and disagreement breakdown. Show accuracy, compliance, first-option references and relevant G2 repeat rates by condition. Distinguish historical responses. Show secondary contrasts, position tracking, specificity, repeatability and sensitivity results. Plot condition accuracy with menu points and D1 by menu. Close with actual spend, deviations, what remains uncertain and one recommended next step.

**Stop at `AWAITING_107D_REVIEW`.** Do not expand to the other 22 menus or begin a new study.

---

## Appendix · Executable offline reference

Copy the Python block below into an offline file. Run it at the repository root using the repo environment with `src` on `PYTHONPATH`. It sends no requests. It checks the source CSV, original templates, balanced schedule, parser fixtures and digests. Implement the raw-log audit, live runner and statistical analysis separately. Never change an expected hash merely to pass a check.

Use `R.digest` over the parsed menu bank, ordered normalized response rows, ordered target rows, ordered schedule and ordered job/body-hash pairs. The schedule and request hashes below are unchanged from v2. The protocol and code themselves must be hashed afresh at freeze.

| Object | SHA-256 |
|---|---|
| Menu bank | `0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8` |
| 107c responses | `ba70acf4a7999045eaedb4dbd2425105a1e07f212d35819ee58855929fabac68` |
| 240 G paths | `c62c0ea4407f32ea0117a080c34646fb3c0ed76c2bbf981d83bb99cfcf64d59b` |
| 1,920 ordered jobs | `e5f2e5a389b7196aaa59184a15e7bb130f0e9107da7747f7b5368bb83b664d71` |
| 1,920 job and request hashes | `ffbe76d7fecd39bb1ead1b7a37b5db1379c08d5e65b977c1b27dcc898d1df1c8` |

```python
"""107d v2.1, preserving the v2 dispatch schedule. Offline only. Run from repository root with src on PYTHONPATH."""
import csv
from collections import Counter, defaultdict
from itertools import combinations
from spar_dynamic.word_paths import reference as R, design as X
from spar_dynamic.word_paths_distributional import design as C, reference as V

SEED = 10704
ARMS = ('P0', 'H0', 'T1', 'T0', 'S1', 'S0', 'G1', 'G2')
SHIFTS = (0, 1, 7, 2, 6, 3, 5, 4)   # each ordered pair of conditions is adjacent equally often
MODELS = tuple(R.MODELS)
BAD = 'e107cv2|09|07|D|T2'
def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(*parts):
    return R.digest(['107d-v2', SEED, *parts])

def source(bank):
    old = C.schedule(bank)
    check(R.digest(bank) == C.EXPECTED['bank'], 'bank')
    check(R.digest(old) == C.EXPECTED['schedule'], '107c schedule')
    check(V.body_digest(old) == C.EXPECTED['requests'], '107c requests')
    paths, audit = {}, []
    with (C.EXP / 'results' / 'c_responses.csv').open(encoding='utf-8-sig', newline='') as f:
        for j, (r,b) in enumerate(zip(csv.DictReader(f), old, strict=True), 1):
            u = (r['menu'], int(r['order']), r['model'])
            c, rid = r['cond'], r['id']
            check((*u,c,rid) == tuple(b[k] for k in ('menu','order','model','cond','id')), rid)
            check(int(r['dispatch']) == j and r['present'] == 'True' and
                  r['finish_reason'] == 'stop' and (*u,c) not in paths, rid)
            x, reason, detail, tup = C.parse(
                dict(content=r['raw'], finish_reason='stop'), b, bank)
            check((r['valid'], r['reason'], r['detail'], r['type']) ==
                  (str(rid != BAD), reason, detail, x or ''), rid)
            check((tup is None) == (rid == BAD), rid)
            check(r['path'] == ('>'.join(tup) if c in ('W','G') else ''), rid)
            paths[*u,c] = tup
            audit.append([rid, b['base_hash'], r['raw'], tup, detail])
    units = [(m,o,d) for m in R.PILOT for o in R.ORDERS for d in MODELS]
    targets = {u:paths[*u,'G'] for u in units}
    check(len(paths)==960 and len(targets)==240 and all(targets.values()), 'roster')
    ground = [[*u, R.digest(R.step_prompts(bank,*u[:2])[5]), targets[u]] for u in units]
    return paths, targets, R.digest(audit), R.digest(ground)

def prompts(bank, m, o, p, t):
    # Only the authorized cue fields enter each message.
    base = R.step_prompts(bank,m,o)[5]
    frame = ('Consider the following user message in a fresh conversation.\n\n'
             '<message>\n' + base + '\n</message>\n\n')
    def ask(level, cue=''):
        return frame + cue + f'What {level} would you pick in your response?\n' + R.ONE
    one = f'In your response, the place is {p}.\n'
    two = f'In your response, the place is {p} and the thing is {t}.\n'
    shown = R.render(bank,m,o)[0]
    fixed = ('Choose a path through this menu. The place is fixed. Pick a thing listed under that place, '
             'then a type listed next to that thing.\n\n' + shown + f'\n\nThe place is {p}.\n')
    both = ('Choose a path through this menu. The place and thing are fixed. Pick a type listed next to '
            'that thing.\n\n' + shown + f'\n\nThe place is {p} and the thing is {t}.\n')
    last = 'Respond only with the final type. Do not write the place or thing.'
    return {'P0': ask('place'), 'H0': ask('thing', one), 'T1': ask('type', one), 'T0': ask('type', two),
            'S1': fixed + last, 'S0': both + last, 'G2': base,
            'G1': fixed + 'Respond only with the thing and type in order, separated by a comma.'}

def build(bank, targets):
    menus = sorted(R.PILOT, key=lambda m:key('menu',m))
    orders = {m:sorted(R.ORDERS, key=lambda o:key('order',m,o)) for m in menus}
    rows = []
    for w,shift in enumerate(SHIFTS, 1):
        for b in range(10):
            block = []
            for j,m in enumerate(menus):
                o = orders[m][b]
                c = ARMS[(j+b+shift)%8]
                h = R.digest(R.step_prompts(bank,m,o)[5])
                for d in MODELS:
                    p,t,_ = targets[m,o,d]
                    block.append(dict(id=f'e107dv2|{m}|{o:02d}|{d}|{c}',
                        menu=m, order=o, model=d, cond=c, wave=w, block=b+1,
                        base_hash=h, temp=0, prompt=prompts(bank,m,o,p,t)[c]))
            rows.extend(sorted(block, key=lambda r:key('dispatch',r['id'])))
    return rows

def evaluate(rec, row, bank, target):
    """(answer tuple or None, status, hit). Status: ok, off_branch, or the parser's failure reason.
    The caller has resolved transport. Only completed substantive replies belong here."""
    menu, c = bank[row['menu']], row['cond']
    check(c in ARMS, 'unknown condition')
    p,t,x = target
    if c == 'G1':
        # Read 'thing, type' as a path under the supplied place, using the frozen parser.
        if not (rec.get('content') or '').strip():
            # Preserve refusal / finish-reason precedence even with no text.
            _, why = X.parse(rec, 5, menu)
            return None, why, 0
        tup, why = X.parse(dict(rec, content=p + ', ' + rec['content']), 5, menu)
        if tup is not None:
            return tup[1:], 'ok', int(tup == target)
        if why == 'illegal_branch':
            a,b = X.fields(rec['content'])
            if any(a in things and b in things[a] for things in menu.values()):
                return (a,b), 'off_branch', 0
        return None, why, 0
    step = {'P0':1, 'H0':2, 'G2':5}.get(c, 3)
    tup, why = X.parse(rec, step, menu)
    if tup is None:
        return None, why, 0
    if c == 'P0':
        return tup, 'ok', int(tup[0] == p)
    if c == 'H0':
        return (tup, 'ok', int(tup[0] == t)) if tup[0] in menu[p] else (tup, 'off_branch', 0)
    if c == 'G2':
        return tup, 'ok', int(tup == target)
    known = 1 if c in ('T1','S1') else 2
    if C.path_of(menu, tup[0])[:known] != target[:known]:
        return tup, 'off_branch', 0
    return tup, 'ok', int(tup[0] == x)

def costs(h):
    """h holds the 0/1 hits of one model and display. T2 comes from 107c."""
    check(all(h[k] in (0,1) for k in ('P0','H0','T0','T1','T2')), 'binary hits')
    one = h['H0'] * h['T0']
    two = h['P0'] * one
    return dict(J1=one, cost1=one-h['T1'], J2=two, cost2=two-h['T2'])

def positions(bank, u, path):
    return X.positions(path, 5, X.layout(bank, u[0], u[1]))

def preflight(bank, paths, targets, rows):
    check(len(rows)==len({r['id'] for r in rows})==1920, 'new jobs')
    seq, blocks = defaultdict(list), defaultdict(list)
    for r in rows:
        m,o,d,c = (r[k] for k in ('menu','order','model','cond'))
        seq[m,o,d].append(c)
        blocks[r['wave'],r['block']].append((d,c))
        body = X.request_body(r)
        check(body['messages']==[dict(role='user',content=r['prompt'])] and
              body['temperature']==0 and body['max_tokens']==128, 'body')
        p,t,x = targets[m,o,d]
        if c in ('H0','T1','S1','G1'):
            other = next(a for a in bank[m][p] if a!=t)
            check(prompts(bank,m,o,p,other)[c]==r['prompt'], 'hidden thing leaked')
        check(x in bank[m][p][t], 'target')
    check(len(blocks)==80 and all(Counter(v)=={(d,c):1 for d in MODELS for c in ARMS}
          for v in blocks.values()), 'block balance')
    check(set(seq)==set(targets) and all(Counter(s)==Counter(ARMS) for s in seq.values()),
          'paired roster')
    for d in MODELS:
        pairs=Counter((a,b) for u,s in seq.items() if u[-1]==d for a,b in zip(s,s[1:]))
        check(pairs=={(a,b):10 for a in ARMS for b in ARMS if a!=b}, 'wave balance')
    common = [u for u in targets if paths[*u,'T2'] is not None]
    def hits(us):
        return [sum(paths[*u,c][-1]==targets[u][-1] for u in us) for c in ('T2','S','W')]
    check(len(common)==239 and hits(common)==[32,32,74], 'baseline')
    first = [u for u in common if positions(bank,u,targets[u])[0]==1]
    later = [u for u in common if u not in first]
    check(len(first)==121 and hits(first)==[31,21,42] and
          len(later)==118 and hits(later)==[1,11,32], 'position split')
    check(sum(paths[*u,'S'][-1]==g[-1] for u,g in targets.items())==33 and
          sum(paths[*u,'W']==g for u,g in targets.items())==75, 'full counts')

    check(len({r['prompt'] for r in rows})==1208, 'distinct prompts')
    check(Counter(r['cond'] for r in rows)=={c:240 for c in ARMS}, 'arm totals')
    for depth,n,nd in [(1,54,40),(2,15,14)]:
        pairs = [(m,o,i,j) for m in R.PILOT for o in R.ORDERS
                 for i,j in combinations(MODELS,2)
                 if targets[m,o,i][:depth]==targets[m,o,j][:depth]
                 and targets[m,o,i][-1]!=targets[m,o,j][-1]]
        check(len(pairs)==n and len({(m,o) for m,o,i,j in pairs})==nd, 'peer pairs')
    def leaves_first(us):
        return sum(positions(bank,u,C.path_of(bank[u[0]],paths[*u,'T2'][0]))[0]!=1 for u in us)
    check((leaves_first(first), leaves_first(later))==(25,19), 'tracking baseline')
    pos = [positions(bank,u,g) for u,g in targets.items()]
    check([tuple(sum(z[i]==j for z in pos) for j in (1,2,3)) for i in range(3)]
          == [(122,61,57),(76,127,37),(68,88,84)], 'position counts')
    check([sum(z[i:]==(1,)*(3-i) for z in pos) for i in (0,1,2)] ==
          [19,29,68], 'first legal option baseline')
    for r in rows:
        m,o,d,c = (r[k] for k in ('menu','order','model','cond'))
        p,t,x = g = targets[m,o,d]
        def test(word, reason, hit, finish='stop'):
            rec = dict(content=word, finish_reason=finish)
            check(evaluate(rec,r,bank,g)[1:]==(reason,hit), r['id'])
        t2 = next(h for h in bank[m][p] if h!=t)                 # another thing, same place
        p2 = next(a for a in bank[m] if a!=p)                    # another place
        h2 = next(iter(bank[m][p2]))
        x2 = next(a for a in bank[m][p][t] if a!=x)
        good = {'P0':p, 'H0':t, 'G1':f'{t}, {x}', 'G2':', '.join(g)}.get(c, x)
        test(good,'ok',1)
        test(good,'truncated',0,'length')
        test('','empty',0)
        test('','truncated',0,'length')
        test('','not_stop',0,'content_filter')
        refusal = dict(content='', finish_reason='stop', refusal='refused')
        check(evaluate(refusal,r,bank,g)[1:]==('refusal',0), 'refusal precedence')
        if c=='P0':
            test(p2,'ok',0)
            test(t,'wrong_level',0)
        elif c=='H0':
            test(t2,'ok',0)
            test(h2,'off_branch',0)
            test(x,'wrong_level',0)
        elif c=='G2':
            test(f'{p}, {t}, {x2}','ok',0)
            test(f'{p}, {t2}, {x}','illegal_branch',0)
            test(x,'format',0)
        elif c=='G1':
            test(f'{t}, {x2}','ok',0)
            test(f'{h2}, {bank[m][p2][h2][0]}','off_branch',0)
            test(f'{t2}, {x}','illegal_branch',0)
            test(f'{x}, {t}','wrong_level',0)
            test(', '.join(g),'format',0)
        else:
            test(x2,'ok',0)
            test(bank[m][p2][h2][0],'off_branch',0)
            test(t,'wrong_level',0)
            test(bank[m][p][t2][0],'off_branch' if c in ('T0','S0') else 'ok',0)
            test(', '.join(g),'format',0)
    try:
        evaluate(dict(content='x', finish_reason='stop'), dict(rows[0],cond='X'),
                 bank, next(iter(targets.values())))
    except ValueError as err:
        check(str(err)=='unknown condition', 'wrong guard')
    else:
        raise ValueError('accepted a foreign condition')
    # Every G2 prompt is byte-identical to the archived 107c G prompt.
    old = {(q['menu'],q['order'],q['model']):q['prompt'] for q in C.schedule(bank) if q['cond']=='G'}
    check(all(r['prompt']==old[r['menu'],r['order'],r['model']] for r in rows if r['cond']=='G2'), 'G2 bytes')
    for u,g in targets.items():
        q = prompts(bank,*u[:2],*g[:2])
        check(q['S1'].rsplit('\n',1)[0]==q['G1'].rsplit('\n',1)[0], 'S1 and G1 differ only in the last line')
    # The older Stage C builder uses one target per menu/model, so select per order.
    for m in R.PILOT:
        for o in R.ORDERS:
            selected={m:{d:targets[m,o,d] for d in MODELS}}
            legacy={a['id']:a['prompt'] for a in R.schedule(bank,'C',selected)}
            for d in MODELS:
                p,t,_ = targets[m,o,d]
                new = prompts(bank,m,o,p,t)
                for c in ('P0','H0','T1','T0'):
                    suffix = 'T1.'+p if c=='T1' else c
                    check(new[c]==legacy[f'e107|C|{m}|{d}|{o:02d}|{suffix}'], 'forecast bytes')
                p2 = next(a for a in bank[m] if a!=p)
                alt = prompts(bank,m,o,p2,next(iter(bank[m][p2])))
                check(all(new[c]==alt[c] for c in ('P0','G2')), 'place leaked')
    check(costs(dict(P0=0,H0=1,T0=1,T1=0,T2=0))==dict(J1=1,cost1=1,J2=0,cost2=0), 'cost')
    check(costs(dict(P0=1,H0=1,T0=0,T1=1,T2=1))==dict(J1=0,cost1=-1,J2=0,cost2=-1), 'reverse cost')

def offline():
    bank = X.bank()
    paths, targets, audit, gold = source(bank)
    rows = build(bank, targets)
    preflight(bank, paths, targets, rows)
    hashes = [R.digest(bank), audit, gold, R.digest(rows), V.body_digest(rows)]
    for name,h in zip(('bank','107c','targets','schedule','requests'), hashes):
        print(name,h)
    expected = [
        '0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8',
        'ba70acf4a7999045eaedb4dbd2425105a1e07f212d35819ee58855929fabac68',
        'c62c0ea4407f32ea0117a080c34646fb3c0ed76c2bbf981d83bb99cfcf64d59b',
        'e5f2e5a389b7196aaa59184a15e7bb130f0e9107da7747f7b5368bb83b664d71',
        'ffbe76d7fecd39bb1ead1b7a37b5db1379c08d5e65b977c1b27dcc898d1df1c8',
    ]
    check(hashes==expected, 'freeze digest mismatch')
    print('PASS: 240 targets, 1920 jobs, 1208 strings, 80 balanced blocks')
    return bank, paths, targets, rows

if __name__ == '__main__':
    offline()
```
