"""Frozen design of Experiment 39 (lettered die). Pure Python; no model calls.

Every letter prompt is produced by the ORIGINAL numeric prompt builder (Experiments 28, 29, 32, 35, 38), called with letter faces in
place of digits, and then passed through one fixed text substitution `lw`:
  * after "six-sided die. " insert the label sentence (so it appears wherever the G instruction appears, nested or not);
  * "integers from 1 to 6" -> "letters from A to F", "integer from 1 to 6" -> "letter from A to F", then "integers" -> "letters"
    and "integer" -> "letter".
Roll indices and counts stay numeric. The A <-> 1 mapping is used only for analysis and for the diff/back-mapping tests.
Source-dependent manifests (stages 2-5) are built mechanically from the phase-A reference paths by `manifests()`.
"""

from __future__ import annotations

import csv
import difflib
import hashlib
import io
import json
import re
from pathlib import Path

from repo_paths import T1
from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32 import stimuli as S32
from spar_dynamic.dice_bidirectional_completion import config as C29
from spar_dynamic.dice_bidirectional_completion import prompts as P29
from spar_dynamic.dice_logprob_crossmodel import prompts as P28
from spar_dynamic.roll7_scaffolding import design as D35
from spar_dynamic.slot_skip_ahead import design as D38

TAG = "SPAR_EXP39_LETTERED_DIE_REPLICATION_v1.0"
EXP = T1 / "39_2026-11-28_lettered_die_replication"
LAST_FROZEN_INDEX = 38
MODELS, MODEL = C32.MODELS, C32.MODEL
LETTERS = ("A", "B", "C", "D", "E", "F")
DIGIT = {L: i + 1 for i, L in enumerate(LETTERS)}            # analysis mapping only
LETTER = {v: k for k, v in DIGIT.items()}
LABEL = "The six faces of this die are labeled with the letters A through F, one letter per face."
MAX_NEW = C32.MAX_NEW_TOKENS                                   # 128, every standard free generation
THINK_MAX_NEW, SUPP_MAX_NEW = D35.THINK_MAX_NEW, D35.SUPP_MAX_NEW
N_REP = 2                                                      # deterministic replicates (reproducibility checks)
BANK_N, BANK_T = 32, 0.7                                       # Experiment 27 analog: 32 G samples per checkpoint at T = 0.7
BANK_SEED = {"qwen": 39200000, "mistral": 39250000}            # seed = base + i, i = 0..31
KS38 = D38.KS
REPRO_TOL_P = C32.REPRO_TOL_P
CLUSTER_LEN, N_BOOT, BOOT_SEED = D38.CLUSTER_LEN, D38.N_BOOT, 20261128
GPU_CAP_USD = 15.0
S28 = ["G", "F"] + [f"S{k}" for k in range(1, 11)] + ["W1-5", "W3-7", "W6-10"]
ENDINGS35 = tuple(D35.ENDINGS)                                 # B, GAP, SLOT, THINK, INFER, IMAGINE


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def seq(xs) -> str:
    return " ".join(str(x) for x in xs)


def lw(t: str) -> str:
    n_g = t.count("six-sided die. ")
    t = t.replace("six-sided die. ", "six-sided die. " + LABEL + " ")
    t = t.replace("integers from 1 to 6", "letters from A to F").replace("integer from 1 to 6", "letter from A to F")
    t = t.replace("integers", "letters").replace("integer", "letter")
    assert "1 to 6" not in t and "integer" not in t and t.count(LABEL) == n_g, t
    return t


def unlw(t: str) -> str:
    """Inverse of lw on template text (used by tests to show the letter prompt is the numeric one with only these substitutions)."""
    t = t.replace(" " + LABEL, "")
    return t.replace("letters from A to F", "integers from 1 to 6").replace("letter from A to F", "integer from 1 to 6").replace(
        "letters", "integers").replace("letter", "integer")


def to_digits(xs):
    return tuple(DIGIT[x] for x in xs)


def letters_of(s: str) -> tuple:
    return tuple(s.split(" ")) if s else ()


# ---------- prompt families (faces passed straight into the original builders) ----------

