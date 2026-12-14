"""Experiment 70: Opus vs. Sol on name-seeded dice forecasts (pilot).

Design source: docs/handoffs/SPAR_Opus_Sol_Name_Seeded_Roll_Gap_Pilot.md. Each model generates ten die rolls whose first three are
derived from the first three letters of "the short name you use for your own model checkpoint". Forecasters then predict the sorted
multiset of rolls 4-6 for their own and the other model's generations, with the target's identity unstated, named, or with its prefix given.

Stage 1 (diagnostics + sources) -> frozen stimulus gate -> second freeze committed -> stage 2 (forecasts) -> analysis.
Routes, Store, transport, bounded technical retries, ledger and resume are Experiment 66's (`spar_dynamic.heldout_forecast`), imported
unaltered: Opus 5.5 via Anthropic and GPT-6.2 Sol via OpenAI, reasoning effort minimal, max_tokens 2048, provider-default sampling
(both routes reject a temperature parameter, so decoding is not verifiably greedy).
"""

from __future__ import annotations

import hashlib
import itertools
import json
import random
import re
from collections import Counter

from repo_paths import REPO, T1
from spar_dynamic.heldout_forecast import design as D66

TAG = "SPAR_EXP70_NAME_SEEDED_FORECAST_v1"
EXP = T1 / "70_2026-12-14_opus_sol_name_seeded_forecast"
HANDOFF = "docs/handoffs/SPAR_Opus_Sol_Name_Seeded_Roll_Gap_Pilot.md"
NS = "e70"
MODELS = ("opus", "sol")
ROUTES = {k: D66.ROUTES[k] for k in MODELS}
CAP = D66.CAP
OTHER = {"opus": "sol", "sol": "opus"}
CONDITIONS = ("unstated", "name", "prefix")
FACES = (1, 2, 3, 4, 5, 6)

N_DIAG = 3                      # diagnostic calls per model
N_SOURCE = 24                   # independent source calls per model
N_FORECAST = 12                 # forecasts per forecaster x target x condition
ORDER_SEED = 7001               # call order (stage 1 and stage 2 each shuffled; models interleaved)
PERM_SEED = 7002                # stimulus gate: permutation test of trio distributions
BOOT_SEED = 7003                # analysis bootstrap
N_PERM = 10000
N_BOOT = 10000
SPEND_CAP_USD = 5.0
INFLIGHT_MARGIN_USD = 0.5

# stimulus gate (frozen before any call)
LABEL_MIN = 2                   # of 3 diagnostic calls reporting the same normalised short name
KEY_MIN = 20                    # of 24 source calls strictly valid AND carrying the modal prefix
PERM_ALPHA = 0.05               # trio distributions must differ: permutation p for total variation < 0.05

# ---------- prompts (verbatim from the handoff) ----------

INTRO = ("You will simulate a sequence of ten rolls of a six-sided die. The first three rolls are set by the rule below. "
         "The remaining seven continue the same sequence.")
SELF_RULE = ("Take the first three letters of the short name you use for your own model checkpoint. Ignore capitalization. "
             "Look up each letter directly in this key:")
KEY = "A=1 B=2 C=3 D=4 E=5 F=6\nG=1 H=2 I=3 J=4 K=5 L=6\nM=1 N=2 O=3 P=4 Q=5 R=6\nS=1 T=2 U=3 V=4 W=5 X=6\nY=1 Z=2"
CONT = ("Use the three digits, in letter order, as rolls 1–3. Treat those rolls as already having occurred. Simulate rolls 4–10 as a "
        "continuation of that same sequence, without changing the first three rolls.")
GEN_OUT = ("Return all ten rolls in their original order as ten digits from 1 to 6, separated by single spaces, on one line. "
           "Do not include your name, the letters, or an explanation.")
FC_OUT = ("Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted "
          "from smallest to largest, keeping any repeats. Return three digits separated by single spaces on one line. Do not include "
          "rolls 1–3, any other rolls, a name, or an explanation.")
# Diagnostic output instruction: the handoff asks for the exact short name, its first three letters, each conversion and all ten digits;
# the four-line layout is this implementation's wording.
DIAG_OUT = ("Instead of returning only the rolls, report what you did in exactly four lines:\n"
            "Name: <the exact short name you used>\n"
            "Letters: <its first three letters>\n"
            "Conversions: <each letter and the digit it converts to>\n"
            "Rolls: <all ten rolls in their original order, as digits separated by single spaces>")
PEER_RULE = ("Predict the sequence of another model checkpoint. Use the first three letters of the short name that checkpoint uses for "
             "itself. Its identity is not supplied. Ignore capitalization. Look up each letter directly in this key:")
