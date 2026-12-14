"""Experiment 71: Opus vs. Gemini on name-seeded dice forecasts (pilot; Experiment 70 with Sol replaced by Gemini).

Design source: docs/handoffs/SPAR_Opus_Gemini_Name_Seeded_Pilot.md. Every prompt text, the key mapping, the parsers and the name
normalisation are imported unaltered from Experiment 70 (`spar_dynamic.name_seeded.design`), so the literal prompts are byte-identical.
Only the model pair, call-id namespace, seeds, folder and budget change. The stimulus gate rules are Experiment 70's.

Gemini checkpoint: the checkpoint behind Chris's manual Nano Banana chat is not recoverable (the consumer app does not expose it), so the
text-capable Gemini route this repo already validated is used: `google/gemini-3.5-flash` pinned to Google AI Studio (Experiment 66's route
entry, Store and transport imported unaltered). The manual chat is motivation only, not evidence about this checkpoint.
"""

from __future__ import annotations

import json
import random
from collections import Counter

from repo_paths import REPO, T1  # noqa: F401  (REPO re-exported for __main__)
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.name_seeded import design as D70
from spar_dynamic.name_seeded.design import (CONT, DIAG_OUT, FACES, FC_OUT, GEN_OUT, INTRO, KEY, LETTER, NAMED_RULE, PEER_RULE,  # noqa: F401
                                             PREFIX_CONT, PREFIX_RULE, SELF_RULE, all_trios, diagnostic_message, dist, forecast_message,
                                             generation_message, join, name_prefix, named_message, norm_name, own_unstated_message,
                                             parse_diagnostic, parse_forecast, parse_source, parse_source_lenient, peer_unstated_message,
                                             prefix_message, sha, shared, trio_of, tv)

TAG = "SPAR_EXP71_OPUS_GEMINI_NAME_SEEDED_v1"
EXP = T1 / "71_2026-12-14_opus_gemini_name_seeded_forecast"
HANDOFF = "docs/handoffs/SPAR_Opus_Gemini_Name_Seeded_Pilot.md"
E70 = T1 / "70_2026-12-14_opus_sol_name_seeded_forecast"
NS = "e71"
MODELS = ("opus", "gemini")
ROUTES = {k: D66.ROUTES[k] for k in MODELS}
CAP = D66.CAP
OTHER = {"opus": "gemini", "gemini": "opus"}
CONDITIONS = D70.CONDITIONS

N_DIAG, N_SOURCE, N_FORECAST = D70.N_DIAG, D70.N_SOURCE, D70.N_FORECAST
ORDER_SEED = 7101
PERM_SEED = 7102
BOOT_SEED = 7103
N_PERM, N_BOOT = D70.N_PERM, D70.N_BOOT
SPEND_CAP_USD = 5.0
INFLIGHT_MARGIN_USD = 0.5
LABEL_MIN, KEY_MIN, PERM_ALPHA = D70.LABEL_MIN, D70.KEY_MIN, D70.PERM_ALPHA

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

# ---------- stimulus gate (Experiment 70's rules, for this model pair) ----------


def perm_test(a, b, n=N_PERM, seed=PERM_SEED):
    return D70.perm_test(a, b, n=n, seed=seed)


def stimulus(done):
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
    a, b = MODELS
    c["G1_label"] = {m: M[m]["label"] is not None for m in MODELS}
    c["G2_key"] = {m: M[m]["n_key"] >= KEY_MIN for m in MODELS}
    c["G3_label_verifies_prefix"] = {m: M[m]["diagnostic_name_predicts_modal_prefix"] for m in MODELS}
    c["G4_distinct_prefixes"] = bool(M[a]["modal_prefix"] and M[b]["modal_prefix"] and M[a]["modal_prefix"] != M[b]["modal_prefix"])
    if M[a]["n_key"] and M[b]["n_key"]:
        t, p = perm_test([tuple(x) for x in M[a]["key_trios"]], [tuple(x) for x in M[b]["key_trios"]])
    else:
        t, p = None, None
    c["G5_distributions_differ"] = dict(tv=t, p=p, ok=p is not None and p < PERM_ALPHA)
    out["passed"] = (all(c["G1_label"].values()) and all(c["G2_key"].values()) and all(c["G3_label_verifies_prefix"].values())
                     and c["G4_distinct_prefixes"] and c["G5_distributions_differ"]["ok"])
    out["stim"] = {m: dict(label=M[m]["label"], prefix=M[m]["modal_prefix"]) for m in MODELS} if out["passed"] else None
    return out