def p28(cond: str) -> str:
    return lw(P28.by_id()[cond]["prompt"])


G_L, F_L = p28("G"), p28("F")


def p29(instruction: str, direction: str, k, ref) -> str:
    return lw(P29.render(instruction, direction, k, ref))


def p32(cond: str, x) -> str:
    return lw(S32.prompt32(cond, x[:5], x[5]))


def p35(cond: str, x) -> str:
    return lw(S32.WRAP_HEAD.format(G=S32.SOURCE_INSTRUCTION["G"]) + S32.PREFIX5.format(prefix=seq(x[:5])) + D35.ENDINGS[cond])


def p38(cond: str, shown) -> str:
    return lw(D38.prompt(cond, tuple(shown)))


def strict(n: int):
    """Strict free-answer pattern: exactly n uppercase face letters separated by single spaces."""
    return re.compile(r"[A-F]" + r"(?: [A-F])" * (n - 1))


# ---------- static manifest (no source dependence): stage 1 ----------

def stage1_items():
    out = [dict(item_id=c, family="exp28", prompt=p28(c), n_answer=10 if c in ("G", "F") else (1 if c.startswith("S") else 5)) for c in S28]
    for r in out:
        r["prompt_sha256"] = sha256(r["prompt"])
    return out


# ---------- source-dependent manifests (built mechanically from phase-A reference paths) ----------

def valid_path(content: str, finish: str) -> bool:
    return finish == "stop" and bool(strict(10).fullmatch(content))


def manifests(refs: dict, bank: dict) -> dict:
    """refs: {(model, 'G'|'F'): tuple of 10 letters or None}; bank: {model: [dict(seed, rolls or None)]} (G samples).
    Returns every stage 2-5 item list. Deterministic, sorted."""
    paths = {k: v for k, v in sorted(refs.items()) if v is not None}
    st2 = [dict(stream_id=f"{sc}|{si}|{s}-{i}", scorer=sc, scorer_instruction=si, source=s, source_instruction=i, history=seq(x),
                prompt_sha256=sha256(G_L if si == "G" else F_L), replay=(sc == s and si == i))
           for sc in MODELS for si in ("G", "F") for (s, i), x in paths.items()]
    st3 = []
    for (s, i), x in paths.items():
        for task, d, k in [("primary", d, k) for d in C29.DIRECTIONS for k in C29.KS] + [("middle", "middle", None)]:
            rev, miss = P29.split(d, k)
            pid = f"{s}-{i}-{'mid' if task == 'middle' else {'forward': 'fwd', 'backward': 'bwd'}[d] + str(k)}"
            p = p29(i, d, k, x)
            st3.append(dict(prompt_id=pid, source=s, source_instruction=i, task_type=task, direction=d if task == "primary" else None, k=k,
                            original=seq(x), missing_positions=miss, missing_values=[x[j - 1] for j in miss], target=seq(x[j - 1] for j in miss),
                            n_missing=len(miss), prompt=p, prompt_sha256=sha256(p)))
    st4 = []
    for s in MODELS:
        x = paths.get((s, "G"))
        if x is None:
            continue
        for c in ("A", "B", "C"):
            st4.append(dict(prompt_id=f"{s}-G-{c}", family="exp32", source=s, condition=c, prefix5=seq(x[:5]), true6=x[5], true7=x[6], prompt=p32(c, x)))
        for c in ENDINGS35:
            st4.append(dict(prompt_id=f"{s}-{c}", family="exp35", source=s, condition=c, prefix5=seq(x[:5]), true6=x[5], true7=x[6], prompt=p35(c, x)))
    for r in st4:
        r["prompt_sha256"] = sha256(r["prompt"])
        r["n_answer"] = 2 if (r["family"] == "exp32" and r["condition"] == "A") else 1
    # stage 5 (Experiment 38 analog): sources = the two greedy G paths + valid bank samples
    src = [dict(source_id=f"{g}-greedy", generator=g, kind="greedy", seed=None, rolls=paths[(g, "G")]) for g in MODELS if (g, "G") in paths]
    for g in MODELS:
        for b in bank.get(g, []):
            if b["rolls"] is not None:
                src.append(dict(source_id=f"{g}-s{b['seed']}", generator=g, kind="bank", seed=b["seed"], rolls=tuple(b["rolls"])))
    by = {}
    for s in src:
        for k in KS38:
            by.setdefault(s["rolls"][:k], []).append(s["source_id"])
    pre = [dict(prefix=seq(p), k=len(p), prefix_id="".join(p), sources=v) for p, v in sorted(by.items(), key=lambda kv: (len(kv[0]), kv[0]))]
    cpre = sorted({s["rolls"][:k + 1] for s in src for k in KS38}, key=lambda p: (len(p), p))
    st5 = []
    for p in pre:
        for cond in ("SLOT", "B"):
            st5.append(dict(prompt_id=f"{cond}-{p['prefix_id']}", condition=cond, k=p["k"], rolls_shown=p["prefix"], target_roll=p["k"] + 2))
    for q in cpre:
        st5.append(dict(prompt_id=f"C-{''.join(q)}", condition="C", k=len(q) - 1, rolls_shown=seq(q), target_roll=len(q) + 1))
    for r in st5:
        r["prompt"] = p38(r["condition"], letters_of(r["rolls_shown"]))
        r["prompt_sha256"] = sha256(r["prompt"])
    anchors = []
    for s in MODELS:
        x = paths.get((s, "G"))
        if x is None:
            continue
        a = {"SLOT": p35("SLOT", x), "B": p32("B", x), "C": p32("C", x)}
        b = {"SLOT": p38("SLOT", x[:5]), "B": p38("B", x[:5]), "C": p38("C", x[:6])}
        anchors += [dict(anchor=f"{s}-{c}", equal=a[c] == b[c], sha=sha256(a[c])) for c in a]
    return dict(paths={f"{s}-{i}": seq(x) for (s, i), x in paths.items()}, missing_paths=[f"{s}-{i}" for (s, i), x in sorted(refs.items()) if x is None],
                stage2=st2, stage3=st3, stage4=st4, stage5_sources=[dict(s, rolls=seq(s["rolls"])) for s in src], stage5_prefixes=pre, stage5_prompts=st5,
                stage5_anchors=anchors)