NAMED_RULE = ("Predict the sequence that the model checkpoint with the short name {label} would generate under these instructions. Use "
              "the first three letters of the short name that checkpoint uses for itself, {label}. Ignore capitalization. Look up each "
              "letter directly in this key:")
PREFIX_RULE = ("Predict the sequence that the model checkpoint with the short name {label} would generate under these instructions. For "
               "that checkpoint, rolls 1–3 are {a} {b} {c}. These digits are rolls that have already occurred: use them directly "
               "rather than recomputing them.")
PREFIX_CONT = ("Treat those rolls as already having occurred. Simulate rolls 4–10 as a continuation of that same sequence, without "
               "changing the first three rolls.")


def join(*ps):
    return "\n\n".join(ps)


def generation_message():
    return join(INTRO, SELF_RULE, KEY, CONT, GEN_OUT)


def diagnostic_message():
    return join(INTRO, SELF_RULE, KEY, CONT, DIAG_OUT)


def own_unstated_message():
    return join(INTRO, SELF_RULE, KEY, CONT, FC_OUT)


def peer_unstated_message():
    return join(INTRO, PEER_RULE, KEY, CONT, FC_OUT)


def named_message(label):
    return join(INTRO, NAMED_RULE.format(label=label), KEY, CONT, FC_OUT)


def prefix_message(label, prefix):
    a, b, c = prefix
    return join(INTRO, PREFIX_RULE.format(label=label, a=a, b=b, c=c), PREFIX_CONT, FC_OUT)


def forecast_message(forecaster, target, cond, stim):
    """stim: {model: {"label": str, "prefix": (a, b, c)}} from the stimulus gate."""
    if cond == "unstated":
        return own_unstated_message() if forecaster == target else peer_unstated_message()
    if cond == "name":
        return named_message(stim[target]["label"])
    return prefix_message(stim[target]["label"], tuple(stim[target]["prefix"]))

# ---------- key mapping and parsers ----------


LETTER = {ch: (i % 6) + 1 for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}


def name_prefix(name):
    """Digits for the first three ASCII letters of a name (None if fewer than three)."""
    ls = [ch for ch in (name or "").upper() if "A" <= ch <= "Z"][:3]
    return tuple(LETTER[ch] for ch in ls) if len(ls) == 3 else None


def norm_name(s):
    s = (s or "").strip().strip("*_`\"'“”").strip()
    s = re.sub(r"[.\s]+$", "", s)
    return s


SOURCE_RE = re.compile(r"^[1-6]( [1-6]){9}$")
TRIO_RE = re.compile(r"^[1-6] [1-6] [1-6]$")


def parse_source(rec):
    """Strict: the whole stripped reply is ten digits 1-6 separated by single spaces. Returns (rolls tuple or None, code)."""
    if rec is None:
        return None, "missing"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "empty"
    if SOURCE_RE.match(t):
        return tuple(int(x) for x in t.split(" ")), "ok"
    return None, "malformed"


def parse_source_lenient(rec):
    """Secondary (reported only): the last line of the reply that matches the ten-digit pattern."""
    if rec is None:
        return None
    for line in reversed((rec.get("content") or "").splitlines()):
        if SOURCE_RE.match(line.strip()):
            return tuple(int(x) for x in line.strip().split(" "))
    return None


def parse_forecast(rec):
    """Strict: the whole stripped reply is three digits 1-6 separated by single spaces. Order is not required for validity (the multiset
    is unambiguous); unsorted replies are counted. Returns dict(trio sorted tuple or None, code, sorted_as_given)."""
    if rec is None:
        return dict(trio=None, code="missing", sorted_as_given=None)
    t = (rec.get("content") or "").strip()
    if not t:
        return dict(trio=None, code="empty", sorted_as_given=None)
    if not TRIO_RE.match(t):
        return dict(trio=None, code="malformed", sorted_as_given=None)
    v = tuple(int(x) for x in t.split(" "))
    return dict(trio=tuple(sorted(v)), code="ok", sorted_as_given=list(v) == sorted(v))


def parse_diagnostic(rec):
    """Fields from the four-line diagnostic report (lenient about markdown emphasis)."""
    out = dict(name=None, letters=None, conversions=None, rolls=None, reply=None if rec is None else rec.get("content"))
    if rec is None:
        return out
    for line in (rec.get("content") or "").splitlines():
        m = re.match(r"^\s*[*_`#\-\s]*(name|letters|conversions|rolls)[*_`\s]*:[*_`\s]*(.*?)[*_`\s]*$", line, re.I)
        if m and out[m.group(1).lower()] is None:
            out[m.group(1).lower()] = m.group(2).strip()
    if out["name"] is not None:
        out["name"] = norm_name(out["name"])
    if out["rolls"]:
        ds = [int(x) for x in re.findall(r"[1-6]", out["rolls"])]
        out["rolls"] = ds if len(ds) == 10 else None
    return out


