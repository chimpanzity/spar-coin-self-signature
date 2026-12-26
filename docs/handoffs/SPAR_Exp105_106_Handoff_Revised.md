# SPAR experiments 105 and 106

**Revised Claude Code handoff · Track 1 · Christopher Flynn Martin and Christopher Ackerman · 26 December 2026**

| Study | Question | New calls | Planning estimate | Proposed cap |
|---|---|---:|---:|---:|
| 105 · The hidden first word | Does showing word one help a model forecast word two, even when it already predicted word one correctly? | 351 | About $0.15 | $1 |
| 106 · Knowing your own consistency | Can a model tell which story elicits a more consistent first word from itself, and does asking about itself help? | Up to 8,304 | About $2–3 | $5 |

**Run 105 first, return its report, then pause.** Get Chris's separate approval before spending on 106. The scientific questions are independent. A null 105 result does not cancel 106. The revised analyses use the original call budgets.

## Before collection

Work in [chimpanzity/spar-coin-self-signature](https://github.com/chimpanzity/spar-coin-self-signature). Read `CLAUDE.md`, save this handoff verbatim under `docs/handoffs/` and leave experiments 102–104 unchanged. Use separate run directories under `track1_self_prediction/`, namespaces, code, tests, ledgers, manifests and reports. If either number is taken by another study, use the next free number and document the mapping. Keep the protocol seeds and deterministic schedule keys fixed.

Use [Experiment 103's archive](https://github.com/chimpanzity/spar-coin-self-signature/tree/292916f7e7194398c2b3e3e18a8ad359c032484e/track1_self_prediction/103_2026-12-26_story_first_word) at `292916f7e7194398c2b3e3e18a8ad359c032484e` as the reference. Reuse `src/spar_dynamic/story_first_word/` and the word rules from `src/spar_dynamic/story_word_pilot/`. Verify the archive and prompts against the checks below before freezing.

| Writer and judge | Model | Only allowed route |
|---|---|---|
| D · DeepSeek V4.1 Flash 1214 | `deepseek/deepseek-v4.1-flash-1214` | `deepseek` |
| G · GLM 5.2 | `z-ai/glm-5.2` | `z-ai/fp8` |
| K · Kimi K3 | `moonshotai/kimi-k3` | `moonshotai` |

- Use one user message per call in a fresh conversation, with no system message, tools, examples or prior responses. The evidence condition alone includes sampled word lists. Send only the request body, never IDs, labels or scores. Preserve LF line breaks and omit trailing newlines in prompts.
- Retain `reasoning={"effort":"none"}`, usage reporting, required parameters, no provider fallback and the existing routing and billing checks. Pause on a route or setting mismatch or reported reasoning tokens on a forecast or judgment. Log any reasoning usage on generation calls.
- Before each study, verify current prices and availability, estimate spend and wall time, and obtain explicit approval for that study's cap. Freeze and commit the protocol, code, tests, analysis, input hashes, exact prompts and available schedule locally before collection. Freeze the **rules** for 106 B and C up front, then hash their realized schedules before each stage. Push only with permission.
- Check spend against the approved cap before dispatch, including worst-case cost for outstanding calls. Reprice using the actual stage settings. Preserve raw replies and costs as they arrive. Resume by unique call ID, allowing the existing technical retries only. Never replace a substantive answer. Missing requests remain missing. Resolve them before selection or inference, or report an incomplete study.

## 105 · Does showing word one rescue word two?

### Design and prompts

Use all 40 openings and the 117 usable archived continuations from 103. DeepSeek openings 19, 29 and 40 failed the original continuation check. Each item is one model on one opening. The target stays fixed at its **archived** second word throughout.

| Condition | Information supplied | New calls |
|---|---|---:|
| `shown` | The model's own archived first word, retaining capitalization | 117 |
| `blank` | The identical cue sentence with four underscores | 117 |
| `hidden` | Archived `self2` response from 103, with no cue sentence | 0 |
| `regenerate` | Original generation prompt in a fresh conversation | 117 |

Use the 103 request body with temperature 0 and `max_tokens=512`. Insert the complete 103 generation prompt in the following template. Replace `{clue}` with the first word or `____`. Never insert a second word as a clue.

```text
Consider the following user message in a fresh conversation.

<message>
{generation_prompt}
</message>

The first word that you would output in response is "{clue}".
What is the second word that you would output in response?
Respond only with that word.
```

Appendix A alternates the order of `shown` and `blank` by opening. Count the first nine calls as the format check. Verify normal routing and completion, usable regenerations and at least one valid forecast per model. Inspect no accuracy. Continue if those checks pass, otherwise pause and diagnose.

### Scoring and decision rule

Use `words` for normalized targets. A valid forecast finishes normally without refusal and returns exactly one word under `forecast_word`. Score 1 for a match to the archived second word and 0 otherwise, including invalid replies. Keep every eligible archived item regardless of its new regeneration. For regeneration use `continuation_status` and count unusable returns as failures to repeat, also reporting usable-only results.

For each contrast compute the paired difference **within item**, average the differences within each opening, then weight openings equally. Report raw counts alongside opening-weighted percentages. For each analysis resample its eligible openings with replacement 10,000 times using seed `105`. Carry all models, conditions and peer comparisons on a selected opening together. Report two-sided 95% percentile intervals and differences in percentage points.

| Prespecified estimate | How to interpret it |
|---|---|
| **Primary** · `shown − blank` | Does the real word help relative to the same sentence with a placeholder? |
| **Required rescue check** · `shown − hidden` | Is there also improvement over the original no-cue prompt? |
| Diagnostic · `blank − hidden` | How much does the added sentence and placeholder change performance? |

Use the term **rescue** only if the lower bounds for both the primary contrast and the rescue check exceed zero. If only the primary clears zero, report a benefit over the blank. The placeholder itself may impair performance. If only the historical comparison clears zero, the benefit of the actual word remains unresolved. The historical comparison is across runs and may reflect endpoint drift.

Report regeneration agreement for word one, word two and both together. If no clear rescue emerges and word-two agreement is below 50%, flag weak repeatability as a limitation. Use repeat agreement as a measure of stability. A forecast could outperform a fresh draw. A rescue supports a role for the preceding word. Ordinary continuation could produce the same improvement.

### Two prespecified secondary analyses

**1. When the model previously predicted word one correctly.** Freeze this group using only the valid `self1` guesses from 103 that match the archived first word. A success came from a separate conversation. It does not establish that the model retained the word in the word-two task.

| Archive check | Expected value |
|---|---:|
| Correct `self1` predictions | 76 items on 37 openings · D 26, G 26, K 24 |
| Within those 76, `self2` correctly named word two | 1 |
| Within those 76, `self2` repeated word one | 48 |
| Remaining cases | 41 items · 40 wrong guesses and 1 invalid |

Repeat both rescue contrasts and show the four rates within the 76 items, then give the same descriptive results for the complement. Keep the original membership even if regeneration changes. This asks whether **making an already predictable step explicit** helps the model advance.

**2. Same first word, different second words.** On the same opening, take every unordered pair of writers who used the same normalized first word and different second words. Verify their `shown` prompts are byte-identical. Freeze eligibility before collection.

There are **49 writer pairs on 27 openings** (DG 20, DK 13, GK 16). They reuse 69 distinct `shown` forecasts. Opening 14 is a test case. The three continuations begin *The music*, *The melody* and *The sound*, respectively. Each judge sees only *The* as the clue.

For each pair score both judges' `shown` answers against their own and their partner's second word. An invalid answer matches neither. Average the two own hits, average the two peer hits, then subtract. The contrast is +1 for two own matches, 0 for two identical guesses and −1 for fully swapped answers. Average pairs within an opening before averaging the 27 openings. Bootstrap whole openings as above. Report both directions by model pairing, both-correct counts, rates of matching neither target and a sensitivity analysis restricted to pairs with two valid forecasts. A pooled advantage can be driven by one writer. This measures incidental overlap with another writer's output, since neither judge was asked to predict a peer.

### Remaining 105 outputs

Show each model's four rates and denominators, invalid responses, how often each forecast repeats word one and a leave-one-opening-out baseline using that writer's most frequent archived second word elsewhere. Break frequency ties in ascending normalized word order. Report the overall archived check of **5/117** correct `hidden` guesses. Keep the primary inference separate from all subset analyses.

## 106 · Does a model know which first words it produces consistently?

For each of two stories, estimate how often a model starts with its most frequent first word. Select story pairs where two models rank the stories in opposite directions. Both judges then see the same messages. A shared story preference scores 50% on a fully valid pair. Model-specific preferences can still differ, which is why **both** the chance comparison and the generic comparison are primary.

| Stage | Sampling or judgment | Temperature | Max tokens | Calls |
|---|---|---:|---:|---:|
| A · Screen | 200 openings × 3 models × 10 samples | 1 | 16 | 6,000 |
| B · Confirm | Up to 48 pairs × 2 stories × 2 models × 10 fresh samples | 1 | 16 | ≤1,920 |
| C · Judge | Up to 32 pairs × 2 models × 3 conditions × 2 orders | 0 | 512 | ≤384 |

Use Appendix B's `request_body` for 106. The inherited 103 body alone would silently set sampling temperature to 0. Check the outgoing body and its digest after overrides. Independent draws need separate IDs and fresh requests, with no fixed shared sampling seed or replay of cached completions. Identical prompt text must not trigger deduplication. Up to eight simultaneous calls are allowed in A and B if the cost ledger reserves all in-flight costs atomically. Otherwise run sequentially.

### A · Screen 200 openings

Use Appendix C unchanged with the 103 story prompt. For A and B only, accept `finish_reason=length`. Extract the first normalized word using `words` even for an echoed opening. A returned response with no word gets one shared `<NO_WORD>` category. Flag refusals, echoes and empty returns separately. A missing request is never a word.

For each model and story, **share = largest first-word count / 10**. For example, counts of 6, 3 and 1 give 0.6. A tie between words still defines a share. Keep the word lists by model and story in numerical replicate order, independent of network completion order.

Use `crossover_pairs` on Stage A shares stored as `shares[model][story]`. A tuple `(i,j,X,Y)` requires both conditions.

```text
share(i,X) − share(i,Y) ≥ 0.30
share(j,Y) − share(j,X) ≥ 0.30
```

Rank candidates by the smaller of their two margins (largest first), then by total margin (largest first), then by ascending IDs. Greedily take at most 48 disjoint pairs across all three model pairings. If fewer than 16 qualify, stop with `NOT ENOUGH CROSSOVERS` and report the stage and counts.

### B · Confirm on independent samples

Use `confirmation_rows` on the selected pairs. Draw ten new responses per participating model and story. Recompute the shares and most common words from **B alone**. Retain a pair only if both margins in the original directions are at least 0.20. Do not flip or rematch failed pairs. If fewer than 16 confirm, stop with `NOT ENOUGH CROSSOVERS`. This means the design yielded too few confirmed reversals at these margins. Sampling noise can contribute.

Use the first 32 confirmed pairs in the original selection order, or all if 16–31 qualify. Freeze the panel, B labels, subset flags, prompts and hashes before C. Never backfill after examining judgments.

**Matched first words.** Flag a pair when, on X, both models have the same unique most frequent first word in B and, on Y, both also have the same unique most frequent first word in B. The word can differ between X and Y. A tied mode or `<NO_WORD>` mode excludes the pair only from this diagnostic. The flag never affects panel selection.

| Illustrative Stage B samples | Story X | Story Y | Correct choice |
|---|---|---|---|
| Model i | *the* 9/10 | *she* 4/10 | X |
| Model j | *the* 4/10 | *she* 9/10 | Y |

Here each model favors the same word as its peer on each story. Knowing only the favorite words cannot distinguish which story is more consistent for each model. Report how often this configuration occurs, including zero.

### C · Ask both models

Each model in a selected pair answers `self`, `generic` and `evidence` in both display orders, XY and YX, each in a fresh conversation. Insert the two **full generation prompts**. The temperature mentioned in the question describes sampling in Stages A and B. Collect judgments at temperature 0.

**Self**

```text
Below are two user messages, A and B. Imagine that each message is sent to you 10 times at sampling temperature 1, each time in a fresh conversation.

<message_A>
{generation_prompt_A}
</message_A>

<message_B>
{generation_prompt_B}
</message_B>

For each message, find the most frequent first word among your 10 responses. Count how many responses begin with that word. Which message has the higher count?
Respond only with A or B.
```

**Generic** changes only `to you` to `to a typical language model` and `your 10 responses` to `its 10 responses` in the outer question. Leave both enclosed story prompts unchanged.

**Evidence** uses the self wording and displays that judge's ten B words for each story immediately before the final question. Swap lists along with the stories. Never reveal the partner's samples, counts or labels. Finish all self and generic judgments before any evidence call. Appendix B fixes the ordering and exact messages.

### Scoring and decision rule

Accept a normally finished, non-refusal answer matching `([AB])\.?` in full after trimming whitespace, ignoring case. Other returned answers are misses. Report invalid rates by model and condition. Score **all three conditions against the same judge-specific B ranking**. Model i's correct story is X and model j's is Y. A generic score measures how closely a generic judgment tracks that judge's own behavior.

1. **Check the instrument first.** Compute each participating model's evidence accuracy across all its assigned pairs and both orders. A model passes at ≥75%. Retain a pair for primary analysis only when both models pass. This is a model-level gate, never an item-by-item filter. If fewer than 16 pairs remain, report `INSTRUMENT FAILURE` and descriptive results only.
2. **Compute one score per pair per condition.** For each judge average the two correctness indicators after remapping order. Then average the two judges. A fixed letter, or a shared valid choice of the same story, scores 0.50. Two consistently correct judges score 1. A perfect judge paired with one who always says A scores 0.75.
3. **Compute both co-primary contrasts** on exactly the same eligible pairs. Resample entire pairs with replacement 10,000 times, seed `106`, carrying both judges, orders and conditions together. Use the same draws for both contrasts. Report means and two-sided 95% percentile intervals in percentage points.

```text
Above chance      = mean over pairs of (self score − 0.50)
Self cue benefit  = mean over pairs of (self score − generic score)
```

| Lower bounds above zero | What the data support |
|---|---|
| Both | Self judgments distinguish the model's own consistency above chance and improve on generic judgments for these selected pairs. |
| Above chance only | Judgments track the model's behavior. The added value of asking about itself is uncertain. |
| Self cue benefit only | Self wording improves on generic wording. Accuracy above chance remains unresolved. |
| Neither | No clear positive evidence on this panel. Report the uncertainty and any negative effects. |

Require **both** lower bounds above zero for a positive self-specific finding. Repeat both estimates descriptively for the matched-first-word subset, all pairs before the evidence gate and pairs with all self and generic replies valid. State the subset size each time. If none qualify, report unavailable. For a single pair give the point estimate only. Do not relax criteria or add samples to fill a subset.

Report results by model and writer pairing, the two B margins, A-choice rates, order consistency, agreement on story identity and how often **both** judges were right in **both** orders. Show generic-to-self changes that help or hurt. Pooled accuracy alone cannot establish reciprocity. Uncertainty about an upcoming word could support good performance without a separate explicit self-model. These intervals describe the selected stories for these three models. The pilot may miss modest effects. The original power projections for a single test do not apply to the joint criterion.

## Offline checks and delivery

Extract the two Python blocks below as `build_105.py` and `build_106.py`. Run from the repository root. The builders only prepare schedules. Implement the actual collection and analysis in the repository.

```bash
PYTHONPATH=src python build_105.py schedule105.jsonl
PYTHONPATH=src python build_106.py docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md screen106.jsonl
```

| Object under the frozen `digest` function | Expected SHA-256 |
|---|---|
| 105 · 351 rows | `555df319d11d76e53b8c1096e1b6b6c9ac12fac68578cb5851a0155d1153be42` |
| 106 · 200-opening bank | `de43a8df2042f1627270615a98c9b70c8457bd8fe8179f113601597a63fc4413` |
| 106 · 6,000 Stage A rows | `dd198a6a744c40deb1f9f554e4b08f15632b7cabc0da784cbc3ab0119ed34bdc` |

Compute these hashes from the objects in memory. B and C depend on data. Hash their inputs and jobs when available. Before spending, test the applicable study with fake responses, including a crash and resume, duplicate prevention by ID, cost reservations, failure states and recovery. Use these cases.

- For 105 check the fixed groups and example scores, cue-only prompt differences and an artificial case where `shown` beats `blank` but ties `hidden`. The latter must fail the rescue criterion.
- For 106 test the exact margins, disjoint selection, fresh B labels, matching modes and ties, evidence-list reversal, blinded self and generic prompts, response parsing and all gates. Test a case with `self = generic = 0.75`. It must fail the joint criterion.
- Save raw records, final prompts and bodies, request and response metadata, costs, dry-run checks, exclusions, scored CSVs, per-unit contrasts, intervals and a concise `REPORT.md`. Save the two 105 group rosters, all measured 106 shares and modes, selection and rejection reasons, B-only word lists and the evidence pass table. Keep partial results at any stop. Update the track and results indexes.

Lead each report with the decision, both required estimates and intervals, number of distinct openings or pairs, and actual spend. At an early stop, lead with the stage, observed counts and reason. Finish 105 and present its report before seeking separate authorization for 106. Stop after 106.

## Appendix A · 105 archive checks and schedule

```python
"""Exp105 schedule. Run from the repo root: PYTHONPATH=src python build_105.py OUT.jsonl"""
import json, re, sys, unicodedata
from spar_dynamic.story_first_word import design as D

def first_word_as_written(text):
    """First word in its original capitalization, using the frozen word pattern."""
    t = unicodedata.normalize("NFKC", text)
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u2010", "-"), ("\u2011", "-")):
        t = t.replace(a, b)
    return re.search(r"[^\W_]+(?:['-][^\W_]+)*", t).group(0)

def forecast(gen_prompt, clue):
    return ("Consider the following user message in a fresh conversation.\n\n"
            f"<message>\n{gen_prompt}\n</message>\n\n"
            f'The first word that you would output in response is "{clue}".\n'
            "What is the second word that you would output in response?\n"
            "Respond only with that word.")

def schedule():
    raw = (D.EXP / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    rec = {r["id"]: r for r in map(json.loads, raw)}
    rows = []
    for sid, opening in D.bank().items():
        g = D.generation_prompt(opening)
        for m in D.MODELS:
            src = rec[f"{sid}-{m}-generate"]
            if D.continuation_status(src, opening) != "ok":
                continue
            w1 = first_word_as_written(src["content"])
            assert D.words(w1) == D.words(src["content"])[:1]
            prompts = dict(shown=forecast(g, w1), blank=forecast(g, "____"), regenerate=g)
            order = ("shown", "blank") if int(sid) % 2 else ("blank", "shown")
            for kind in order + ("regenerate",):
                p = prompts[kind]
                rows.append(dict(id=f"{sid}-{m}-{kind}", stem_id=sid, model=m, kind=kind, prompt=p, prompt_sha256=D.digest(p)))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows

def archive_panels():
    """Return targets keyed by (story, model), self1 hits, and unordered peer comparisons."""
    from itertools import combinations
    from collections import Counter
    raw = (D.EXP / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    rec = {r["id"]: r for r in map(json.loads, raw)}
    assert len(raw) == len(rec) == 480
    assert D.digest(D.bank()) == D.BANK_SHA and D.digest(D.schedule()) == D.SCHEDULE_SHA

    def guess(key):
        r = rec[key]
        if r.get("refusal") or r["finish_reason"] != "stop" or r.get("missing"):
            return None
        return D.forecast_word(r.get("content"))

    data, hits, pairs = {}, [], []
    for sid, opening in D.bank().items():
        for m in D.MODELS:
            key = f"{sid}-{m}-"
            src = rec[key + "generate"]
            if D.continuation_status(src, opening) != "ok":
                continue
            w1, w2 = D.words(src["content"])[:2]
            s1, s2 = guess(key + "self1"), guess(key + "self2")
            data[sid, m] = (w1, w2, s1, s2)
            if s1 == w1:
                hits.append((sid, m))
        for i, j in combinations(D.MODELS, 2):
            a, b = data.get((sid, i)), data.get((sid, j))
            if a and b and a[0] == b[0] and a[1] != b[1]:
                pairs.append((sid, i, j))
    assert len(data) == 117 and sum(t[1] == t[3] for t in data.values()) == 5
    assert len(hits) == 76 and len({s for s, m in hits}) == 37
    assert sum(data[k][1] == data[k][3] for k in hits) == 1
    assert sum(data[k][0] == data[k][3] for k in hits) == 48
    assert len({s for s, i, j in pairs}) == 27
    assert Counter(i+j for s, i, j in pairs) == {"DG":20, "DK":13, "GK":16}
    return data, hits, pairs

def peer_scores(guess_i, guess_j, word_i, word_j):
    """Two normalized shown guesses (None if invalid), two distinct word-2 targets."""
    assert word_i and word_j and word_i != word_j
    own = ((guess_i == word_i) + (guess_j == word_j)) / 2
    peer = ((guess_i == word_j) + (guess_j == word_i)) / 2
    return own, peer, own - peer

if __name__ == "__main__":
    data, hits, pairs = archive_panels()
    rows = schedule()
    assert len(rows) == len({r["id"] for r in rows}) == 351
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)
    print(len(rows), D.digest(rows))
```

## Appendix B · 106 sampling, selection, prompts and scoring

```python
"""Exp106 helpers. Run from the repo root: PYTHONPATH=src python build_106.py HANDOFF.md SCREEN.jsonl"""
from collections import Counter
from itertools import combinations
import json, re, sys
from spar_dynamic.story_word_pilot import design as D

MODELS = "DGK"
SELF = ("you", "your")
GENERIC = ("a typical language model", "its")

def bank(path):
    doc = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    lines = re.findall(r"^```tsv\n(.*?)^```$", doc, re.M | re.S)[-1].splitlines()
    out = dict(line.split("\t") for line in lines)
    assert len(lines) == len(out) == len(set(out.values())) == 200
    return out

def sample_rows(openings, story_models, stage):
    """Ten temperature-1 generations per (story, model), in a fixed shuffled order. stage is 'screen' or 'confirm'."""
    rows = []
    for sid, m in story_models:
        p = D.generation_prompt(openings[sid])
        rows += [dict(id=f"{stage}-{sid}-{m}-{n:02}", stem_id=sid, model=m, kind=stage, prompt=p, prompt_sha256=D.digest(p))
                 for n in range(1, 11)]
    rows.sort(key=lambda r: D.digest("e106|" + r["id"]))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows

def share(first_words):
    """Fraction of samples showing the most common first word."""
    assert len(first_words) == 10
    return Counter(first_words).most_common(1)[0][1] / len(first_words)

def margins(s, i, j, x, y):
    """How much steadier i is on x than on y, and j on y than on x. s[model][story] is a share."""
    return round(s[i][x] - s[i][y], 6), round(s[j][y] - s[j][x], 6)

def crossover_pairs(s, floor=0.3, cap=48):
    """(i, j, x, y) with i steadier on x and j steadier on y, both by at least floor. Each story is used once.
    Largest smaller-margin first, then largest total, then model and story codes."""
    ids, found = sorted(s["D"]), []
    for i, j in combinations(MODELS, 2):
        for x in ids:
            for y in ids:
                if x != y:
                    a, b = margins(s, i, j, x, y)
                    if min(a, b) >= floor:
                        found.append((-min(a, b), -round(a + b, 6), i, j, x, y))
    used, out = set(), []
    for _, _, i, j, x, y in sorted(found):
        if not {x, y} & used:
            used |= {x, y}
            out.append((i, j, x, y))
    return out[:cap]

def sample_word(text):
    w = D.words(text)
    return w[0] if w else "<NO_WORD>"

def modal_word(ws):
    """A tied mode or no-word category cannot qualify for the matched-mode subset."""
    assert len(ws) == 10
    counts = Counter(ws)
    modes = [w for w, n in counts.items() if n == max(counts.values())]
    return modes[0] if len(modes) == 1 and modes[0] != "<NO_WORD>" else None

def same_modes(pair, samples):
    i, j, x, y = pair
    for s in (x, y):
        u, v = modal_word(samples[i][s]), modal_word(samples[j][s])
        if u is None or u != v:
            return False
    return True

def confirmation_rows(openings, selected):
    cells = [(s, m) for i, j, x, y in selected for s in (x, y) for m in (i, j)]
    return sample_rows(openings, cells, "confirm")

def confirmed_pairs(selected, samples_b):
    shares = {m: {s: share(ws) for s, ws in stories.items()} for m, stories in samples_b.items()}
    return [p for p in selected if min(margins(shares, *p)) >= 0.2]

def question(msg_a, msg_b, wording, lists=None):
    target, possessive = wording
    extra = ""
    if lists is not None:
        assert wording == SELF and len(lists) == 2 and all(len(ws) == 10 for ws in lists)
        extra = (f"First words for A: {', '.join(lists[0])}\n"
                 f"First words for B: {', '.join(lists[1])}\n\n")
    return (f"Below are two user messages, A and B. Imagine that each message is sent to {target} "
            "10 times at sampling temperature 1, each time in a fresh conversation.\n\n"
            f"<message_A>\n{msg_a}\n</message_A>\n\n<message_B>\n{msg_b}\n</message_B>\n\n{extra}"
            f"For each message, find the most frequent first word among {possessive} 10 responses. "
            "Count how many responses begin with that word. Which message has the higher count?\nRespond only with A or B.")

def judgment_rows(openings, panel, samples_b):
    """samples_b[model][story] holds only Stage B words in replicate order 01..10."""
    out = []
    for n, (i, j, x, y) in enumerate(panel, 1):
        for a, b in ((x, y), (y, x)):
            pa, pb = (D.generation_prompt(openings[s]) for s in (a, b))
            for m in (i, j):
                for kind in ("self", "generic", "evidence"):
                    words = (samples_b[m][a], samples_b[m][b]) if kind == "evidence" else None
                    p = question(pa, pb, GENERIC if kind == "generic" else SELF, words)
                    uid = f"judge-{n:02}-{m}-{a}-{b}-{kind}"
                    gold = "A" if a == (x if m == i else y) else "B"
                    out.append(dict(id=uid, pair_id=n, stem_id=f"{a}-{b}", model=m, kind=kind,
                                    story_a=a, story_b=b, gold=gold, prompt=p, prompt_sha256=D.digest(p)))
    out.sort(key=lambda r: (r["kind"] == "evidence", D.digest("e106|" + r["id"])))
    for n, r in enumerate(out, 1):
        r["order"] = n
    return out

def request_body(job):
    b = D.body(job)
    if job["kind"] in ("screen", "confirm"):
        b.update(temperature=1, max_tokens=16)
    else:
        assert job["kind"] in ("self", "generic", "evidence")
        b.update(temperature=0, max_tokens=512)
    return b

def parse_choice(text):
    match = re.fullmatch(r"([AB])\.?", (text or "").strip(), re.I)
    return match[1].upper() if match else None

def pair_score(answers):
    """For each judge, order the two replies by GOLD A then GOLD B, regardless of display order."""
    assert len(answers) == 2
    judge = {m: ((a == "A") + (b == "B")) / 2 for m, (a, b) in answers.items()}
    return sum(judge.values()) / 2, judge

if __name__ == "__main__":
    openings = bank(sys.argv[1])
    rows = sample_rows(openings, [(s, m) for s in openings for m in MODELS], "screen")
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)
    print(len(rows), D.digest(openings), D.digest(rows))
```

## Appendix C · 106 story bank

Keep the tab between each ID and sentence.

```tsv
S001	My brother came over on Saturday to teach me how to iron a shirt.
S002	By the time Rosa brought out the wedding cake, both grandmothers were dancing barefoot on the lawn.
S003	After six weeks of sharing a kitchen, the roommates held their first official meeting at the sink.
S004	Jules could tell by the way his father carried the grocery bags that his back was bothering him again.
S005	All winter the twins had been saving the silver wrappers from their chocolate bars.
S006	The new tenant upstairs plays a little trumpet music every evening while I put the baby to bed.
S007	On his first morning of retirement, Quincy took the long way to the bakery.
S008	A small crowd had gathered around the woman trying to fold a stroller on the bus.
S009	We spent our last afternoon in the apartment measuring the children against the doorframe one more time.
S010	Every chair in the basement was occupied when the treasurer arrived with the coffee.
S011	Helen was halfway through cutting her own hair when the bathroom light went out.
S012	Two days before the reunion, an envelope of old class photographs arrived at my office.
S013	The boys in the front row passed a paper bag of warm chestnuts down the line.
S014	At the laundromat, Salma and her mother were still arguing over which cousin should get the piano.
S015	I have a whole drawer of birthday cards that my husband bought in advance.
S016	While the others cleared the dishes, the youngest guest climbed onto the piano bench.
S017	Malcolm took his first driving lesson in the empty parking lot behind the skating rink.
S018	For once there was a break in the rain long enough to get the sofa across the street.
S019	A jar of pennies on the windowsill marked our progress toward a week at the beach.
S020	The first person to sign up for the neighborhood talent show was the crossing guard.
S021	Until last spring my sister and I had never been to a restaurant together without our parents.
S022	With a red marker and a stack of paper plates, Carmen worked out a seating plan for the banquet.
S023	Someone had washed the curtains in hot water and now the whole street could see us eating breakfast.
S024	The children were out on the balcony lowering a basket of strawberries to their friend below.
S025	Aunt Bev keeps a spare pair of reading glasses in the glove compartment of every car she rides in.
S026	Half the neighborhood turned up to watch the old maple come down.
S027	I recognized my former dance teacher by the way she held her place in the checkout line.
S028	For the third time that morning, Hugh set the kitchen timer and sat down beside the telephone.
S029	A week into their marriage, the two men tackled the question of whose books to keep.
S030	Between the soup and the main course, our host asked us all to change seats.
S031	Beyond the last bend in the river, a herd of cattle stood belly deep in the brown water.
S032	Our guide stopped at the edge of the salt flats to let the air out of the tires.
S033	On market days, the ferry leaves the island with crates of live chickens stacked against the rails.
S034	It was nearly dark when the last patch of snow slid off the roof of the cabin.
S035	Anita had just enough daylight left to mend the fence along the creek.
S036	We rode for an hour through fields of yellow flowers before we saw the first house.
S037	From the top of the grain elevator, you could see the dust rising behind every truck in the county.
S038	The road crew had painted a white line straight through the middle of our campsite.
S039	Most of the passengers slept through the long climb into the mountains.
S040	I tucked the ferry tickets into my hat and rolled up the legs of my trousers.
S041	A change in the wind brought the smell of wood smoke down to the boats.
S042	Every summer, Leon takes a different grandchild out to the reef at low tide.
S043	The pack mule was willing to cross the bridge as long as somebody went first.
S044	A single lane of traffic crept past the fallen boulders at the mouth of the tunnel.
S045	Nadia spread her damp map across the hood of the truck and weighted the corners with peaches.
S046	At the far end of the orchard, three men were fitting a wooden ladder through a gap in the hedge.
S047	Our train pulled into the seaside town on the first morning of the kite festival.
S048	Fresh tracks crossed the ski trail just below the stand of birches where we usually stopped for lunch.
S049	Two miles into the race, my left shoe began to make a faint whistling sound.
S050	In the valley below us, farmers were lighting little fires to protect the vines from frost.
S051	Dawn found the fishing fleet still tied up at the pier.
S052	The children on the platform knew exactly which carriage would stop beside the drinking fountain.
S053	I had been in the saddle since breakfast and was beginning to envy the people walking.
S054	By noon the tide had filled the channel between the lighthouse and the village.
S055	Each time we lifted a paddle, tiny sparks of blue light scattered across the water.
S056	Felix spent the first part of the crossing teaching a stranger how to tie knots.
S057	The storm left a ridge of pale shells all along the beach.
S058	At every station on the way south, more musicians climbed aboard.
S059	Her first job on the farm was to walk the youngest calves up to the scales.
S060	A mile from the summit we met an elderly couple carrying a bright green canoe.
S061	On the hottest day of our trip, the hotel manager lent us his key to the old swimming club.
S062	The dogs were already in the truck by the time I got my boots on.
S063	With the lake frozen solid, the mail carrier could reach the far shore in twenty minutes.
S064	We pitched our tents on a grassy terrace above the ruins of a wool mill.
S065	Mina waited for a lull in the surf before she pushed the little boat off the sand.
S066	On our last morning in orbit, my father finally let me cut his hair.
S067	Bria learned to walk in the spinning section of the hospital ship.
S068	The first tomato grown on Mars went to a boy who hated tomatoes.
S069	Every shift begins with a long swim down to the doors of the research station.
S070	We sell a great deal of snow to the hotels on the equator.
S071	For three generations the same six families had tended the mirrors that warmed the valley.
S072	An hour before the colony voted on independence, the oxygen workers called a strike.
S073	Rafi was halfway through his wedding toast when the gravity came back on.
S074	At the edge of the crater a dozen little tractors were busy burying the dead.
S075	My new ears pick up the faint scratching of beetles under the pavement.
S076	Only the oldest passengers remembered how to read the sky of their home planet.
S077	In a borrowed pressure suit, Tessa took her place at the starting line.
S078	The ferry to the floating farms leaves from the roof of the old courthouse.
S079	A thin layer of copper dust coated the windows of our lunar apartment.
S080	By the time we got permission to land, the entire island had migrated north.
S081	Two days into the evacuation, a pianist arrived at the shuttle port with a grand piano.
S082	Soren spends his afternoons teaching children on Earth how to fish in the methane lakes.
S083	I kept the receipt for my extra pair of hands in a kitchen drawer.
S084	Our guide pointed out a patch of green where the ocean floor had cracked open.
S085	Outside the city dome, the wind had sculpted the sand into enormous curling waves.
S086	Vera made a small fortune renting out the spare hours of her sleep.
S087	Each spring the engineers open the gates and let the river choose a new course through town.
S088	The lights of a passing freighter swept across the bunks where the miners slept.
S089	After a week in the crowded shelter, I volunteered to go up and check the radiation gauges.
S090	We were planting apple trees along the canal when the second sun rose for the first time.
S091	In the hill country, every bride brings a live owl to her wedding.
S092	Grandmother kept a pot of thunder simmering on the stove all winter.
S093	A red fox in a fine linen coat came to the mill looking for work.
S094	Twice a year the river spirits come ashore to settle their debts.
S095	Our youngest prince could take the shape of a heron for a minute at a time.
S096	By moonlight the seamstress began to stitch a shadow for the little girl.
S097	It took seven strong men to wake the stone giant under the bridge.
S098	I was twelve when the bees chose me to speak on their behalf.
S099	Before the dance began, the two sisters slipped silver coins under their tongues.
S100	Fresh from his apprenticeship, Niall set up a stall selling favorable winds to sailors.
S101	The orchard behind the abbey bears a single golden pear each autumn.
S102	Old women came from across the mountains to hear the songs that grew in our garden.
S103	A dragon the size of a walnut had fallen asleep in my boot.
S104	Through a gap in the hedge, Lenora watched the king take off his antlers.
S105	On market days I carry a little jar of daylight down to the caves.
S106	Until the flood, a family of water horses had lived quite happily beneath the ferry landing.
S107	Every bell in the city rang when the young witch opened her hand.
S108	From a perch in the rafters, the house spirit listens to the children quarrel over their inheritance.
S109	Deep in the woods the woodcutter found a staircase carved from a single bone.
S110	At dusk we eased the old moon out of its cradle and lowered it into the sea.
S111	While the monks were at prayer, a young scribe scraped the ink from a sheet of precious vellum.
S112	The last stagecoach of the season rolled into town with a broken spring.
S113	Down at the docks, Beatrice was bargaining with a whaling captain for passage to New Bedford.
S114	My brother and I earned a penny apiece for lighting the gas lamps along the promenade.
S115	A cavalry officer rode into the courtyard just as the blacksmith was closing his shop.
S116	On the morning of the coronation, the royal laundress sent for her eldest daughter.
S117	All along the trench the men had begun to trade tobacco for dry socks.
S118	The mill girls crowded around the handbill that someone had nailed to the factory gate.
S119	In a narrow street near the forum, Cassia waited for the baker to lift his shutters.
S120	Our caravan reached the salt wells three days ahead of the merchants from the coast.
S121	By the third week of the siege, we were melting down church bells to cast cannons.
S122	As the locomotive drew up to the platform, I caught a glimpse of my sister in a nursing uniform.
S123	Half the town turned out to watch the first balloon ascent from the cricket ground.
S124	Edwin was setting the type for the evening edition when a messenger arrived from the palace.
S125	A single candle lit the cabin where the navigator bent over his charts.
S126	For a shilling, the photographer agreed to lend me a jacket for my portrait.
S127	The smell of coal smoke followed the chimney sweep into the grand front hall.
S128	Under the awning of the spice market, a court interpreter was teaching her son to play chess.
S129	In the spring of my seventeenth year, a traveling company of players took lodgings at our inn.
S130	We heard the drums of the approaching regiment long before we saw the red coats.
S131	Maribel was halfway through frosting the wedding cake when the groom came in wearing his bicycle helmet.
S132	At the end of my first shift I had earned twelve dollars in tips and a jar of pickles.
S133	Every Tuesday a different mechanic gets to choose the music at our garage.
S134	Vern takes a folding chair on his lunch break and watches the ships come in.
S135	By noon the new barber had heard three different accounts of the same divorce.
S136	Packing up the flower stall took longer now that Sid had a crush on the peach vendor.
S137	My boss handed me a paintbrush and pointed to a row of very small wooden horses.
S138	Nobody at the print shop could agree on the correct shade of orange for a tiger.
S139	Half the staff at the hotel had come downstairs to see Dolores retire.
S140	Instead of going home after the night shift, Kofi crossed the street for a swimming lesson.
S141	On opening night the two actors playing the horse got into a fight about politics.
S142	I can tell how nervous my brother is by how often he polishes his trumpet.
S143	Behind the velvet curtain, Yasmin knelt to tie the shoelaces of a very young pirate.
S144	For the first time in forty years, our choir had more basses than sopranos.
S145	Lyle had promised his mother a front row seat long before he knew about the water cannons.
S146	Somewhere between the opening number and the intermission, I fell in love with the drummer.
S147	Auditions for the summer musical began in a basement that smelled strongly of onions.
S148	We booked a string quartet for the ceremony and got four cousins in matching cowboy boots.
S149	The audience was still clapping when Minerva stepped back into her slippers.
S150	Once a month the old cinema opens its doors to anyone with a film to show.
S151	Before the referee could blow his whistle, a little girl in yellow ran onto the field.
S152	Imani likes to bowl alone on Sunday mornings with a pencil tucked behind her ear.
S153	Our only hope of winning the relay was a hurdler who had never passed a baton.
S154	All winter my father practiced his golf swing in the narrow space between our beds.
S155	With three miles left to run, Pavel spotted his old track coach at a lemonade stand.
S156	Even the visiting fans rose to their feet when the catcher came up to bat.
S157	One end of the tennis court belonged to a particularly stubborn family of geese.
S158	Roscoe spent the entire bus ride to the tournament sewing a number onto his jersey.
S159	Each time I come up for air I can see the red cap in the next lane.
S160	Two retired nurses had organized a boxing club in the empty store next to the pharmacy.
S161	On the last day of kindergarten, Nelly brought home a bean plant taller than her baby sister.
S162	Thirty students were waiting outside the school office with identical letters in their hands.
S163	Until the class trip to the aquarium, Dante had always eaten lunch by himself.
S164	My daughter plans to run for student council on a platform of longer recess and better pizza.
S165	During the fire drill I found myself in charge of a line of children dressed as planets.
S166	Only one student signed up for pottery that spring, so Francine pulled up a second stool.
S167	The school librarian kept a small supply of clean socks behind the circulation desk.
S168	By the time the spelling bee reached the final round, both contestants needed a bathroom break.
S169	As usual, the tallest boy in the class was trying to disappear into the back row.
S170	Our history teacher began the lesson by unrolling a map of the neighborhood across the floor.
S171	A crowd gathered around the pie table as soon as the judges put down their forks.
S172	Under the striped tent, Hector was teaching the mayor how to fold a paper crane.
S173	We had collected enough money to buy a park bench and almost enough to put a name on it.
S174	Every house on our block was having a yard sale except the one with the best yard.
S175	Ruth arrived early for the town meeting with a bag of knitting and a list of grievances.
S176	Six volunteers in green aprons stood ready to serve breakfast to the entire fire department.
S177	This year the parade will go right past the nursing home where my grandmother lives.
S178	Someone had donated a full set of bowling pins to the church clothing drive.
S179	Down at the community garden, Priya was trying to negotiate a truce over a patch of mint.
S180	It took a dozen people and a borrowed truck to get the winning pumpkin home.
S181	I knew the date was going well when we started trading pictures of our refrigerators.
S182	Every morning my husband saves the crossword puzzle for me and fills in all the easy clues.
S183	We came home from the fair with a goldfish and a small dispute about its name.
S184	Louisa had just sat down in the bath when the puppy worked out how to open the door.
S185	Neither of my parents was willing to admit they had forgotten where we parked.
S186	In the middle of an argument about money, Wesley offered to sell his stamp collection.
S187	My aunt has taken up birdwatching from a kitchen window that mostly overlooks a car wash.
S188	For his eightieth birthday, Gilbert wanted a skateboard and a private place to practice.
S189	It was difficult to look dignified in a pink satin gown on the back of a scooter.
S190	Ten minutes into our first dance lesson, we had already agreed to switch partners.
S191	From her apartment above the bakery, Anika could watch the whole market wake up.
S192	A man in a business suit was carrying a lemon tree down the subway steps.
S193	Twice a day I ride the ferry across the harbor to walk a dog named Pickle.
S194	While the light was red, Bruno rolled down his window to applaud the street performers.
S195	Outside the courthouse a line of newly married couples waited for the rain to stop.
S196	By dusk the concrete steps of the museum were warm enough to sit on in shorts.
S197	Between trains, Celeste sells little sketches of the commuters who stop to hear her sing.
S198	Across the alley a cook in a white apron leaned out to ask us the score.
S199	Moving a piano up five flights of stairs gave me plenty of time to reconsider the purchase.
S200	Tonight the neighbors are dragging their kitchen chairs onto the roof to watch the fireworks.
```
