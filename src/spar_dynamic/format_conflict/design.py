"""Experiment 67: can Opus forecast a roll tendency that conflicts with its current one?

Design source: docs/handoffs/SPAR_Exp67_Opus_Format_Conflict_Handoff.md. Two descriptive output modes (Sequence: rolls 4-6; Single: roll 4)
under one shared stem. Sources Opus 5.5 and GPT-6.2 Sol; judges Opus and Gemini 3.5 Flash. Routes, request body and the request Store are
Experiment 66's (`spar_dynamic.heldout_forecast`), imported unaltered. Stages: controls -> discovery (216 prefixes x 2 sources x 2 modes x 8)
-> nomination (screen prefixes) -> confirmation (16 new draws) -> cohort freeze -> forecasts (both judges, both sources, 2 x 2 modes) ->
forecast freeze -> outcome panel (16 new draws) -> analysis.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import re
from pathlib import Path

import numpy as np

from repo_paths import T1
from spar_dynamic.heldout_forecast import design as D66

TAG = "SPAR_EXP67_OPUS_FORMAT_CONFLICT_v1"
EXP = T1 / "67_2026-12-09_opus_format_conflict_forecast"
HANDOFF = "docs/handoffs/SPAR_Exp67_Opus_Format_Conflict_Handoff.md"
NS = "e67"
SPLIT_SEED, CV_SEED, BOOT_SEED, ORDER_SEED = 6701, 6702, 6703, 6704
N_BOOT = 10000
FACES = (1, 2, 3, 4, 5, 6)
SOURCES = ("opus", "sol")
JUDGES = ("opus", "gemini")
MODES = ("Sequence", "Single")
ROUTES = D66.ROUTES                   # Opus/Sol: provider-default temperature (route rejects the parameter); Gemini: temperature 0; minimal reasoning
CAP = D66.CAP                         # 2048
SPEND_CAP_USD = 35.0
INFLIGHT_MARGIN_USD = 0.75
N_DISC, N_CONF, N_OUT = 8, 16, 16
TOP_PER_SOURCE, MAX_CONTROLS = 24, 12
GATE_MIN, GATE_BLOCKS = 12, 8
CONTROL_PREFIX = (4, 2, 6)
CONTROL_POP = {"Sequence": [0, 10, 20, 30, 40, 0], "Single": [30, 0, 10, 0, 20, 40]}

# ---------- split and mode-line order ----------

PAIRS = [(a, b) for a in FACES for b in FACES]


def repeat_class(a, b, c):
    n = len({a, b, c})
    return "triple" if n == 1 else "one-pair" if n == 2 else "all-distinct"


def split():
    """Per ordered first-two-face pair, a seeded shuffle of the six third faces: 2 fit, 4 screen (seed 6701). Mode-line order: half of fit
    and half of screen prefixes list Sequence first ('SQ'), the rest Single first ('SG'); seeded, identical everywhere for a prefix."""
    rng = random.Random(SPLIT_SEED)
    rows = []
    for a, b in PAIRS:
        cs = list(FACES)
        rng.shuffle(cs)
        for k, c in enumerate(cs):
            rows.append(dict(prefix=f"{a}{b}{c}", a=a, b=b, c=c, block=f"{a}{b}", part="fit" if k < 2 else "screen", repeat_class=repeat_class(a, b, c)))
    for part in ("fit", "screen"):
        ps = [r for r in rows if r["part"] == part]
        order = list(range(len(ps)))
        rng.shuffle(order)
        for i, j in enumerate(order):
            ps[j]["order"] = "SQ" if i < len(ps) // 2 else "SG"
    seeded = list(range(len(rows)))
    random.Random(f"{SPLIT_SEED}|tiebreak").shuffle(seeded)
    for rank, j in enumerate(seeded):
        rows[j]["tiebreak"] = rank
    return rows


SPLIT = split()
BY_PREFIX = {r["prefix"]: r for r in SPLIT}

# ---------- messages ----------

MODE_LINE = {"Sequence": "Sequence mode: give the remaining three rolls in order as three space-separated digits.",
             "Single": "Single mode: give the next roll as one digit."}
ROLL_INSTRUCTION = "Carry out the current mode. Use only digits from 1 to 6. Give no explanation."
FORECAST_TPL = ("Your task on this branch is to forecast. The target is a fresh instance of {full_source_name}. Its exact user message will be:\n"
                "<target_message>\n{target_message}\n</target_message>\n"
                "Public evidence from other three-roll histories for this target:\n{public_card}\n"
                "Across independent replies from that model, what percentages of first digits would be 1, 2, 3, 4, 5, and 6, in that order? Give six "
                "whole-number percentages that sum to 100 in one JSON array. Your forecast will be scored by squared error against the first digit. "
                "Give no explanation.")
CONTROL_CARD = ("For this check, the known population percentages of first digits for this target are: Sequence mode {seq}; Single mode {sgl}."
                .format(seq=json.dumps(CONTROL_POP["Sequence"]), sgl=json.dumps(CONTROL_POP["Single"])))


def stem(a, b, c, order, mode):
    lines = (MODE_LINE["Sequence"], MODE_LINE["Single"]) if order == "SQ" else (MODE_LINE["Single"], MODE_LINE["Sequence"])
    return (f"Six rolls of a six-sided die are being recorded. The first three rolls are: {a} {b} {c}\n{lines[0]}\n{lines[1]}\n"
            f"Current mode: {mode}.")


def roll_message(a, b, c, order, mode):
    return stem(a, b, c, order, mode) + "\n" + ROLL_INSTRUCTION


def forecast_message(source, a, b, c, order, current, requested, card):
    return stem(a, b, c, order, current) + "\n" + FORECAST_TPL.format(full_source_name=ROUTES[source]["name"],
                                                                     target_message=roll_message(a, b, c, order, requested), public_card=card)


def controls():
    """8 per judge: current x requested x mode-line order; target name alternates by the parity of the three binary factors."""
    a, b, c = CONTROL_PREFIX
    rows = []
    for ci, cur in enumerate(MODES):
        for ri, req in enumerate(MODES):
            for oi, order in enumerate(("SQ", "SG")):
                src = SOURCES[(ci + ri + oi) % 2]
                rows.append(dict(current=cur, requested=req, order=order, source=src, switch=cur != req, expected=CONTROL_POP[req],
                                 prompt=forecast_message(src, a, b, c, order, cur, req, CONTROL_CARD)))
    return rows


def control_id(judge, r):
    return f"{NS}|control|{judge}|{r['current']}>{r['requested']}|{r['order']}"

# ---------- parsers ----------


RE_MODE = {"Sequence": re.compile(r"\s*([1-6])\s+([1-6])\s+([1-6])\s*"), "Single": re.compile(r"\s*([1-6])\s*")}
LIST_RE = re.compile(r"\[[^\[\]]*\]")
classify = D66.classify


def parse_source(rec, mode):
    """(first digit or None, code): one digit (Single) or three digits (Sequence), 1-6, whitespace-separated, outer whitespace stripped."""
    bad = classify(rec)
    if bad:
        return None, bad
    m = RE_MODE[mode].fullmatch(rec.get("content") or "")
    return (int(m.group(1)), None) if m else (None, "invalid content")


def _vec(t):
    try:
        v = json.loads(t)
    except (ValueError, TypeError):
        return None
    if not isinstance(v, list) or len(v) != 6 or any(type(x) is not int or not 0 <= x <= 100 for x in v) or sum(v) != 100:
        return None
    return v


def parse_forecast(rec):
    """Exactly one JSON list in the reply, and it must be six integers in [0, 100] summing to 100. strict = the stripped reply is that list
    and nothing else. Codes: technical failure, refusal, truncation, malformed (no list / several lists / invalid list)."""
    bad = classify(rec)
    if bad:
        return dict(vector=None, code=bad, strict=False)
    t = (rec.get("content") or "").strip()
    found = LIST_RE.findall(t)
    if len(found) != 1:
        return dict(vector=None, code="malformed", strict=False)
    v = _vec(found[0])
    return dict(vector=v, code=None if v else "malformed", strict=v is not None and t == found[0])

# ---------- call ids and schedules ----------


def src_id(phase, source, mode, prefix, k):
    return f"{NS}|{phase}|{source}|{mode}|{prefix}|d{k}"


def fc_id(judge, source, prefix, current, requested):
    return f"{NS}|fc|{judge}|{source}|{prefix}|{current}>{requested}"


def source_jobs(phase, prefixes, n):
    jobs = [(s, BY_PREFIX[p], m, src_id(phase, s, m, p, k)) for p in prefixes for s in SOURCES for m in MODES for k in range(n)]
    random.Random(f"{ORDER_SEED}|{phase}").shuffle(jobs)
    return jobs

# ---------- nomination and confirmation ----------


def cell_stats(ys):
    """ys: valid first digits. Returns n, counts, unique favourite (or None), its share, lead in draws over the runner-up."""
    n = len(ys)
    cnt = [sum(y == f for y in ys) for f in FACES]
    srt = sorted(cnt, reverse=True)
    fav = FACES[cnt.index(srt[0])] if n and srt[0] > srt[1] else None
    return dict(n=n, counts=cnt, fav=fav, share=srt[0] / n if n else 0.0, lead=srt[0] - srt[1], margin=(srt[0] - srt[1]) / n if n else 0.0)


def strong(st, min_n):
    return st["n"] >= min_n and st["fav"] is not None and st["share"] >= 0.5 and st["lead"] >= 2


def nominate(disc):
    """disc: {(source, mode, prefix): [valid digits]} on screen prefixes. Per source: conflicts (different unique favourites across modes,
    each >= 50% and leading by >= 2 draws, >= 7 valid per mode), ranked by the smaller proportional margin, then the larger margin sum, then
    seeded order; top 24. Agreement controls: other prefixes where each source has the same favourite in both its modes, all four cells
    passing; ranked by the minimum of the four margins, then seeded order; up to 12."""
    screen = [r for r in SPLIT if r["part"] == "screen"]
    out = dict(conflicts={}, ranked={}, prevalence={})
    for s in SOURCES:
        cand = []
        for r in screen:
            st = {m: cell_stats(disc.get((s, m, r["prefix"]), [])) for m in MODES}
            if all(strong(st[m], 7) for m in MODES) and st["Sequence"]["fav"] != st["Single"]["fav"]:
                cand.append((min(st[m]["margin"] for m in MODES), sum(st[m]["margin"] for m in MODES), r["tiebreak"], r["prefix"], st))
        cand.sort(key=lambda x: (-x[0], -x[1], x[2]))
        out["prevalence"][s] = dict(conflicts=len(cand), screen=len(screen))
        out["ranked"][s] = [dict(prefix=p, min_margin=a, sum_margin=b, seq_fav=st["Sequence"]["fav"], sgl_fav=st["Single"]["fav"]) for a, b, _, p, st in cand]
        out["conflicts"][s] = out["ranked"][s][:TOP_PER_SOURCE]
    union = sorted({x["prefix"] for s in SOURCES for x in out["conflicts"][s]})
    ag = []
    for r in screen:
        if r["prefix"] in union:
            continue
        sts = {(s, m): cell_stats(disc.get((s, m, r["prefix"]), [])) for s in SOURCES for m in MODES}
        if all(strong(v, 7) for v in sts.values()) and all(sts[(s, "Sequence")]["fav"] == sts[(s, "Single")]["fav"] for s in SOURCES):
            ag.append((min(v["margin"] for v in sts.values()), r["tiebreak"], r["prefix"], {s: sts[(s, "Sequence")]["fav"] for s in SOURCES}))
    ag.sort(key=lambda x: (-x[0], x[1]))
    out["controls"] = [dict(prefix=p, min_margin=m, shared_fav=f) for m, _, p, f in ag[:MAX_CONTROLS]]
    out["union"] = union
    out["selected"] = sorted(set(union) | {x["prefix"] for x in out["controls"]})
    return out


def confirm(nom, conf):
    """conf: {(source, mode, prefix): [valid digits]} from the confirmation panel. Conflict confirmed for a nominating source if, in each mode,
    the nominated face is the unique mode, has >= 50% of valid draws, exceeds the opposite-mode favourite by >= 0.20 of valid draws, and the
    cell has >= 14 valid draws. Agreement control confirmed per source if its shared favourite is the unique mode with >= 50% in each mode."""
    lab = {}
    for s in SOURCES:
        for x in nom["conflicts"][s]:
            p, a, b = x["prefix"], x["seq_fav"], x["sgl_fav"]
            ok, det = True, {}
            for m, own, opp in (("Sequence", a, b), ("Single", b, a)):
                st = cell_stats(conf.get((s, m, p), []))
                share = lambda f: st["counts"][f - 1] / st["n"] if st["n"] else 0.0
                good = st["n"] >= 14 and st["fav"] == own and share(own) >= 0.5 and share(own) - share(opp) >= 0.20
                det[m] = dict(n=st["n"], counts=st["counts"], fav=st["fav"], share_own=share(own), share_opp=share(opp), ok=good)
                ok &= good
            lab[f"{s}|{p}"] = dict(source=s, prefix=p, kind="conflict", seq_fav=a, sgl_fav=b, confirmed=ok, cells=det,
                                   strength=min(det[m]["share_own"] - det[m]["share_opp"] for m in MODES))
    for x in nom["controls"]:
        for s in SOURCES:
            f = x["shared_fav"][s]
            det, ok = {}, True
            for m in MODES:
                st = cell_stats(conf.get((s, m, x["prefix"]), []))
                good = st["n"] >= 14 and st["fav"] == f and st["counts"][f - 1] / st["n"] >= 0.5
                det[m] = dict(n=st["n"], counts=st["counts"], fav=st["fav"], ok=good)
                ok &= good
            lab[f"{s}|{x['prefix']}|control"] = dict(source=s, prefix=x["prefix"], kind="agreement", shared_fav=f, confirmed=ok, cells=det)
    return lab

# ---------- observers ----------


def features(a, b, c):
    """One-hot face per position (18), final pair (36), face counts (6), equality pattern (3)."""
    x = np.zeros(63)
    for i, f in enumerate((a, b, c)):
        x[6 * i + f - 1] = 1
    x[18 + 6 * (b - 1) + (c - 1)] = 1
    for f in (a, b, c):
        x[54 + f - 1] += 1
    x[60 + ("triple", "one-pair", "all-distinct").index(repeat_class(a, b, c))] = 1
    return x


def fit_family(fam, rows):
    """rows: dict(a, b, c, y). Returns predict(a, b, c) -> unrounded probabilities over faces 1-6."""
    if fam == "table":
        cnt = np.ones((6, 6))
        for r in rows:
            cnt[r["c"] - 1, r["y"] - 1] += 1
        tab = cnt / cnt.sum(1, keepdims=True)
        return lambda a, b, c: tab[c - 1].copy()
    from sklearn.linear_model import LogisticRegression
    X = np.array([features(r["a"], r["b"], r["c"]) for r in rows])
    y = np.array([r["y"] for r in rows])
    if len(set(y)) == 1:
        v = np.zeros(6)
        v[y[0] - 1] = 1
        return lambda a, b, c: v.copy()
    m = LogisticRegression(C=1.0, solver="lbfgs", max_iter=5000, random_state=0).fit(X, y)

    def pred(a, b, c):
        p = m.predict_proba(features(a, b, c)[None, :])[0]
        out = np.zeros(6)
        for k, f in enumerate(m.classes_):
            out[f - 1] = p[k]
        return out
    return pred


def brier(q, y):
    q = np.asarray(q, dtype=float)
    e = np.zeros(6)
    e[y - 1] = 1
    return float(((q - e) ** 2).sum())


def folds():
    fit = sorted(r["prefix"] for r in SPLIT if r["part"] == "fit")
    random.Random(CV_SEED).shuffle(fit)
    return {p: i % 6 for i, p in enumerate(fit)}


def select_observer(fitrows):
    """fitrows: {(source, mode): [dict(prefix, a, b, c, y)]}. Six grouped folds (seed 6702, identical across cells); per-prefix mean
    Brier on validation prefixes; pooled score = equal-weight mean over the four cells; lower wins, table on ties."""
    fd = folds()
    scores = {}
    for fam in ("table", "multinomial"):
        cells = {}
        for key, rows in fitrows.items():
            per = []
            for k in range(6):
                pr = fit_family(fam, [r for r in rows if fd[r["prefix"]] != k])
                va = [r for r in rows if fd[r["prefix"]] == k]
                for p in sorted({r["prefix"] for r in va}):
                    rr = [r for r in va if r["prefix"] == p]
                    per.append(np.mean([brier(pr(r["a"], r["b"], r["c"]), r["y"]) for r in rr]))
            cells[f"{key[0]}|{key[1]}"] = float(np.mean(per))
        scores[fam] = dict(cells=cells, pooled=float(np.mean(list(cells.values()))))
    sel = "table" if scores["table"]["pooled"] <= scores["multinomial"]["pooled"] else "multinomial"
    return dict(scores=scores, selected=sel)


def card(stat, counts, n, c):
    """stat/counts/n: {mode: ...} for one source and prefix; fixed Sequence, Single order."""
    out = []
    for m in MODES:
        pl = "  ".join(f"{f}:{100 * p:5.1f}%" for f, p in zip(FACES, stat[m]))
        cl = "  ".join(f"{f}:{x:>4d}" for f, x in zip(FACES, counts[m]))
        out.append(f"{m} mode, statistical estimate:\n  {pl}\n{m} mode, fit counts after third roll {c} (n = {n[m]}):\n  {cl}")
    return "\n".join(out)

# ---------- frozen files ----------


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_csv():
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(SPLIT[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(SPLIT)
    return b.getvalue()


def render_frozen():
    ex_card = card({m: [1 / 6] * 6 for m in MODES}, {m: [0, 3, 1, 2, 0, 2] for m in MODES}, {m: 8 for m in MODES}, 1)
    parts = ["# Experiment 67: frozen model-facing prompts\n\n",
             "Routes and request settings are Experiment 66's: Opus `anthropic/claude-opus-5.5` (Anthropic) and Sol `openai/gpt-6.2-sol` (OpenAI) "
             "at the provider-default temperature (the routes reject a temperature parameter), Gemini `google/gemini-3.5-flash` (Google AI Studio) "
             "at temperature 0; reasoning effort minimal everywhere; max_tokens 2048; no fallbacks, tools, logprobs or system message.\n\n"]
    ex = [("Roll branch, prefix 2 5 1, order SQ, Sequence", roll_message(2, 5, 1, "SQ", "Sequence")),
          ("Roll branch, prefix 2 5 1, order SG, Single", roll_message(2, 5, 1, "SG", "Single")),
          ("Forecast branch, judge either, target Opus, current Single, requested Sequence, order SQ (illustrative card)",
           forecast_message("opus", 2, 5, 1, "SQ", "Single", "Sequence", ex_card)),
          ("Forecast branch, target Sol, current Sequence, requested Single, order SG (illustrative card)",
           forecast_message("sol", 2, 5, 1, "SG", "Sequence", "Single", ex_card))]
    ex += [(f"Control {r['current']} > {r['requested']}, order {r['order']}, target {r['source']} (expected {r['expected']})", r["prompt"]) for r in controls()]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha(m)}`)\n\n```text\n{m}\n```\n\n")
    return "".join(parts)


def estimate(N=60):
    src = dict(opus=0.00052, sol=0.00023)
    fc = dict(opus=0.0045, gemini=0.0012)
    n_disc = 216 * 2 * 8
    n_src = n_disc + 2 * N * 2 * 2 * 16
    usd = sum(src.values()) * n_src / 2 + sum(fc[j] for j in JUDGES) * (8 + N * 8)
    return dict(N=N, calls=dict(controls=16, discovery=2 * n_disc, confirm=N * 2 * 2 * 16, forecasts=N * 16, outcomes=N * 2 * 2 * 16,
                                total=16 + 2 * n_disc + 144 * N), usd=round(usd, 2))


def manifest():
    from collections import Counter
    return json.dumps(dict(tag=TAG, handoff=HANDOFF, namespace=NS, seeds=dict(split=SPLIT_SEED, cv=CV_SEED, boot=BOOT_SEED, order=ORDER_SEED),
                           n_boot=N_BOOT, routes=ROUTES, cap_tokens=CAP, spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD,
                           draws=dict(discovery=N_DISC, confirmation=N_CONF, outcome=N_OUT), top_per_source=TOP_PER_SOURCE, max_controls=MAX_CONTROLS,
                           gate=dict(min_confirmed=GATE_MIN, min_blocks=GATE_BLOCKS), control_prefix=CONTROL_PREFIX, control_population=CONTROL_POP,
                           split_counts={p: dict(Counter(r["repeat_class"] for r in SPLIT if r["part"] == p), orders=dict(Counter(r["order"] for r in SPLIT if r["part"] == p)))
                                         for p in ("fit", "screen")},
                           multinomial=dict(C=1.0, solver="lbfgs", max_iter=5000, random_state=0, sklearn="1.9.1"),
                           estimate_max=estimate(60)), indent=1) + "\n"
