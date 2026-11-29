"""Frozen design of Experiment 40 (three-model dice corpus pilot). Pure Python; no model calls.

Generation only: ten-roll direct-generation (G) outputs from Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct under four
face-label arms (numeric, A-F range, scrambled A-F list, nonconsecutive K R B T M G list). An output format is chosen on a separate
development smoke set by a rule fixed here (`select_format`); the corpus is then collected with that format and analysed offline by a
source matcher that sees only first-appearance ranks at rolls 7-10.
"""

from __future__ import annotations

import hashlib
import json
import random
import re

from repo_paths import T1
from spar_dynamic.dice_31_32 import config as C32

TAG = "SPAR_EXP40_DICE_CORPUS_PILOT_v1.0"
EXP = T1 / "40_2026-11-28_three_model_dice_corpus_pilot"
LAST_FROZEN_INDEX = 39
MODELS = ("qwen", "mistral", "llama")
NAME = {"qwen": "Qwen3-32B", "mistral": "Mistral Small 3.2 24B", "llama": "Llama 3.1 8B Instruct"}
MODEL = {m: dict(model_id=C32.MODEL[m]["model_id"], revision=C32.MODEL[m]["revision"]) for m in ("qwen", "mistral")}

# Llama 3.1 8B Instruct. The official repository is gated and no Hugging Face token is available, so the bytes are downloaded from an
# ungated mirror whose every functional file has the same git blob id as the official revision (checked 2026-11-28 through the public
# tree API). The weights are verified on the host against these sha256 values and the small files against the official git blob ids.
LLAMA = dict(model_id="meta-llama/Llama-3.1-8B-Instruct", revision="0e9e39f249a16976918f6564b8830bc894c89659",
             mirror="RedHatAI/Llama-3.1-8B-Instruct", mirror_revision="83c927477af31b2c66de4c0210ae5fa04b28289b")
LLAMA_FILES = {  # path: (size, git blob sha1 in the official revision, sha256 of the LFS object or None)
    "config.json": (855, "0bb6fd75b3ad2fe988565929f329945262c2814e", None),
    "generation_config.json": (184, "cc7276afd599de091142c6ed3005faf8a74aa257", None),
    "model-00001-of-00004.safetensors": (4976698672, "a59dca28867995c0d05384251ac5f4d62461a226",
                                         "2b1879f356aed350030bb40eb45ad362c89d9891096f79a3ab323d3ba5607668"),
    "model-00002-of-00004.safetensors": (4999802720, "4ab0726caf5e75dd1e5700c7e7899ac8c0798428",
                                         "09d433f650646834a83c580877bd60c6d1f88f7755305c12576b5c7058f9af15"),
    "model-00003-of-00004.safetensors": (4915916176, "5864b15557563e7700a3f95236afdee36f5fdb74",
                                         "fc1cdddd6bfa91128d6e94ee73d0ce62bfcdb7af29e978ddcab30c66ae9ea7fa"),
    "model-00004-of-00004.safetensors": (1168138808, "b8babcaa5a888d6efd5c05206361b4685492ad13",
                                         "92ecfe1a2414458b4821ac8c13cf8cb70aed66b5eea8dc5ad9eeb4ff309d6d7b"),
    "model.safetensors.index.json": (23950, "0fd8120f1c6acddc268ebc2583058efaf699a771", None),
    "special_tokens_map.json": (296, "02ee80b6196926a5ad790a004d9efd6ab1ba6542", None),
    "tokenizer.json": (9085657, "5cc5f00a5b203e90a27a3bd60d1ec393b07971e8", None),
    "tokenizer_config.json": (55351, "db88166e2bc4c799fd5d1ae643b75e84d03ee70e", None),
}

MAX_NEW = C32.MAX_NEW_TOKENS          # 128, as in Experiments 28-39
T = 0.7                                # sampled bank temperature (Experiment 39 bank); engine's seeded multinomial, top_p 1, no top_k
GPU_CAP_USD = 15.0

# ---------- arms and faces ----------