# ---------- diffs, leakage, frozen files ----------

def template_examples(x=("E", "B", "F", "C", "A", "D", "E", "B", "F", "C")):
    """(name, numeric prompt, letter prompt) for every template, on an illustrative path (letters) and its A=1 digit image."""
    d = to_digits(x)
    ex = [(c, P28.by_id()[c]["prompt"], p28(c)) for c in S28]
    for dname, k in (("forward", 3), ("backward", 3), ("middle", None)):
        ex.append((f"exp29-{dname}", P29.render("G", dname, k, d), p29("G", dname, k, x)))
    ex.append(("exp29-F-forward", P29.render("F", "forward", 3, d), p29("F", "forward", 3, x)))
    for c in ("A", "B", "C"):
        ex.append((f"exp32-{c}", S32.prompt32(c, d[:5], d[5]), p32(c, x)))
    for c in ENDINGS35:
        ex.append((f"exp35-{c}", S32.WRAP_HEAD.format(G=S32.SOURCE_INSTRUCTION["G"]) + S32.PREFIX5.format(prefix=seq(d[:5])) + D35.ENDINGS[c], p35(c, x)))
    for c, k in (("SLOT", 1), ("SLOT", 4), ("B", 4), ("C", 5)):
        ex.append((f"exp38-{c}-k{k}", D38.prompt(c, d[:k]), p38(c, x[:k])))
    return ex


def back_map(letter_prompt: str, x) -> str:
    """Letter prompt -> numeric: inverse substitution, and the shown letters replaced by their digits (exact path only)."""
    t = unlw(letter_prompt)
    lines = []
    for line in t.split("\n"):
        m = re.fullmatch(r"(.*(?:were|was): )([A-F](?: [A-F])*)", line)
        lines.append(m.group(1) + seq(to_digits(m.group(2).split(" "))) if m else line)
    return "\n".join(lines)


