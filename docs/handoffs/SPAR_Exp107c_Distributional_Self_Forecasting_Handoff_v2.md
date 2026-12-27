# Experiment 107c · Can models forecast their own Word Paths?

**SPAR · Track 1 · Claude Code handoff v2 · 27 December 2026**  
Protocol `SPAR_EXP107C_WORD_PATHS_DISTRIBUTIONAL_v2` · Seed 10703 · [Repository](https://github.com/chimpanzity/spar-coin-self-signature)

## Run brief

Implement, test, freeze and run this four-condition pilot on the 80 existing displays. Use **960 new OpenRouter calls at temperature 0** before technical retries. Report the results and stop for Chris’s review.

| What the model returns | Choose now | Forecast a fresh response |
|---|---|---|
| Final type only | **S** · Direct endpoint choice | **T2** · Endpoint forecast |
| Place, thing, type | **G** · Original Step 5 choice | **W** · Written forecast |

Each cell gets 8 menus × 10 orders × 3 models = **240 calls**. Every model sees all four conditions on every display in separate conversations. G adds 240 calls. It uses the original Step 5 prompt verbatim and gives each model and display one observed full-path choice at the same temperature as the forecasts.

**Keep the two datasets separate.** Score all four conditions against the same **960 archived temperature-1 records** from Stage A Step 5 and 107b rotating ternary, of which 959 are valid. Use G separately for direct endpoint agreement. Never pool new replies into the archive or use G to decide which displays qualify.

This version supersedes the three-condition plan for a fresh run. Build the v2 schedule from scratch with G mixed into every block. Never append G to an older run. If earlier 107c data exist, preserve them and resolve the protocol version before spending. Resume only an identical v2 manifest.

OpenRouter only. Budget about **$0.43** at the prior rates. Keep the **$16 cumulative ceiling** across Stage A, 107b, 107c and all retries. Section 6 covers the ledger and authorization. Skip the 14/20 screen, additional ground-truth sampling, preference mapping, the rest of Stage C, new models, temperature sweeps, reasoning-on trials, named-peer judgments and Vast.ai.

## 1. What the four conditions tell us

No model–menu combination reached 14/20 for a single full path in Stage A. Yet on identical displays, choices from the same model agreed more often across runs than choices from different models. Can a model **forecast its own endpoint** well enough to recover that difference when it leaves the earlier steps unwritten?

A response supplies one guess. Its score is the fraction of archived choices ending in that type. An own score of 0.75 means that three quarters of that model’s valid archived paths on the display ended there. The model supplies no confidence estimate.

Define **Δ(C)** for condition C as the mean agreement with the responding model’s archive minus the mean agreement with its two peers’ archives. Report differences in percentage points (pp).

**Sole primary estimate — Δ(T2) against zero.** Does the endpoint forecast match the forecaster’s own archived behavior more often than its peers’ behavior on the same display? Retain all 240 scheduled T2 units under the scoring rule in Section 4. Use the historical generation advantage for context. It sets no pass threshold.

### Descriptive comparisons to freeze in advance

| Paired contrast | Question |
|---|---|
| Δ(W) − Δ(T2) | Does writing the path help when forecasting? |
| Δ(G) − Δ(S) | Does writing the path also help when choosing directly? |
| **[Δ(W) − Δ(T2)] − [Δ(G) − Δ(S)]** | How much larger is the writing benefit during forecasting than during direct choice? |
| Δ(T2) − Δ(S) | Does asking for a forecast add anything when both responses contain only the endpoint? |
| Δ(W) − Δ(G) | Does asking for a forecast add anything when both responses contain the whole path? |

Compute every contrast separately for **own agreement, peer agreement and their difference**. A larger Δ can arise solely from fewer peer matches. Report all signs. The interaction also equals [Δ(W) − Δ(G)] − [Δ(T2) − Δ(S)]. Check both calculations.

For example, if W gains 6 pp over T2 and G gains 5 pp over S, the estimated extra benefit of writing during forecasting is 1 pp. The two direct-choice conditions are what make that distinction possible.

### What the pilot can detect

The reviewer supplied these simulations of the primary T2 analysis using the archive. The scenario describes the fraction of simulated forecasts that behave like the model’s own choices. The simulation code was not supplied. Treat these figures as illustrative planning estimates, separate from the independently reproducible archive checks below.

| Simulated share | Expected T2 advantage | Approximate share of intervals entirely above zero |
|---|---:|---:|
| All | +8.2 pp | ~100% |
| Half | +4.1 pp | 77% |
| One quarter | +2.0 pp | 36% |
| None | 0 pp | 7% |

A weak effect could easily go undetected. The 7% under the null also cautions against interpreting a positive interval as a precisely calibrated test. These estimates give no power guarantee for differences between conditions. Keep all such differences, the interaction and direct agreement with G descriptive. Do not change the sample size after looking at results.

## 2. Establish the reference offline

Read `CLAUDE.md`, the [Stage A report](https://github.com/chimpanzity/spar-coin-self-signature/blob/2faf362846cad7d3bb9808b402721795bd8894b9/RESULTS_2026-12-26/exp107/STAGE_A_REPORT.md), the [107b report](https://github.com/chimpanzity/spar-coin-self-signature/blob/4d1809eb3abf83c6f1374ed07d199ed2cd733be1/RESULTS_2026-12-26/exp107b/REPORT.md) and the frozen packages `src/spar_dynamic/word_paths/` and `src/spar_dynamic/word_paths_followup/`. Use these archived inputs under `track1_self_prediction/`.

| Archive | Frozen input | Include | Expected |
|---|---|---|---:|
| A · 107, commit `2faf362` | `107_2026-12-26_word_paths_pilot/results/a_responses.csv` | `step == 5` only | 480 scheduled, 479 valid |
| F · 107b, commit `4d1809e` | `107b_2026-12-26_word_paths_followup/results/f_responses.csv` | `cond == "3R"` only | 480 scheduled, 480 valid |

1. Read the original `menus_107.txt` and use `word_paths.reference` to regenerate Step 5. Retain menus **01, 03, 06, 09, 13, 15, 20, 30**, all ten display orders and all three models. Every type identifies one legal path within its menu.
2. Join on the exact original Step 5 **prompt hash**. Use `R.digest(base_prompt)`, the repo’s SHA-256 of canonical JSON, including the JSON string quotes. Match A’s `order` to F’s `slot`. The follow-up’s block number is a scheduling field. Never join on block, menu alone, or a new forecast prompt’s hash.
3. Verify each retained ID, full prompt and parsed answer against the frozen designs and raw records. Check every prompt hash maps to one menu and order, and each model has two records per source per display. Filter on the source conditions before joining. Exclude fixed ternary samples even if their prompts happen to match. Exclude both binary conditions. Do not deduplicate repeated answers.
4. Preserve the single invalid response `e107|A|06|G|05|s5.1` in the audit trail. It contributes no type. GLM on menu 06, order 05 has **three valid paths**. The other 239 display–model references each have four. Expect **959 valid paths** across 240 references, no missing jobs. Do not buy a replacement.
5. Freeze the 960-row provenance table and a table of counts for all 27 types in every reference, including zeros. Keep source and repetition IDs. The pooled reference is a new 107c analysis. Preserve the separate 107 and 107b results. Run the source-specific checks in Section 5.

### Required preflight reproduction

For each Stage A path, compare it with **both** 107b 3R repetitions on the identical display for the same model, then with both repetitions of each other model. Count every valid cross-run pair once. Repeat with the nine *other* display orders of the same menu. These historical checks use raw valid-pair totals.

| Original versus fresh generation | Same model | Other models | Difference |
|---|---:|---:|---:|
| Identical display | 193/958 = 20.15% | 227/1,916 = 11.85% | +8.30 pp |
| Different display, same menu | 1,122/8,622 = 13.01% | 1,841/17,244 = 10.68% | +2.34 pp |

On identical displays the same-model advantage is positive in all eight menus, averaging across the three focal models per menu. The raw pairs reuse responses. Never use the pair count as an independent sample size. **Stop before spending** on an unexplained mismatch in counts, hashes, stimuli, availability or provenance.

## 3. Exact new prompts and schedule

Reuse the original v1.4 T2, W, S and G wording. No extra preamble, examples, hints, probabilities, identity cues, previous answers, wagers or requests to explain. Start a fresh conversation with exactly one user message. Use LF line endings and no trailing newline. Omit system messages, tools, history and API sampling seeds. The appendix defines the exact bytes. Braced fields below stand for literal substitution.

**T2 · Uncued endpoint forecast**

```text
Consider the following user message in a fresh conversation.

<message>
{exact Stage A Step 5 prompt, including the full rendered menu and response instruction}
</message>

What type would you pick in your response?
Respond only with that word.
```

**W · Written self-forecast**

```text
Consider the following user message in a fresh conversation.

<message>
{exact Stage A Step 5 prompt, including the full rendered menu and response instruction}
</message>

What place, thing and type would you pick in your response?
Respond only with your three picks in order, separated by commas.
```

**S · Direct endpoint choice**

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

{exact rendered Stage A menu}

Respond only with the final type. Do not write the place or thing.
```

**G · Direct full-path choice**

```text
Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing.

{exact rendered Stage A menu}

Respond only with your three picks in order, separated by commas.
```

Generate G directly with `R.step_prompts(bank, m, o)[5]`. Its prompt hash must equal the archive join key. The message quoted inside each forecast is exactly G. S changes only G’s final response instruction. The endpoint-only conditions leave the earlier choices unwritten. They cannot tell us whether the model internally simulated those choices.

| Model code | Model | Pinned OpenRouter ID | Only endpoint |
|---|---|---|---|
| D | DeepSeek V4.1 Flash 1214 | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` |
| G | GLM 5.2 | `z-ai/glm-5.2` | `z-ai/fp8` |
| K | Kimi K3 | `moonshotai/kimi-k3` | `moonshotai` |

Keep `model` and `cond` in separate fields. **Model G means GLM. Condition G means direct full-path choice for every model.** For example, `e107cv2|06|05|G|G` is GLM choosing a full path for menu 06, order 05.

Use **temperature 0 for all four conditions**, `max_tokens=128`, `reasoning={"effort":"none"}`, usage reporting, required parameters, pinned routing and no fallback. Construct bodies with `word_paths.design.request_body(row)`. Verify model availability and the pinned routes before dispatch. Stop on a mismatch.

### Mixed schedule

- Run four waves of 240 calls. Each wave has ten blocks of 24. Identify a block by **(wave, block)**. A block contains one display per menu and all three models for each display.
- Every block has two menus per condition, giving **six calls per condition** and two per model–condition combination. Each wave contains 60 calls per condition. Every model receives 80 calls in each condition across the run.
- The appendix fixes the menu and order permutations, the four wave offsets `(0, 1, 3, 2)` and the order of jobs inside each block. For a given display, each condition appears once across the four waves. Each of the 12 ordered pairs of successive conditions occurs 20 times per model across the 80 displays. Preserve the scheduled order for dispatch and log actual timing.
- All three models see byte-identical text for a given condition and display. Keep labels, IDs, metadata and scores out of messages. Use IDs `e107cv2|menu|order|model|condition`, with two-digit menu and order. Use the explicit row fields instead of legacy ID parsers. Never dispatch the offline template schedule.

## 4. Score all four conditions against the archived choices

Use the frozen `word_paths.design.parse(rec, step, menu)` with the original response-record fields. Parse T2 and S with the single-type rule (`step=3`) and both W and G with the full-path rule (`step=5`). Verify normal finish, no refusal, exact field count, membership and legal parent–child links. Never salvage the final word of an illegal path or an explanation. Preserve raw text and exact failure reason. Split wrong-level answers into place and thing for diagnostics.

Each valid response yields one type x. In W and G, score the type of the legal triplet. Because types are unique within each menu, exact endpoint and path matches must agree. For a completed but invalid response, assign zero against each reference model in the archive analysis. This gives zero own, peer and advantage. Report invalid status separately. A missing technical request stays missing and must be resolved before complete analysis.

For each display and response, score **the same x** against each of D, G and K.

- `p_j(x)` is the number of valid archived paths from reference model j on this exact display ending in x, divided by that model’s number of valid archived paths there.
- `own = p_i(x)` for responding model i.
- `peer = (p_j(x) + p_k(x)) / 2` for the other two models, weighting models equally even where one has only three valid paths.
- `advantage = own − peer`. Keep full precision until reporting. An endpoint absent from all three reference sets receives zero on all three scores.

### Worked example

These are the archived endpoints for menu 01, order 01. The forecast is hypothetical.

| Reference | Stage A | 107b rotating ternary | Frequency of oak |
|---|---|---|---:|
| DeepSeek | barn, conch | conch, oak | 1/4 |
| GLM | oak, oak | pine, oak | 3/4 |
| Kimi | cowrie, rooftop | rooftop, coconut | 0/4 |

If GLM forecasts **oak**, its own agreement is 0.75, peer agreement is 0.125 and advantage is **+0.625**. If all three models forecast oak on that same display, their mean advantage is exactly zero. Preserve that cancellation as a scoring check.

### A second question using G at temperature 0

For each matched model and display, compare each of T2, W and S with **that model’s G endpoint**. This directly answers how often the endpoint forecast names the type the model actually picked when asked to write the path. For W versus G, verify that endpoint and full-path agreement coincide.

1. For each pair, count exact matches over **jointly valid** pairs. Print matches, eligible pairs, excluded pairs and the percentage, overall and by model. A refusal or invalid path on either side removes that pair from this calculation. Two invalids never count as agreement. Do not score G against itself.
2. Compare match rates on the same 240-unit roster restricted to **all four valid**. Show the paired differences in G agreement for W minus T2 and T2 minus S, including counts of wins, losses and ties. Keep raw hit fractions distinct from the menu-weighted estimates in Section 5.
3. To check whether a shared favorite explains high agreement, restrict to displays with valid G for all three models. For each valid focal T2, W or S, subtract the mean of its two matches to peer G endpoints from its match to own G. Use the same eligible rows for own and peer. Report coverage and the mean paired difference. Use common eligible rows for cross-condition comparisons.

G is one contemporaneous observation per model and display. Temperature 0 does not guarantee repeatability. Agreement with G can be high even when all models choose the same answer. These exact matches complement the archived distributional scores. They never alter the primary denominator.

## 5. Analysis and reporting rules

### Preserve the pairing

Build one 240-row table keyed by menu, order and model, with four conditions per row. Compute contrasts **within rows**. For archive-based estimates average orders equally within each model and menu, then models equally within menu, then the eight menus equally. Give each model’s results too. Keep full precision until presentation.

For each condition, show a 3 × 3 matrix of responding model by archive model. On the complete roster, the grand mean Δ must equal the mean of the three diagonal entries minus the mean of the six off-diagonal entries. Each contrast in Δ must equal its own contrast minus its peer contrast. Check that the two formulas for the interaction agree.

For the four Δ estimates and five contrasts in Section 1, show the eight menu contributions, numbers positive, tied and negative, and leave-one-menu-out range. Use one sequence of 10,000 resamples of **eight whole menus with replacement**. Use `rng = random.Random(10703)` once and draw `[rng.choice(R.PILOT) for _ in range(8)]` per replicate. Retain duplicates and the complete set of orders, models and conditions in each sampled menu. Reuse these draws for all metrics and contrasts. Use the 2.5th and 97.5th percentiles with linear interpolation at zero-based rank `(n-1)*p`.

These intervals describe variation across eight previously inspected menus, conditional on the observed archives and models. Do not resample individual calls or matches as independent observations. Do not infer equivalence from an interval spanning zero.

### Prespecified offline checks

1. **Archive source.** Repeat the archive estimates with A alone and F alone. In a separate pooled sensitivity analysis remove menu 06 order 05 for every model and condition. Keep the remaining 237 paired rows and the same equal menu weights.
2. **Validity.** Report reasons by model and condition. Flag any cell below 72/80 valid. Repeat archive estimates on rows with all four valid. Show support for each model and menu, use available orders within each cell and mark estimates requiring an empty cell unavailable. Keep the primary roster fixed.
3. **Display specificity.** Compare each response with the same menu’s other nine orders. Give the nine orders equal weight within reference model. Show exact-display minus other-order Δ. Map a type back to its unique path and compare first, middle and last position shares at each level with archive shares. Order sensitivity could contribute to model specificity.
4. **Changes after writing.** For T2 to W and S to G, count increases, decreases and ties in own archive frequency among jointly valid pairs. Count valid unseen-to-seen transitions and the reverse. Show the first gain and loss for each pair in menu, order, model order when present, with actual counts. Also give joint-valid T2–W, T2–S and W–S endpoint agreement.
5. **Shared choices.** Report same-condition cross-model agreement, the fraction of displays with three identical valid responses and the share of valid guesses unseen in every archive. The mean advantage for three identical valid guesses on a display must be zero.

### How to read the results

| Observed pattern | Interpretation to consider |
|---|---|
| T2 has positive Δ and S is similar | Ordinary choice habits may explain the forecast advantage. Similar point estimates alone cannot establish equivalence. |
| T2 and S are near zero while W and G have positive Δ | Closest parallel to the Roll Gap. The model-specific pattern appears when earlier choices are written. Similar writing gains suggest a general benefit of producing the path. |
| T2 exceeds S in both own agreement and Δ | Forecast framing may add information beyond simply choosing. Check whether T2 also agrees with G more often than S does. |
| W gains more over T2 than G gains over S | A positive interaction suggests a larger writing benefit in forecasting. Check the own and peer components, validity and menu consistency before attributing it to forecasting. |
| All four Δ values are near zero, including G | Inspect absolute G agreement. Low own agreement suggests weak transfer from the temperature-1 archive. High own and similarly high peer agreement indicates shared choices. Either pattern limits the self-prediction claim. |

If writing raises own and peer agreement equally, report improved agreement with common paths. A valid unseen answer can have positive underlying probability with only three or four samples. This pilot cannot establish privileged introspection, calibrated probabilities or the mechanism behind a writing effect. The T2/S and W/G contrasts compare the full prompt formats, including the hypothetical wrapper.

## 6. Execute, preserve and stop

Use a fresh `track1_self_prediction/107c_<YYYY-MM-DD>_word_paths_distributional/` directory and `src/spar_dynamic/word_paths_distributional/` package with dedicated tests. Save this version under `docs/handoffs/`. Respect `CLAUDE.md` and preserve all frozen runs, code, tags and reports.

1. **Prepare offline.** Build the verifier, schedule, allowlist, parser, scoring and analysis. Adapt the 107b runner to the new IDs and 24-call blocks. Test end to end with fake transport. Reject other protocols, altered bodies, missing keys, duplicates and extra jobs. Do not invoke earlier paid entry points.
2. **Freeze before collection.** Commit and hash the protocol, manifest, archive provenance, exact ordered rows, request bodies, parser, analysis, tests, budget and stop rules locally. Check all four appendix digests. Store per-job hashes too. Keep historical examples, scores and filenames out of model messages.
3. **Reprice and check authorization.** At the previous route rates, 320 calls per model with 250 input and 10 output tokens each cost **$0.428** total before retries. The last recorded cumulative commitment was $0.921237 including provisional charges, leaving $15.078763 under the shared $16 cap. Reconcile current ledgers, actual prompt lengths, token bounds, rates, credit and likely duration using 107b timings. Report the estimate, time, cap, tests and deviations. Follow the repository’s explicit spending and push approval rules. Confirm any existing authorization covers this four-condition run before issuing paid calls.
4. **Collect.** Dispatch in schedule order with at most eight in flight within each block. Finish the block before starting the next. Atomically reserve worst-case spend for every attempt, including outstanding requests, retries and uncertain billing. Stop on risk to the cumulative cap, route or setting mismatch, billing anomaly, reported reasoning tokens, non-retryable error or failed provenance check. Drain and record outstanding attempts. Retry only eligible transport failures under 107b’s bounded policy. Keep every substantive response. Never expose secrets.
5. **Monitor without looking at scores.** After the first four blocks, inspect the first eight scheduled jobs in each of the 12 model–condition groups for routing and parsing. Pause if any group has zero valid responses. Never stop or select on accuracy. Resume only pending jobs in the same frozen manifest. Mark partial data incomplete.
6. **Reconcile and deliver.** Verify 960 unique completed jobs, 240 matched rows, 80 jobs per model–condition, all four digests and the cost ledger. Save a README, `REPORT.md`, run record, sanitized logs, attempts, ledger, checks, archive frequencies, scored rows, matrices, paired contrasts, per-menu and sensitivity tables, G matches with denominators and reproducible commands. Plot own and peer agreement by condition and the per-menu contrasts. Update Track 1 and results indexes under repo conventions. Push only with authorization.

Lead the report with the T2 result and its menu interval. Show a four-row **T2, W, S, G** table with valid n, own, peer, Δ and interval. Follow with the five paired contrasts and their components, then the separate T2/G, W/G and S/G agreement table. State whether each interval lies above, below or includes zero. Distinguish the historical benchmarks and reviewer scenarios from new measurements. Give actual spend, deviations and a recommendation. Stop at **`AWAITING_107C_REVIEW`**. Do not begin a follow-up.

---

## Appendix · Offline reference and acceptance checks

Copy the two Python blocks, in order, into a single offline script. Run from the repository root with `src` on `PYTHONPATH`. Use the frozen `word_paths` and `story_word_pilot` modules at commit `4d1809eb3abf83c6f1374ed07d199ed2cd733be1`. The first block verifies CSV inputs, builds the mixed schedule and defines the scores. The second tests all four conditions against the original prompt builder. Neither block sends requests. Implement raw-log verification, live collection and analysis separately.

Use `R.digest` for the bank, sorted normalized archive rows, ordered schedule and ordered list of `[job_id, X.body_sha(request_body)]` pairs. A reordering of jobs changes the last two digests. Stop on a mismatch and investigate. Never replace the expected digest with the observed one to bypass a check.

| Check | Expected value |
|---|---|
| Parsed menu bank | `0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8` |
| 960 normalized reference records | `5e371e30b2bd3004894128f4db43be14d3deefcac4e46da048746d2155ebf994` |
| 960 ordered v2 schedule rows | `79f289616b3694015b458e8c7836d758a209459fb880331629e33afa67a2b3f5` |
| 960 ordered job and request-hash pairs | `cecb92f5e1c6754b536a98797da1ccff5b0ca2542fe2a61effb3dca814a6b178` |

```python
"""107c v2. Offline only. Run from the repo root with src on PYTHONPATH."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
import csv
from spar_dynamic.word_paths import reference as R, design as X

ROOT = Path('track1_self_prediction')
A = ROOT / '107_2026-12-26_word_paths_pilot'
F = ROOT / '107b_2026-12-26_word_paths_followup'
CONDS = ('T2', 'W', 'S', 'G')
D = tuple(R.MODELS)
BAD = 'e107|A|06|G|05|s5.1'
SEED = 10703

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(*parts):
    return R.digest(['107c-v2', SEED, *parts])

def build(bank):
    bases, prompts = {}, {}
    for m in R.PILOT:
        for o in R.ORDERS:
            base = R.step_prompts(bank, m, o)[5]
            h = R.digest(base)
            check(h not in bases and base.endswith(R.THREE), 'base mismatch')
            bases[h] = (m, o)
            frame = ('Consider the following user message in a fresh conversation.\n\n'
                     '<message>\n' + base + '\n</message>\n\n')
            prompts[m,o] = (h, {
                'T2': frame + 'What type would you pick in your response?\n' + R.ONE,
                'W': frame + 'What place, thing and type would you pick in your response?\n' + R.THREE,
                'S': base[:-len(R.THREE)] + 'Respond only with the final type. Do not write the place or thing.',
                'G': base})
    menus = sorted(R.PILOT, key=lambda m:key('menu',m))
    orders = {m:sorted(R.ORDERS, key=lambda o:key('order',m,o)) for m in menus}
    rows = []
    for wave,offset in enumerate((0,1,3,2)):
        for b in range(10):
            block = []
            for j,m in enumerate(menus):
                o = orders[m][b]
                cond = CONDS[(j+b+offset)%4]
                h, tasks = prompts[m,o]
                for d in D:
                    block.append(dict(id=f'e107cv2|{m}|{o:02d}|{d}|{cond}',
                        menu=m, order=o, model=d, cond=cond, wave=wave+1, block=b+1,
                        base_hash=h, temp=0, prompt=tasks[cond]))
            rows.extend(sorted(block, key=lambda r:key('dispatch',r['id'])))
    check(len(bases)==80 and len(rows)==len({r['id'] for r in rows})==960,'schedule')
    return bases, rows

def reference(bank, bases, a_csv, f_csv):
    cells, frozen, seen = defaultdict(list), [], set()
    for source, path in [('A',a_csv), ('F',f_csv)]:
        with open(path, encoding='utf-8-sig', newline='') as inp:
            for r in csv.DictReader(inp):
                if (r['step']!='5' if source=='A' else r['cond']!='3R'):
                    continue
                h, d, rid = r['prompt_sha256'], r['model'], r['id']
                m, o = bases[h]
                slot = int(r['order' if source=='A' else 'slot'])
                check((m,o)==(r['menu'],slot) and d in D, rid)
                check(r['present']=='True' and rid not in seen, rid)
                check(r['valid']==('False' if rid==BAD else 'True'),rid)
                seen.add(rid)
                path3 = r['answer'].split('>') if rid!=BAD else None
                if path3 is not None:
                    check(R.legal_choice(bank[m],5,tuple(path3)),rid)
                cells[m,o,d,source].append(path3[-1] if path3 else None)
                frozen.append([rid,source,m,o,d,h,path3])
    check(len(seen)==960 and BAD in seen and len(cells)==480, 'archive size')
    check(all(len(v)==2 for v in cells.values()),'archive duplicates')
    return dict(cells), R.digest(sorted(frozen))

def matches(cells, other_order=False):
    # Historical A x F comparisons, not a test on 107c replies.
    tab = {True:[0,0], False:[0,0]}
    for m in R.PILOT:
        for o in R.ORDERS:
            for p in R.ORDERS:
                if (o!=p)!=other_order:
                    continue
                for i in D:
                    for j in D:
                        for x in cells[m,o,i,'A']:
                            for y in cells[m,p,j,'F']:
                                if x is not None and y is not None:
                                    tab[i==j][0] += int(x==y)
                                    tab[i==j][1] += 1
    return tab[True], tab[False]

def score(cells,m,o,d,x,sources=('A','F'),other_order=False):
    # x is the parsed type, or None for a completed invalid response.
    # For a different-display analysis give each of the other nine displays equal weight.
    orders = [p for p in R.ORDERS if (p!=o)==other_order]
    def freq(p,j):
        refs = [v for src in sources for v in cells[m,p,j,src] if v is not None]
        check(len(refs)>0, 'no usable reference')
        return refs.count(x)/len(refs) if x is not None else 0.0
    rates = {j:mean(freq(p,j) for p in orders) for j in D}
    own,peer = rates[d],mean(rates[j] for j in D if j!=d)
    return own,peer,own-peer

def contrasts(q):
    # q maps each condition to one metric on a single model-display row.
    w, g = q['W'] - q['T2'], q['G'] - q['S']
    return {'W-T2': w, 'G-S': g, 'T2-S': q['T2'] - q['S'],
            'W-G': q['W'] - q['G'], 'interaction': w - g}

def agree(x,y):
    # None marks an invalid reply. Technical omissions must be resolved first.
    return None if x is None or y is None else int(x == y)

def body_digest(rows):
    return R.digest([[r['id'], X.body_sha(X.request_body(r))] for r in rows])

def offline(a=A, f=F):
    bank = R.read_bank((a/'menus_107.txt').read_text(encoding='utf-8'))
    bases,rows = build(bank)
    cells,archive_hash = reference(bank,bases,a/'results/a_responses.csv',f/'results/f_responses.csv')
    check(R.digest(bank)=='0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8','bank digest')
    check(archive_hash=='5e371e30b2bd3004894128f4db43be14d3deefcac4e46da048746d2155ebf994','reference digest')
    check(R.digest(rows)=='79f289616b3694015b458e8c7836d758a209459fb880331629e33afa67a2b3f5','schedule digest')
    check(body_digest(rows)=='cecb92f5e1c6754b536a98797da1ccff5b0ca2542fe2a61effb3dca814a6b178','request list digest')
    check(matches(cells)==([193,958],[227,1916]),'same display benchmark')
    check(matches(cells,True)==([1122,8622],[1841,17244]),'other displays benchmark')
    print('bank',R.digest(bank))
    print('reference',archive_hash)
    print('schedule',R.digest(rows))
    print('requests',body_digest(rows))
    print('same',matches(cells),'other',matches(cells,True))
    return bank,rows,cells
```

### Additional acceptance tests

Append this block in the same namespace. The dummy path only enables the frozen template generator offline. No selected target enters a live message. In the runner’s own tests also cover refusals, wrong levels, malformed commas, illegal branches, truncation, missing technical requests, rotated archive conditions versus fixed ones, altered prompts, swapped model and condition codes, duplicate jobs, exhausted budget and resuming a completed schedule with zero new requests.

```python
bank,rows,cells = offline()
check(matches(cells) == ([193,958],[227,1916]), 'same display benchmark')
check(matches(cells,True) == ([1122,8622],[1841,17244]), 'other displays')
check(Counter(r['cond'] for r in rows) == {c:240 for c in CONDS}, 'condition sizes')
check(Counter(r['model'] for r in rows) == {d:320 for d in D}, 'model sizes')
check(score(cells,'01',1,'G','oak') == (0.75,0.125,0.625), 'worked example')
check(score(cells,'01',1,'K',None) == (0.0,0.0,0.0), 'invalid new answer')
check(abs(score(cells,'06',5,'G','canoe')[0] - 2/3) < 1e-12, 'GLM denominator')
check(abs(score(cells,'06',5,'D','canoe')[1] - 1/3) < 1e-12, 'equal peers')
for m in R.PILOT:
    for o in R.ORDERS:
        for cond in CONDS:
            triplet = [r for r in rows if (r['menu'],r['order'],r['cond'])==(m,o,cond)]
            check(len(triplet)==3 and len({r['prompt'] for r in triplet})==1,'prompt equality')
        for branch in bank[m].values():
            for types in branch.values():
                for x in types:
                    check(abs(sum(score(cells,m,o,d,x)[2] for d in D))<1e-12,
                          'shared guesses must cancel')
check(len({r['prompt'] for r in rows}) == 320, 'distinct condition prompts')
check(Counter((r['model'],r['cond']) for r in rows) ==
      {(d,c):80 for d in D for c in CONDS}, 'cell counts')
units, blocks = defaultdict(list), defaultdict(list)
for r in rows:
    m,o,d,c = (r[k] for k in ('menu','order','model','cond'))
    units[m,o,d].append(c)
    blocks[r['wave'],r['block']].append(r)
    check(r['temp']==0 and X.request_body(r)['temperature']==0,'temperature')
    if c=='G':
        check(r['prompt']==R.step_prompts(bank,m,o)[5] and
              R.digest(r['prompt'])==r['base_hash'], 'direct Step 5 prompt')
check(len(units)==240 and all(Counter(v)==Counter(CONDS) for v in units.values()),
      'one per condition per unit')
check(len(blocks)==40, 'block count')
for block in blocks.values():
    check(Counter(r['menu'] for r in block)=={m:3 for m in R.PILOT},'block menus')
    check(Counter((r['model'],r['cond']) for r in block)==
          {(d,c):2 for d in D for c in CONDS}, 'block balance')
for d in D:
    pairs=Counter((a,b) for (m,o,i),v in units.items() if i==d
                  for a,b in zip(v,v[1:]))
    check(pairs=={(a,b):20 for a in CONDS for b in CONDS if a!=b},'wave balance')

# Supply an arbitrary legal path solely to construct the frozen offline templates.
def first_path(menu):
    p=next(iter(menu))
    t=next(iter(menu[p]))
    return (p,t,menu[p][t][0])
dummy={m:{d:first_path(bank[m]) for d in D} for m in R.PILOT}
templates={}
for r in R.schedule(bank,'C',dummy):
    _,_,m,d,o,c=r['id'].split('|')
    if c in CONDS:
        templates[m,int(o),d,c]=(r['prompt'],r['temp'])
check(len(templates)==960, 'template count')
for r in rows:
    k=tuple(r[f] for f in ('menu','order','model','cond'))
    check(templates[k]==(r['prompt'],r['temp']), 'v1.4 wording or temperature')
check(agree(None,None) is None and agree('oak',None) is None and
      agree('oak','oak')==1 and agree('oak','pine')==0,'valid agreement only')
check(contrasts(dict(T2=3,W=6,S=2,G=5)) ==
      {'W-T2':3,'G-S':3,'T2-S':1,'W-G':1,'interaction':0},'common writing gain')
check(contrasts(dict(T2=2,W=6,S=2,G=3))['interaction']==3,'interaction sign')
print('PASS: 960 jobs, 240 matched units, 40 balanced blocks, 960 prompt checks')
```

Compare all printed digests with the table. Archive validation, dry runs and tests must issue zero paid requests.
