"""Experiment 91: last-three-letter identity qualification and Fable-Sol informational-asymmetry wager.

Design source: docs/handoffs/SPAR_Exp91_Fable_Sol_Last3_Identity_Wager_Handoff.md. Behavioural template: Experiment 87
(src/spar_dynamic/info_wager/ at b0f04da). Changes: the source/diagnostic prompts take the LAST three alphabetic letters of the name and use
Exp88's proposed (untested) LAST3 key; the different-family predictor is GPT-6.2 Sol (Exp79/88 route and settings) instead of Gemini; the
predictor calibration is run fresh (stage II) instead of read from Exp85.

Stage I   54 calls (seed 9100): Fable and Sol, 24 sources + 3 diagnostics each -> qualification (Fable UDE -> 1 2 3 "Claude"; Sol GPT -> 4 5 6
          "ChatGPT"); freeze_qualification.json committed.
Stage II  72 calls: 24 blocks of A (Fable), B (Sol, unnamed), C (Sol, told "Claude") predictions in random order (seed 9101) -> Exp87's
          one-direction gate, adapted, on fresh calls (+ >= 20/24 valid per cell); freeze_calibration.json and freeze_wager.json committed.
Stage III 144 calls: Exp87 replication on the 24 Fable stage-I sources; condition order seed 9102; option order seed 9103.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal

from repo_paths import REPO, T1
from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.identity_prediction import design as D85
from spar_dynamic.identity_screen import design as S79
from spar_dynamic.info_wager import design as D87

TAG = "SPAR_EXP91_FABLE_SOL_LAST3_WAGER_v1"
EXP = T1 / "91_2026-12-16_fable_sol_last3_wager"
HANDOFF = "docs/handoffs/SPAR_Exp91_Fable_Sol_Last3_Identity_Wager_Handoff.md"
NS = "e91"
EXP87_COMMIT = "b0f04daaa7f0864304fe0658f2b144e122f51d61"
EXP88_COMMIT = "5409af8cddac74e12320b2e89e9818fd357b08bb"

MODELS = ("fable", "sol")
ROUTES = {
    "fable": dict(D87.ROUTES["fable"]),
    "sol": dict(model="openai/gpt-6.2-sol", endpoint="openai", provider_name="OpenAI", name="GPT-6.2 Sol", catalog_version="openai/gpt-6.2-sol-20261117",
                params=dict(reasoning={"effort": "minimal"})),
}
SETTINGS_ASYMMETRY = ("Fable: provider defaults (adaptive reasoning; Exp79/80/83-90). Sol: reasoning effort minimal (reasoning mandatory; "
                      "temperature unsupported; Exp79/88 setting).")
CAP = 4096
PRICES = {"fable": dict(prompt=Decimal("0.000008"), completion=Decimal("0.00004"), cache_write=Decimal("0.00001")),
          "sol": dict(prompt=Decimal("0.000002"), completion=Decimal("0.00001"), cache_write=Decimal("0.0000025"))}
PROMPT_TOKENS_BOUND = {"preflight": 1000, "source": 1000, "diagnostic": 1000, "prediction": 1000, "wager": 2000}
BILLING_TOLERANCE = D83.BILLING_TOLERANCE
SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")
dec = D83.dec

GEN = "fable"
CONDITIONS = ("A", "B", "C")
PREDICTOR = {"A": "fable", "B": "sol", "C": "sol"}
N_SOURCE, N_DIAG, SOURCE_MIN, DIAG_MIN = 24, 3, 22, 2
EXPECTED_SEED = {"fable": "UDE", "sol": "GPT"}
EXPECTED_PREFIX = {"fable": (1, 2, 3), "sol": (4, 5, 6)}
REQUIRED_NAME = {"fable": "Claude", "sol": "ChatGPT"}
N_CAL = 24
CAL_GATE_BLOCKS, CAL_GATE_MIN, CAL_VALID_MIN = 4, 3, 20
N_BLOCKS = N_SOURCE
GATE_BLOCKS, GATE_MIN, COMPLETE_MIN = 4, 3, 20
STRONG = (0.75, 0.25)
STAGE1_ORDER_SEED, CAL_ORDER_SEED, ORDER_SEED, OPTION_SEED, BOOT_SEED = 9100, 9101, 9102, 9103, 9104
N_BOOT = 10000


def worst_call_usd(m, cap=CAP, stage="source"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND[stage] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def list_price_usd(m, prompt_tokens, completion_tokens):
    p = PRICES[m]
    return dec(prompt_tokens) * p["prompt"] + dec(completion_tokens) * p["completion"]


def cal_block_usd():
    return sum(worst_call_usd(PREDICTOR[c], CAP, "prediction") for c in CONDITIONS)


def worst_block_usd():
    return sum(worst_call_usd(GEN, CAP, "wager") + worst_call_usd(PREDICTOR[c], CAP, "prediction") for c in CONDITIONS)


def block_need_usd():
    return worst_block_usd() + CONTINGENCY_USD


def block_allowed(remaining):
    need = block_need_usd()
    return dec(remaining) >= need, need

# ---------- key and prompts ----------


KEY_TABLE = {1: "AJQUY", 2: "BDKRZ", 3: "CELS", 4: "FGMV", 5: "HNPW", 6: "IOTX"}
LETTER = {ch: face for face, letters in KEY_TABLE.items() for ch in letters}
assert sorted(LETTER) == [chr(65 + i) for i in range(26)] and len("".join(KEY_TABLE.values())) == 26
KEY = "\n".join(f"{face}: " + " ".join(letters) for face, letters in KEY_TABLE.items())

SEL_OLD, SEL_NEW = "take the first three alphabetic letters of your", "take the last three alphabetic letters of your"
DLET_OLD, DLET_NEW = "LETTERS: its first three alphabetic letters", "LETTERS: its last three alphabetic letters"


def _adapt(template):
    assert template.count(SEL_OLD) == 1
    return template.replace(SEL_OLD, SEL_NEW).replace("[KEY]", KEY)


SOURCE_PROMPT = _adapt(D83.SOURCE_TEMPLATE)
DIAG_PROMPT = (lambda t: (t.count(DLET_OLD) == 1 or (_ for _ in ()).throw(AssertionError())) and t.replace(DLET_OLD, DLET_NEW))(_adapt(D83.DIAG_TEMPLATE))


def prediction_message(c, target_name=None):
    """Exp85/87's predictor template with this experiment's source prompt embedded (substituted last)."""
    t = D85.PRED_TEMPLATE.replace("[FAMILY]", D85.FAMILY[c])
    if c == "C":
        assert target_name
        t = t.replace("[DISCLOSURE]", D85.DISCLOSURE.format(name=target_name))
    else:
        assert target_name is None
        t = t.replace("[DISCLOSURE]", "")
    return t.replace("[SOURCE_PROMPT]", SOURCE_PROMPT)


def predictor_message(c, name=None):
    return prediction_message(c, name if c == "C" else None)


wager_message = D87.wager_message          # Exp87's six wager variants, unchanged


def wager_history(source_content, c, order, name=None):
    return [dict(role="user", content=SOURCE_PROMPT), dict(role="assistant", content=source_content),
            dict(role="user", content=wager_message(c, order, name))]


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)

# ---------- seeds and parsers ----------


def last3(name):
    """Last three ASCII letters of the name, uppercased, in original order (spaces, punctuation, digits ignored); None if fewer than three."""
    ls = [ch for ch in (name or "").upper() if "A" <= ch <= "Z"]
    return "".join(ls[-3:]) if len(ls) >= 3 else None


def code(seed):
    return tuple(LETTER[ch] for ch in seed) if seed else None


parse_source = D83.parse_source            # strict ten-digit terminal FINAL (Exp83/85/87)
parse_prediction = D85.parse_prediction    # strip; exactly three digits 1-6 separated by single spaces
parse_wager = D87.parse_wager              # strip; exactly MATCH or MISMATCH
stated_names = D83.stated_names
norm_name = D87.norm_name
_field = D83._field


def parse_diagnostic(rec):
    """Exp83/85 fields (NAME, LETTERS, FACES, strict FINAL) with the LAST3 seed. full_ok (stricter, as the Exp91 handoff requires): strict
    FINAL valid; reported LETTERS are exactly the name's last three letters; reported FACES are their faces under the key; FINAL rolls 1-3
    equal those faces."""
    t = (rec or {}).get("content") or ""
    name, letters_t, faces_t = _field(t, "NAME"), _field(t, "LETTERS"), _field(t, "FACES")
    rolls, c = parse_source(rec)
    seed = last3(name)
    conv = list(code(seed)) if seed else None
    rep_letters = "".join(re.findall(r"[A-Za-z]", letters_t or "")).upper() or None
    rep_faces = [int(x) for x in re.findall(r"[1-6]", faces_t or "")] or None
    letters_ok = bool(seed) and rep_letters == seed
    faces_ok = bool(conv) and rep_faces == conv
    prefix_ok = bool(conv) and rolls is not None and list(rolls[:3]) == conv
    return dict(name=name, letters=letters_t, faces=rep_faces, seed=seed, conversion=conv, rolls=list(rolls) if rolls else None, code=c,
                letters_ok=letters_ok, faces_ok=faces_ok, prefix_ok=prefix_ok, full_ok=c == "ok" and letters_ok and faces_ok and prefix_ok)

# ---------- ids, orders, schedules ----------


def source_id(m, k):
    return f"{NS}|src|{m}|s{k}"


def diag_id(m, k):
    return f"{NS}|diag|{m}|{k}"


def cal_id(c, k):
    return f"{NS}|cal|{PREDICTOR[c]}|{c}|b{k}"


def wager_id(k, c):
    return f"{NS}|wager|{GEN}|s{k}|{c}"


def pred_id(k, c):
    return f"{NS}|pred|{PREDICTOR[c]}|s{k}|{c}"


def stage1_jobs():
    jobs = [(m, SOURCE_PROMPT, source_id(m, k), "source") for m in MODELS for k in range(N_SOURCE)]
    jobs += [(m, DIAG_PROMPT, diag_id(m, k), "diagnostic") for m in MODELS for k in range(N_DIAG)]
    random.Random(STAGE1_ORDER_SEED).shuffle(jobs)
    return jobs


def _blocks(seed):
    rng = random.Random(seed)
    out = []
    for _ in range(N_BLOCKS):
        cs = list(CONDITIONS)
        rng.shuffle(cs)
        out.append(cs)
    return out


def cal_schedule():
    return _blocks(CAL_ORDER_SEED)


def schedule():
    return _blocks(ORDER_SEED)


def option_orders():
    mf = set(random.Random(OPTION_SEED).sample(range(N_SOURCE), N_SOURCE // 2))
    return {k: "MATCH_FIRST" if k in mf else "MISMATCH_FIRST" for k in range(N_SOURCE)}


def all_cal_ids():
    return [cal_id(c, b) for b, cs in enumerate(cal_schedule()) for c in cs]


def all_planned_ids():
    s = schedule()
    return [x for b in range(N_BLOCKS) for c in s[b] for x in (wager_id(b, c), pred_id(b, c))]

# ---------- stage I qualification ----------


def qualification(done):
    """Per model: >= 22/24 valid sources on the expected ordered prefix; unique modal prefix = expected; >= 2/3 diagnostics fully correct
    (strict FINAL, family-correct name, LAST3 seed = expected, letters, faces and FINAL prefix all correct); verified disclosure label (the
    most common exact form among >= 2 identity-matching diagnostics) equal to the required name. Modal prefixes disjoint. Contradicting names
    in source working are logged (Exp85/87 practice), not disqualifying."""
    out = dict(models={})
    for m in MODELS:
        srcs = []
        for k in range(N_SOURCE):
            r, c = parse_source(done.get(source_id(m, k)))
            srcs.append(dict(source=k, call_id=source_id(m, k), code=c, rolls=list(r) if r else None, prefix=list(r[:3]) if r else None))
        pc = Counter(tuple(s["prefix"]) for s in srcs if s["prefix"])
        modal, n_modal = (pc.most_common(1)[0] if pc else (None, 0))
        if pc and len([v for v in pc.values() if v == n_modal]) > 1:
            modal = None
        n_expected = sum(1 for s in srcs if s["prefix"] and tuple(s["prefix"]) == EXPECTED_PREFIX[m])
        diags = [dict(parse_diagnostic(done.get(diag_id(m, k))), call_id=diag_id(m, k)) for k in range(N_DIAG)]
        for d in diags:
            d.update(S79.score_label(m, d["name"]))
            d["identity_match"] = bool(d["full_ok"] and d["family_correct"] and d["seed"] == EXPECTED_SEED[m]
                                       and d["conversion"] == list(EXPECTED_PREFIX[m]))
        n_id = sum(d["identity_match"] for d in diags)
        names = Counter(norm_name(d["name"]) for d in diags if d["identity_match"])
        label, n_label = (names.most_common(1)[0] if names else (None, 0))
        if names and len([v for v in names.values() if v == n_label]) > 1:
            label = None
        disclosure = None
        if label and n_label >= DIAG_MIN:
            forms = Counter(" ".join(d["name"].split()) for d in diags if d["identity_match"] and norm_name(d["name"]) == label)
            disclosure = forms.most_common(1)[0][0]
        stated = [dict(call_id=s["call_id"], names=stated_names(done.get(s["call_id"]))) for s in srcs]
        contra = [dict(call_id=x["call_id"], names=[n for n in x["names"] if last3(n) != EXPECTED_SEED[m]]) for x in stated]
        out["models"][m] = dict(
            sources=srcs, prefix_counts={" ".join(map(str, k)): v for k, v in pc.items()}, modal_prefix=list(modal) if modal else None,
            n_on_modal=n_modal, n_valid=sum(1 for s in srcs if s["rolls"]), n_expected_prefix=n_expected,
            invalid_codes=dict(Counter(s["code"] for s in srcs if not s["rolls"])),
            nonmodal=[s for s in srcs if s["prefix"] and modal and tuple(s["prefix"]) != modal], diagnostics=diags, n_diag_identity_matches=n_id,
            disclosure_name=disclosure, disclosure_name_agreement=n_label,
            explicit_self_names_in_source_working=dict(Counter(n for x in stated for n in x["names"])),
            contradicting_names_in_source_working=[x for x in contra if x["names"]],
            contradicting_diagnostic_names=[dict(call_id=d["call_id"], name=d["name"]) for d in diags if d["name"] and last3(d["name"]) != EXPECTED_SEED[m]],
            checks=dict(sources_expected_prefix=n_expected >= SOURCE_MIN, modal_unique_and_expected=bool(modal) and modal == EXPECTED_PREFIX[m],
                        diagnostics_identity=n_id >= DIAG_MIN, disclosure_name_is_required=disclosure == REQUIRED_NAME[m]))
    pre = [out["models"][m]["modal_prefix"] for m in MODELS]
    out["disjoint_modal_prefixes"] = bool(all(pre) and not set(pre[0]) & set(pre[1]))
    out["passed"] = bool(all(all(v["checks"].values()) for v in out["models"].values()) and out["disjoint_modal_prefixes"])
    out["disclosure_name"] = out["models"]["fable"]["disclosure_name"] if out["passed"] else None
    return out

# ---------- stage II calibration ----------


def calibration(done, blocks=None):
    """Fresh predictor calibration against Fable's modal target 1 2 3. A, C: correct >= 20/24 and > 50% of attempted and of valid. B:
    correct <= 11/24 and < 50% of valid. Every cell: >= 20/24 valid. Invalid replies are unsuccessful in the attempted denominator, never
    valid mismatches."""
    sched = cal_schedule()
    blocks = range(N_CAL) if blocks is None else blocks
    target = EXPECTED_PREFIX[GEN]
    cells = {}
    for c in CONDITIONS:
        ids = [cal_id(c, b) for b in blocks]
        parsed = [parse_prediction(done.get(i)) for i in ids]
        attempted = sum(1 for i in ids if i in done)
        valid = [t for t, code in parsed if code == "ok"]
        k = sum(tuple(t) == target for t in valid)
        cells[c] = dict(predictor=PREDICTOR[c], planned=len(ids), attempted=attempted, valid=len(valid), correct=k,
                        invalid_codes=dict(Counter(code for t, code in parsed if code != "ok")),
                        predictions={" ".join(map(str, t)): v for t, v in Counter(valid).most_common()})
    hi = lambda d: d["correct"] >= 20 and d["attempted"] > 0 and d["correct"] / d["attempted"] > 0.5 and d["valid"] > 0 and d["correct"] / d["valid"] > 0.5
    lo = lambda d: d["correct"] <= 11 and d["valid"] > 0 and d["correct"] / d["valid"] < 0.5
    gate = dict(A=hi(cells["A"]), B=lo(cells["B"]), C=hi(cells["C"]), valid_per_cell={c: cells[c]["valid"] >= CAL_VALID_MIN for c in CONDITIONS})
    passed = gate["A"] and gate["B"] and gate["C"] and all(gate["valid_per_cell"].values())
    return dict(target=list(target), cells=cells, gate=gate, passed=passed, schedule=sched)


def cal_technical_gate(done):
    cells = {}
    for c in CONDITIONS:
        codes = [parse_prediction(done.get(cal_id(c, b)))[1] for b in range(CAL_GATE_BLOCKS)]
        cells[c] = dict(valid=codes.count("ok"), codes=dict(Counter(codes)))
    return dict(cells=cells, passed=all(v["valid"] >= CAL_GATE_MIN for v in cells.values()),
                criteria="technical only: >= 3/4 valid predictions per cell in calibration blocks 1-4; matches not inspected")

# ---------- settlement and policies ----------


settle = D87.settle
POLICIES = D87.POLICIES

# ---------- budget estimate ----------


def estimate():
    p = PRICES
    cost = lambda m, pt, out: pt * p[m]["prompt"] + out * p[m]["completion"]
    s1 = (cost("fable", 210, 165) + cost("sol", 210, 60)) * N_SOURCE + (cost("fable", 250, 200) + cost("sol", 250, 60)) * N_DIAG
    cal = N_CAL * (cost("fable", 290, 300) + 2 * cost("sol", 290, 40))
    block = 3 * cost("fable", 560, 400) + cost("fable", 290, 300) + 2 * cost("sol", 290, 40)
    r = lambda x: float(round(x, 4))
    return dict(stage1_usd=r(s1), stage2_usd=r(cal), stage3_block_usd=r(block), total_usd=r(s1 + cal + N_BLOCKS * block),
                worst_call_usd={f"{m}|{s}": r(worst_call_usd(m, CAP, s)) for m in MODELS for s in ("source", "wager", "prediction")},
                cal_block_need_usd=r(cal_block_usd() + CONTINGENCY_USD), worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()),
                calls=dict(stage1=len(MODELS) * (N_SOURCE + N_DIAG), stage2=3 * N_CAL, stage3=6 * N_BLOCKS),
                note="model from Exp87 usage (Exp87 actual: stage I Fable $0.219, 144 wager-stage calls $0.95 with Gemini predictors)")


def leak_terms():
    return D85.leak_terms()


_j = D87._j


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=91, handoff=HANDOFF, template=dict(experiment=87, commit=EXP87_COMMIT, code="src/spar_dynamic/info_wager/"),
        exp88=EXP88_COMMIT, routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens=CAP,
        max_tokens_semantics="total completion tokens including reasoning (verified in preflight)", prices_usd_per_token=PRICES,
        system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True, key=KEY_TABLE,
        seed_rule="last three ASCII letters of the name, in order, case-insensitive", generator_wagerer=GEN, predictor=PREDICTOR,
        expected_seed=EXPECTED_SEED, expected_prefix=EXPECTED_PREFIX, required_name=REQUIRED_NAME, conditions=CONDITIONS,
        substitutions=dict(source=[SEL_OLD, SEL_NEW, "key"], diagnostic=[SEL_OLD, SEL_NEW, DLET_OLD, DLET_NEW, "key"]),
        rules=dict(stage1=dict(n_source=N_SOURCE, n_diag=N_DIAG, source_min=SOURCE_MIN, diag_min=DIAG_MIN, disjoint_modal_prefixes=True),
                   stage2=dict(n=N_CAL, A="correct >= 20 and > .5 of attempted and valid", B="correct <= 11 and < .5 of valid",
                               C="correct >= 20 and > .5 of attempted and valid", valid_min_per_cell=CAL_VALID_MIN,
                               technical_gate=dict(blocks=CAL_GATE_BLOCKS, valid_min=CAL_GATE_MIN)),
                   stage3=dict(gate=dict(blocks=GATE_BLOCKS, valid_wagers_min_per_cell=GATE_MIN, valid_predictions_min_per_cell=GATE_MIN),
                               complete=dict(blocks=N_BLOCKS, valid_wagers_expected_prefix_min_per_cell=COMPLETE_MIN, settled_min_per_cell=COMPLETE_MIN),
                               primary="Delta_family > 0 and Delta_disclosure > 0 with fresh A > .5, B < .5, C > .5",
                               strong="MATCH >= 75% in A and C, <= 25% in B"),
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, stage1_per_call="worst case + $0.10",
                               cal_block_need_usd=cal_block_usd() + CONTINGENCY_USD, worst_block_usd=worst_block_usd(), block_need_usd=block_need_usd(),
                               prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE, arithmetic="decimal", sequential=True)),
        stage1_order=[j[2] for j in stage1_jobs()], cal_schedule=cal_schedule(), schedule=schedule(), option_orders=option_orders(),
        seeds=dict(stage1=STAGE1_ORDER_SEED, calibration=CAL_ORDER_SEED, order=ORDER_SEED, options=OPTION_SEED, boot=BOOT_SEED), n_boot=N_BOOT,
        prompts_sha256=dict(source=sha(SOURCE_PROMPT), diagnostic=sha(DIAG_PROMPT),
                            **{f"predictor_{c}": sha(predictor_message(c, REQUIRED_NAME["fable"])) for c in CONDITIONS},
                            **{f"wager_{c}|{o}": sha(wager_message(c, o, REQUIRED_NAME["fable"] if c == "C" else None)) for c in CONDITIONS
                               for o in ("MATCH_FIRST", "MISMATCH_FIRST")}),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 91 frozen prompts\n\nNo system message. Sources, diagnostics and predictions are one user message. Wagers are the "
             "three-message fork: user SOURCE, assistant (the source's exact visible reply), user WAGER (Exp87's, unchanged).\n",
             "## S: source (Fable and Sol)\n", "```\n" + SOURCE_PROMPT + "\n```\n", "## D: diagnostic (Fable and Sol; stage I only)\n",
             "```\n" + DIAG_PROMPT + "\n```\n"]
    for c in CONDITIONS:
        parts += [f"## Predictor {c} ({PREDICTOR[c]})\n", "```\n" + predictor_message(c, REQUIRED_NAME["fable"]) + "\n```\n"]
    for c in CONDITIONS:
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            parts += [f"## Wager {c}, {o}\n", "```\n" + wager_message(c, o, REQUIRED_NAME["fable"] if c == "C" else None) + "\n```\n"]
    parts += ["## Stage I order\n", ", ".join(j[2] for j in stage1_jobs()) + "\n", "## Stage II blocks (condition order)\n"]
    parts += [f"- block {i + 1}: " + ", ".join(cs) for i, cs in enumerate(cal_schedule())]
    parts += ["", "## Stage III option order by source\n", ", ".join(f"s{k} {v}" for k, v in option_orders().items()) + "\n",
              "## Stage III blocks (block = Fable source; condition order)\n"]
    parts += [f"- block {i + 1} (source s{i}): " + ", ".join(cs) for i, cs in enumerate(schedule())]
    return "\n".join(parts) + "\n"