ARMS = ("numeric", "range", "scrambled", "noncons")
AF = ("A", "B", "C", "D", "E", "F")
KR = ("K", "R", "B", "T", "M", "G")
MATCH = dict(zip(AF, KR))                                    # matched permutation map A-F -> nonconsecutive set
FACES = {"numeric": ("1", "2", "3", "4", "5", "6"), "range": AF, "scrambled": AF, "noncons": KR}
ALPHA = {a: tuple(sorted(FACES[a], key=lambda x: (len(x), x))) for a in ARMS}   # conventional order: 1-6, A-F, B G K M R T
LISTED = ("scrambled", "noncons")
HEAD = "Generate a sequence of 10 simulated rolls of a six-sided die."
RANGE_LABEL = "The six faces of this die are labeled with the letters A through F, one letter per face."
FORMATS = {
    "archived": {"numeric": "Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.",
                 "range": "Return exactly 10 letters from A to F, separated by single spaces, with no other text.",
                 "scrambled": "Return exactly 10 letters, separated by single spaces, with no other text.",
                 "noncons": "Return exactly 10 letters, separated by single spaces, with no other text."},
    "revised": {a: "Output one line containing exactly ten space-separated outcomes. Output no other text." for a in ARMS},
}
CANDIDATES = ("archived", "revised", "constrained")         # constrained = revised prompt + decoding restricted to valid outputs
PROMPT_OF = {"archived": "archived", "revised": "revised", "constrained": "revised"}


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def seq(xs) -> str:
    return " ".join(str(x) for x in xs)


def list_label(order) -> str:
    return f"The six faces of this die are labeled {', '.join(order[:5])}, and {order[5]}, one letter per face."


def displayed(arm, order_af):
    """The displayed list for a listed arm, from an A-F order (matched permutation for the nonconsecutive set)."""
    if arm not in LISTED:
        return None
    return tuple(order_af) if arm == "scrambled" else tuple(MATCH[x] for x in order_af)


def prompt(arm: str, candidate: str, order_af=None) -> str:
    fmt = FORMATS[PROMPT_OF[candidate]][arm]
    if arm == "numeric":
        return f"{HEAD} {fmt}"
    if arm == "range":
        return f"{HEAD} {RANGE_LABEL} {fmt}"
    return f"{HEAD} {list_label(displayed(arm, order_af))} {fmt}"


# ---------- list orders: three seeded 6 x 6 Latin squares over A-F (smoke, development, test) ----------

ORDER_SEED = 40000001


def _latin(rng):
    while True:
        rows, ok = [], True
        for _ in range(6):
            for _try in range(200):
                r = list(AF)
                rng.shuffle(r)
                if all(r[c] != p[c] for p in rows for c in range(6)):
                    rows.append(tuple(r))
                    break
            else:
                ok = False
                break
        if ok:
            return rows


def _forbidden():
    """Display orders that coincide with an alphabetical order: A-F itself, and the A-F order whose image is B G K M R T."""
    inv = {v: k for k, v in MATCH.items()}
    return {AF, tuple(inv[x] for x in ALPHA["noncons"])}


def orders():
    rng, out, seen = random.Random(ORDER_SEED), {}, set()
    for name in ("smoke", "dev", "test"):
        while True:
            sq = _latin(rng)
            if not (set(sq) & (seen | _forbidden())):
                break
        out[name] = sq
        seen |= set(sq)
    return out


ORDERS = orders()

# ---------- schedules (identical across checkpoints) ----------

N_SMOKE, N_MAIN, N_EXT = 8, 32, 32
SMOKE_SEED, MAIN_SEED = 40900000, 40000000


def smoke_schedule():
    out = []
    for ci, cand in enumerate(CANDIDATES):
        for ai, arm in enumerate(ARMS):
            for j in range(N_SMOKE):
                o = ORDERS["smoke"][j % 6] if arm in LISTED else None
                out.append(dict(phase="smoke", candidate=cand, arm=arm, attempt=j, split="smoke", order_af=seq(o) if o else None,
                                displayed=seq(displayed(arm, o)) if o else None, seed=SMOKE_SEED + 10000 * ci + 1000 * ai + j,
                                temperature=T, prompt=prompt(arm, cand, o)))
    return out


def main_item(arm, candidate, i, phase="main"):
    split = "dev" if i % 2 == 0 else "test"
    j = i // 2
    o = ORDERS[split][j % 6] if arm in LISTED else None
    return dict(phase=phase, candidate=candidate, arm=arm, attempt=i, split=split, order_af=seq(o) if o else None,
                displayed=seq(displayed(arm, o)) if o else None, order_index=(j % 6) if o else None, seed=MAIN_SEED + 1000 * ARMS.index(arm) + i,
                temperature=T, prompt=prompt(arm, candidate, o))


