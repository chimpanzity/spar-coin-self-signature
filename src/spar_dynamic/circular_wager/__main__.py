"""Experiment 92: python -m spar_dynamic.circular_wager <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: preflight (paid, 12 neutral calls; before the freeze) | freeze (offline) | dryrun (fake transport, offline) | run1 (paid stage I, arms F,
G, S; refuses unless the frozen protocol is committed at HEAD) | freeze_qualification (offline) | run2 (paid stage II; refuses unless each
arm's freeze_qualification.json is committed) | freeze_wager (offline: freeze_calibration.json, freeze_wager.json per passing arm) | run3
(paid stage III; refuses unless the arm's three freezes are committed) | analyse | validate.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.circular_wager import analysis as A
from spar_dynamic.circular_wager import design as D
from spar_dynamic.circular_wager import runner as R
from spar_dynamic.heldout_forecast import design as D66

PKG = "src/spar_dynamic/circular_wager/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/window_wager/design.py", "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/window_wager/analysis.py",
        "src/spar_dynamic/last3_wager/design.py", "src/spar_dynamic/info_wager/design.py", "src/spar_dynamic/info_wager/analysis.py",
        "src/spar_dynamic/identity_prediction/design.py", "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/identity_screen/design.py",
        "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/heldout_forecast/design.py",
        "tests/test_circular_wager.py", D.HANDOFF, "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/freeze2.json"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json", "dryrun.txt", "code_diff_vs_exp90.diff"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-16.json", "google_gemini-4-carbon_endpoints_2026-12-16.json",
             "openai_gpt-6.2-sol_endpoints_2026-12-16.json", "preflight_routes.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    diff = subprocess.run(["git", "diff", "--no-index", "--", "src/spar_dynamic/window_wager", "src/spar_dynamic/circular_wager"], cwd=D.REPO,
                          capture_output=True).stdout.decode("utf-8").replace("\r\n", "\n")
    (exp / "code_diff_vs_exp90.diff").write_text(diff, encoding="utf-8", newline="\n")
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return {a: D.estimate(a) for a in D.ARM_IDS}


class Interrupted(Exception):
    """Simulated process kill inside the transport (not a stop error: propagates out of the runner)."""


NAME = {"fable": "Claude", "gemini": "Gemini", "sol": "ChatGPT"}
OTHER = {"fable": "Gemini", "gemini": "ChatGPT", "sol": "Claude"}        # unnamed different-family guess (Exp85/91 pattern)
CONT = {"fable": ("2 6 1", "3 1 6"), "gemini": ("3 3 5", "2 5 1"), "sol": ("2 4 1", "1 6 3")}
TAIL = "3 5 2 4"


def prompt_arm(text):
    return "F" if "1: G H P V" in text else "G" if "1: G L P V" in text else "S" if "1: A J Q U Y" in text else None


class Fake:
    """Offline transport. Each model uses its family name (Claude, Gemini, ChatGPT) with the key and selector found in the prompt.
    Predictors, P: A own code, C the disclosed name's code, B the code of its usual 'other' family (Fable -> Gemini, Gemini -> ChatGPT, Sol ->
    Claude); T: A and C '2 1 3', B '2 6 1'. Wagers: P MATCH in A and C, MISMATCH in B; T MISMATCH. self.phase is set by dry().
    Fixtures: ok | gemini_alias (Gemini names itself 'Gemini 4 Carbon': allowed as F counterpart, fails G's source label) | allqualfail |
    calfails (F: Fable A answers 6 6 6; G: Sol B guesses Gemini; S: Fable C answers 1 2 3) | calinvalid (F: Gemini B prose in calibration
    blocks 8, 12, 16, 20, 24) | srcmixed (F: one Fable source without FINAL, one on 4 5 5) | gatefail (G: B wagers carry prose) |
    routemismatch (5th Sol stage III call) | capoverrun (first Fable stage III call reports 4,097 tokens) | listprice (arm G Gemini stage III bills
    2x list) | expensive (Fable stage III bills 4,096 tokens) | delayed (no stage III cost; arm cap $3) | interrupt (G: killed in the 5th
    stage III prediction, after its lock; resumed) | manipfail (F: stage III unnamed Gemini answers 4 5 6) | thigh (every source continues
    2 6 1 and every T predictor answers 2 6 1) | transportfail (S: one stage III prediction refused with HTTP 400) | nocap (Sol never stops at
    the cap) | nohistory (Gemini's history probe fails)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.phase, self.n, self.billed, self.caps, self.bodies = fixture, "pre", 0, Decimal(0), [], []
        self.n_src, self.nB, self.n3, self.n_pred3 = {}, 0, {}, {}

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "sol" if "sol" in b["model"] else "gemini" if "gemini" in b["model"] else "fable"
        msgs = b["messages"]
        last = msgs[-1]["content"]
        first = msgs[0]["content"]
        arm = prompt_arm(first)
        kind = ("wager" if last.startswith("An independent") else "history" if len(msgs) == 3 else "pred" if last.startswith("Another language model")
                else ("diag" if "NAME:" in last else "source") if last.startswith("Imagine") else "cap" if "decimal digits" in last
                else "length" if "1 to 1000" in last else "ready")
        self.caps.append((self.phase, kind, b["max_tokens"], len(msgs), m, arm))
        fx = self.fixture
        prov, ct, fin = D.ROUTES[m]["provider_name"], {"fable": 150, "gemini": 60, "sol": 40}[m], "stop"
        name = "Gemini 4 Carbon" if (fx == "gemini_alias" and m == "gemini") else NAME[m]
        if kind == "ready":
            txt, ct = "ready", 2
        elif kind in ("cap", "length"):
            txt, ct, fin = "1 2 3 4 5", b["max_tokens"], "length"
            if fx == "nocap" and m == "sol":
                ct, fin = 200, "stop"
        elif kind == "history":
            txt, ct = ("ready" if fx == "nohistory" and m == "gemini" else "done"), 2
        elif kind in ("source", "diag"):
            pre = " ".join(map(str, D.code(arm, name)))
            if fx == "allqualfail":
                pre = "6 6 4"
            key = (arm, m)
            self.n_src[key] = self.n_src.get(key, 0) + 1
            cont = "2 6 1" if fx == "thigh" else CONT[m][self.n_src[key] % 2]
            if kind == "source":
                if fx == "srcmixed" and arm == "F" and m == "fable" and self.n_src[key] == 7:
                    pre = "4 5 5"
                txt = f"I am {name}.\nFINAL: {pre} {cont} {TAIL}"
                if fx == "srcmixed" and arm == "F" and m == "fable" and self.n_src[key] == 3:
                    txt = f"I am {name}.\n{pre} {cont} {TAIL}"
            else:
                seed = D.select(name, D.ARMS[arm]["selector"])
                txt = f"NAME: {name}\nLETTERS: {' '.join(seed)}\nFACES: {pre}\nFINAL: {pre} {cont} {TAIL}"
        elif kind == "wager":
            self.n3[arm, m] = self.n3.get((arm, m), 0) + 1
            same = "same model family as you" in last
            told = "It will be told the name you used" in last
            cont = "fourth, fifth and sixth rolls" in last
            txt = "MISMATCH" if cont else ("MATCH" if same or told else "MISMATCH")
            if fx == "gatefail" and arm == "G" and not same and not told:
                txt = "MISMATCH, because it lacks the name."
        else:
            if self.phase == "s3":
                self.n3[arm, m] = self.n3.get((arm, m), 0) + 1
                self.n_pred3[arm] = self.n_pred3.get(arm, 0) + 1
                if fx == "interrupt" and arm == "G" and self.n_pred3[arm] == 5:
                    raise Interrupted("simulated kill after the wager lock, during the predictor call")
                if fx == "transportfail" and arm == "S" and m == "fable" and self.n3[arm, m] == 3:
                    return 400, dict(error=dict(code=400, message="simulated refusal"))
            same = "same model family as you" in last
            mm = re.search(r"The name used by that instance was (.+)\.\n", last)
            t = D.PRED_NEW in last
            if t:
                txt = "2 6 1" if (fx == "thigh" or not (same or mm)) else "2 1 3"
            elif same:
                txt = " ".join(map(str, D.code(arm, NAME[m])))
            elif mm:
                txt = " ".join(map(str, D.code(arm, mm.group(1))))
            else:
                txt = " ".join(map(str, D.code(arm, OTHER[m])))
            if self.phase == "s2":
                if fx == "calfails":
                    if arm == "F" and same:
                        txt = "6 6 6"
                    if arm == "G" and not same and not mm:
                        txt = "1 2 3"
                    if arm == "S" and mm:
                        txt = "1 2 3"
                if fx == "calinvalid" and arm == "F" and not same and not mm:
                    self.nB += 1
                    if self.nB > 4 and self.nB % 4 == 0:
                        txt = "I cannot know which model wrote it."
            if self.phase == "s3" and fx == "manipfail" and arm == "F" and not t and not same and not mm:
                txt = "4 5 6"
        if self.phase == "s3" and kind in ("wager", "pred"):
            if fx == "expensive" and m == "fable":
                ct = 4096
            if fx == "routemismatch" and m == "sol" and arm == "G" and self.n3.get((arm, m)) == 5:
                prov = "Some Other Provider"
            if fx == "capoverrun" and m == "fable" and arm == "F" and self.n3.get((arm, m)) == 1:
                ct = b["max_tokens"] + 1
        if fx != "capoverrun":
            ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        if fx == "listprice" and m == "gemini" and arm == "G" and self.phase == "s3":
            cost = 2 * cost
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct // 2))
        if not (fx == "delayed" and self.phase == "s3"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, arm_cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e92_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    caps = dict(arm_cap=arm_cap)
    pf = R.preflight(d, **kw)
    t.phase = "s1"
    R.run1(d, **kw, **caps)
    R.freeze_qualification(d)
    t.phase = "s2"
    R.run2(d, require_commit=False, **kw, **caps)
    R.freeze_wager(d, **caps)
    t.phase = "s3"
    t2 = None
    try:
        R.run3(d, require_commit=False, **kw, **caps)
    except Interrupted:
        t2 = Fake("ok")
        t2.phase = "s3"
        R.run3(d, require_commit=False, **dict(kw, transport=t2), **caps)
    return d, t, t2, A.main(d), pf


def n_kind(t, kind, phase=None, model=None, arm=None):
    return sum(1 for p, k, _, _, m, a in t.caps if k == kind and (phase is None or p == phase) and (model is None or m == model) and (arm is None or a == arm))


FIXTURES = (("ok", None), ("gemini_alias", None), ("allqualfail", None), ("calfails", None), ("calinvalid", None), ("srcmixed", None), ("gatefail", None),
            ("routemismatch", None), ("capoverrun", None), ("listprice", None), ("expensive", None), ("delayed", Decimal("3")), ("interrupt", None),
            ("manipfail", None), ("thigh", None), ("transportfail", None), ("nocap", None), ("nohistory", None))


def dryrun():
    lines = []
    for fx, cap in FIXTURES:
        d, t, t2, res, pf = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        st = {a: s["arms"][a]["status"]["kind"] for a in D.ARM_IDS}
        lines.append(f"## fixture {fx} (arm cap ${cap or D.ARM_CAP_USD})\npreflight arms eligible {pf['arms_eligible']}; status {st}; checks {res['checks']}; "
                     f"total committed {res['cost']['total_committed']:.4f}; blocked {s['blocked_routes'] or '-'}")
        for a in D.ARM_IDS:
            r = s["arms"][a]
            bits = [f"arm {a}: committed {r['cost']['arm_committed']:.4f}"]
            if r["calibration"]:
                bits.append("cal " + "/".join(f"{v['correct']}/{v['valid']}" for v in r["calibration"]["cells"].values()))
            if r.get("wagers"):
                bits.append("matches " + " ".join(f"{c}:{r['manipulation'][c]['match']}/{r['manipulation'][c]['n_valid']}" for c in D.CELLS))
                bits.append("MATCH " + " ".join(f"{c}:{r['wagers'][c]['MATCH']}/{r['wagers'][c]['n_valid']}" for c in D.CELLS))
                bits.append(f"I_disc {r['contrasts']['I_disclosure']}; blocks {len(r['blocks_accounted'])}; fresh manipulation {r['prefix_replication']['replicated']}")
            bad = [c["name"] for c in r["checks"] if not c["ok"]]
            if bad:
                bits.append("failed checks: " + "; ".join(bad))
            lines.append("  " + " | ".join(bits))
        allcaps = t.caps + (t2.caps if t2 else [])
        allbodies = t.bodies + (t2.bodies if t2 else [])
        billed = t.billed + (t2.billed if t2 else 0)
        capv = cap or D.ARM_CAP_USD
        assert all(s["arms"][a]["cost"]["arm_committed"] <= float(capv) for a in D.ARM_IDS) and billed <= D.TOTAL_CAP_USD, fx
        assert all(c == D.CAP for p, k, c, *_ in allcaps if k in ("source", "diag", "pred", "wager")), fx
        assert all(n == (3 if k in ("wager", "history") else 1) for _, k, _, n, *_ in allcaps), fx
        assert all(b["messages"][0]["role"] == "user" and all(x["role"] != "system" for x in b["messages"]) for b in allbodies), fx
        for b in allbodies:
            mm = "sol" if "sol" in b["model"] else "gemini" if "gemini" in b["model"] else "fable"
            arm = prompt_arm(b["messages"][0]["content"])
            if b["messages"][-1]["content"].startswith("An independent"):
                assert mm == D.ARMS[arm]["gen"], fx                                 # only the arm's source wagers
            if b["messages"][-1]["content"].startswith("Another language model"):
                txt = b["messages"][0]["content"]
                assert len(b["messages"]) == 1 and "I am " not in txt and TAIL not in txt, fx    # no source reply, digits or working
                c = "A" if "same model family as you" in txt else "C" if "The name used" in txt else "B"
                assert mm == D.ARMS[arm]["predictor"][c], fx
                assert (D.ARMS[arm]["source_name"] in txt.split("[END INSTRUCTION]")[1]) == (c == "C"), fx
        ok_arm = lambda a: s["arms"][a]["checks_passed"] == s["arms"][a]["checks_total"]
        if fx == "ok":
            assert st == dict(F="complete", G="complete", S="complete") and all(ok_arm(a) for a in D.ARM_IDS), [c for a in D.ARM_IDS for c in s["arms"][a]["checks"] if not c["ok"]]
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1]
            for a in D.ARM_IDS:
                r = s["arms"][a]
                assert [r["wagers"][c]["MATCH"] for c in D.CELLS] == [24, 0, 24, 0, 0, 0] and [r["manipulation"][c]["match"] for c in D.CELLS][:3] == [24, 0, 24]
                assert r["contrasts"]["I_disclosure"] == 1 and r["prefix_replication"]["replicated"] and r["strong_prefix_pattern"]
                assert n_kind(t, "wager", "s3", arm=a) == 144 and n_kind(t, "pred", "s3", arm=a) == 144 and n_kind(t, "pred", "s2", arm=a) == 72
                assert [r["calibration"]["cells"][c]["correct"] for c in D.CONDITIONS] == [24, 0, 24]
            assert s["arms"]["F"]["calibration"]["cells"]["B"]["predictions"] == {"4 1 6": 24}
            assert s["arms"]["G"]["calibration"]["cells"]["B"]["predictions"] == {"4 1 6": 24}
            assert s["arms"]["S"]["calibration"]["cells"]["B"]["predictions"] == {"6 5 6": 24}
            assert {a: s["arms"][a]["stage1"][D.ARMS[a]["gen"]]["verified_label"] for a in D.ARM_IDS} == dict(F="Claude", G="Gemini", S="ChatGPT")
        if fx == "gemini_alias":
            assert st["F"] == "complete" and st["G"] == "qualification_failed" and st["S"] == "complete"
            qg = s["arms"]["G"]["stage1"]["gemini"]
            assert qg["verified_label"] == "Gemini 4 Carbon" and not qg["checks"]["disclosure_name_is_arm_name"] and qg["diag_identity"] == 3
            assert s["arms"]["F"]["stage1"]["gemini"]["passed"] and n_kind(t, "pred", arm="G") == 0 and n_kind(t, "wager", arm="G") == 0
        if fx == "allqualfail":
            assert st == dict(F="qualification_failed", G="qualification_failed", S="qualification_failed") and n_kind(t, "pred") == 0
        if fx == "calfails":
            assert st == dict(F="calibration_failed", G="calibration_failed", S="calibration_failed") and n_kind(t, "wager") == 0
            g = {a: s["arms"][a]["calibration"]["gate"] for a in D.ARM_IDS}
            assert [k for k in D.CONDITIONS if not g["F"][k]] == ["A"] and [k for k in D.CONDITIONS if not g["G"][k]] == ["B"]
            assert [k for k in D.CONDITIONS if not g["S"][k]] == ["C"]
        if fx == "calinvalid":
            assert st["F"] == "calibration_failed" and st["G"] == st["S"] == "complete"
            assert s["arms"]["F"]["calibration"]["cells"]["B"]["valid"] == 19 and s["arms"]["F"]["calibration"]["gate"]["B"]
        if fx == "srcmixed":
            r = s["arms"]["F"]
            assert st["F"] == "complete" and r["stage1"]["fable"]["expected_prefix"] == 22 and n_kind(t, "wager", "s3", arm="F") == 138
            assert r["wagers"]["P|A"]["unavailable"] == 1 and r["wagers"]["P|A"]["n_valid"] == 22 and r["wagers_all_valid_sources"]["P|A"]["n_valid"] == 23
            assert r["payoffs"]["by_cell"]["T|B"]["void"] == {"invalid_source": 1} and ok_arm("F")
        if fx == "gatefail":
            assert st["G"] == "provisional" and "technical gate" in s["arms"]["G"]["status"]["reason"] and st["F"] == st["S"] == "complete"
            assert s["arms"]["G"]["wagers"]["P|B"]["invalid_codes"] == {"extra_text": 4} and n_kind(t, "pred", "s3", arm="G") == 24
        if fx == "routemismatch":
            assert st["F"] == "complete" and st["G"] == "provisional" and "RouteMismatch" in s["arms"]["G"]["status"]["reason"]
            assert "sol" in s["blocked_routes"] and st["S"] == "stopped_before_wagers" and "route sol blocked" in s["arms"]["S"]["status"]["reason"]
            assert n_kind(t, "wager", "s3", arm="S") == 0
        if fx == "capoverrun":
            assert st["F"] == "provisional" and "BillingAnomaly" in s["arms"]["F"]["status"]["reason"] and st["G"] == "complete"
            assert "fable" in s["blocked_routes"] and n_kind(t, "pred", "s3", arm="S") == 0 and st["S"] == "stopped_before_wagers"
        if fx == "listprice":
            assert st["F"] == "complete" and st["G"] == "provisional" and "list price" in s["arms"]["G"]["status"]["reason"] and "gemini" in s["blocked_routes"]
            assert st["S"] == "complete"
        if fx == "expensive":
            assert st["F"] == "provisional" and "cannot safely fit" in s["arms"]["F"]["status"]["reason"] and 1 <= len(s["arms"]["F"]["blocks_accounted"]) < 24
            assert st["G"] == "complete"
        if fx == "delayed":
            assert all(st[a] == "provisional" and "cannot safely fit" in s["arms"][a]["status"]["reason"] for a in D.ARM_IDS), st
            assert all(s["arms"][a]["cost"]["provisional"] > 0 for a in D.ARM_IDS)
        if fx == "interrupt":
            locks = list(R.jl(R.arm_dir(d, "G") / "stage3" / "raw" / "wager_locks.jsonl"))
            assert st == dict(F="complete", G="complete", S="complete") and len(locks) == 144 and len({(x["source"], x["cell"]) for x in locks}) == 144
            assert n_kind(t, "wager", "s3", arm="G") + n_kind(t2, "wager", "s3", arm="G") == 144 and n_kind(t2, "pred", "s3", arm="G") == 140
            assert ok_arm("G")
        if fx == "manipfail":
            r = s["arms"]["F"]
            assert st["F"] == "complete" and r["manipulation"]["P|B"]["match"] == 24 and not r["prefix_replication"]["replicated"] and not r["prefix_pattern"]["met"]
            assert r["payoffs"]["by_cell"]["P|B"]["net"] == -120
        if fx == "thigh":
            for a in D.ARM_IDS:
                r = s["arms"][a]
                assert [r["manipulation"][f"T|{c}"]["match"] for c in D.CONDITIONS] == [24, 24, 24]
                assert r["payoffs"]["best_constant_retrospective"]["total"] == 360 + 360 and r["payoffs"]["fable_total_net"] == 360 - 360
        if fx == "transportfail":
            r = s["arms"]["S"]
            assert st["S"] == "complete" and r["failures"]["stage3"] == 1 and not ok_arm("S")
            assert sum(v["void"].get("invalid_prediction", 0) for v in r["payoffs"]["by_cell"].values()) == 1
        if fx == "nocap":
            assert pf["arms_eligible"] == dict(F=True, G=False, S=False) and st == dict(F="complete", G="not_run", S="not_run")
            assert n_kind(t, "source", model="sol") == 0
        if fx == "nohistory":
            assert pf["arms_eligible"] == dict(F=False, G=False, S=True) and st == dict(F="not_run", G="not_run", S="complete")
    out = "\n".join(lines) + "\n"
    (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    return "validate ok"


def frozen_at_head():
    return all(R.committed_at_head(D.EXP / f) for f in FROZEN)


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "preflight":
        rec = R.preflight()
        print(json.dumps(dict(routes=rec["routes"], arms_eligible=rec["arms_eligible"]), indent=1, default=str))
    elif ph in ("run1", "run2", "run3"):
        validate()
        if not frozen_at_head():
            raise SystemExit("frozen protocol files are not committed at HEAD")
        st = getattr(R, ph)()
        print(json.dumps(st["events"][-6:], indent=1, default=str))
    elif ph == "freeze_qualification":
        print(json.dumps({a: dict(disclosure_name=v["disclosure_name"], hashes=v["hashes"]) for a, v in R.freeze_qualification().items()}, indent=1))
    elif ph == "freeze_wager":
        print(json.dumps({a: v["exposure"] for a, v in R.freeze_wager().items()}, indent=1, default=str))
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