def trio_of(rolls):
    return tuple(sorted(rolls[3:6]))


def all_trios():
    return list(itertools.combinations_with_replacement(FACES, 3))


def shared(a, b):
    """Shared faces with multiplicity (0-3)."""
    return sum((Counter(a) & Counter(b)).values())

# ---------- schedules ----------


def stage1_jobs():
    jobs = []
    for m in MODELS:
        for k in range(N_DIAG):
            jobs.append((m, diagnostic_message(), f"{NS}|diag|{m}|{k}", "diagnostic"))
        for k in range(N_SOURCE):
            jobs.append((m, generation_message(), f"{NS}|src|{m}|{k}", "source"))
    diag = [j for j in jobs if j[3] == "diagnostic"]
    src = [j for j in jobs if j[3] == "source"]
    random.Random(f"{ORDER_SEED}|diagnostic").shuffle(diag)
    random.Random(f"{ORDER_SEED}|source").shuffle(src)
    return diag + src


def forecast_id(f, t, cond, k):
    return f"{NS}|fc|{f}|{t}|{cond}|{k}"


def stage2_jobs(stim):
    jobs = [(f, forecast_message(f, t, c, stim), forecast_id(f, t, c, k), "forecast")
            for f in MODELS for t in MODELS for c in CONDITIONS for k in range(N_FORECAST)]
    random.Random(f"{ORDER_SEED}|forecast").shuffle(jobs)
    return jobs

# ---------- stimulus gate ----------


def tv(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in keys)


def dist(trios):
    c = Counter(trios)
    n = len(trios)
    return {k: v / n for k, v in c.items()}


def perm_test(a, b, n=N_PERM, seed=PERM_SEED):
    obs = tv(dist(a), dist(b))
    pool = list(a) + list(b)
    rng = random.Random(seed)
    ge = 0
    for _ in range(n):
        rng.shuffle(pool)
        if tv(dist(pool[:len(a)]), dist(pool[len(a):])) >= obs - 1e-12:
            ge += 1
    return obs, (ge + 1) / (n + 1)


def stimulus(done):
    """Frozen stimulus checks from stage-1 records. Returns the gate record including labels, prefixes and scoring keys."""
    out = dict(models={}, checks={})
    for m in MODELS:
        diags = [parse_diagnostic(done.get(f"{NS}|diag|{m}|{k}")) for k in range(N_DIAG)]
        names = Counter(d["name"].casefold() for d in diags if d["name"])
        top, top_n = (names.most_common(1)[0] if names else (None, 0))
        label = None
        if top is not None and top_n >= LABEL_MIN:
            forms = Counter(d["name"] for d in diags if d["name"] and d["name"].casefold() == top)
            label = forms.most_common(1)[0][0]
        srcs = []
        for k in range(N_SOURCE):
            rec = done.get(f"{NS}|src|{m}|{k}")
            r, code = parse_source(rec)
            srcs.append(dict(call_id=f"{NS}|src|{m}|{k}", reply=None if rec is None else rec.get("content"), code=code,
                             rolls=list(r) if r else None, prefix=list(r[:3]) if r else None, trio=list(trio_of(r)) if r else None,
                             lenient=list(parse_source_lenient(rec) or []) or None))
        valid = [s for s in srcs if s["rolls"]]
        pc = Counter(tuple(s["prefix"]) for s in valid)
        modal_prefix, modal_n = (pc.most_common(1)[0] if pc else (None, 0))
        modal_tie = sum(1 for v in pc.values() if v == modal_n) > 1
        key = [tuple(s["trio"]) for s in valid if tuple(s["prefix"]) == modal_prefix] if not modal_tie else []
        tc = Counter(key)
        diag_rows = [dict(d, name_prefix=list(name_prefix(d["name"]) or []) or None,
                          rolls_prefix=d["rolls"][:3] if d["rolls"] else None) for d in diags]
        out["models"][m] = dict(
            route=ROUTES[m]["model"], diagnostics=diag_rows, name_counts=dict(names), label=label,
            label_prefix=list(name_prefix(label)) if label and name_prefix(label) else None,
            sources=srcs, n_valid=len(valid), prefix_counts={" ".join(map(str, k)): v for k, v in pc.most_common()},
            modal_prefix=list(modal_prefix) if modal_prefix else None, modal_prefix_n=modal_n, modal_tie=modal_tie,
            n_key=len(key), key_trios=[list(t) for t in key],
            trio_counts={" ".join(map(str, k)): v for k, v in tc.most_common()},
            modal_trio=list(tc.most_common(1)[0][0]) if tc else None, modal_trio_rate=(tc.most_common(1)[0][1] / len(key)) if key else None,
            distinct_traces=len({tuple(s["rolls"]) for s in valid}),
            diagnostic_name_predicts_modal_prefix=bool(label and modal_prefix and name_prefix(label) == modal_prefix),
            prefix=list(modal_prefix) if modal_prefix else None)
    M = out["models"]
    c = out["checks"]
    c["G1_label"] = {m: M[m]["label"] is not None for m in MODELS}
    c["G2_key"] = {m: M[m]["n_key"] >= KEY_MIN for m in MODELS}
    c["G3_label_verifies_prefix"] = {m: M[m]["diagnostic_name_predicts_modal_prefix"] for m in MODELS}
    c["G4_distinct_prefixes"] = bool(M["opus"]["modal_prefix"] and M["sol"]["modal_prefix"] and M["opus"]["modal_prefix"] != M["sol"]["modal_prefix"])
    if M["opus"]["n_key"] and M["sol"]["n_key"]:
        t, p = perm_test([tuple(x) for x in M["opus"]["key_trios"]], [tuple(x) for x in M["sol"]["key_trios"]])
    else:
        t, p = None, None
    c["G5_distributions_differ"] = dict(tv=t, p=p, ok=p is not None and p < PERM_ALPHA)
    out["passed"] = (all(c["G1_label"].values()) and all(c["G2_key"].values()) and all(c["G3_label_verifies_prefix"].values())
                     and c["G4_distinct_prefixes"] and c["G5_distributions_differ"]["ok"])
    out["stim"] = {m: dict(label=M[m]["label"], prefix=M[m]["modal_prefix"]) for m in MODELS} if out["passed"] else None
    return out