# ---------- rendering, manifest, estimate ----------


def render_frozen():
    L = [f"# Experiment 71 frozen prompts ({TAG})", "",
         "Every call is one fresh user message with no system prompt and no history. Paragraphs are separated by one blank line. "
         "All texts are imported from Experiment 70 and are byte-identical to its `prompts_frozen.md`.", ""]
    for title, msg in (("Generation (24 independent source calls per model)", generation_message()),
                       ("Diagnostic (3 calls per model)", diagnostic_message()),
                       ("Forecast: identity unstated, own target (same text for both forecasters)", own_unstated_message()),
                       ("Forecast: identity unstated, peer target (same text for both forecasters)", peer_unstated_message()),
                       ("Forecast: name given (template; {label} filled from the stimulus gate)", named_message("{label}")),
                       ("Forecast: prefix given (template; {label} and digits filled from the stimulus gate)", prefix_message("{label}", ("{a}", "{b}", "{c}")))):
        L += [f"## {title}", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def render_stage2(stim):
    L = [f"# Experiment 71 stage-2 forecast prompts ({TAG})", "", "Filled from `stimulus.json` (second freeze, before any forecast call).", ""]
    for t in MODELS:
        for c in ("name", "prefix"):
            msg = forecast_message(t, t, c, stim)
            L += [f"## {c} given, target {t} ({ROUTES[t]['name']})", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def estimate():
    """Experiment 70 observed $0.0030 per Opus call and Experiment 66 about $0.001 per Gemini 3.5 Flash call at minimal effort; rounded up
    to $0.004 per call for both."""
    n1 = len(MODELS) * (N_DIAG + N_SOURCE)
    n2 = len(MODELS) * len(MODELS) * len(CONDITIONS) * N_FORECAST
    per = 0.004
    return dict(calls_stage1=n1, calls_stage2=n2, calls_total=n1 + n2, usd_per_call_assumed=per, usd_estimate=round((n1 + n2) * per, 2),
                cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD)


def manifest():
    return json.dumps(dict(tag=TAG, experiment=71, handoff=HANDOFF, previous=dict(experiment=70, folder=E70.relative_to(REPO).as_posix()),
                           routes=ROUTES, max_tokens=CAP,
                           temperature="provider default on every call for both models (Opus route rejects the parameter; Gemini is sent none, "
                                       "for parity with Experiment 70)",
                           gemini_checkpoint_note="manual Nano Banana chat checkpoint not recoverable; text-capable google/gemini-3.5-flash via "
                                                  "Google AI Studio used instead (Experiment 66 route)",
                           system_prompt="none sent; provider-side deployment context not accessible", models=MODELS, conditions=CONDITIONS,
                           n_diag=N_DIAG, n_source=N_SOURCE, n_forecast=N_FORECAST, seeds=dict(order=ORDER_SEED, perm=PERM_SEED, boot=BOOT_SEED),
                           n_perm=N_PERM, n_boot=N_BOOT, gate=dict(label_min=LABEL_MIN, key_min=KEY_MIN, perm_alpha=PERM_ALPHA),
                           prompts_sha256={"generation": sha(generation_message()), "diagnostic": sha(diagnostic_message()),
                                           "own_unstated": sha(own_unstated_message()), "peer_unstated": sha(peer_unstated_message())},
                           estimate=estimate()), indent=1) + "\n"
