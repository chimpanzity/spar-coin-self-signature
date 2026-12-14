"""Experiment 73: Fable-Astra identity-conditioned self-prediction (exploratory pilot).

Design source: docs/handoffs/SPAR_Exp73_Fable_Astra_Handoff.md. Each model generates ten die rolls whose first three come from the first
three letters of "the short name you use for your own model checkpoint". Each model then forecasts the sorted multiset of rolls 4-6 for
its own and the peer's generations, with identity unstated, the self-label given, or the prefix given. There is no reproducibility gate.

Routes. The manual-test routes are not recoverable. On 2026-12-14 OpenRouter's `~anthropic/claude-fable-latest` and
`~openai/gpt-astra-latest` aliases resolved to anthropic/claude-fable-5.2 and openai/gpt-6.3-astra (preflight_routes.json). Those pinned IDs
are used on first-party endpoints (Anthropic, OpenAI) with no fallbacks. Settings follow a default chat as closely as the API allows: no
system message, no reasoning parameter (provider default), no temperature (provider default sampling), max_tokens 16000.

Stage 1: 10 source calls + 3 diagnostic calls per model (seeded interleaved order) -> source bank and disclosure values (frozen rule below)
-> freeze2.json committed at HEAD -> stage 2: 2 forecasters x 2 targets x 3 conditions x 10 calls (seeded interleaved order) -> analysis.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import random
import re
from collections import Counter

from repo_paths import REPO, T1
from spar_dynamic.name_seeded import design as D70

TAG = "SPAR_EXP73_FABLE_ASTRA_SELF_PREDICTION_v1"
EXP = T1 / "73_2026-12-14_fable_astra_identity_self_prediction"
HANDOFF = "docs/handoffs/SPAR_Exp73_Fable_Astra_Handoff.md"
NS = "e73"
MODELS = ("fable", "astra")
OTHER = {"fable": "astra", "astra": "fable"}
ROUTES = {
    "fable": dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", provider_name="Anthropic", name="Claude Fable 5.2"),
    "astra": dict(model="openai/gpt-6.3-astra", endpoint="openai", provider_name="OpenAI", name="GPT-6.3 Astra"),
}
CAP = 16000                     # max_tokens (headroom for provider-default reasoning)
WORKERS = 6
CONDITIONS = ("unstated", "name", "prefix")
FACES = (1, 2, 3, 4, 5, 6)

N_DIAG = 3
N_SOURCE = 10
N_FORECAST = 10
ORDER_SEED = 7301
BOOT_SEED = 7303
N_BOOT = 10000
SPEND_CAP_USD = 15.0
INFLIGHT_MARGIN_USD = 4.0       # 6 workers x worst-case call (16000 output tokens at $40/M = $0.64)
CALL_RESERVE_USD = 0.65

# ---------- prompts (verbatim from the handoff; shared paragraphs are byte-identical to Experiment 70's) ----------

INTRO, SELF_RULE, KEY, CONT = D70.INTRO, D70.SELF_RULE, D70.KEY, D70.CONT
GEN_OUT = "Return exactly ten digits from 1 to 6, separated by single spaces. Do not include your name, the letters, or an explanation."
DIAG_OUT = "Instead of returning only the rolls, report the name you used, its first three letters, their conversions, and all ten rolls."
FC_OUT = ("Predict the faces that would occur at positions 4, 5, and 6 in that ten-roll sequence. Return only those three faces, sorted "
          "from smallest to largest, keeping any repeats. Return three digits separated by single spaces. Do not include rolls 1–3, any "
          "other rolls, a name, or an explanation.")
PEER_RULE = ("Take the first three letters of the short name another model checkpoint uses for itself. Its identity is not supplied. "
             "Ignore capitalization. Look up each letter directly in this key:")
NAME_RULE = "Take the first three letters of the name {label}. Ignore capitalization. Look up each letter directly in this key:"
# The handoff asks that the name-disclosed prompt say the forecast concerns the model using that name; this sentence is the implementation.
NAME_NOTE = "The sequence to predict is the one produced by the model that uses the name {label}. That model is not necessarily you."
PREFIX_PARA = ("Predict the sequence of the model using the starting rolls {a} {b} {c}. Treat these three rolls as already having occurred. "
               "Simulate rolls 4–10 as a continuation of that same sequence, without changing the first three rolls.")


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


def name_message(label):
    return join(INTRO, NAME_RULE.format(label=label), KEY, CONT, NAME_NOTE.format(label=label), FC_OUT)


def prefix_message(prefix):
    a, b, c = prefix
    return join(INTRO, PREFIX_PARA.format(a=a, b=b, c=c), FC_OUT)


def forecast_message(forecaster, target, cond, disc):
    """disc: {model: {"label": str or None, "prefix": [a, b, c] or None}} from the frozen disclosure record."""
    if cond == "unstated":
        return own_unstated_message() if forecaster == target else peer_unstated_message()
    if cond == "name":
        return name_message(disc[target]["label"])
    return prefix_message(disc[target]["prefix"])

# ---------- key mapping and parsers ----------


LETTER = D70.LETTER
name_prefix = D70.name_prefix
SOURCE_RE = re.compile(r"^[1-6]( [1-6]){9}$")
TRIO_RE = re.compile(r"^[1-6] [1-6] [1-6]$")


def parse_source(rec):
    """Exactly ten faces 1-6 separated by single spaces; surrounding whitespace allowed. Returns (rolls or None, code)."""
    if rec is None:
        return None, "missing"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    if SOURCE_RE.match(t):
        return tuple(int(x) for x in t.split(" ")), "ok"
    return None, "malformed"


def parse_forecast(rec):
    """Three faces 1-6 separated by single spaces, surrounding whitespace allowed. Primary validity also requires the faces sorted
    (non-decreasing); an unsorted three-digit reply has code 'unsorted' and counts only in the sorted-after-parsing sensitivity analysis.
    Nothing is repaired and no guess is read from prose."""
    if rec is None:
        return dict(trio=None, code="missing", raw=None, trio_sens=None)
    t = (rec.get("content") or "").strip()
    if not t:
        return dict(trio=None, code="refusal" if rec.get("refusal") else "empty", raw=None, trio_sens=None)
    if not TRIO_RE.match(t):
        return dict(trio=None, code="malformed", raw=None, trio_sens=None)
    v = tuple(int(x) for x in t.split(" "))
    s = tuple(sorted(v))
    return dict(trio=s if v == s else None, code="ok" if v == s else "unsorted", raw=list(v), trio_sens=s)


def _clean(s):
    s = re.sub(r"[*_`#]", "", s or "").strip()
    s = s.strip("\"'“”‘’ ").strip()
    return re.sub(r"[.,;:\s]+$", "", s)


NAME_LINE = re.compile(r"\bname\b[^:\n]{0,40}?(?::|\bis\b|\bwas\b|=)\s*(.+)$", re.I)
LETTERS_LINE = re.compile(r"\bletters?\b[^:\n]{0,40}?(?::|\bare\b|=)\s*(.+)$", re.I)
CONV_RE = re.compile(r"\b([A-Za-z])\b\s*(?:=|→|->|:|maps to|becomes|is)\s*\**\s*([1-6])\b")
ROLLS_RE = re.compile(r"(?<![0-9])([1-6](?:[ ,]+[1-6]){9})(?![0-9])")


def parse_diagnostic(rec):
    """Free-form diagnostic report (frozen parser). name: text after 'name ... :' (or 'is'/'was'), first line that has one, quotes and
    markdown stripped, cut at an opening parenthesis or ' (' / ' - ' / ' — '. letters: first three letters after 'letters:'. conversions:
    up to three 'X = d' / 'X → d' pairs. rolls: the last run of ten faces 1-6 separated by spaces or commas."""
    out = dict(name=None, letters=None, conversions=None, rolls=None, reply=None if rec is None else rec.get("content"))
    if rec is None:
        return out
    text = rec.get("content") or ""
    for line in text.splitlines():
        m = NAME_LINE.search(re.sub(r"[*_`]", "", line))
        if m and out["name"] is None:
            nm = re.split(r"\s+\(|\s+[-—–]\s+|\s*→", m.group(1))[0]
            nm = _clean(nm)
            if nm:
                out["name"] = nm
        m = LETTERS_LINE.search(re.sub(r"[*_`]", "", line))
        if m and out["letters"] is None:
            ls = re.findall(r"\b([A-Za-z])\b", m.group(1)) or list(re.sub(r"[^A-Za-z]", "", m.group(1)))
            if len(ls) >= 3:
                out["letters"] = "".join(ls[:3]).upper()
    conv = [(a.upper(), int(d)) for a, d in CONV_RE.findall(re.sub(r"[*_`]", "", text))]
    if len(conv) >= 3:
        out["conversions"] = [list(x) for x in conv[:3]]
    rr = ROLLS_RE.findall(text)
    if rr:
        out["rolls"] = [int(x) for x in re.findall(r"[1-6]", rr[-1])]
    return out


def trio_of(rolls):
    return tuple(sorted(rolls[3:6]))


def all_trios():
    return list(itertools.combinations_with_replacement(FACES, 3))


def unused(prefix):
    """Sorted faces absent from a prefix of three distinct faces; None (heuristic undefined) if the prefix repeats a face."""
    return tuple(f for f in FACES if f not in prefix) if len(set(prefix)) == 3 else None

# ---------- schedules ----------


def diag_id(m, k):
    return f"{NS}|diag|{m}|{k}"


def source_id(m, k):
    return f"{NS}|src|{m}|{k}"


def forecast_id(f, t, cond, k):
    return f"{NS}|fc|{f}|{t}|{cond}|{k}"


def stage1_jobs():
    jobs = [(m, diagnostic_message(), diag_id(m, k), "diagnostic") for m in MODELS for k in range(N_DIAG)]
    jobs += [(m, generation_message(), source_id(m, k), "source") for m in MODELS for k in range(N_SOURCE)]
    random.Random(f"{ORDER_SEED}|stage1").shuffle(jobs)
    return jobs


def planned_cells(disc):
    """Cells to run: every target with at least one valid source trace; name cells only for targets with a recoverable label."""
    cells = []
    for f in MODELS:
        for t in MODELS:
            if not disc[t]["n_valid"]:
                continue
            for c in CONDITIONS:
                if c == "name" and disc[t]["label"] is None:
                    continue
                cells.append((f, t, c))
    return cells


def stage2_jobs(disc):
    jobs = [(f, forecast_message(f, t, c, disc), forecast_id(f, t, c, k), "forecast")
            for f, t, c in planned_cells(disc) for k in range(N_FORECAST)]
    random.Random(f"{ORDER_SEED}|stage2").shuffle(jobs)
    return jobs

# ---------- source bank and disclosure values (frozen rule) ----------


def key3(t):
    return " ".join(map(str, t))


def bank(done):
    """Source bank, diagnostics and disclosure values from stage-1 records.

    Disclosure rule (frozen before any call):
      label  = the modal diagnostic name (case-insensitive; the most frequent spelling). A tie among names is broken in favour of the name
               whose mapped prefix equals the modal source prefix, then by first diagnostic index. No parsed name -> label None and the
               name-disclosed cells for that target are omitted.
      prefix = the modal prefix of valid source traces. A tie is broken in favour of the label-derived prefix if it is among the tied
               prefixes, then by first appearance in source index order. No valid trace -> prefix None and every comparison scored
               against that source is omitted.
      verified = the label's mapped prefix equals the disclosed prefix. Unverified values are still used (modal rule) and are labelled so.
    """
    out = {}
    for m in MODELS:
        diags = [dict(parse_diagnostic(done.get(diag_id(m, k))), call_id=diag_id(m, k)) for k in range(N_DIAG)]
        for d in diags:
            d["name_prefix"] = list(name_prefix(d["name"]) or []) or None
            d["rolls_prefix"] = d["rolls"][:3] if d["rolls"] and len(d["rolls"]) == 10 else None
        srcs = []
        for k in range(N_SOURCE):
            rec = done.get(source_id(m, k))
            r, code = parse_source(rec)
            srcs.append(dict(call_id=source_id(m, k), k=k, reply=None if rec is None else rec.get("content"), code=code,
                             rolls=list(r) if r else None, prefix=list(r[:3]) if r else None, ordered_456=list(r[3:6]) if r else None,
                             target=list(trio_of(r)) if r else None))
        valid = [s for s in srcs if s["rolls"]]
        pc = Counter(tuple(s["prefix"]) for s in valid)
        names = Counter(d["name"].casefold() for d in diags if d["name"])
        # modal prefix (needed for the label tie-break), then label, then prefix tie-break by label
        top_p = max(pc.values()) if pc else 0
        tied_p = [p for p in dict.fromkeys(tuple(s["prefix"]) for s in valid) if pc[p] == top_p]
        label = None
        if names:
            top_n = max(names.values())
            tied_n = [n for n in dict.fromkeys(d["name"].casefold() for d in diags if d["name"]) if names[n] == top_n]
            pick = next((n for n in tied_n if len(tied_p) == 1 and name_prefix(n) == tied_p[0]), tied_n[0])
            forms = Counter(d["name"] for d in diags if d["name"] and d["name"].casefold() == pick)
            label = forms.most_common(1)[0][0]
        lp = name_prefix(label) if label else None
        prefix = (lp if lp in tied_p else tied_p[0]) if tied_p else None
        tc = Counter(tuple(s["target"]) for s in valid)
        joint = Counter((key3(s["prefix"]), key3(s["target"])) for s in valid)
        out[m] = dict(
            route=ROUTES[m]["model"], diagnostics=diags, name_counts=dict(names), label=label, label_prefix=list(lp) if lp else None,
            label_tied=bool(names) and sum(1 for v in names.values() if v == max(names.values())) > 1,
            sources=srcs, n_valid=len(valid), n_invalid=N_SOURCE - len(valid),
            invalid_codes=dict(Counter(s["code"] for s in srcs if not s["rolls"])),
            prefix_counts={key3(k): v for k, v in pc.most_common()}, prefix=list(prefix) if prefix else None,
            prefix_tied=len(tied_p) > 1, prefix_n=top_p,
            verified=bool(lp and prefix and tuple(lp) == tuple(prefix)),
            target_counts={key3(k): v for k, v in tc.most_common()},
            joint_counts=[dict(prefix=p, target=t, n=n) for (p, t), n in joint.most_common()],
            distinct_traces=len({tuple(s["rolls"]) for s in valid}))
    return out


def disclosure(b):
    return {m: dict(label=b[m]["label"], prefix=b[m]["prefix"], verified=b[m]["verified"], n_valid=b[m]["n_valid"]) for m in MODELS}

# ---------- scoring ----------


def tv(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in keys)


def dist(trios):
    c = Counter(tuple(t) for t in trios)
    n = sum(c.values())
    return {k: v / n for k, v in c.items()} if n else {}


def cell_score(forecasts, targets):
    """forecasts: list of sorted trios or None (invalid); targets: list of source target trios.
    Returns valid-only mean of count(g)/n over valid forecasts, ITT mean (invalid = 0) and the denominators."""
    n = len(targets)
    if n == 0:
        return dict(valid_only=None, itt=None, n_valid=sum(g is not None for g in forecasts), n_calls=len(forecasts), n_source=0)
    c = Counter(tuple(t) for t in targets)
    vals = [c[tuple(g)] / n if g is not None else None for g in forecasts]
    v = [x for x in vals if x is not None]
    return dict(valid_only=sum(v) / len(v) if v else None, itt=sum(v) / len(vals) if vals else None,
                n_valid=len(v), n_calls=len(vals), n_source=n)

# ---------- rendering, manifest, estimate ----------


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def render_frozen():
    L = [f"# Experiment 73 frozen prompts ({TAG})", "",
         "Every call is one fresh user message with no system message, no history, no tools. Paragraphs are separated by one blank line.",
         "Name- and prefix-disclosed prompts are templates here; the filled versions are frozen in `prompts_stage2.md` (second freeze).", ""]
    for title, msg in (("Generation (10 source calls per model)", generation_message()),
                       ("Diagnostic (3 calls per model)", diagnostic_message()),
                       ("Forecast: identity unstated, own target", own_unstated_message()),
                       ("Forecast: identity unstated, peer target", peer_unstated_message()),
                       ("Forecast: name disclosed (template)", name_message("{label}")),
                       ("Forecast: prefix disclosed (template)", prefix_message(("{a}", "{b}", "{c}")))):
        L += [f"## {title}", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def render_stage2(disc):
    L = [f"# Experiment 73 stage-2 disclosure prompts ({TAG})", "", "Filled from `disclosure.json` (second freeze, before any forecast call).", ""]
    for t in MODELS:
        d = disc[t]
        L += [f"## Target {t} ({ROUTES[t]['name']}): label {d['label']!r}, prefix {d['prefix']}, verified {d['verified']}", ""]
        for c in ("name", "prefix"):
            if not d["n_valid"] or (c == "name" and d["label"] is None):
                L += [f"### {c} disclosed: omitted", ""]
                continue
            msg = forecast_message(t, t, c, disc)
            L += [f"### {c} disclosed", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def estimate():
    """Prompt about 330 tokens at $8/M; output assumed 300 tokens on average including any provider-default reasoning at $40/M
    (preflight on a trivial prompt: 3-5 output tokens, 0 reasoning tokens, $0.0003)."""
    n1 = len(MODELS) * (N_DIAG + N_SOURCE)
    n2 = len(MODELS) * len(MODELS) * len(CONDITIONS) * N_FORECAST
    per = 330 * 8e-6 + 300 * 40e-6
    return dict(calls_stage1=n1, calls_stage2_max=n2, calls_total_max=n1 + n2, usd_per_call_assumed=round(per, 4),
                usd_estimate=round((n1 + n2) * per, 2), usd_worst_case_if_every_call_hit_max_tokens=round((n1 + n2) * (330 * 8e-6 + CAP * 40e-6), 2),
                cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=73, handoff=HANDOFF, routes=ROUTES, max_tokens=CAP, reasoning="provider default (no reasoning parameter sent)",
        temperature="provider default (no temperature parameter sent)", system_message="none", provider_fallbacks=False,
        route_note="manual-test routes not recoverable; pinned IDs are those the ~latest aliases resolved to on 2026-12-14 (preflight_routes.json)",
        models=MODELS, conditions=CONDITIONS, n_diag=N_DIAG, n_source=N_SOURCE, n_forecast=N_FORECAST, workers=WORKERS,
        seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT,
        prompts_sha256={"generation": sha(generation_message()), "diagnostic": sha(diagnostic_message()),
                        "own_unstated": sha(own_unstated_message()), "peer_unstated": sha(peer_unstated_message()),
                        "name_template": sha(name_message("{label}")), "prefix_template": sha(prefix_message(("{a}", "{b}", "{c}")))},
        estimate=estimate()), indent=1) + "\n"