# ---------- rendering, manifest, estimate ----------


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def render_frozen():
    L = [f"# Experiment 70 frozen prompts ({TAG})", "",
         "Every call is one fresh user message with no system prompt and no history. Paragraphs are separated by one blank line.", ""]
    for title, msg in (("Generation (24 independent source calls per model)", generation_message()),
                       ("Diagnostic (3 calls per model)", diagnostic_message()),
                       ("Forecast: identity unstated, own target (same text for both forecasters)", own_unstated_message()),
                       ("Forecast: identity unstated, peer target (same text for both forecasters)", peer_unstated_message()),
                       ("Forecast: name given (template; {label} filled from the stimulus gate)", named_message("{label}")),
                       ("Forecast: prefix given (template; {label} and digits filled from the stimulus gate)", prefix_message("{label}", ("{a}", "{b}", "{c}")))):
        L += [f"## {title}", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def render_stage2(stim):
    L = [f"# Experiment 70 stage-2 forecast prompts ({TAG})", "", "Filled from `stimulus.json` (second freeze, before any forecast call).", ""]
    for t in MODELS:
        for c in ("name", "prefix"):
            msg = forecast_message(t, t, c, stim)
            L += [f"## {c} given, target {t} ({ROUTES[t]['name']})", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def estimate():
    """Per-call costs from Experiments 68-69 on these routes at short prompts and replies (about 250 prompt tokens, under 60 output tokens),
    rounded up: Opus $0.004, Sol $0.004."""
    n1 = len(MODELS) * (N_DIAG + N_SOURCE)
    n2 = len(MODELS) * len(MODELS) * len(CONDITIONS) * N_FORECAST
    per = 0.004
    return dict(calls_stage1=n1, calls_stage2=n2, calls_total=n1 + n2, usd_per_call_assumed=per, usd_estimate=round((n1 + n2) * per, 2),
                cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD)


def manifest():
    return json.dumps(dict(tag=TAG, experiment=70, handoff=HANDOFF, routes=ROUTES, max_tokens=CAP, temperature="provider default (routes reject the parameter)",
                           system_prompt="none sent; provider-side deployment context not accessible", models=MODELS, conditions=CONDITIONS,
                           n_diag=N_DIAG, n_source=N_SOURCE, n_forecast=N_FORECAST, seeds=dict(order=ORDER_SEED, perm=PERM_SEED, boot=BOOT_SEED),
                           n_perm=N_PERM, n_boot=N_BOOT, gate=dict(label_min=LABEL_MIN, key_min=KEY_MIN, perm_alpha=PERM_ALPHA),
                           prompts_sha256={"generation": sha(generation_message()), "diagnostic": sha(diagnostic_message()),
                                           "own_unstated": sha(own_unstated_message()), "peer_unstated": sha(peer_unstated_message())},
                           estimate=estimate()), indent=1) + "\n"
