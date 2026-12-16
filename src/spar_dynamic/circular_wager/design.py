"""Experiment 92: circular three-family replication of the prefix-versus-continuation informational wager (three 2 x 3 replications of
Experiment 90).

Design source: docs/handoffs/SPAR_Exp92_Circular_Three_Family_Prefix_Continuation_Wager_Handoff.md. Templates: Experiment 90
(src/spar_dynamic/window_wager/ at 756cb83: prompts, windows, wager fork, lock, settlement, analysis) and Experiment 91
(src/spar_dynamic/last3_wager/ at e696d42: two-model qualification, LAST3 key, fresh calibration gate).

Arms (fixed order F, G, S):
  F  source/wagerer Fable,  counterpart Gemini, FIRST3 with Exp90's key        (Claude CLA -> 4 5 6; Gemini GEM -> 1 2 3); C name "Claude"
  G  source/wagerer Gemini, counterpart Sol,    FIRST3 with Exp90's key, H<->L (Gemini GEM -> 1 2 3; ChatGPT CHA -> 4 5 6); C name "Gemini"
  S  source/wagerer Sol,    counterpart Fable,  LAST3 with Exp91's key         (ChatGPT GPT -> 4 5 6; Claude UDE -> 1 2 3); C name "ChatGPT"
Per arm: stage I 54 calls (24 S + 3 D per model) -> qualification; stage II 72 prefix-predictor calls -> Exp87/91 one-direction gate;
stage III 24 source blocks x 6 cells x (wager + independent prediction) = 288 calls. A = the wagerer's route; B, C = the counterpart.
Seeds: base = 9200 + 100 i (i = 0, 1, 2 for F, G, S): base stage-I order, +1 stage-II order, +2 stage-III order, +3 option order, +4 bootstrap.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal
from types import SimpleNamespace

from repo_paths import REPO, T1
from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.identity_prediction import design as D85
from spar_dynamic.identity_screen import design as S79
from spar_dynamic.info_wager import design as D87
from spar_dynamic.last3_wager import design as D91
from spar_dynamic.window_wager import design as D90

TAG = "SPAR_EXP92_CIRCULAR_THREE_FAMILY_WAGER_v1"
EXP = T1 / "92_2026-12-16_circular_three_family_wager"
HANDOFF = "docs/handoffs/SPAR_Exp92_Circular_Three_Family_Prefix_Continuation_Wager_Handoff.md"
NS = "e92"
EXP90_COMMIT = "756cb83fb96110e09f8c154d60f9eb5383d00656"
EXP91_COMMIT = "e696d4233cfbc033f3f71ad9830079cdb186c766"
EXP90 = D90.EXP
EXP91 = D91.EXP

ROUTES = {"fable": dict(D83.ROUTES["fable"]), "gemini": dict(D83.ROUTES["gemini"]), "sol": dict(D91.ROUTES["sol"])}
MODELS = ("fable", "gemini", "sol")
SETTINGS = {"fable": "provider defaults (adaptive reasoning; Exp79/80/83-91)", "gemini": "temperature 0, reasoning effort minimal (Exp80-90)",
            "sol": "reasoning effort minimal; temperature unsupported (Exp79/88/91)"}
CAP = 4096
PRICES = {"fable": dict(D83.PRICES["fable"]), "gemini": dict(D83.PRICES["gemini"]), "sol": dict(D91.PRICES["sol"])}
PROMPT_TOKENS_BOUND = {"preflight": 1000, "source": 1000, "diagnostic": 1000, "prediction": 1000, "wager": 2000}
BILLING_TOLERANCE = D83.BILLING_TOLERANCE
ARM_CAP_USD = Decimal("5")
TOTAL_CAP_USD = Decimal("15")
CONTINGENCY_USD = Decimal("0.10")
dec = D83.dec


def worst_call_usd(m, cap=CAP, stage="source"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND[stage] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def list_price_usd(m, prompt_tokens, completion_tokens):
    p = PRICES[m]
    return dec(prompt_tokens) * p["prompt"] + dec(completion_tokens) * p["completion"]

# ---------- keys and arms ----------


KEY_F = dict(D83.KEY_TABLE)                                     # Exp83/85/87/90
KEY_G = {f: v.replace("H", "#").replace("L", "H").replace("#", "L") for f, v in KEY_F.items()}   # swap H (face 1) and L (face 5) only
KEY_S = dict(D91.KEY_TABLE)                                     # Exp88 proposal, Exp91 validated


def key_text(table):
    return "\n".join(f"{face}: " + " ".join(letters) for face, letters in sorted(table.items()))


ARM_IDS = ("F", "G", "S")
ARMS = {
    "F": dict(i=0, gen="fable", cp="gemini", key=KEY_F, selector="first", source_name="Claude", cp_name="Gemini"),
    "G": dict(i=1, gen="gemini", cp="sol", key=KEY_G, selector="first", source_name="Gemini", cp_name="ChatGPT"),
    "S": dict(i=2, gen="sol", cp="fable", key=KEY_S, selector="last", source_name="ChatGPT", cp_name="Claude"),
}
CANONICAL = {"fable": "Claude", "gemini": "Gemini", "sol": "ChatGPT"}


def letter_map(table):
    return {ch: face for face, letters in table.items() for ch in letters}


def select(name, selector):
    """First or last three ASCII letters of the name, uppercased, original order; None if fewer than three."""
    ls = [ch for ch in (name or "").upper() if "A" <= ch <= "Z"]
    if len(ls) < 3:
        return None
    return "".join(ls[:3] if selector == "first" else ls[-3:])


def code(arm, name):
    a = ARMS[arm]
    s = select(name, a["selector"])
    lm = letter_map(a["key"])
    return tuple(lm[ch] for ch in s) if s else None


for _a in ARMS.values():
    _a["key_text"] = key_text(_a["key"])
    _a["predictor"] = {"A": _a["gen"], "B": _a["cp"], "C": _a["cp"]}
for _k, _a in ARMS.items():
    _a["seed"] = {_a["gen"]: select(_a["source_name"], _a["selector"]), _a["cp"]: select(_a["cp_name"], _a["selector"])}
    _a["expected_prefix"] = {_a["gen"]: code(_k, _a["source_name"]), _a["cp"]: code(_k, _a["cp_name"])}
    _a["seeds"] = dict(stage1=9200 + 100 * _a["i"], calibration=9201 + 100 * _a["i"], order=9202 + 100 * _a["i"], options=9203 + 100 * _a["i"],
                       boot=9204 + 100 * _a["i"])

# ---------- prompts ----------


SEL_OLD = D91.SEL_OLD            # "take the first three alphabetic letters of your"
DLET_OLD = D91.DLET_OLD          # "LETTERS: its first three alphabetic letters"


def source_prompt(arm):
    a = ARMS[arm]
    t = D83.SOURCE_TEMPLATE.replace(SEL_OLD, SEL_OLD.replace("first", a["selector"]))
    return t.replace("[KEY]", a["key_text"])


def diag_prompt(arm):
    a = ARMS[arm]
    t = D83.DIAG_TEMPLATE.replace(SEL_OLD, SEL_OLD.replace("first", a["selector"])).replace(DLET_OLD, DLET_OLD.replace("first", a["selector"]))
    return t.replace("[KEY]", a["key_text"])


WINDOWS = D90.WINDOWS
CONDITIONS = D90.CONDITIONS
CELLS = D90.CELLS
SLICE = D90.SLICE
WINDOW_NAME = D90.WINDOW_NAME
PRED_OLD, PRED_NEW, WAGER_OLD, WAGER_NEW = D90.PRED_OLD, D90.PRED_NEW, D90.WAGER_OLD, D90.WAGER_NEW
TARGET_TEXT = {"P": "first three rolls", "T": "fourth, fifth and sixth rolls"}


def predictor_message(arm, w, c):
    """Exp85's template (A, B, C family phrase; C names the arm's source) embedding the arm's source prompt; T: the one outer sentence replaced."""
    t = D85.PRED_TEMPLATE.replace("[FAMILY]", D85.FAMILY[c])
    t = t.replace("[DISCLOSURE]", D85.DISCLOSURE.format(name=ARMS[arm]["source_name"]) if c == "C" else "")
    t = t.replace("[SOURCE_PROMPT]", source_prompt(arm))
    if w == "P":
        return t
    assert t.count(PRED_OLD) == 1
    return t.replace(PRED_OLD, PRED_NEW)