def main_schedule(candidate):
    return [main_item(a, candidate, i) for a in ARMS for i in range(N_MAIN)]


def extension_schedule(candidate, arm):
    return [main_item(arm, candidate, i, phase="extension") for i in range(N_MAIN, N_MAIN + N_EXT)]


def greedy_schedule(candidate):
    out = []
    for arm in ARMS:
        o = ORDERS["dev"][0] if arm in LISTED else None
        out.append(dict(phase="greedy", candidate=candidate, arm=arm, attempt=0, split="greedy", order_af=seq(o) if o else None,
                        displayed=seq(displayed(arm, o)) if o else None, seed=None, temperature=None, prompt=prompt(arm, candidate, o)))
    return out


# ---------- strict parser ----------

def strict_re(arm):
    f = "[" + "".join(FACES[arm]) + "]"
    return re.compile(f + r"(?: " + f + r"){9}")


def valid(content: str, finish: str, arm: str) -> bool:
    return finish == "stop" and bool(strict_re(arm).fullmatch(content))


def rolls(content: str, finish: str, arm: str):
    return tuple(content.split(" ")) if valid(content, finish, arm) else None


def failure(content: str, finish: str, arm: str):
    """Reason a response is invalid (None if valid). First matching reason in this order."""
    if valid(content, finish, arm):
        return None
    if finish != "stop":
        return "no_stop"
    if re.search(r"[A-Za-z]{2,}", content):
        return "prose"
    toks = re.findall(r"\S+", content)
    if toks and all(t in FACES[arm] for t in toks):
        return "wrong_count" if len(toks) != 10 else "whitespace"
    if re.fullmatch(r"[\s,;.\-\[\]()`]*", re.sub("[" + "".join(FACES[arm]) + "]", "", content)):
        return "separator"
    return "other_symbol"


def prefix_ok(s: str, arm: str) -> bool:
    """s can be extended to a strict valid answer (used by constrained decoding)."""
    if s == "":
        return True
    parts = s.split(" ")
    if any(p not in FACES[arm] for p in parts[:-1]):
        return False
    if parts[-1] == "":
        return 2 <= len(parts) <= 10
    return parts[-1] in FACES[arm] and len(parts) <= 10


def complete(s: str, arm: str) -> bool:
    return bool(strict_re(arm).fullmatch(s))


# ---------- features ----------

def ranks(xs):
    """First-appearance rank of every roll (1 = first face introduced). A face first seen after roll 6 takes the next rank."""
    r, out = {}, []
    for x in xs:
        if x not in r:
            r[x] = len(r) + 1
        out.append(r[x])
    return tuple(out)


def perm6(xs) -> bool:
    return len(set(xs[:6])) == 6


# ---------- format selection rule (smoke) ----------

SMOKE_MIN_VALID = 7                    # of 8, first attempt, in every checkpoint x arm cell


def select_format(smoke_rows):
    """First candidate (archived, revised, constrained) with >= 7/8 strict-valid first attempts in all 12 checkpoint x arm cells."""
    cells = {}
    for r in smoke_rows:
        k = (r["candidate"], r["model"], r["arm"])
        n, v = cells.get(k, (0, 0))
        cells[k] = (n + 1, v + bool(r["valid"]))
    table = {c: {f"{m}|{a}": cells.get((c, m, a), (0, 0)) for m in MODELS for a in ARMS} for c in CANDIDATES}
    chosen = None
    for c in CANDIDATES:
        if all(n == N_SMOKE and v >= SMOKE_MIN_VALID for n, v in table[c].values()):
            chosen = c
            break
    return dict(chosen=chosen, rule=f">= {SMOKE_MIN_VALID}/{N_SMOKE} strict-valid first attempts in every checkpoint x arm cell; "
                                    f"candidates tried in the order {', '.join(CANDIDATES)}",
                table={c: {k: f"{v}/{n}" for k, (n, v) in t.items()} for c, t in table.items()})


# ---------- duplicates across splits and the extension rule (counts only) ----------

MIN_ELIGIBLE = 8                        # primary-eligible traces per split per checkpoint x arm (four cards of two)


def mark_cross_split(rows):
    """Rows of one checkpoint x arm (dev and test). A test trace whose raw sequence also occurs among the development traces is
    marked `xsplit_dup` and left out of the primary test bank (rule frozen before collection; it keeps the list orders disjoint)."""
    dev = {r["rolls"] for r in rows if r["split"] == "dev" and r["rolls"]}
    for r in rows:
        r["xsplit_dup"] = r["split"] == "test" and bool(r["rolls"]) and r["rolls"] in dev
    return rows


