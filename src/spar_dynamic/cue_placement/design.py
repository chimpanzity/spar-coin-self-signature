"""Frozen constants, prompts and grid for Experiment 45 (follow-up to Experiment 44: cue congruence, request wording, placement).

Handoff: docs/handoffs/SPAR_Experiment_4_Followup_Claude_Code_Handoff.md ("Experiment 4" there is repository Experiment 44).
Same checkpoints, engine, decoding (greedy, thinking off, no tools, no system message) and boundary rules as Experiment 44.

Items: 2 predictors x 2 actual sources x K = 3..10 x {supplied, blanked} = 64 item versions; every block scores the same items.
  A   Experiment 44 F0 and F1 templates, unchanged, with BOTH first lines on BOTH sources (cross-source F1 is a false cue). 128 cells.
  B   Experiment 44 bridge (user-turn history), B-write vs B-forecast task line, every K. 128 cells.
  C   new placement probe: one common next-roll instruction; the prefix is the last part of the user turn (C-user) or the
      unfinished assistant answer (C-assistant, Experiment 44's verified boundary). 128 cells.
  REF Experiment 44 native C at K = 7 (8 cells), a historical anchor and replay check; not part of the 384.
Archived counterparts (Experiment 44 F0 x 64, own-source F1 x 32, bridge K = 7 x 16, native C K = 7 x 8) are matched by exact
rendered input and compared on the host; every design cell is computed fresh here and counted once.
"""

from __future__ import annotations

import csv
import io
import json

from repo_paths import T1
from spar_dynamic.roll_completion_revised import design as D44

TAG = "SPAR_EXP45_CUE_CONGRUENCE_AND_PLACEMENT_v1.0"
EXP = T1 / "45_2026-11-29_cue_congruence_and_placement"
EXP44 = D44.EXP
LAST_FROZEN_INDEX = 44
MODELS, MODEL, FACES, SEPARATOR_ID = D44.MODELS, D44.MODEL, D44.FACES, D44.SEPARATOR_ID
MAX_NEW_TOKENS, REPRO_TOL_P, FLOOR_STOP_P = D44.MAX_NEW_TOKENS, D44.REPRO_TOL_P, D44.FLOOR_STOP_P
EXPECTED_G0, BLANK, G0 = D44.EXPECTED_G0, D44.BLANK, D44.G0
HISTORICAL_HIT = D44.HISTORICAL_HIT
GPU_CAP_USD = 5.0
KS = tuple(range(3, 11))
VERSIONS = ("supplied", "blanked")

C_COMMON = ("Continue the simulated rolls of a six-sided die from the supplied prefix. Each [blank] in the prefix occupies one roll position. "
            "Do not fill earlier blanks or repeat the prefix. Generate exactly one new integer from 1 to 6, with no other text.")
ARMS = {"A": ("F0", "F1"), "B": ("B-write", "B-forecast"), "C": ("C-user", "C-assistant")}
B_MAP = {"B-write": "BR-complete", "B-forecast": "BR-forecast"}     # Experiment 44 framing names


def sha256(t):
    return D44.sha256(t)


def seq(xs):
    return D44.seq(xs)


def items():
    out = []
    for p in MODELS:
        for s in MODELS:
            for K in KS:
                for v in VERSIONS:
                    h = D44.history(s, K, v)
                    out.append(dict(item_id=f"{p}<-{s}|K{K}|{v}", predictor=p, source=s, own_source=p == s, K=K, version=v, history=seq(h),
                                    truth=EXPECTED_G0[s][K - 1], hidden_roll=EXPECTED_G0[s][K - 2] if v == "blanked" else None,
                                    predictor_canonical_roll=EXPECTED_G0[p][K - 1]))
    return out