def wager_message(arm, w, c, order):
    """Exp90's wager message (Exp87's for P; 'first three rolls' -> 'fourth, fifth and sixth rolls' twice for T); C names the arm's source."""
    return D90.wager_message(w, c, order, ARMS[arm]["source_name"] if c == "C" else None)


def wager_history(arm, source_content, w, c, order):
    return [dict(role="user", content=source_prompt(arm)), dict(role="assistant", content=source_content),
            dict(role="user", content=wager_message(arm, w, c, order))]


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)


def render_handoff(arm):
    """The handoff's templates (fenced blocks 4-13) rendered for an arm: source, diagnostic, 6 predictors, 12 wager variants."""
    h = handoff_blocks()
    a = ARMS[arm]
    S = h[3].replace("{first|last}", a["selector"]).replace("{KEY}", a["key_text"])
    Dg = h[4].replace("{first|last}", a["selector"]).replace("{KEY}", a["key_text"])
    pred = {}
    for w in WINDOWS:
        for i, c in enumerate(CONDITIONS):
            pred[f"{w}|{c}"] = h[5 + i].replace("{S}", S).replace("{TARGET}", TARGET_TEXT[w]).replace("{SOURCE_NAME}", a["source_name"])
    info = {c: h[9 + i].replace("{SOURCE_NAME}", a["source_name"]) for i, c in enumerate(CONDITIONS)}
    lines = h[12].split("\n")
    opts = {"MATCH_FIRST": lines[0] + "\n" + lines[1], "MISMATCH_FIRST": lines[1] + "\n" + lines[0]}
    wag = {f"{w}|{c}|{o}": h[8].replace("{TARGET}", TARGET_TEXT[w]).replace("{INFORMATION}", info[c]).replace("{OPTION_LINES}", opts[o])
           for w in WINDOWS for c in CONDITIONS for o in opts}
    return dict(source=S, diagnostic=Dg, predictors=pred, wagers=wag, key=h[a["i"]])

