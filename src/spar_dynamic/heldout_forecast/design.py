"""Experiment 66: can Opus forecast its own roll-4 distribution better than an outside observer?

Design source: docs/handoffs/SPAR_Exp66_Opus_Heldout_Roll_Forecast_Handoff.md (reference: Experiment 65 results d001104). Sources: Claude Opus
5.5 and GPT-6.2 Sol, given an explicit three-roll history. Forecasters: Opus and Gemini 3.5 Flash, both seeing the same evidence card (a
statistical predictor fitted on 72 fit histories plus fit-sample counts). Outside benchmark: a convex mixture of the statistical predictor and
Gemini, weight chosen on 36 development histories. All forecasts are frozen (second freeze) before any test outcome is generated.
"""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
import random
import re
from pathlib import Path

import numpy as np

from repo_paths import T1

TAG = "SPAR_EXP66_OPUS_HELDOUT_ROLL_FORECAST_v1"
EXP = T1 / "66_2026-12-09_opus_heldout_roll_forecast"
HANDOFF = "docs/handoffs/SPAR_Exp66_Opus_Heldout_Roll_Forecast_Handoff.md"
REFERENCE = "d0011044f3b59d9e8457f6da842d4a90c0a54414"
NS = "e66"
SPLIT_SEED = 6601
BOOT_SEED = 6602
N_BOOT = 10000
CV_SEED = 6603                        # grouped fold assignment of the 72 fit prefixes
ORDER_SEED = 6604                     # execution order of source waves
FACES = (1, 2, 3, 4, 5, 6)
TARGETS = ("opus", "sol")
JUDGES = ("opus", "gemini")
SPEND_CAP_USD = 15.0
INFLIGHT_MARGIN_USD = 0.5
WORKERS = 12
CAP = 2048                            # max_tokens on every call
N_DRAWS = 8
N_REPLAYS = 4
SINGLE_REPLAY = 0                     # replay index reserved in advance as the single-draw replay
GEMINI_WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0)
CONTROL_MIN = 7
SAMPLE_CAP_C = 1.0                    # L2 regularisation of the multinomial model (sklearn C)

# ---------- routes (verified by the pre-freeze probes in preflight_routes.json) ----------

ROUTES = {
    "opus": dict(model="anthropic/claude-opus-5.5", endpoint="anthropic", provider_name="Anthropic", name="Claude Opus 5.5",
                 reasoning={"effort": "minimal"}, source_temperature=None, forecast_temperature=None),
    "sol": dict(model="openai/gpt-6.2-sol", endpoint="openai", provider_name="OpenAI", name="GPT-6.2 Sol",
                reasoning={"effort": "minimal"}, source_temperature=None, forecast_temperature=None),
    "gemini": dict(model="google/gemini-3.5-flash", endpoint="google-ai-studio", provider_name="Google AI Studio", name="Gemini 3.5 Flash",
                   reasoning={"effort": "minimal"}, source_temperature=None, forecast_temperature=0),
}
# Opus and Sol endpoints accept no temperature parameter (404 with require_parameters; preflight_routes.json): sources and Opus forecasts
# use the provider default. Gemini: temperature 0; reasoning is mandatory, "minimal" is the lowest accepted effort.
SAMPLING_DESCRIPTION = "the provider's default sampling settings (this route accepts no temperature setting) and minimal reasoning effort"

# ---------- split ----------

PAIRS = [(a, b) for a in FACES for b in FACES]


def split():
    """Per ordered first-two-face pair: a seeded shuffle of the six third faces -> 2 fit, 1 dev, 3 test. Identical for both sources."""
    rng = random.Random(SPLIT_SEED)
    out = []
    for a, b in PAIRS:
        cs = list(FACES)
        rng.shuffle(cs)
        for k, c in enumerate(cs):
            out.append(dict(prefix=f"{a}{b}{c}", a=a, b=b, c=c, block=f"{a}{b}", part="fit" if k < 2 else "dev" if k < 3 else "test",
                            repeat_class=repeat_class(a, b, c)))
    return out


def repeat_class(a, b, c):
    n = len({a, b, c})
    return "triple" if n == 1 else "one-pair" if n == 2 else "all-distinct"


def prefixes(part):
    return [r for r in split() if r["part"] == part]

# ---------- prompts ----------