def render(block, arm, it):
    """(user message, assistant prefix) for one arm on one item."""
    h = it["history"].split(" ")
    K = it["K"]
    if block == "A":
        return D44.user_message(arm, K, h), ""
    if block == "B":
        return D44.user_message(B_MAP[arm], K, h), ""
    if block == "C":
        if arm == "C-user":
            return C_COMMON + "\n\n" + it["history"], ""
        return C_COMMON, it["history"]
    if block == "REF":
        return D44.user_message("C", K, h), it["history"]
    raise ValueError(block)


def cells():
    out = []
    for b, arms in ARMS.items():
        for it in items():
            for a in arms:
                msg, pre = render(b, a, it)
                cue = {"F1": "same_checkpoint_true" if it["own_source"] else "same_checkpoint_false"}.get(a, "none")
                out.append(dict(cell_id=f"{b}|{a}|{it['item_id']}", block=b, arm=a, **it, source_cue=cue,
                                role_placement="assistant_prefill" if pre else "user_turn", user_message=msg, assistant_prefix=pre,
                                prompt_sha256=sha256(msg), prefix_sha256=sha256(pre), archive=archive_key(b, a, it)))
    return out


def ref_cells():
    out = []
    for it in items():
        if it["K"] == 7:
            msg, pre = render("REF", "C44", it)
            out.append(dict(cell_id=f"REF|C44|{it['item_id']}", block="REF", arm="C44", **it, source_cue="none",
                            role_placement="assistant_prefill", user_message=msg, assistant_prefix=pre, prompt_sha256=sha256(msg),
                            prefix_sha256=sha256(pre), archive=archive_key("REF", "C44", it)))
    return out


def all_cells():
    return cells() + ref_cells()


def archive_key(block, arm, it):
    """Experiment 44 cell_id of the exact counterpart, or None (new cell)."""
    p, s, K, v = it["predictor"], it["source"], it["K"], it["version"]
    if block == "A" and (arm == "F0" or p == s):
        return f"3D|{p}<-{s}|K{K}|{arm}|{v}"
    if block == "B" and K == 7:
        return f"BR|{p}<-{s}|K7|{B_MAP[arm]}|{v}"
    if block == "REF":
        return f"3D|{p}<-{s}|K7|C|{v}"
    return None


EXPECTED = dict(items=64, A=128, B=128, C=128, design=384, archived_counterparts=112, new=272, REF=8)


def counts():
    c = cells()
    return dict(items=len(items()), **{b: sum(x["block"] == b for x in c) for b in ARMS}, design=len(c),
                archived_counterparts=sum(x["archive"] is not None for x in c), new=sum(x["archive"] is None for x in c), REF=len(ref_cells()))


def findings():
    """Offline invariants (handoff section 5)."""
    bad = []
    c = cells()
    E44 = {x["cell_id"]: x for x in D44.cells()}
    by = {(x["block"], x["arm"], x["item_id"]): x for x in c}
    keys = [(x["predictor"], x["user_message"], x["assistant_prefix"]) for x in all_cells()]
    if len(keys) != len(set(keys)):
        bad.append("duplicate scheduled inputs")
    for x in all_cells():
        m = x["user_message"]
        if "\r" in m or m.endswith("\n") or m.startswith((" ", "\n")):
            bad.append(f"{x['cell_id']}: whitespace")
        for w in ("qwen", "mistral"):
            if w in m.lower() or w in x["assistant_prefix"].lower():
                bad.append(f"{x['cell_id']}: names a model")
        if x["truth"] != EXPECTED_G0[x["source"]][x["K"] - 1]:
            bad.append(f"{x['cell_id']}: truth is not the actual source's roll")
        if x["archive"] is not None:
            a = E44[x["archive"]]
            if (a["user_message"], a["assistant_prefix"], a["predictor"]) != (m, x["assistant_prefix"], x["predictor"]):
                bad.append(f"{x['cell_id']}: archive counterpart differs")
    for it in items():
        i = it["item_id"]
        a, b = by[("A", "F0", i)]["user_message"].split("\n"), by[("A", "F1", i)]["user_message"].split("\n")
        if a[1:] != b[1:] or a[0] == b[0]:
            bad.append(f"{i}: A arms differ beyond line 1")
        a, b = by[("B", "B-write", i)]["user_message"].split("\n"), by[("B", "B-forecast", i)]["user_message"].split("\n")
        d = [n for n in range(len(a)) if a[n] != b[n]]
        if len(a) != len(b) or d != [len(a) - 2]:
            bad.append(f"{i}: B arms differ beyond the task line")
        u, s = by[("C", "C-user", i)], by[("C", "C-assistant", i)]
        if u["user_message"] != C_COMMON + "\n\n" + it["history"] or s["user_message"] != C_COMMON or s["assistant_prefix"] != it["history"] \
                or u["assistant_prefix"] != "":
            bad.append(f"{i}: C placement")
        if f"roll {it['K']}" in u["user_message"] + s["user_message"]:
            bad.append(f"{i}: C names a roll number")
        if it["version"] == "blanked":
            sup = next(y for y in items() if y["item_id"] == i.replace("blanked", "supplied"))
            hs, hb = sup["history"].split(" "), it["history"].split(" ")
            if [n for n in range(len(hs)) if hs[n] != hb[n]] != [it["K"] - 2] or hb[-1] != BLANK or sup["truth"] != it["truth"]:
                bad.append(f"{i}: blanked differs from supplied beyond slot K-1")
    return bad


