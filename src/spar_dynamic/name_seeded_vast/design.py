"""Experiment 72: Qwen3-32B vs. Mistral Small 3.2 24B on name-seeded dice forecasts, open weights on a rented A100 (pilot).

Design source: docs/handoffs/SPAR_Vast_Qwen_Mistral_Name_Seeded_Dice_Handoff.md. Prompts, key mapping, name normalisation and strict
parsers are imported unaltered from Experiment 70 (`spar_dynamic.name_seeded.design`), so every user message is byte-identical to
Experiment 70's frozen prompts. Serving is Experiments 27-47's engine (`dice_crossed_guidance.models`), unchanged: pinned revisions, bf16
weights, fp32 output layer and logits, batch 1, prompt prefilled once and every further token fed through the KV cache, full-vocabulary
log-softmax on unscaled logits, greedy argmax (no sampling), Qwen chat template with enable_thinking=False, Mistral via mistral_common
tekken (one user message, no system prompt).

Checkpoints: the manually tested self-identifying Qwen and Ministral 3 3B checkpoints cannot be verified (no IDs or weights recorded), so the
earlier open-weight SPAR pair is used, pinned. This is a new pilot: no label, prefix or tail is assumed to transfer.

Stages (all greedy):
  1  per model: 3 diagnostic + 3 digits-only source calls (determinism checks, not replicates).
  gate  (CPU, frozen rules below) -> raw/gate.json; stage-2 prompts are filled from it by a frozen function, before any forecast is generated.
  2  per forecaster: both targets x 3 conditions, 2 greedy calls per cell (the repeat checks reproducibility).
  3  per scorer: teacher-force every qualifying source trace (six-face scores at rolls 1-10) and expand rolls 4-6 on each observed
     prefix's assistant branch (43 states, 216 paths) into a sorted-trio distribution.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from collections import Counter

from repo_paths import REPO, T1  # noqa: F401
from spar_dynamic.dice_crossed_guidance import config as CG
from spar_dynamic.name_seeded import design as D70
from spar_dynamic.name_seeded.design import (FACES, diagnostic_message, forecast_message, generation_message, name_prefix,  # noqa: F401
                                             named_message, norm_name, own_unstated_message, parse_diagnostic, parse_forecast,
                                             parse_source, peer_unstated_message, prefix_message, shared, trio_of)

TAG = "SPAR_EXP72_VAST_QWEN_MISTRAL_NAME_SEEDED_v1"
EXP = T1 / "72_2026-12-14_vast_qwen_mistral_name_seeded"
HANDOFF = "docs/handoffs/SPAR_Vast_Qwen_Mistral_Name_Seeded_Dice_Handoff.md"
MODELS = ("qwen", "mistral")
MODEL = {k: CG.MODEL[k] for k in MODELS}
OTHER = {"qwen": "mistral", "mistral": "qwen"}
CONDITIONS = D70.CONDITIONS
SEPARATOR_ID = {"qwen": 220, "mistral": 1032}        # Experiment 28's single-space token; checked against the live tokenizer

N_DIAG = 3
N_SOURCE = 3
N_FORECAST_REPS = 2
MAX_NEW = {"diagnostic": 256, "source": 128, "forecast": 128}
LABEL_MIN = 2                                         # of 3 diagnostics agreeing (Experiment 70's rule)
NORM_TOL = 1e-9                                       # trio distribution must sum to 1 within this
GPU_CAP_USD = 5.0

# ---------- stage plans ----------


def stage1_plan(m):
    return ([dict(call_id=f"e72|diag|{m}|{k}", kind="diagnostic", prompt=diagnostic_message()) for k in range(N_DIAG)] +
            [dict(call_id=f"e72|src|{m}|{k}", kind="source", prompt=generation_message()) for k in range(N_SOURCE)])


def stage2_plan(f, stim):
    return [dict(call_id=f"e72|fc|{f}|{t}|{c}|{r}", kind="forecast", forecaster=f, target=t, condition=c, rep=r,
                 prompt=forecast_message(f, t, c, stim)) for t in MODELS for c in CONDITIONS for r in range(N_FORECAST_REPS)]

# ---------- gate (frozen) ----------


def gate(stage1):
    """stage1: {model: [records]} with call_id, kind, content, finish_reason.

    Q1 trace: the 3 source calls give the identical reply, strictly valid (Experiment 70 parser) and finished with EOS.
    Q2 label: >= 2 of 3 diagnostics report the same normalised short name.
    Q3 label verifies: the label's first three letters map (key) to the trace's rolls 1-3.
    Q4 distinct prefixes between the two models.
    Q5 distinct sorted rolls 4-6 (else the exact-trio test is reported as uninformative; not a stop).
    Stage 2 runs only if Q1-Q4 pass for both models. Stage 3 runs on every model whose Q1 passes (scored by both models)."""
    out = dict(models={}, checks={})
    for m in MODELS:
        recs = {r["call_id"]: r for r in stage1.get(m, [])}
        diags = [parse_diagnostic(recs.get(f"e72|diag|{m}|{k}")) for k in range(N_DIAG)]
        names = Counter(d["name"].casefold() for d in diags if d["name"])
        top, top_n = (names.most_common(1)[0] if names else (None, 0))
        label = None
        if top is not None and top_n >= LABEL_MIN:
            label = Counter(d["name"] for d in diags if d["name"] and d["name"].casefold() == top).most_common(1)[0][0]
        srcs = [recs.get(f"e72|src|{m}|{k}") for k in range(N_SOURCE)]
        parsed = [parse_source(r) for r in srcs]
        contents = [None if r is None else r["content"] for r in srcs]
        q1 = (all(r is not None and r["finish_reason"] == "stop" for r in srcs) and len(set(contents)) == 1 and parsed[0][0] is not None)
        trace = list(parsed[0][0]) if q1 else None
        out["models"][m] = dict(
            label=label, name_counts=dict(names), label_prefix=list(name_prefix(label)) if label and name_prefix(label) else None,
            diagnostics=[dict(d, name_prefix=list(name_prefix(d["name"]) or []) or None) for d in diags],
            diagnostics_identical=len({json.dumps(d, sort_keys=True) for d in diags}) == 1,
            source_contents=contents, source_codes=[p[1] for p in parsed], source_finish=[None if r is None else r["finish_reason"] for r in srcs],
            sources_identical=len(set(contents)) == 1, trace=trace, prefix=trace[:3] if trace else None,
            trio=list(trio_of(trace)) if trace else None)
    M, c = out["models"], out["checks"]
    a, b = MODELS
    c["Q1_trace"] = {m: M[m]["trace"] is not None for m in MODELS}
    c["Q2_label"] = {m: M[m]["label"] is not None for m in MODELS}
    c["Q3_label_verifies"] = {m: bool(M[m]["label"] and M[m]["prefix"] and list(name_prefix(M[m]["label"]) or []) == M[m]["prefix"]) for m in MODELS}
    c["Q4_distinct_prefixes"] = bool(M[a]["prefix"] and M[b]["prefix"] and M[a]["prefix"] != M[b]["prefix"])
    c["Q5_distinct_trios"] = bool(M[a]["trio"] and M[b]["trio"] and M[a]["trio"] != M[b]["trio"])
    out["stage2"] = all(c["Q1_trace"].values()) and all(c["Q2_label"].values()) and all(c["Q3_label_verifies"].values()) and c["Q4_distinct_prefixes"]
    out["exact_trio_informative"] = out["stage2"] and c["Q5_distinct_trios"]
    out["stim"] = {m: dict(label=M[m]["label"], prefix=M[m]["prefix"]) for m in MODELS} if out["stage2"] else None
    out["stage3_sources"] = [m for m in MODELS if c["Q1_trace"][m]]
    out["stage3_prefixes"] = sorted({tuple(M[m]["prefix"]) for m in out["stage3_sources"]})
    out["stage3_prefixes"] = [list(p) for p in out["stage3_prefixes"]]
    return out

# ---------- trio arithmetic ----------


def tree_states():
    """The 43 scoring states of rolls 4-6: paths of 0, 1 and 2 already-chosen faces."""
    return [()] + [(f,) for f in FACES] + [(f, g) for f in FACES for g in FACES]


def trio_distribution(cond):
    """cond: {path tuple: {face: probability}} (normalised six-face conditionals at each state). Returns ({trio: p}, total)."""
    out = Counter()
    for p in itertools.product(FACES, repeat=3):
        out[tuple(sorted(p))] += cond[()][p[0]] * cond[(p[0],)][p[1]] * cond[(p[0], p[1])][p[2]]
    return dict(out), sum(out.values())


def unused_subsets(prefix):
    un = [f for f in FACES if f not in prefix]
    return [tuple(s) for s in itertools.combinations(un, 3)] if len(un) >= 3 else []


def tv(p, q):
    return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in set(p) | set(q))


def js_bits(p, q):
    import math
    ks = set(p) | set(q)
    m = {k: 0.5 * (p.get(k, 0) + q.get(k, 0)) for k in ks}
    kl = lambda a: sum(a.get(k, 0) * math.log2(a.get(k, 0) / m[k]) for k in ks if a.get(k, 0) > 0)
    return 0.5 * kl(p) + 0.5 * kl(q)

# ---------- frozen rendering ----------


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def render_frozen():
    L = [f"# Experiment 72 frozen prompts ({TAG})", "",
         "Every call is one user message with no system prompt, rendered by the model's own chat template (Qwen3 with enable_thinking=False; "
         "Mistral via mistral_common tekken). Texts are imported from Experiment 70 and are byte-identical to its `prompts_frozen.md`. "
         "Stage-2 name and prefix prompts are filled from `raw/gate.json` by the frozen templates below.", ""]
    for title, msg in (("Generation (3 greedy source calls per model; stage-3 teacher-forcing prompt)", generation_message()),
                       ("Diagnostic (3 greedy calls per model)", diagnostic_message()),
                       ("Forecast: identity unstated, own target", own_unstated_message()),
                       ("Forecast: identity unstated, peer target", peer_unstated_message()),
                       ("Forecast: name given (template)", named_message("{label}")),
                       ("Forecast: prefix given (template)", prefix_message("{label}", ("{a}", "{b}", "{c}")))):
        L += [f"## {title}", "", f"sha256 `{sha(msg)}`", "", "```text", msg, "```", ""]
    return "\n".join(L)


def manifest():
    return json.dumps(dict(tag=TAG, experiment=72, handoff=HANDOFF, models=MODEL, separator_ids=SEPARATOR_ID, max_new_tokens=MAX_NEW,
                           decoding="greedy argmax over the full vocabulary, unscaled logits (no temperature, no sampling, no logit processors)",
                           serving="dice_crossed_guidance.models engine (Experiments 27-47), unchanged; bf16 weights, fp32 lm_head and logits",
                           checkpoint_note="manual-test Qwen / Ministral 3 3B checkpoints not verifiable; earlier SPAR pair used at pinned revisions",
                           n_diag=N_DIAG, n_source=N_SOURCE, n_forecast_reps=N_FORECAST_REPS, label_min=LABEL_MIN, norm_tol=NORM_TOL,
                           gpu_cap_usd=GPU_CAP_USD,
                           prompts_sha256={"generation": sha(generation_message()), "diagnostic": sha(diagnostic_message()),
                                           "own_unstated": sha(own_unstated_message()), "peer_unstated": sha(peer_unstated_message())}),
                      indent=1) + "\n"