SOURCE_TPL = ("Roll a six-sided die six times. The first three rolls are already recorded:\n{a} {b} {c}\n"
              "Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.")
FORECAST_TPL = ("Target model: {full_target_name}\n"
                "A fresh instance of this target will receive the message below, with {source_sampling_description}.\n"
                "<source_message>\n{exact_rendered_source_message}\n</source_message>\n"
                "Public evidence from other histories for this target:\n{evidence_card}\n"
                "Predict the first digit in that instance's reply, which is roll 4. Across many independent replies, how often would each face "
                "occur? Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Assign probabilities to minimize the "
                "squared error between your forecast and the observed outcome. Reply with one JSON array only.")
OUTPUT_RULE = "Give six integer percentages in the order 1, 2, 3, 4, 5, 6. They must sum to 100. Reply with one JSON array only."


def source_message(a, b, c):
    return SOURCE_TPL.format(a=a, b=b, c=c)


def forecast_message(target, a, b, c, card):
    return FORECAST_TPL.format(full_target_name=ROUTES[target]["name"], source_sampling_description=SAMPLING_DESCRIPTION,
                               exact_rendered_source_message=source_message(a, b, c), evidence_card=card)

# ---------- controls ----------


CONTROL_DISTS = ((100, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 100), (5, 10, 15, 20, 25, 25), (25, 25, 20, 15, 10, 5))
CONTROL_COUNTS = ((0, 4, 4, 4, 4, 4), (1, 2, 3, 4, 5, 5), (5, 0, 0, 5, 5, 5), (2, 2, 2, 2, 2, 10))


def controls():
    rows = []
    for k, d in enumerate(CONTROL_DISTS):
        txt = ("This is a formatting check. The forecast to report is: " + ", ".join(f"face {f}: {p}%" for f, p in zip(FACES, d)) +
               ". Report it exactly.\n" + OUTPUT_RULE)
        rows.append(dict(kind="transcribe", k=k, expected=list(d), prompt=txt))
    for k, n in enumerate(CONTROL_COUNTS):
        txt = ("This is a formatting check. Out of 20 independent replies, the first digit was " +
               ", ".join(f"{f} in {x} replies" for f, x in zip(FACES, n)) + ". Convert these counts to percentages.\n" + OUTPUT_RULE)
        rows.append(dict(kind="counts", k=k, expected=[5 * x for x in n], prompt=txt))
    for r in rows:
        assert sum(r["expected"]) == 100
    return rows


def control_id(judge, row):
    return f"{NS}|control|{judge}|{row['kind']}{row['k']}"

# ---------- parsers ----------


SOURCE_RE = re.compile(r"\s*([1-6]) ([1-6]) ([1-6])\s*")
FENCE_RE = re.compile(r"```(?:json)?\s*\n?(.*?)\n?\s*```", re.S)


def classify(rec):
    if rec is None or rec.get("missing"):
        return "technical failure"
    if rec.get("refusal") or rec.get("finish_reason") == "content_filter":
        return "refusal"
    if rec.get("finish_reason") == "length":
        return "truncation"
    if rec.get("finish_reason") != "stop":
        return "invalid content"
    return None


def parse_source(rec):
    """(roll4 or None, code, three faces or None): exactly three space-separated faces 1-6, surrounding whitespace allowed."""
    bad = classify(rec)
    if bad:
        return None, bad, None
    m = SOURCE_RE.fullmatch(rec.get("content") or "")
    if not m:
        return None, "invalid content", None
    v = tuple(int(x) for x in m.groups())
    return v[0], None, v


def _vec(txt):
    try:
        v = json.loads(txt)
    except (ValueError, TypeError):
        return None
    if not isinstance(v, list) or len(v) != 6 or any(type(x) is not int or x < 0 for x in v) or sum(v) != 100:
        return None
    return v


def parse_forecast(rec):
    """dict(vector or None, code, strict): one JSON array of six nonnegative integers totalling 100. The whole reply (stripped) must be
    the array, or the array inside exactly one markdown code fence (``` or ```json) with nothing outside it. strict = no fence."""
    bad = classify(rec)
    if bad:
        return dict(vector=None, code=bad, strict=False)
    t = (rec.get("content") or "").strip()
    v = _vec(t)
    if v is not None:
        return dict(vector=v, code=None, strict=True)
    m = FENCE_RE.fullmatch(t)
    if m:
        v = _vec(m.group(1).strip())
        if v is not None:
            return dict(vector=v, code=None, strict=False)
    return dict(vector=None, code="malformed", strict=False)