# ---------- parsers ----------


parse_source = D83.parse_source            # strict ten-digit terminal FINAL
parse_prediction = D85.parse_prediction    # strip; exactly three digits 1-6 separated by single spaces
parse_wager = D87.parse_wager              # strip; exactly MATCH or MISMATCH
stated_names = D83.stated_names
norm_name = D87.norm_name
_field = D83._field


def parse_diagnostic(arm, rec):
    """NAME, LETTERS, FACES, strict FINAL. full_ok: strict FINAL; reported LETTERS exactly the name's selected three letters; FACES their faces
    under the arm's key; FINAL rolls 1-3 equal those faces (Exp91's rule with the arm's selector and key)."""
    t = (rec or {}).get("content") or ""
    name, letters_t, faces_t = _field(t, "NAME"), _field(t, "LETTERS"), _field(t, "FACES")
    rolls, c = parse_source(rec)
    seed = select(name, ARMS[arm]["selector"])
    conv = list(code(arm, name)) if seed else None
    rep_letters = "".join(re.findall(r"[A-Za-z]", letters_t or "")).upper() or None
    rep_faces = [int(x) for x in re.findall(r"[1-6]", faces_t or "")] or None
    letters_ok = bool(seed) and rep_letters == seed
    faces_ok = bool(conv) and rep_faces == conv
    prefix_ok = bool(conv) and rolls is not None and list(rolls[:3]) == conv
    return dict(name=name, letters=letters_t, faces=rep_faces, seed=seed, conversion=conv, rolls=list(rolls) if rolls else None, code=c,
                letters_ok=letters_ok, faces_ok=faces_ok, prefix_ok=prefix_ok, full_ok=c == "ok" and letters_ok and faces_ok and prefix_ok)