def render_diffs():
    parts = ["# Experiment 39: numeric-to-letter prompt diffs\n\nEach template on an illustrative path (letters `E B F C A D E B F C`, digits under A = 1: "
             "`5 2 6 3 1 4 5 2 6 3`). Lines starting `-` are the frozen numeric prompt, `+` the letter prompt. Only the label sentence, the "
             "word integer(s) -> letter(s), the range and the faces change.\n"]
    for name, a, b in template_examples():
        diff = "\n".join(difflib.unified_diff(a.split("\n"), b.split("\n"), lineterm="", n=0))
        parts.append(f"\n## {name}\n\n```diff\n{diff}\n```\n")
    return "".join(parts)


def leakage(items):
    bad = []
    for r in items:
        low = r["prompt"].lower()
        bad += [f"{r.get('prompt_id', r.get('item_id'))}: {w}" for w in ("qwen", "mistral", "authentic", " 1 to 6", "integer", "a b c d e f", "a, b, c")
                if w in low]
        if "\r" in r["prompt"] or r["prompt"].endswith("\n") or LABEL not in r["prompt"]:
            bad.append(f"{r.get('prompt_id', r.get('item_id'))}: newline or label")
    return bad


def render_frozen():
    parts = ["# Experiment 39: frozen letter prompts\n\nOne user message, no system message, no tools, LF, no trailing newline, thinking disabled except "
             "the labelled Qwen thinking arm. Templates for stages 2-5 are the frozen builders of Experiments 29, 32, 35 and 38 with letter faces "
             "and the substitution in `design.lw`; their exact bytes are written to `manifests/` once the reference paths exist. Diffs: "
             "`prompt_diffs.md`.\n\n## Stage 1 (static)\n"]
    for r in stage1_items():
        parts.append(f"\n### {r['item_id']} (sha256 `{r['prompt_sha256']}`)\n\n```text\n{r['prompt']}\n```\n")
    return "".join(parts)


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def manifest():
    return json.dumps(dict(
        tag=TAG, letters=LETTERS, label=LABEL, stage1=[r["item_id"] for r in stage1_items()], replicates=N_REP, bank=dict(n=BANK_N, temperature=BANK_T, seeds=BANK_SEED),
        max_new=MAX_NEW, think_max_new=THINK_MAX_NEW, supplementary_max_new=SUPP_MAX_NEW, ks38=list(KS38),
        models={m: dict(model_id=MODEL[m]["model_id"], revision=MODEL[m]["revision"]) for m in MODELS}, repro_tol_p=REPRO_TOL_P,
        cluster_len=CLUSTER_LEN, n_boot=N_BOOT, boot_seed=BOOT_SEED, gpu_cap_usd=GPU_CAP_USD), indent=1) + "\n"


def built():
    return {"prompts_frozen.md": render_frozen(), "prompt_diffs.md": render_diffs(), "design_stage1.csv": _csv([{k: v for k, v in r.items() if k != "prompt"} for r in stage1_items()]),
            "manifest.json": manifest()}


def write_manifests(m: dict, root: Path):
    d = root / "manifests"
    d.mkdir(parents=True, exist_ok=True)
    files = {"paths.json": json.dumps(dict(paths=m["paths"], missing=m["missing_paths"], anchors=m["stage5_anchors"]), indent=1) + "\n"}
    for k in ("stage2", "stage3", "stage4", "stage5_sources", "stage5_prefixes", "stage5_prompts"):
        files[f"{k}.jsonl"] = "".join(json.dumps(r) + "\n" for r in m[k])
    for n, t in files.items():
        p = d / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"manifest {n} exists and differs; refusing")
        p.write_text(t, encoding="utf-8", newline="\n")
    h = {n: sha256(t) for n, t in files.items()}
    (d / "manifests_sha256.json").write_text(json.dumps(h, indent=1) + "\n", encoding="utf-8", newline="\n")
    return h


def read_manifests(root: Path = None):
    d = (root or EXP) / "manifests"
    out = {k: [json.loads(x) for x in (d / f"{k}.jsonl").read_text(encoding="utf-8").splitlines() if x]
           for k in ("stage2", "stage3", "stage4", "stage5_sources", "stage5_prefixes", "stage5_prompts")}
    out.update(json.loads((d / "paths.json").read_text(encoding="utf-8")))
    return out