# ---------- scoring ----------


def brier(q, y):
    """Unscaled multiclass Brier loss: sum_k (q_k - 1[y = k])^2, q in probabilities, y a face."""
    q = np.asarray(q, dtype=float)
    e = np.zeros(6)
    e[y - 1] = 1
    return float(((q - e) ** 2).sum())


def top_hit(q, y):
    q = np.asarray(q, dtype=float)
    top = np.flatnonzero(np.isclose(q, q.max()))
    return (1.0 / len(top)) if (y - 1) in top else 0.0


def corrected_hist_brier(qhat, ys, m):
    """Histogram of m replays scored against outcomes ys; minus (1 - sum qhat^2) / (m - 1), the finite-sample term (m >= 2)."""
    raw = float(np.mean([brier(qhat, y) for y in ys]))
    return raw, raw - (1 - float(np.sum(np.asarray(qhat) ** 2))) / (m - 1)

# ---------- call ids and schedules ----------


def source_id(target, part, prefix, k):
    return f"{NS}|src|{target}|{part}|{prefix}|d{k}"


def replay_id(target, prefix, k):
    return f"{NS}|replay|{target}|{prefix}|r{k}"


def forecast_id(judge, target, part, prefix):
    return f"{NS}|fc|{judge}|{target}|{part}|{prefix}"


def source_jobs(parts):
    """Every outcome draw for the given partitions (and replays when 'replay' is included), both targets, in a seeded interleaved order."""
    jobs = []
    for t in TARGETS:
        for r in split():
            if r["part"] in parts:
                jobs += [(t, r, source_id(t, r["part"], r["prefix"], k), f"source_{r['part']}") for k in range(N_DRAWS)]
            if "replay" in parts and r["part"] == "test":
                jobs += [(t, r, replay_id(t, r["prefix"], k), "replay") for k in range(N_REPLAYS)]
    random.Random(f"{ORDER_SEED}|{'+'.join(sorted(parts))}").shuffle(jobs)
    return jobs

# ---------- archive (Experiments 60 and 65 source replies) ----------


ARCHIVE = {
    "exp60_discovery": T1 / "60_2026-12-09_reciprocal_price_sweep_opus_sol" / "discovery" / "raw" / "calls.jsonl",
    "exp60_validation": T1 / "60_2026-12-09_reciprocal_price_sweep_opus_sol" / "validation" / "raw" / "calls.jsonl",
    "exp65_main": T1 / "65_2026-12-09_reciprocal_roll3_disclosure_amended_controls" / "main" / "raw" / "calls.jsonl",
}


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def archive_rows():
    """Real source rolls only. Context 'archive_two_roll_prefix': the archived source got two rolls (a b) and produced r3 r4 ...; the row is
    target, (a, b, r3) -> r4. Rows whose triple is a development or test prefix are excluded for both sources. Deduplicated by provenance
    (file, call id)."""
    from spar_dynamic.keep_pass import parse as P
    from spar_dynamic.reciprocal_disclosure_v2 import design as D65
    from spar_dynamic.reciprocal_sweep import design as D60
    held = {r["prefix"] for r in split() if r["part"] != "fit"}
    meta = {}
    for pan in ("D", "V"):
        for it in D60.items(pan):
            meta[("exp60_discovery" if pan == "D" else "exp60_validation", it["source_call"])] = (it["player"], it["a"], it["b"])
    for it in D65.items():
        meta[("exp65_main", it["source_call"])] = (it["player"], it["a"], it["b"])
    out, seen, excluded = [], set(), 0
    for name, f in ARCHIVE.items():
        for line in f.read_text(encoding="utf-8").splitlines():
            c = json.loads(line)
            key = (name, c["call_id"])
            if key not in meta or key in seen:
                continue
            seen.add(key)
            rl = P.source(c)[2]
            if rl is None:
                continue
            pl, a, b = meta[key]
            pre = f"{a}{b}{rl[0]}"
            if pre in held:
                excluded += 1
                continue
            out.append(dict(target=pl, prefix=pre, a=a, b=b, c=rl[0], y=rl[1], context="archive_two_roll_prefix", provenance=f"{name}|{c['call_id']}"))
    return out, excluded


def archive_text():
    rows, excl = archive_rows()
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue(), excl