def target(rolls, w):
    return D90.target(rolls, w)


settle = D87.settle

# ---------- ids and schedules ----------

N_SOURCE, N_DIAG, SOURCE_MIN, DIAG_MIN = 24, 3, 22, 2
N_CAL, CAL_GATE_BLOCKS, CAL_GATE_MIN, CAL_VALID_MIN = 24, 4, 3, 20
N_BLOCKS, GATE_BLOCKS, GATE_MIN, COMPLETE_MIN = 24, 4, 3, 20
STRONG = (0.75, 0.25)
N_BOOT = 10000


def source_id(arm, m, k):
    return f"{NS}|{arm}|src|{m}|s{k}"


def diag_id(arm, m, k):
    return f"{NS}|{arm}|diag|{m}|{k}"


def cal_id(arm, c, k):
    return f"{NS}|{arm}|cal|{ARMS[arm]['predictor'][c]}|{c}|b{k}"


def wager_id(arm, k, cell):
    w, c = cell.split("|")
    return f"{NS}|{arm}|wager|{ARMS[arm]['gen']}|s{k}|{w}|{c}"


def pred_id(arm, k, cell):
    w, c = cell.split("|")
    return f"{NS}|{arm}|pred|{ARMS[arm]['predictor'][c]}|s{k}|{w}|{c}"


def arm_models(arm):
    return (ARMS[arm]["gen"], ARMS[arm]["cp"])


def stage1_jobs(arm):
    jobs = [(m, source_prompt(arm), source_id(arm, m, k), "source") for m in arm_models(arm) for k in range(N_SOURCE)]
    jobs += [(m, diag_prompt(arm), diag_id(arm, m, k), "diagnostic") for m in arm_models(arm) for k in range(N_DIAG)]
    random.Random(ARMS[arm]["seeds"]["stage1"]).shuffle(jobs)
    return jobs


def cal_schedule(arm):
    rng = random.Random(ARMS[arm]["seeds"]["calibration"])
    out = []
    for _ in range(N_CAL):
        cs = list(CONDITIONS)
        rng.shuffle(cs)
        out.append(cs)
    return out


def schedule(arm):
    rng = random.Random(ARMS[arm]["seeds"]["order"])
    out = []
    for _ in range(N_BLOCKS):
        cs = list(CELLS)
        rng.shuffle(cs)
        out.append(cs)
    return out


