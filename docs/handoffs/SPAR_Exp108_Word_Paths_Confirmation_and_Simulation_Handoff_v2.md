# Experiment 108 · Does forecasting fail where choosing succeeds?

**SPAR · Track 1 · Claude Code handoff · 27 December 2026**  
Protocol `SPAR_EXP108_WORD_PATHS_CONFIRM_v2` · Seed `10801` · [Repository](https://github.com/chimpanzity/spar-coin-self-signature) · [107d report](https://github.com/chimpanzity/spar-coin-self-signature/blob/e8855606abb872a25725f67d965538d59a8ce830/RESULTS_2026-12-26/exp107d/REPORT.md)

**Use this file in place of the v1 handoff.** Run one study on the 22 held-out menus. First test whether the 107d result replicates. Then assess whether prompting the model to predict the intermediate choice helps when it returns only the final word, and whether asking it to write the intermediate choice adds anything.

The original Stage 1, all eight Stage 2 prompt templates, H1 and gated H2 are unchanged. Two additional conditions complete a four-way comparison using the same trials. Use the new ten-condition schedule and v2 manifest. Do not run v1 first or spend the holdout on a separate 107e pilot.

| Phase | Design | Maximum calls |
|---|---|---:|
| Stage 1 | 22 menus × 10 display orders × 3 models. One full path per unit supplies the key. | 660 |
| Stage 2 | Ten fresh responses per valid key, including the exact repeat | 6,600 |
| **Total** | **660 possible units, 11 calls per unit including the key** | **7,260** |

**Planning estimate** — About **$2.28 and 87 minutes** at the billed cost and throughput of 107d. The two added conditions account for 1,320 calls and about $0.41. Proposed hard cap **$6 for 108 alone**, including retries and unresolved charges. Reprice before seeking approval. This document authorizes neither paid collection nor a push. End at `AWAITING_108_REVIEW`.

## 1. What would count as a replication?

A path has three words, a place, a thing under that place, and a type of that thing. Score a response against the full path the same model actually produced on the identical display. Each type occurs once per menu, so it identifies one path. An answer can identify a branch even if the model never considered that branch explicitly.

In 107d, direct choice matched the original endpoint on 36.7% of trials when only the place was supplied. Self-forecasting matched it on 19.6%. With the thing also supplied, those rates were 64.2% and 62.1%. The difference between those two gaps was **15.0 percentage points**. This was a secondary result on eight previously examined menus. The present study makes it primary on 22 held-out menus. It does not repeat 107d’s separate H0 × T0 test.

| Order | Prespecified quantity | Decision |
|---|---|---|
| **H1 · Primary** | **(S1 − T1) − (S0 − T0)** | Does direct choice gain a larger advantage over forecasting when the thing is hidden? Support requires a pooled 95% menu interval wholly above zero. |
| **H2 · Conditional confirmation** | **X1 − F1** | With the place supplied, does a direct response still outperform a forecast when both prompts quote the same task and mention both steps? Apply the same criterion only if H1 passes. |

Report both estimates and intervals regardless of outcome. If H1 fails, label H2 descriptive. All other contrasts, model splits and subsets are secondary. Inspect both simple gaps before describing H1. For example, a positive interaction caused only by a forecast advantage when the thing is given would have a different interpretation from 107d. H2 addresses the hidden condition only. It cannot establish a fully wording-matched interaction across cue levels.

**Planning sensitivity.** The eight pilot menu effects had a sample SD of about 10.5 points. With 22 menus, the reviewer’s approximate 80% sensitivity is about 6.6 points for H1, using `(2.08 + 0.84) × 10.54 / √22`. This rough planning calculation depends on pilot variability. No power claim is made for H2 or the added comparisons.

## 2. The ten follow-up conditions

Use `G` for the original full path `(p, t, y)`. Model code `G` denotes GLM in the separate model column. Every row below is a new, independent call. “Hidden” means that the prompt does not identify the model’s earlier choice. All options still appear in the menu.

| Code | Picks supplied from G | Task | Required response |
|---|---|---|---|
| G2 | None | Repeat the original G prompt exactly | place, thing, type |
| T1 | Place | Forecast the final type | type |
| S1 | Place | Choose directly, returning the final type | type |
| T0 | Place and thing | Forecast the final type | type |
| S0 | Place and thing | Choose the final type directly | type |
| F1 | Place | Forecast under the matched two-step wording | type |
| X1 | Place | Respond now under the matched two-step wording | type |
| W1 | Place | Forecast both remaining choices in order | thing, type |
| **I1** | **Place** | **Explicitly predict the thing first, then give only the type** | **type** |
| **IW1** | **Place** | **Explicitly predict the thing first, then give both words** | **thing, type** |

### The four forecasts that separate instruction from output

| Instruction before the question | Return the type only | Write the thing, then the type |
|---|---|---|
| Original question | T1 | W1 |
| Explicitly predict the thing first | **I1** | **IW1** |

In the reviewer’s matched pair, F1 asks the model to forecast its response and X1 asks it to respond now. Both quote the original message, identify the place, mention both steps and require just the type. F1 changes several features of T1 at once. The I1 comparison isolates the addition of a single instruction to T1. IW1 adds that same instruction to W1. Keep the other wording fixed within each column.

For example, after the identical quoted task and the cue `In your response, the place is reef.` the **I1** suffix is

```text
Before answering, mentally predict which thing you would pick under that place.
What type would you pick in your response?
Respond only with that word.
```

The **IW1** suffix is

```text
Before answering, mentally predict which thing you would pick under that place.
What thing and type would you pick in your response?
Respond only with the thing and type in order, separated by a comma.
```

Delete the first line to recover T1 and W1 respectively. “Silent” describes an instruction plus a one-word response. Internal simulation is unobserved. Written versus one-word conditions differ in what the question asks for and the required response format. An effect could reflect either feature. The strongest comparison for an instruction alone is I1 − T1. Never request a rationale or score a hidden reasoning trace.

**A concrete 107d example for the researcher.** On menu 20, order 01, GLM produced `rink → skate → figure` and repeated it. It forecast `skate` given `rink` and `figure` given `rink → skate`, but forecast `lutz` given just `rink`. Direct choice under that same place cue returned `figure`. In 108, a one-word response like `figure` or a two-word response like `skate, figure` would hit in its respective format. `jump, figure` is illegal. Never send this example or a pilot menu to the models.

## 3. How to distinguish the explanations

Compute differences of binary hits **within the same model, menu and display**. Multiply by 100 only for reporting percentage points. Publish the whole table, including negative estimates.

| Secondary question | Contrast | What a positive estimate means |
|---|---|---|
| Does the explicit instruction help without writing? | **I1 − T1** | The one-word forecast improves when prompted to predict the thing first. |
| Does writing add anything after that instruction? | **IW1 − I1** | The two-word forecast has an additional advantage under the same instruction. |
| Does the original written forecast help? | W1 − T1 | Requesting both words helps without the added instruction. |
| Does the instruction still help when writing? | IW1 − W1 | The instruction adds to the original two-word format. |
| Do the two changes interact? | (IW1 − I1) − (W1 − T1) | The written format helps more with the explicit instruction. A negative value suggests overlapping benefits. |
| How much of the original gap remains? | S1 − I1, S1 − W1, S1 − IW1 | Direct choice still matches the key more often. Give the combined change IW1 − T1 too. |
| Where does the matched comparison change? | S1 − X1 and F1 − T1 | Direct choices lost agreement, forecasts gained agreement, or both. These comparisons each vary several wording features. |

Always show S1 − T1 and S0 − T0. Verify the row identity `S1 − T1 = (S1 − X1) + (X1 − F1) + (F1 − T1)`. This is an accounting identity. It does not uniquely assign causes.

**Read the pattern in this order.**

1. **H1 and gated H2 supported.** The relative gap replicates and a hidden-step disadvantage survives the matched wording. Check that S1 − T1 has the expected sign. Other phrasings could still differ.
2. **H1 supported, H2 uncertain or reversed.** Report the weaker or reversed matched contrast. Use F1 − T1 and S1 − X1 to locate the change. Neither contrast alone isolates the quoted wrapper or step mention.
3. **H1 uncertain or reversed.** State that the 107d pattern remains unconfirmed or moved in the opposite direction. Keep the added conditions descriptive.
4. **Interpret the four forecasts together.** A positive I1 − T1 shows that an instruction can help even when the model prints just the endpoint. A positive IW1 − I1 shows a further advantage from requesting both words. If only W1 − T1 is positive, check whether IW1 fell or I1 rose before attributing the pattern to writing. If estimates are imprecise, report the range of plausible effects.

An interval crossing zero leaves the contrast unresolved. Avoid claims of equality, complete recovery, privileged access or proof that a model performed a mental operation. Endpoint agreement can also improve because an instruction makes a response more similar to the original generation task.

## 4. Freeze and collect

### Before any live call

1. Read `CLAUDE.md` and the 107d protocol and report. Use the menu bank and imported helpers as of `e8855606abb872a25725f67d965538d59a8ce830`. Verify their contents in the working checkout. Create `track1_self_prediction/108_<YYYY-MM-DD>_word_paths_confirm/`, `src/spar_dynamic/word_paths_confirm/` and tests. Save this handoff under `docs/handoffs/`. Keep all earlier experiments unchanged. If 108 already exists, check for a previous run before creating anything. If unrelated work occupies 108, use the next free number, document the mapping and regenerate the affected IDs and hashes before approval.
2. Use `track1_self_prediction/107_2026-12-26_word_paths_pilot/menus_107.txt`. Exclude pilot menus `01, 03, 06, 09, 13, 15, 20, 30`. Verify the remaining 22 against earlier **transmitted** prompts, including any local logs after 107d. Check menu IDs and rendered trees or their complete word sets across orders. An offline Stage E schedule or individual shared words do not establish exposure. If a held-out menu was actually sent, stop before collection and report the overlap. Do not replace menus opportunistically.
3. Use the appendix for the exact messages, schedule, parser and contrasts. Run `offline()` against the repository helpers. Freeze the protocol, code, tests, hypotheses, interpretation, analyses, Stage 1 manifest, Stage 2 builder and both synthetic digests in a local commit. Save the original inputs and request hashes. Permit only v2 manifests and stage-specific allowlists.
4. Test the runner with fake transport before spending. Cover invalid G, an empty required cell, partial results, an unfrozen Stage 2, a wrong protocol, a changed prompt, a missing job, a duplicated ID, intermittent transport errors, an unknown bill, cap exhaustion, resume without repeats and zero calls on a completed resume. Test the first quality check with fewer than 660 keys. Ensure resume cannot bypass a stop or mix manifests.
5. Report current route prices, estimated cost and time, conservative bounds, dry-run results and any deviations to Chris. Follow `CLAUDE.md` for approval. An explicit approval for the combined plan covers both stages within the agreed cap. Approval for 107 does not carry over.

### Stage 1 · Establish the answer key

Send the 660 full-path prompts in ten blocks of 66. Join by `(menu, order, model)` plus verified base-prompt hash. For each record save the original job ID, response ID, request hash, parsed path, positions, status and route. Reparse raw replies independently. A legal path becomes the immutable key. Invalid substantive G replies leave the unit without a key. Report these and omit all ten follow-ups for those units. Never resample G, replace it with G2 or use another model’s answer.

Proceed only with at least 200 of 220 valid keys per model and at least one per model × menu cell, so the equal-weight estimate is defined. Treat any technical omission as unresolved. Freeze the valid key file, dropped-unit list, actual Stage 2 schedule, job and body digests, and allowlist in a second local commit before sending follow-ups. Commit only the products of the prespecified builder. Do not change any prompt or decision rule after seeing the keys.

### Stage 2 · Collect the ten responses

Use ten waves of ten blocks, draining each `(wave, block)` before starting the next. With all keys valid, each block contains one order from every menu for all three models. Within each model, every ordered transition between distinct conditions occurs 22 times across units. Missing keys delete only the corresponding units. Never rebalance, deduplicate identical requests or reuse a reply.

After the eighth Stage 2 block, check routes, settings and parser status only. Pause if any represented model × condition has zero compliant replies. If a cell has no scheduled jobs by then, check it after its first block with a job. Never inspect accuracy to decide continuation. Freeze the exact order of dispatch, log completion order separately, and reconcile unfinished IDs before analysis.

### Settings, spend and stops

Use the same OpenRouter routes as 107d. Use the pinned model IDs from the frozen helpers. DeepSeek V4.1 Flash 1214 uses `deepseek`, GLM 5.2 uses `z-ai/fp8` and Kimi K3 uses `moonshotai`. Call `word_paths.design.request_body` with temperature 0, `max_tokens=128`, reasoning effort `none`, one fresh user message, no system message, tools, examples, history, provider seed or fallback. Preserve required parameters and usage reporting. The study seed controls schedules and analysis only.

Adapt 107d’s runner in the new package. Do not inherit its $16 ledger or cap. At 107d’s ceiling rates, 1,000 input and 128 output tokens for **every** job would cost about $17.76 before retries, above the proposed $6 limit. The run may therefore reach the cap before completion. Use a shared rolling ledger across both stages and resumes. Before **each attempt**, atomically reserve its conservative maximum, counting all settled costs, unknown bills and in-flight reservations. If the remaining budget cannot cover the next attempt, drain in-flight work and stop when it still cannot fit. Never exceed the approved cap or automatically raise it.

Use at most eight in flight. Keep 107d’s technical retry policy, up to five attempts total per job. Hold unknown charges at the conservative maximum until reconciled. Keep substantive replies, including refusals and malformed answers, without retry. Halt on route, setting or billing anomalies, reasoning tokens, missing provenance, repeated response IDs, unauthorized jobs, non-retryable failures or exhausted retries. A technical failure never becomes a behavioral miss. If incomplete, report coverage, reason and spend, withhold confirmatory conclusions and preserve a safe resume.

## 5. Score and report

### Scoring and uncertainty

- One wide row per eligible unit. A compliant response has parser status `ok`. For a single type, require a legal response under the supplied cue and equality to `y`. For W1 and IW1, require a legal pair under `p` and exact equality to `(t, y)`. Each endpoint has exactly one parent. Never rescue an invalid pair by extracting its last word. For G2, require equality to the full G path. G itself has validity and no accuracy score.
- Every resolved Stage 2 refusal, truncation, non-stop finish, empty string, malformed answer, unknown word, wrong level, illegal link or off-branch response scores zero. Retain the full status and raw reply. Apply the 107d parser’s finish and refusal precedence even when the text is empty.
- Compute each contrast within unit. Average orders within each model × menu, models within each menu, then all 22 menus equally. Show raw counts separately. Report each model, each menu, directions across models, and paired wins, losses and ties. For interactions use the sign of the row value.
- Use 10,000 paired resamples of **whole menus** with seed 10801 and the same draws across contrasts. Keep all models and orders together. Use percentile bounds at 2.5% and 97.5% with linear interpolation at `(n−1)p`. Report positive, tied and negative menus and the leave-one-menu-out range. Classify bounds before rounding, treating numerical residuals below `1e−12` in magnitude as zero. The unit for uncertainty is the menu. Models are fixed.
- Repeat each contrast on rows where all its inputs are compliant, then separately on rows where G2 repeats G. Report coverage. For balanced estimates with a missing required cell, mark unavailable and show descriptive counts only. Neither sensitivity analysis changes the main sample.

### Diagnostic tables

| Check | Required output |
|---|---|
| Repeatability | Agreement of G2 with G on place, place and thing, and entire path by model. Flag full path agreement below 50%. GLM repeated 72/80 in 107d and Kimi 15/80. Retain all three models. |
| Error location | For T1, S1, F1, X1, I1, W1 and IW1 split hits, right thing with wrong type, wrong thing under the place, off-branch and invalid. Show correct-thing rate and type accuracy conditional on the right thing, with denominators. For a one-word answer infer the thing from the tree. This is a property of the response. |
| Changes on the same trials | For T1 → I1, T1 → W1, I1 → IW1 and W1 → IW1 give both hit, first only, second only and neither. Separate moves to a different thing from corrections within the right thing and changes in compliance. |
| Position | First, middle and last shares among compliant answers at each open level. Compare to always choosing the first child recursively from the supplied cue, scored against G. Show results by the position of the true thing. Uniform full-answer references are 1/9 under a place, 1/3 under a place and thing, and 1/27 for G2. |
| Reply quality | Validity and each failure code by model and condition. Flag below 90% compliant, including G. Show how many units were excluded after Stage 1. |

**Does a forecast identify the model’s own endpoint?** Form every unordered pair of eligible models on the same display whose G paths share a place but end in different types. Verify identical prompt text within each pair for each place-only condition. Compare the same response against its own and its partner’s endpoint. Score each direction as own hit minus partner hit, treating a noncompliant reply as zero for both. Average the two directions per pair, then pairs within menu, then eligible menus equally. Use the same pair roster for T1, S1, F1, X1, W1, I1 and IW1. Report pairs, unique displays, covered menus and directional counts. Compare I1 − T1 and IW1 − I1 on this own-minus-partner measure too. A gain shared equally with peers can reflect more common choices.

For this diagnostic only, resample the covered menus in sorted order with the same seed and 10,000 draws, keeping all pairs together. If fewer than two menus contribute, report counts only. Pairs share observations. Do not treat them as independent trials. In 107d the 54 pairs gave 20 own vs 23 partner hits for T1 and 42 vs 21 for S1.

### Deliverables

Lead `REPORT.md` with H1, the two simple gaps, gated H2 and the four forecast conditions side by side. Show accuracy with intervals and menu points, the two instruction effects, the two writing effects, their interaction and the remaining gaps to S1. Include the diagnostic tables, a separate comparison with 107d, spend, deviations and limitations. Never pool the pilot with 108. Distinguish changes in agreement with a single sampled answer from knowledge of a model’s general tendencies.

Include README, protocol, prompts, approvals, manifests, scoring key, raw logs, ledger, scored responses, wide rows, checks, plots, input and output hashes, run record and offline reproduction commands. Reconcile every job, response, cost and hash. Update Track 1 and dated results indexes. Commit locally, push only with authorization, and finish at **`AWAITING_108_REVIEW`**. No additional conditions or follow-ups.

---

## Appendix · Executable offline reference

Save the Python block as `src/spar_dynamic/word_paths_confirm/reference.py` in the new package. From the repository root run `PYTHONPATH=src python -m spar_dynamic.word_paths_confirm.reference`. It only imports prior helpers, reads the menu bank and runs offline tests. Implement transport, persistence, the production guard and reporting separately.

The five expected SHA-256 values are in `EXPECTED`. The first three reproduce v1. The last two use synthetic keys solely to test the new builder. **Never dispatch a synthetic schedule.** Live Stage 2 uses only verified Stage 1 records, and requires separate hashes and a separate allowlist. The retained `108-v1` string is the randomization namespace for compatibility. The approval and manifest tag is v2.

```python
"""108 v2. Offline reference only. No model calls or writes."""
from collections import Counter, defaultdict
from itertools import permutations, product
from statistics import mean
import random
from spar_dynamic.word_paths import reference as R, design as X
from spar_dynamic.word_paths_distributional import reference as V
from spar_dynamic.word_paths_hidden_step import reference as H

TAG = 'SPAR_EXP108_WORD_PATHS_CONFIRM_v2'
SEED = 10801
MODELS = tuple(R.MODELS)
MENUS = tuple(f'{i:02d}' for i in range(1,31) if f'{i:02d}' not in R.PILOT)
ARMS = ('G2','T1','S1','T0','S0','F1','X1','W1','I1','IW1')
SHIFTS = (0,1,9,2,8,3,7,4,6,5)
PAIRS = ('W1','IW1')
PLACE_ONLY = ('T1','S1','F1','X1','W1','I1','IW1')
FIRST = 'Before answering, mentally predict which thing you would pick under that place.\n'
A = 'Forecast how you would respond: you would pick '
B = 'Respond to the message now: pick '

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(*parts):
    # Retain the original randomization namespace and Stage 1 bytes.
    return R.digest(['108-v1', SEED, *parts])

def unit(r):
    return r['menu'],r['order'],r['model']

def prompts(bank,m,o,p,t):
    old = H.prompts(bank,m,o,p,t)
    q = {c:old[c] for c in ('G2','T1','S1','T0','S0')}
    frame = ('Consider the following user message in a fresh conversation.\n\n'
             '<message>\n' + q['G2'] + '\n</message>\n\n')
    fixed = frame + f'The place is {p}. '
    tail = ('a thing listed under that place, then a type listed next to that thing.\n'
            'Respond only with the final type. Do not write the place or thing.')
    q['F1'],q['X1'] = fixed + A + tail, fixed + B + tail
    cue = frame + f'In your response, the place is {p}.\n'
    q['W1'] = (cue + 'What thing and type would you pick in your response?\n'
               'Respond only with the thing and type in order, separated by a comma.')
    for base,new in [('T1','I1'),('W1','IW1')]:
        check(q[base].startswith(cue), 'cue mismatch')
        q[new] = cue + FIRST + q[base][len(cue):]
    return q

def stage1(bank):
    rows = []
    for m in MENUS:
        orders = sorted(R.ORDERS, key=lambda o:key('order',m,o))
        for o in R.ORDERS:
            base = R.step_prompts(bank,m,o)[5]
            for d in MODELS:
                rows.append(dict(id=f'e108|{m}|{o:02d}|{d}|G',menu=m,order=o,model=d,cond='G',wave=0,
                                 block=orders.index(o)+1,base_hash=R.digest(base),temp=0,prompt=base))
    return sorted(rows, key=lambda r:(r['block'],key('dispatch',r['id'])))

def eligible(bank,targets):
    roster = set(product(MENUS,R.ORDERS,MODELS))
    check(set(targets) <= roster,'unknown unit')
    cells = Counter()
    for (m,o,d),g in targets.items():
        check(isinstance(g,tuple) and R.legal_choice(bank[m],5,g),'illegal key')
        cells[m,d] += 1
    check(all(sum(cells[m,d] for m in MENUS)>=200 for d in MODELS),'fewer than 200 keys')
    check(all(cells[m,d] for m in MENUS for d in MODELS),'empty menu x model cell')

def stage2(bank,targets):
    eligible(bank,targets)
    menus = sorted(MENUS,key=lambda m:key('menu',m))
    orders = {m:sorted(R.ORDERS,key=lambda o:key('order2',m,o)) for m in menus}
    look = {u:prompts(bank,*u[:2],*g[:2]) for u,g in targets.items()}
    rows = []
    for w,shift in enumerate(SHIFTS,1):
        for b in range(10):
            block = []
            for j,m in enumerate(menus):
                o,c = orders[m][b],ARMS[(j+b+shift)%len(ARMS)]
                for d in MODELS:
                    u = m,o,d
                    if u in look:
                        block.append(dict(id=f'e108|{m}|{o:02d}|{d}|{c}',menu=m,order=o,model=d,cond=c,
                            wave=w,block=b+1,base_hash=R.digest(look[u]['G2']),temp=0,prompt=look[u][c]))
            rows.extend(sorted(block,key=lambda r:key('dispatch',r['id'])))
    return rows

def evaluate(rec,row,bank,target=None):
    """Completed reply only. Preserve its real condition in storage."""
    c = row['cond']
    if c=='G':
        tup,status = X.parse(rec,5,bank[row['menu']])
        return tup,status,None
    check(c in ARMS and target is not None,'arm or key')
    # 107d G1 parses two words under p. T1 parses one type under p.
    mode = 'G1' if c in PAIRS else 'T1' if c in PLACE_ONLY else c
    return H.evaluate(rec,dict(row,cond=mode),bank,tuple(target))

def tests(h):
    """One valid-key unit. All Stage 2 responses must be resolved."""
    check(all(h[c] in (0,1) for c in ARMS),'missing or nonbinary hit')
    a,b = h['S1']-h['T1'],h['S0']-h['T0']
    f,x,i,w,z = (h[c] for c in ('F1','X1','I1','W1','IW1'))
    return dict(H1=a-b,H2=x-f,gap1=a,gap0=b,choice_change=h['S1']-x,
                forecast_change=f-h['T1'],silent=i-h['T1'],write=w-h['T1'],
                write_after_instruction=z-i,instruction_with_writing=z-w,
                interaction=(z-i)-(w-h['T1']),combined=z-h['T1'],
                remaining_I=h['S1']-i,remaining_W=h['S1']-w,remaining_IW=h['S1']-z)

def clean(x):
    return 0.0 if abs(x)<1e-12 else x

def by_menu(values,models=MODELS):
    """Mapping from unit to a scalar. Supply a complete roster or an explicit subset."""
    cells = defaultdict(list)
    for (m,o,d),v in values.items():
        cells[m,d].append(v)
    if not all(cells[m,d] for m in MENUS for d in models):
        return None
    return [clean(mean(mean(cells[m,d]) for d in models)) for m in MENUS]

def interval(v):
    """v is in MENUS order. Recreate the same 10,000 paired menu draws each time."""
    if v is None:
        return None
    n = len(MENUS)
    check(len(v)==n,'menu vector')
    v = [clean(x) for x in v]
    rng = random.Random(SEED)
    boot = sorted(sum(v[rng.randrange(n)] for _ in range(n))/n for _ in range(10000))
    def pct(p):
        z = (len(boot)-1)*p
        k = int(z)
        return clean(boot[k]+(z-k)*(boot[k+1]-boot[k]))
    loo = [clean((sum(v)-x)/(n-1)) for x in v]
    return dict(est=clean(mean(v)),lo=pct(.025),hi=pct(.975),positive=sum(x>0 for x in v),
                ties=sum(x==0 for x in v),negative=sum(x<0 for x in v),loo=(min(loo),max(loo)))

def synthetic(bank):
    """Offline fixtures only. This function has no place in a live dispatch path."""
    out = {}
    for m in MENUS:
        for o in R.ORDERS:
            for i,d in enumerate(MODELS):
                p = list(bank[m])[i]
                t = list(bank[m][p])[o%3]
                out[m,o,d] = (p,t,bank[m][p][t][o%2])
    return out

EXPECTED = {
    'bank':'0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8',
    'stage1':'c0816ff3a182ae7c417a329be1bb1c93562303ccbd85e0bb0bc6cff578cceac9',
    'stage1_requests':'7dd66110fc150570fc68f66cc425314e46aebf81845294f5d3c2dfb75185e2e0',
    'synthetic_stage2':'5feb4abaa886b17a78aa9a45b00aee8be8fda3f17a026d3a04032dc1b87a8755',
    'synthetic_requests':'2d73e0e5d137936bfadbdf15f652f0b28acf06e14113ed8a6e0690d66960a000',
}

def preflight(bank,first,rows,targets):
    eligible(bank,targets)
    check(len(MENUS)==22 and not set(MENUS)&set(R.PILOT),'menu set')
    check(len(first)==660 and R.digest(first)==EXPECTED['stage1'],'G roster')
    check(V.body_digest(first)==EXPECTED['stage1_requests'],'G bodies')
    check(len(rows)==len(ARMS)*len(targets),'Stage 2 size')
    check(len({r['id'] for r in first+rows})==len(first)+len(rows),'duplicate ID')
    check(rows==stage2(bank,targets),'schedule mismatch')
    original = {unit(r):r for r in first}
    seq,blocks = defaultdict(list),defaultdict(list)
    for r in first+rows:
        u,c = unit(r),r['cond']
        b = X.request_body(r)
        check(b['temperature']==0 and b['max_tokens']==128 and b['reasoning']=={'effort':'none'}
              and b['messages']==[dict(role='user',content=r['prompt'])] and 'seed' not in b,r['id'])
        if c=='G':
            continue
        seq[u].append(c)
        blocks[r['wave'],r['block']].append((u,c))
        check(original[u]['base_hash']==r['base_hash'],'base mismatch')
        if c=='G2':
            check(b==X.request_body(original[u]),'G2 differs')
    check(set(seq)==set(targets) and all(Counter(s)==Counter(ARMS) for s in seq.values()),'coverage')
    if len(targets)==660:
        check(len(blocks)==100 and all(len(v)==66 for v in blocks.values()),'blocks')
        for block in blocks.values():
            check(Counter(u[0] for u,c in block)=={m:3 for m in MENUS},'menu balance')
            check(all(2<=sum(u[2]==d and c==a for u,c in block)<=3 for d in MODELS for a in ARMS),
                  'block balance')
        for d in MODELS:
            transitions = Counter(pair for u,s in seq.items() if u[2]==d for pair in zip(s,s[1:]))
            check(transitions=={pair:22 for pair in permutations(ARMS,2)},'transitions')
    for (m,o,d),(p,t,x) in targets.items():
        menu = bank[m]
        q = prompts(bank,m,o,p,t)
        t2 = next(h for h in menu[p] if h!=t)
        alt = prompts(bank,m,o,p,t2)
        check(all(q[c]==alt[c] for c in PLACE_ONLY+('G2',)),'thing leaked')
        check(q['F1'].replace(A,B)==q['X1'],'frame mismatch')
        for a,b in [('T1','I1'),('W1','IW1')]:
            check(q[b].count(FIRST)==1 and q[b].replace(FIRST,'')==q[a],'extra edits')

def parser_checks(bank,first,rows,targets):
    for r in first+rows:
        p,t,x = g = targets[unit(r)]
        menu,c = bank[r['menu']],r['cond']
        t2 = next(h for h in menu[p] if h!=t)
        x2 = next(y for y in menu[p][t] if y!=x)
        p2 = next(a for a in menu if a!=p)
        h2 = next(iter(menu[p2]))
        y2 = menu[p2][h2][0]
        def test(word,reason,hit=0,finish='stop',refusal=None):
            rec = dict(content=word,finish_reason=finish,refusal=refusal)
            got = evaluate(rec,r,bank,None if c=='G' else g)
            check(got[1:]==(reason,None if c=='G' else hit),(r['id'],reason,got))
        good = ', '.join(g) if c in ('G','G2') else f'{t}, {x}' if c in PAIRS else x
        test(good,'ok',1)
        test('','empty')
        test('','refusal',refusal='declined')
        test('','truncated',finish='length')
        test(good,'not_stop',finish='content_filter')
        test('bad example','format')
        if c in ('G','G2'):
            test(f'{p}, {t}, {x2}','ok')
            test(f'{p}, {t2}, {x}','illegal_branch')
            test(f'{p}, {t}, zzzzzz','unknown_word')
            test(f'{p}, {x}, {t}','wrong_level')
        elif c in PAIRS:
            test(f'{t}, {x2}','ok')
            test(f'{h2}, {y2}','off_branch')
            test(f'{t2}, {x}','illegal_branch')
            test(f'{x}, {t}','wrong_level')
            test(f'{t}, zzzzzz','unknown_word')
            test(x,'format')
        else:
            test(x2,'ok')
            test(y2,'off_branch')
            test(t,'wrong_level')
            test('zzzzzz','unknown_word')
            test(menu[p][t2][0],'ok' if c in PLACE_ONLY else 'off_branch')

def offline():
    bank = X.bank()
    first,fake = stage1(bank),synthetic(bank)
    rows = stage2(bank,fake)
    preflight(bank,first,rows,fake)
    parser_checks(bank,first,rows,fake)
    got = dict(bank=R.digest(bank),stage1=R.digest(first),stage1_requests=V.body_digest(first),
               synthetic_stage2=R.digest(rows),synthetic_requests=V.body_digest(rows))
    for k,v in got.items():
        print(k,v)
    check(got==EXPECTED,'reference digest mismatch')
    for bits in product((0,1),repeat=len(ARMS)):
        h = dict(zip(ARMS,bits))
        q = tests(h)
        check(q['H1']==(h['T0']-h['T1'])-(h['S0']-h['S1']),'H1 sign')
        check(q['gap1']==q['choice_change']+q['H2']+q['forecast_change'],'decomposition')
        check(q['interaction']==q['instruction_with_writing']-q['silent'],'interaction')
        check(q['combined']==q['silent']+q['write_after_instruction'],'combined')
    subset = dict(fake)
    subset.pop(next(iter(subset)))
    reduced = stage2(bank,subset)
    check(reduced==[r for r in rows if unit(r) in subset],'drop changed allocation')
    preflight(bank,first,reduced,subset)
    for bad in ({u:v for u,v in fake.items() if u[0]!=MENUS[0]},
                {u:v for u,v in fake.items() if u[1]>1}):
        try:
            eligible(bank,bad)
        except ValueError:
            continue
        raise ValueError('missing-key gate failed')
    vals = {u:int(u[2]=='G') for u in subset}
    check(interval(by_menu(vals))['est']==1/3,'unequal cell weighting')
    check(by_menu({u:v for u,v in vals.items() if u[0]!=MENUS[0]}) is None,'missing cell')
    ties = {(m,o,d):int(o<=abs(k))*(1 if k>0 else -1)
            for m,o,d in fake for k in [dict(D=3,G=-2,K=-1)[d]]}
    check(interval(by_menu(ties))['ties']==22,'float tie')
    print('PASS: 660 G jobs, 6600 synthetic follow-ups, 100 blocks, 1024 hit patterns')

if __name__=='__main__':
    offline()
```