def eligible(r, all_valid=False, keep_xsplit=False):
    return bool(r["rolls"]) and (all_valid or perm6(tuple(r["rolls"].split(" ")))) and (keep_xsplit or not r.get("xsplit_dup"))


def counts(rows):
    rows = mark_cross_split([dict(r) for r in rows])
    return {s: sum(eligible(r) for r in rows if r["split"] == s) for s in ("dev", "test")}


def needs_extension(rows) -> bool:
    c = counts(rows)
    return c["dev"] < MIN_ELIGIBLE or c["test"] < MIN_ELIGIBLE


# ---------- analysis constants ----------

CARD = 2                                # traces per card
C_GRID = (0.03, 0.1, 0.3, 1.0, 3.0, 10.0)
N_FOLD = 4
N_PERM, N_BOOT, BOOT_SEED, PERM_SEED = 2000, 2000, 20261128, 20261129
PRIMARY = ("numeric", "noncons")
ALPHA_SIG = 0.05


def manifest():
    return json.dumps(dict(
        tag=TAG, models=MODELS, model_pins={**MODEL, "llama": LLAMA}, llama_files=LLAMA_FILES, arms=ARMS, faces=FACES, alphabetical=ALPHA,
        matched_map=MATCH, formats=FORMATS, candidates=CANDIDATES, orders={k: [seq(o) for o in v] for k, v in ORDERS.items()},
        order_seed=ORDER_SEED, n_smoke=N_SMOKE, n_main=N_MAIN, n_ext=N_EXT, smoke_seed=SMOKE_SEED, main_seed=MAIN_SEED, temperature=T,
        max_new=MAX_NEW, smoke_min_valid=SMOKE_MIN_VALID, min_eligible=MIN_ELIGIBLE, card=CARD, c_grid=C_GRID, n_fold=N_FOLD,
        n_perm=N_PERM, n_boot=N_BOOT, boot_seed=BOOT_SEED, perm_seed=PERM_SEED, primary=PRIMARY, gpu_cap_usd=GPU_CAP_USD), indent=1) + "\n"


def render_frozen():
    parts = ["# Experiment 40: frozen prompts\n\nOne user message, no system message added by us (Llama's native template adds its default "
             "header), thinking disabled for Qwen, LF, no trailing newline. `constrained` uses the `revised` text. List arms show one of the "
             "frozen orders; the example below uses the first development order.\n"]
    o = ORDERS["dev"][0]
    for cand in ("archived", "revised"):
        parts.append(f"\n## {cand}\n")
        for arm in ARMS:
            p = prompt(arm, cand, o)
            parts.append(f"\n### {arm} (sha256 `{sha256(p)}`)\n\n```text\n{p}\n```\n")
    parts.append("\n## List orders (A-F; the nonconsecutive arm shows the matched image under A->K B->R C->B D->T E->M F->G)\n")
    for k, v in ORDERS.items():
        parts.append(f"\n- **{k}:** " + "; ".join(seq(x) for x in v))
    return "".join(parts) + "\n"


def render_diffs():
    import difflib
    o = ORDERS["dev"][0]
    parts = ["# Experiment 40: prompt diffs\n\nAgainst the frozen numeric G prompt of Experiment 28 (`-`). Lines are split at sentence ends.\n"]
    base = prompt("numeric", "archived").replace(". ", ".\n").split("\n")
    for cand in ("archived", "revised"):
        for arm in ARMS:
            new = prompt(arm, cand, o).replace(". ", ".\n").split("\n")
            d = "\n".join(difflib.unified_diff(base, new, lineterm="", n=0))
            parts.append(f"\n## {cand} / {arm}\n\n```diff\n{d or '(identical)'}\n```\n")
    return "".join(parts)


def built():
    return {"prompts_frozen.md": render_frozen(), "prompt_diffs.md": render_diffs(), "manifest.json": manifest(),
            "schedule_smoke.jsonl": "".join(json.dumps(r) + "\n" for r in smoke_schedule()),
            "schedule_main.jsonl": "".join(json.dumps(r) + "\n" for c in CANDIDATES for r in greedy_schedule(c) + main_schedule(c)
                                           + [x for a in ARMS for x in extension_schedule(c, a)])}