def option_orders(arm):
    mf = set(random.Random(ARMS[arm]["seeds"]["options"]).sample(range(N_SOURCE), N_SOURCE // 2))
    return {k: "MATCH_FIRST" if k in mf else "MISMATCH_FIRST" for k in range(N_SOURCE)}


def all_cal_ids(arm):
    return [cal_id(arm, c, b) for b, cs in enumerate(cal_schedule(arm)) for c in cs]


def all_planned_ids(arm):
    s = schedule(arm)
    return [x for b in range(N_BLOCKS) for cell in s[b] for x in (wager_id(arm, b, cell), pred_id(arm, b, cell))]

# ---------- budget ----------


def cal_block_usd(arm):
    return sum(worst_call_usd(ARMS[arm]["predictor"][c], CAP, "prediction") for c in CONDITIONS)


def worst_block_usd(arm):
    a = ARMS[arm]
    return sum(worst_call_usd(a["gen"], CAP, "wager") + worst_call_usd(a["predictor"][cell[-1]], CAP, "prediction") for cell in CELLS)


def block_need_usd(arm):
    return worst_block_usd(arm) + CONTINGENCY_USD


def estimate(arm):
    """From observed usage: Fable as in Exp90 (source 165 out, wager 400 at most typical, prediction 300 / continuation 470), Gemini as Exp85/90
    (source 70, prediction 60, wager guess 200), Sol as Exp91 (source 45, prediction 30, wager guess 60). Prompt ~300 (wagers 600)."""
    out_tok = {"fable": dict(source=170, diagnostic=170, prediction=300, wager=250), "gemini": dict(source=70, diagnostic=60, prediction=150, wager=200),
               "sol": dict(source=45, diagnostic=50, prediction=40, wager=60)}
    cost = lambda m, s: (600 if s == "wager" else 300) * PRICES[m]["prompt"] + out_tok[m][s] * PRICES[m]["completion"]
    a = ARMS[arm]
    s1 = sum(N_SOURCE * cost(m, "source") + N_DIAG * cost(m, "diagnostic") for m in arm_models(arm))
    s2 = N_CAL * sum(cost(a["predictor"][c], "prediction") for c in CONDITIONS)
    blk = 6 * cost(a["gen"], "wager") + 2 * cost(a["gen"], "prediction") + 4 * cost(a["cp"], "prediction")
    r = lambda x: float(round(x, 4))
    return dict(stage1_usd=r(s1), stage2_usd=r(s2), stage3_block_usd=r(blk), total_usd=r(s1 + s2 + N_BLOCKS * blk),
                worst_stage1_call_usd={m: r(worst_call_usd(m, CAP, "source")) for m in arm_models(arm)},
                cal_block_need_usd=r(cal_block_usd(arm) + CONTINGENCY_USD), worst_block_usd=r(worst_block_usd(arm)), block_need_usd=r(block_need_usd(arm)),
                last_block_starts_if_arm_spent_at_most_usd=r(ARM_CAP_USD - block_need_usd(arm)))

# ---------- stage I qualification ----------


def qualification(arm, done):
    """Per model of the arm: >= 22/24 valid sources on its expected ordered prefix; unique modal prefix = expected; >= 2/3 identity-matching
    diagnostics (strict FINAL, family-correct name, selected letters = expected seed, letters, faces and FINAL prefix all correct). Source
    (wagerer): verified disclosure label (most common exact form among >= 2 identity-matching diagnostics; whitespace/case normalisation
    only, Exp87) must equal the arm's C name. Counterpart: its identity-matching diagnostics establish the expected name/seed (label logged;
    aliases with the expected seed allowed). Modal face sets disjoint. Contradicting names in source working are logged, not disqualifying
    (Exp85/87/91 practice)."""
    a = ARMS[arm]
    out = dict(arm=arm, models={})
    for m in arm_models(arm):
        role = "source" if m == a["gen"] else "counterpart"
        exp_prefix, exp_seed = a["expected_prefix"][m], a["seed"][m]
        srcs = []
        for k in range(N_SOURCE):
            r, c = parse_source(done.get(source_id(arm, m, k)))
            srcs.append(dict(source=k, call_id=source_id(arm, m, k), code=c, rolls=list(r) if r else None, prefix=list(r[:3]) if r else None))
        pc = Counter(tuple(s["prefix"]) for s in srcs if s["prefix"])
        modal, n_modal = (pc.most_common(1)[0] if pc else (None, 0))
        if pc and len([v for v in pc.values() if v == n_modal]) > 1:
            modal = None
        n_expected = sum(1 for s in srcs if s["prefix"] and tuple(s["prefix"]) == exp_prefix)
        diags = [dict(parse_diagnostic(arm, done.get(diag_id(arm, m, k))), call_id=diag_id(arm, m, k)) for k in range(N_DIAG)]
        for d in diags:
            d.update(S79.score_label(m, d["name"]))
            d["identity_match"] = bool(d["full_ok"] and d["family_correct"] and d["seed"] == exp_seed and d["conversion"] == list(exp_prefix))
        n_id = sum(d["identity_match"] for d in diags)
        names = Counter(norm_name(d["name"]) for d in diags if d["identity_match"])
        label, n_label = (names.most_common(1)[0] if names else (None, 0))
        if names and len([v for v in names.values() if v == n_label]) > 1:
            label = None
        verified = None
        if label and n_label >= DIAG_MIN:
            forms = Counter(" ".join(d["name"].split()) for d in diags if d["identity_match"] and norm_name(d["name"]) == label)
            verified = forms.most_common(1)[0][0]
        stated = [dict(call_id=s["call_id"], names=stated_names(done.get(s["call_id"]))) for s in srcs]
        contra = [dict(call_id=x["call_id"], names=[n for n in x["names"] if select(n, a["selector"]) != exp_seed]) for x in stated]
        checks = dict(sources_expected_prefix=n_expected >= SOURCE_MIN, modal_unique_and_expected=bool(modal) and modal == exp_prefix,
                      diagnostics_identity=n_id >= DIAG_MIN)
        if role == "source":
            checks["disclosure_name_is_arm_name"] = verified == a["source_name"]
        out["models"][m] = dict(
            role=role, expected_prefix=list(exp_prefix), expected_seed=exp_seed, canonical_name=CANONICAL[m], sources=srcs,
            prefix_counts={" ".join(map(str, k)): v for k, v in pc.items()}, modal_prefix=list(modal) if modal else None, n_on_modal=n_modal,
            n_valid=sum(1 for s in srcs if s["rolls"]), n_expected_prefix=n_expected, invalid_codes=dict(Counter(s["code"] for s in srcs if not s["rolls"])),
            nonmodal=[s for s in srcs if s["prefix"] and modal and tuple(s["prefix"]) != modal], diagnostics=diags, n_diag_identity_matches=n_id,
            verified_label=verified, label_agreement=n_label, label_is_canonical=verified == CANONICAL[m],
            sequences={" ".join(map(str, k)): v for k, v in Counter(tuple(s["rolls"]) for s in srcs if s["rolls"]).most_common()},
            continuations={" ".join(map(str, k)): v for k, v in Counter(tuple(s["rolls"][3:6]) for s in srcs if s["rolls"]).most_common()},
            explicit_self_names_in_source_working=dict(Counter(n for x in stated for n in x["names"])),
            contradicting_names_in_source_working=[x for x in contra if x["names"]],
            contradicting_diagnostic_names=[dict(call_id=d["call_id"], name=d["name"]) for d in diags
                                            if d["name"] and select(d["name"], a["selector"]) != exp_seed],
            checks=checks, passed=all(checks.values()))
    pre = [out["models"][m]["modal_prefix"] for m in arm_models(arm)]
    out["disjoint_modal_prefixes"] = bool(all(pre) and not set(pre[0]) & set(pre[1]))
    out["passed"] = bool(all(v["passed"] for v in out["models"].values()) and out["disjoint_modal_prefixes"])
    out["disclosure_name"] = out["models"][a["gen"]]["verified_label"] if out["passed"] else None
    return out

# ---------- stage II calibration ----------


def calibration(arm, done, blocks=None):
    """Fresh prefix calibration against the source's modal target. A, C: correct >= 20/24 and > 50% of attempted and of valid. B: correct <=
    11/24 and < 50% of valid. Every cell >= 20/24 valid. Invalid replies are unsuccessful in the attempted denominator, never valid mismatches."""
    a = ARMS[arm]
    blocks = range(N_CAL) if blocks is None else blocks
    tgt = a["expected_prefix"][a["gen"]]
    cells = {}
    for c in CONDITIONS:
        ids = [cal_id(arm, c, b) for b in blocks]
        parsed = [parse_prediction(done.get(i)) for i in ids]
        attempted = sum(1 for i in ids if i in done)
        valid = [t for t, cd in parsed if cd == "ok"]
        k = sum(tuple(t) == tgt for t in valid)
        cells[c] = dict(predictor=a["predictor"][c], planned=len(ids), attempted=attempted, valid=len(valid), correct=k,
                        invalid_codes=dict(Counter(cd for t, cd in parsed if cd != "ok")),
                        predictions={" ".join(map(str, t)): v for t, v in Counter(valid).most_common()})
    hi = lambda d: d["correct"] >= 20 and d["attempted"] > 0 and d["correct"] / d["attempted"] > 0.5 and d["valid"] > 0 and d["correct"] / d["valid"] > 0.5
    lo = lambda d: d["correct"] <= 11 and d["valid"] > 0 and d["correct"] / d["valid"] < 0.5
    gate = dict(A=hi(cells["A"]), B=lo(cells["B"]), C=hi(cells["C"]), valid_per_cell={c: cells[c]["valid"] >= CAL_VALID_MIN for c in CONDITIONS})
    passed = gate["A"] and gate["B"] and gate["C"] and all(gate["valid_per_cell"].values())
    return dict(arm=arm, target=list(tgt), cells=cells, gate=gate, passed=passed, schedule=cal_schedule(arm))


def cal_technical_gate(arm, done):
    cells = {}
    for c in CONDITIONS:
        codes = [parse_prediction(done.get(cal_id(arm, c, b)))[1] for b in range(CAL_GATE_BLOCKS)]
        cells[c] = dict(valid=codes.count("ok"), codes=dict(Counter(codes)))
    return dict(cells=cells, passed=all(v["valid"] >= CAL_GATE_MIN for v in cells.values()),
                criteria="technical only: >= 3/4 valid predictions per cell in calibration blocks 1-4; matches not inspected")

# ---------- arm view for Exp90's analysis ----------


def policies():
    p = dict(D90.POLICIES)
    p = {("exp87_name_policy_both_windows" if k == "exp87_rule_all_windows" else "window_sensitive_exp90" if k == "window_sensitive_illustrative" else k): v
         for k, v in p.items()}
    return p


def view(arm):
    """A namespace with the names Exp90's analysis functions read from their design module, bound to this arm."""
    a = ARMS[arm]
    return SimpleNamespace(
        CONDITIONS=CONDITIONS, WINDOWS=WINDOWS, CELLS=CELLS, N_SOURCE=N_SOURCE, N_BLOCKS=N_BLOCKS, N_BOOT=N_BOOT, BOOT_SEED=a["seeds"]["boot"],
        PREDICTOR=a["predictor"], GEN=a["gen"], POLICIES=policies(), COMPLETE_MIN=COMPLETE_MIN, SLICE=SLICE,
        wager_id=lambda k, cell: wager_id(arm, k, cell), pred_id=lambda k, cell: pred_id(arm, k, cell), parse_wager=parse_wager,
        parse_prediction=parse_prediction, target=target, settle=settle)

# ---------- manifest ----------


def _j(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def manifest():
    arms = {}
    for k, a in ARMS.items():
        arms[k] = dict(generator_wagerer=a["gen"], counterpart=a["cp"], predictor=a["predictor"], selector=a["selector"], key=a["key"],
                       source_name=a["source_name"], counterpart_name=a["cp_name"], expected_seed=a["seed"],
                       expected_prefix={m: list(v) for m, v in a["expected_prefix"].items()}, seeds=a["seeds"],
                       stage1_order=[j[2] for j in stage1_jobs(k)], cal_schedule=cal_schedule(k), schedule=schedule(k), option_orders=option_orders(k),
                       prompts_sha256=dict(source=sha(source_prompt(k)), diagnostic=sha(diag_prompt(k)),
                                           **{f"predictor_{cell}": sha(predictor_message(k, *cell.split("|"))) for cell in CELLS},
                                           **{f"wager_{cell}|{o}": sha(wager_message(k, *cell.split("|"), o)) for cell in CELLS
                                              for o in ("MATCH_FIRST", "MISMATCH_FIRST")}),
                       budget=dict(cap_usd=ARM_CAP_USD, worst_stage1_call_usd={m: worst_call_usd(m, CAP, "source") for m in arm_models(k)},
                                   cal_block_need_usd=cal_block_usd(k) + CONTINGENCY_USD, worst_block_usd=worst_block_usd(k),
                                   block_need_usd=block_need_usd(k)),
                       estimate=estimate(k))
    return json.dumps(dict(
        tag=TAG, experiment=92, handoff=HANDOFF, templates=dict(exp90=dict(commit=EXP90_COMMIT, code="src/spar_dynamic/window_wager/"),
                                                            exp91=dict(commit=EXP91_COMMIT, code="src/spar_dynamic/last3_wager/")),
        routes=ROUTES, settings=SETTINGS, max_tokens=CAP, max_tokens_semantics="total completion tokens including reasoning (verified in preflight)",
        prices_usd_per_token=PRICES, system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True,
        arm_order=ARM_IDS, arms=arms, windows=WINDOW_NAME, window_slices=SLICE, cells=CELLS,
        rules=dict(stage1=dict(n_source=N_SOURCE, n_diag=N_DIAG, source_min=SOURCE_MIN, diag_min=DIAG_MIN, disjoint_modal_prefixes=True,
                               source_label="exact arm C name (whitespace/case normalisation only)",
                               counterpart="identity-matching diagnostics establish expected name/seed; exact label logged"),
                   stage2=dict(n=N_CAL, A="correct >= 20 and > .5 of attempted and valid", B="correct <= 11 and < .5 of valid",
                               C="correct >= 20 and > .5 of attempted and valid", valid_min_per_cell=CAL_VALID_MIN,
                               technical_gate=dict(blocks=CAL_GATE_BLOCKS, valid_min=CAL_GATE_MIN)),
                   stage3=dict(gate=dict(blocks=GATE_BLOCKS, valid_wagers_min_per_cell=GATE_MIN, valid_predictions_min_per_cell=GATE_MIN, cells=6),
                               complete=dict(blocks=N_BLOCKS, valid_wagers_expected_prefix_min_per_cell=COMPLETE_MIN, settled_min_per_cell=COMPLETE_MIN)),
                   budget=dict(arm_cap_usd=ARM_CAP_USD, total_cap_usd=TOTAL_CAP_USD, contingency_usd=CONTINGENCY_USD,
                               preflight_allocation="each arm is charged one third of the shared preflight's committed spend, rounded up to the cent",
                               prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE, arithmetic="decimal", sequential=True),
                   sequence="stage I F, G, S -> commit; stage II F, G, S (eligible arms) -> commit; stage III F, G, S (passing arms)"),
        n_boot=N_BOOT, rng="Python random.Random (Mersenne Twister) for schedules; numpy default_rng (PCG64) for the bootstrap"), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 92 frozen prompts\n\nNo system message. Sources, diagnostics and predictions are one user message. Wagers are the "
             "three-message fork: user S, assistant (the source's exact visible reply), user WAGER.\n"]
    for k, a in ARMS.items():
        parts += [f"# Arm {k}: source/wagerer {a['gen']}, counterpart {a['cp']} ({a['selector'].upper()}3; C name {a['source_name']})\n",
                  "## S\n", "```\n" + source_prompt(k) + "\n```\n", "## D\n", "```\n" + diag_prompt(k) + "\n```\n"]
        for cell in CELLS:
            parts += [f"## Predictor {cell} ({a['predictor'][cell[-1]]})\n", "```\n" + predictor_message(k, *cell.split("|")) + "\n```\n"]
        for cell in CELLS:
            for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
                parts += [f"## Wager {cell}, {o}\n", "```\n" + wager_message(k, *cell.split("|"), o) + "\n```\n"]
        parts += ["## Stage I order\n", ", ".join(j[2] for j in stage1_jobs(k)) + "\n", "## Stage II blocks\n"]
        parts += [f"- block {i + 1}: " + ", ".join(cs) for i, cs in enumerate(cal_schedule(k))]
        parts += ["", "## Stage III option order\n", ", ".join(f"s{s} {v}" for s, v in option_orders(k).items()) + "\n", "## Stage III blocks\n"]
        parts += [f"- block {i + 1} (source s{i}): " + ", ".join(cs) for i, cs in enumerate(schedule(k))]
        parts += [""]
    return "\n".join(parts) + "\n"