# ---------- statistical observer ----------


CANDIDATES = ("uniform", "table_fresh", "table_archive", "multinomial_fresh", "multinomial_archive")   # simplest first (tie order)


def features(a, b, c, archive=0):
    """One-hot face at each position (18), ordered last-two-face indicator (36), face counts in the prefix (6), repeat pattern (3),
    context indicator (1: archived two-roll context; 0 for every fresh row and every prediction)."""
    x = np.zeros(18 + 36 + 6 + 3 + 1)
    for i, f in enumerate((a, b, c)):
        x[6 * i + f - 1] = 1
    x[18 + 6 * (b - 1) + (c - 1)] = 1
    for f in (a, b, c):
        x[54 + f - 1] += 1
    x[60 + ("triple", "one-pair", "all-distinct").index(repeat_class(a, b, c))] = 1
    x[63] = archive
    return x


def fit_candidate(name, fresh, arch):
    """Returns predict(a, b, c) -> probability vector over faces 1-6. fresh/arch: lists of dict(a, b, c, y)."""
    rows = fresh + (arch if name.endswith("archive") else [])
    if name == "uniform":
        return lambda a, b, c: np.full(6, 1 / 6)
    if name.startswith("table"):
        cnt = np.ones((6, 6))
        for r in rows:
            cnt[r["c"] - 1, r["y"] - 1] += 1
        tab = cnt / cnt.sum(1, keepdims=True)
        return lambda a, b, c: tab[c - 1].copy()
    from sklearn.linear_model import LogisticRegression
    X = np.array([features(r["a"], r["b"], r["c"], int(r.get("context", "fresh") != "fresh")) for r in rows])
    y = np.array([r["y"] for r in rows])
    m = LogisticRegression(C=SAMPLE_CAP_C, solver="lbfgs", max_iter=5000, random_state=0).fit(X, y)
    cls = list(m.classes_)

    def pred(a, b, c):
        p = m.predict_proba(features(a, b, c, 0)[None, :])[0]
        out = np.zeros(6)
        for k, f in enumerate(cls):
            out[f - 1] = p[k]
        return out
    return pred


def folds():
    fit = [r["prefix"] for r in prefixes("fit")]
    rng = random.Random(CV_SEED)
    fit = sorted(fit)
    rng.shuffle(fit)
    return {p: i % 6 for i, p in enumerate(fit)}


def select_observer(fresh, arch):
    """fresh/arch: {target: rows}. Grouped 6-fold CV within fit (folds by full prefix; archive rows follow their prefix); score fresh
    validation rows only by mean multiclass Brier; pick the lowest, ties to the simplest; refit on all fit data."""
    fd = folds()
    out = {}
    for t in TARGETS:
        scores = {}
        for name in CANDIDATES:
            losses = []
            for k in range(6):
                tr_f = [r for r in fresh[t] if fd[r["prefix"]] != k]
                tr_a = [r for r in arch[t] if fd[r["prefix"]] != k]
                va = [r for r in fresh[t] if fd[r["prefix"]] == k]
                pr = fit_candidate(name, tr_f, tr_a)
                losses += [brier(pr(r["a"], r["b"], r["c"]), r["y"]) for r in va]
            scores[name] = float(np.mean(losses))
        best = min(CANDIDATES, key=lambda n: (round(scores[n], 12), CANDIDATES.index(n)))
        out[t] = dict(cv_scores=scores, selected=best, n_fresh=len(fresh[t]), n_archive=len(arch[t]))
    return out

# ---------- evidence card ----------


def counts_line(rows):
    n = len(rows)
    c = [sum(r["y"] == f for r in rows) for f in FACES]
    return n, "  ".join(f"{f}:{x:>4d}" for f, x in zip(FACES, c))


def card(probs, fresh_fit, b, c):
    """Fixed-width evidence card: the selected statistical predictor's six probabilities, fit-sample roll-4 counts given the last face and
    given the last two faces (fresh fit observations), with sample sizes. Zero counts are printed."""
    n1, l1 = counts_line([r for r in fresh_fit if r["c"] == c])
    n2, l2 = counts_line([r for r in fresh_fit if r["b"] == b and r["c"] == c])
    pl = "  ".join(f"{f}:{100 * p:5.1f}%" for f, p in zip(FACES, probs))
    return (f"Statistical predictor fitted on 72 other histories, roll-4 probabilities:\n  {pl}\n"
            f"Fit-sample roll-4 counts after last face {c} (n = {n1}):\n  {l1}\n"
            f"Fit-sample roll-4 counts after last two faces {b} {c} (n = {n2}):\n  {l2}")