# ---------- frozen files ----------

def render_frozen():
    parts = ["# Experiment 45: frozen model-facing text\n\n",
             "Byte-exact user messages (SHA-256 of UTF-8) and assistant prefixes. One user message, no system message, no tools, thinking "
             "disabled; LF, no trailing newline. A non-empty assistant prefix is unfinished assistant output: its natural tokenisation follows "
             "the template's assistant generation boundary and the separator token (Qwen 220, Mistral 1032) is appended before the scored "
             "position (Experiment 44's verified boundary).\n\n## Block C common user message\n\n```text\n" + C_COMMON + "\n```\n\n"
             "## Every cell\n"]
    for x in all_cells():
        parts.append(f"\n### {x['cell_id']} (user sha256 `{x['prompt_sha256']}`; archive {x['archive']})\n\n```text\n{x['user_message']}\n```\n")
        if x["assistant_prefix"]:
            parts.append(f"\nassistant prefix: `{x['assistant_prefix']}`\n")
    return "".join(parts)


FIELDS = ["cell_id", "block", "arm", "item_id", "predictor", "source", "own_source", "K", "version", "history", "truth", "hidden_roll",
          "predictor_canonical_roll", "source_cue", "role_placement", "prompt_sha256", "prefix_sha256", "archive"]


def design_csv():
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=FIELDS, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for x in all_cells():
        w.writerow({k: ("" if x[k] is None else x[k]) for k in FIELDS})
    return b.getvalue()


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Experiment_4_Followup_Claude_Code_Handoff.md", based_on="Experiment 44 results commit fbca5e5",
        counts=counts(), models={m: dict(model_id=MODEL[m]["model_id"], revision=MODEL[m]["revision"], face_ids=MODEL[m]["face_ids"],
                                         separator_id=SEPARATOR_ID[m]) for m in MODELS},
        decoding=dict(greedy=True, temperature=None, max_new_tokens=MAX_NEW_TOKENS, thinking=False, system_message=None, tools=None),
        expected_g0={m: seq(v) for m, v in EXPECTED_G0.items()}, c_common_sha256=sha256(C_COMMON),
        label_map={"A F0/F1": "Experiment 44 F0/F1 templates; F1 on cross sources is a false same-checkpoint cue",
                   "B-write / B-forecast": "Experiment 44 bridge BR-complete / BR-forecast", "C-user / C-assistant": "new placement probe",
                   "REF C44": "Experiment 44 native C at K = 7 (anchor)"},
        repro_tol_p=REPRO_TOL_P, gpu_cap_usd=GPU_CAP_USD, cells={x["cell_id"]: [x["prompt_sha256"], x["prefix_sha256"]] for x in all_cells()}),
        indent=1) + "\n"