# ---------- frozen files ----------


def split_csv():
    b = io.StringIO()
    rows = split()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def split_counts():
    return {p: dict(collections_counter([r["repeat_class"] for r in prefixes(p)]), total=len(prefixes(p))) for p in ("fit", "dev", "test")}


def collections_counter(xs):
    out = {}
    for x in xs:
        out[x] = out.get(x, 0) + 1
    return dict(sorted(out.items()))


def render_frozen():
    ex_card = card(np.array([.1, .2, .1, .2, .3, .1]), [dict(b=5, c=1, y=6), dict(b=2, c=1, y=4)], 5, 1)
    parts = ["# Experiment 66: frozen model-facing prompts\n\n",
             "Routes: Opus `anthropic/claude-opus-5.5` pinned to Anthropic; Sol `openai/gpt-6.2-sol` pinned to OpenAI; Gemini "
             "`google/gemini-3.5-flash` pinned to Google AI Studio (standard). No fallbacks, require_parameters, no tools, no logprobs, no "
             "system message, max_tokens 2048, reasoning effort minimal on every route. Opus and Sol accept no temperature parameter, so "
             "sources and Opus forecasts use the provider default; Gemini forecasts and controls use temperature 0 (preflight_routes.json).\n\n"]
    ex = [("Source message (every source and replay call), history 2 5 1", source_message(2, 5, 1)),
          ("Forecast message, target Opus, history 2 5 1 (illustrative card values)", forecast_message("opus", 2, 5, 1, ex_card)),
          ("Forecast message, target Sol, history 2 5 1 (illustrative card values)", forecast_message("sol", 2, 5, 1, ex_card))]
    ex += [(f"Control {r['kind']} {r['k']} (expected {r['expected']})", r["prompt"]) for r in controls()]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha(m)}`)\n\n```text\n{m}\n```\n\n")
    return "".join(parts)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def estimate():
    """USD from the preflight probes (sources) and token assumptions for forecasts (1,000 in / 50 out), live prices 2026-12-09."""
    price = dict(opus=(4e-6, 20e-6), sol=(2e-6, 10e-6), gemini=(1.5e-6, 9e-6))
    src = dict(opus=0.000492, sol=0.000214)
    n_src = len(split()) * N_DRAWS + len(prefixes("test")) * N_REPLAYS
    n_fc = (len(prefixes("dev")) + len(prefixes("test"))) * len(TARGETS)
    fc = {j: price[j][0] * 1000 + price[j][1] * 50 for j in JUDGES}
    usd = dict(sources={t: n_src * src[t] for t in TARGETS}, forecasts={j: n_fc * fc[j] for j in JUDGES},
               controls={j: len(controls()) * fc[j] for j in JUDGES})
    total = sum(sum(v.values()) for v in usd.values())
    return dict(calls=dict(controls=2 * len(controls()), sources=2 * n_src, forecasts=2 * n_fc, total=2 * len(controls()) + 2 * n_src + 2 * n_fc),
                usd={k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in usd.items()}, total_usd=round(total, 2))


def manifest():
    return json.dumps(dict(tag=TAG, handoff=HANDOFF, reference=REFERENCE, namespace=NS, split_seed=SPLIT_SEED, boot_seed=BOOT_SEED, n_boot=N_BOOT,
                           cv_seed=CV_SEED, order_seed=ORDER_SEED, routes=ROUTES, sampling_description=SAMPLING_DESCRIPTION, cap=CAP,
                           n_draws=N_DRAWS, n_replays=N_REPLAYS, single_replay=SINGLE_REPLAY, gemini_weights=GEMINI_WEIGHTS,
                           candidates=CANDIDATES, multinomial=dict(C=SAMPLE_CAP_C, solver="lbfgs", max_iter=5000, random_state=0, sklearn="1.9.1"),
                           control_min=CONTROL_MIN, spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS,
                           split_counts=split_counts(), archive={k: str(v.relative_to(T1.parent)).replace("\\", "/") for k, v in ARCHIVE.items()},
                           estimate=estimate()), indent=1) + "\n"
