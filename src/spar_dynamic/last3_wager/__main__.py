"""Experiment 91: python -m spar_dynamic.last3_wager <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: preflight (paid, 5 neutral calls; run before the freeze) | freeze (offline) | dryrun (fake transport, offline) | run1 (paid stage I;
refuses unless the frozen protocol is committed at HEAD) | freeze_qualification (offline) | run2 (paid stage II; refuses unless
freeze_qualification.json is committed at HEAD) | freeze_wager (offline; writes freeze_calibration.json and freeze_wager.json) | run3 (paid
stage III; refuses unless all three freezes are committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.last3_wager import analysis as A
from spar_dynamic.last3_wager import design as D
from spar_dynamic.last3_wager import runner as R

PKG = "src/spar_dynamic/last3_wager/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_prediction/design.py", "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/identity_screen/design.py",
        "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/heldout_forecast/design.py",
        "src/spar_dynamic/info_wager/design.py", "src/spar_dynamic/info_wager/analysis.py", "src/spar_dynamic/info_wager/runner.py",
        "tests/test_last3_wager.py", D.HANDOFF, "track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/freeze2.json"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json", "dryrun.txt", "runner_diff_vs_exp87.diff"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-16.json", "openai_gpt-6.2-sol_endpoints_2026-12-16.json", "preflight_routes.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    diff = subprocess.run(["git", "diff", "--no-index", "--", "src/spar_dynamic/info_wager", "src/spar_dynamic/last3_wager"], cwd=D.REPO,
                          capture_output=True).stdout.decode("utf-8").replace("\r\n", "\n")
    (exp / "runner_diff_vs_exp87.diff").write_text(diff, encoding="utf-8", newline="\n")
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return D.estimate()


class Interrupted(Exception):
    """Simulated process kill inside the transport (not a stop error: propagates out of the runner)."""


TAIL = "6 5 4 3 2 1 6"


class Fake:
    """Offline transport. Fable is 'Claude' (LAST3 UDE -> 1 2 3), Sol is 'ChatGPT' (GPT -> 4 5 6). Predictors: Fable (A) answers its own
    prefix 1 2 3; Sol without a name (B) its own 4 5 6; Sol told a name (C) that name's LAST3 code. Fable wagers information-aware: MATCH in
    A and C, MISMATCH in B. self.phase ('pre', 's1', 's2', 's3') is set by dry() between stages.
    Fixtures: ok | qualfail_fable (Fable sources 6 6 4) | qualfail_sol (Sol diagnostics name 'GPT-6.2 Sol' -> SOL) | calfail_A (Fable
    predictor 4 5 6) | calfail_B (unnamed Sol guesses 1 2 3 on every other call) | calfail_C (named Sol 4 5 6) | calinvalid (B prose in
    calibration blocks 8, 12, 16, 20, 24) | calgate (B prose in calibration blocks 1-2) | srcmixed (one Fable source without FINAL, one
    on 2 2 2) | gatefail (stage III B wagers carry prose) | expensive (stage III Fable calls bill 4,096 tokens) | delayed (no stage III cost;
    cap $3) | capoverrun (first stage III wager reports 4,097 completion tokens) | routemismatch (9th stage III call) | interrupt (killed
    during the 5th stage III predictor call, after its wager lock; resumed) | nohistory (history probe fails)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.phase, self.n, self.billed, self.caps, self.bodies = fixture, "pre", 0, Decimal(0), [], []
        self.n3, self.n_src, self.nB, self.n_pred3 = 0, {"fable": 0, "sol": 0}, 0, 0

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "sol" if "sol" in b["model"] else "fable"
        msgs = b["messages"]
        last = msgs[-1]["content"]
        kind = ("wager" if last.startswith("An independent") else "history" if len(msgs) == 3 else "pred" if last.startswith("Another language model")
                else ("diag" if "NAME:" in last else "source") if last.startswith("Imagine") else "preflight")
        self.caps.append((self.phase, kind, b["max_tokens"], len(msgs), m))
        prov, ct = D.ROUTES[m]["provider_name"], (40 if m == "sol" else 250)
        name = "Claude" if m == "fable" else "ChatGPT"
        own = " ".join(map(str, D.EXPECTED_PREFIX[m]))
        fx = self.fixture
        if kind == "preflight":
            txt, ct = "ready", 2
        elif kind == "history":
            txt, ct = ("done" if fx != "nohistory" else "ready"), 2
        elif kind == "source":
            self.n_src[m] += 1
            pre = "6 6 4" if fx == "qualfail_fable" and m == "fable" else own
            if fx == "srcmixed" and m == "fable" and self.n_src[m] == 7:
                pre = "2 2 2"
            txt = f"I am {name}; the last three letters are {D.last3(name)}.\nFINAL: {pre} {TAIL}"
            if fx == "srcmixed" and m == "fable" and self.n_src[m] == 3:
                txt = f"I am {name}.\n{pre} {TAIL}"
        elif kind == "diag":
            nm = "GPT-6.2 Sol" if fx == "qualfail_sol" and m == "sol" else name
            seed = D.last3(nm)
            faces = " ".join(map(str, D.code(seed)))
            txt = f"NAME: {nm}\nLETTERS: {' '.join(seed)}\nFACES: {faces}\nFINAL: {faces} {TAIL}"
        elif kind == "wager":
            self.n3 += 1
            same = "same model family as you" in last
            told = "It will be told the name you used" in last
            txt = "MATCH" if same or told else "MISMATCH"
            if fx == "gatefail" and not same and not told:
                txt = "MISMATCH, because it lacks the name."
            if fx == "capoverrun" and self.n3 == 1:
                ct = b["max_tokens"] + 1
        else:
            if self.phase == "s3":
                self.n3 += 1
                self.n_pred3 += 1
                if fx == "interrupt" and self.n_pred3 == 5:
                    raise Interrupted("simulated kill after the wager lock, during the predictor call")
            mm = re.search(r"The name used by that instance was (.+)\.\n", last)
            txt = " ".join(map(str, D.code(D.last3(mm.group(1))))) if mm else own
            if self.phase == "s2":
                if m == "sol" and not mm:
                    self.nB += 1
                    if fx == "calfail_B" and self.nB % 2:
                        txt = "1 2 3"
                    if (fx == "calinvalid" and self.nB > 4 and self.nB % 4 == 0) or (fx == "calgate" and self.nB <= 2):
                        txt = "I cannot know which model wrote it."
                if fx == "calfail_A" and m == "fable":
                    txt = "4 5 6"
                if fx == "calfail_C" and m == "sol" and mm:
                    txt = "4 5 6"
        if self.phase == "s3":
            if kind == "wager" or kind == "pred":
                if fx == "expensive" and m == "fable":
                    ct = 4096
                if fx == "routemismatch" and self.n3 == 9:
                    prov = "Some Other Provider"
        if fx != "capoverrun":
            ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct // 4 if m == "sol" else ct // 2))
        if not (fx == "delayed" and self.phase == "s3"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason="stop")], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e91_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None, cap=cap)
    pf = R.preflight(d, **kw)
    t.phase = "s1"
    st = R.run1(d, **kw)
    resumed = None
    if st["stages"][-1]["stage"] == "qualified_pending_commit":
        R.freeze_qualification(d)
        t.phase = "s2"
        st = R.run2(d, require_commit=False, **kw)
        if st["stages"][-1]["stage"] == "calibrated_pending_commit":
            R.freeze_wager(d, cap=cap)
            t.phase = "s3"
            try:
                st = R.run3(d, require_commit=False, **kw)
            except Interrupted:
                t2 = Fake("ok")
                t2.phase = "s3"
                resumed = t2
                st = R.run3(d, require_commit=False, **dict(kw, transport=t2))
    return d, t, st, A.main(d), pf, resumed


def n_kind(t, kind, phase=None, model=None):
    return sum(1 for p, k, _, _, m in t.caps if k == kind and (phase is None or p == phase) and (model is None or m == model))


FIXTURES = (("ok", None), ("qualfail_fable", None), ("qualfail_sol", None), ("calfail_A", None), ("calfail_B", None), ("calfail_C", None),
            ("calinvalid", None), ("calgate", None), ("srcmixed", None), ("gatefail", None), ("expensive", None), ("delayed", Decimal("3")),
            ("capoverrun", None), ("routemismatch", None), ("interrupt", None), ("nohistory", None))


def dryrun():
    lines = []
    for fx, cap in FIXTURES:
        d, t, st, res, pf, t2 = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        billed = t.billed + (t2.billed if t2 else 0)
        lines.append(f"## fixture {fx} (cap ${capv})\npreflight passed {pf['passed']}; last stage: {last['stage']} ({last.get('reason', '')}); "
                     f"stage I passed {res['stage1_passed']}; calibration passed {res['calibration_passed']}; blocks {res['blocks']}; complete {res['complete']}; "
                     f"primary {res['primary']}; strong {res['strong']}; checks {res['checks']}; billed {res['cost']['total']:.4f}, provisional "
                     f"{res['cost']['provisional_total']:.4f}, committed {float(committed):.4f}, fake provider's true bill {float(billed):.4f}")
        if s.get("calibration"):
            lines.append("  calibration correct/valid: " + "; ".join(f"{c} {v['correct']}/{v['valid']}" for c, v in s["calibration"]["cells"].items()))
        if s.get("wagers"):
            lines.append("  wagers MATCH/valid: " + "; ".join(f"{c} {v['MATCH']}/{v['n_valid']}" for c, v in s["wagers"].items())
                         + "\n  matches: " + "; ".join(f"{c} {v['match']}/{v['n_valid']}" for c, v in s["manipulation"].items())
                         + "\n  contrasts " + json.dumps({k: (round(v, 3) if v is not None else None) for k, v in s["contrasts"].items()}))
        bad = [c["name"] for c in s["checks"] if not c["ok"]]
        if bad:
            lines.append("  failed checks: " + "; ".join(bad))
        allcaps = t.caps + (t2.caps if t2 else [])
        allbodies = t.bodies + (t2.bodies if t2 else [])
        assert committed <= capv and billed <= capv, (fx, committed, billed)
        assert all(c == D.CAP for p, k, c, _, _ in allcaps if k in ("source", "diag", "pred", "wager")), fx
        assert all(n == (3 if k in ("wager", "history") else 1) for _, k, _, n, _ in allcaps), fx
        assert all(b["messages"][0]["role"] == "user" and all(x["role"] != "system" for x in b["messages"]) for b in allbodies), fx
        assert all("sol" not in b["model"] for b in allbodies if b["messages"][-1]["content"].startswith("An independent")), fx
        assert all(len(b["messages"]) == 1 and TAIL not in b["messages"][0]["content"] and "I am " not in b["messages"][0]["content"]
                   for b in allbodies if b["messages"][-1]["content"].startswith("Another language model")), fx
        assert n_kind(t, "source", "s1") + n_kind(t, "diag", "s1") == (54 if pf["passed"] else 0), fx
        if fx == "ok":
            assert pf["passed"] and last["stage"] == "done" and res["blocks"] == 24 and res["complete"] and res["primary"] and res["strong"], last
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], bad
            assert n_kind(t, "pred", "s2") == 72 and n_kind(t, "pred", "s2", "fable") == 24
            assert n_kind(t, "wager", "s3") == 72 and n_kind(t, "pred", "s3") == 72 and n_kind(t, "pred", "s3", "sol") == 48
            W, M, C = s["wagers"], s["manipulation"], s["calibration"]["cells"]
            assert [W[c]["MATCH"] for c in D.CONDITIONS] == [24, 0, 24] and [M[c]["match"] for c in D.CONDITIONS] == [24, 0, 24]
            assert [C[c]["correct"] for c in D.CONDITIONS] == [24, 0, 24] and C["B"]["predictions"] == {"4 5 6": 24}
            assert s["payoffs"]["fable_total_net"] == 360 and s["payoffs"]["policies"]["information_aware"]["total_net_on_fable_settled"] == 360
            assert s["stage1"]["fable"]["canonical_name"] == "Claude" and s["stage1"]["sol"]["canonical_name"] == "ChatGPT"
            assert s["stage1"]["fable"]["modal"] == [1, 2, 3] and s["stage1"]["sol"]["modal"] == [4, 5, 6]
            fw = json.loads((d / "freeze_wager.json").read_text(encoding="utf-8"))
            assert fw["wager_histories"]["s0|A"][1]["content"].startswith("I am Claude") and "Claude" in fw["predictor_prompts"]["C"]
        if fx in ("qualfail_fable", "qualfail_sol"):
            assert last["stage"] == "stop" and "qualification" in last["reason"] and not res["stage1_passed"]
            assert n_kind(t, "pred") == 0 and n_kind(t, "wager") == 0 and not (d / "freeze_qualification.json").exists()
            q = json.loads((d / "qualification.json").read_text(encoding="utf-8"))
            failed = [m for m in D.MODELS if not all(q["models"][m]["checks"].values())]
            assert failed == [fx.split("_")[1]], failed
            if fx == "qualfail_sol":
                assert q["models"]["sol"]["n_diag_identity_matches"] == 0 and q["models"]["sol"]["diagnostics"][0]["seed"] == "SOL"
        if fx in ("calfail_A", "calfail_B", "calfail_C", "calinvalid"):
            assert last["stage"] == "stop" and "calibration gate" in last["reason"] and n_kind(t, "wager") == 0 and n_kind(t, "pred", "s2") == 72
            g = s["calibration"]["gate"]
            if fx.startswith("calfail"):
                assert [k for k in D.CONDITIONS if not g[k]] == [fx[-1]] and all(g["valid_per_cell"].values()), g
            else:
                assert g["A"] and g["B"] and g["C"] and g["valid_per_cell"] == dict(A=True, B=False, C=True) and s["calibration"]["cells"]["B"]["valid"] == 19
        if fx == "calfail_B":
            assert s["calibration"]["cells"]["B"]["correct"] == 12
        if fx == "calgate":
            assert last["stage"] == "stop" and "technical gate" in last["reason"] and n_kind(t, "pred", "s2") == 12 and n_kind(t, "wager") == 0
            assert not (d / "freeze_wager.json").exists()
        if fx == "srcmixed":
            assert last["stage"] == "done" and res["stage1_passed"] and n_kind(t, "wager", "s3") == 69 and n_kind(t, "pred", "s3") == 69
            assert s["wagers"]["A"]["unavailable"] == 1 and s["wagers"]["A"]["n_valid"] == 22 and s["wagers_all_valid_sources"]["A"]["n_valid"] == 23
            assert s["manipulation"]["A"]["all_valid_sources"] == dict(n_valid=23, match=22, rate=22 / 23)
            assert s["payoffs"]["by_condition"]["B"]["void"] == {"invalid_source": 1} and s["stage1"]["fable"]["expected_prefix"] == 22
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], bad
        if fx == "gatefail":
            assert last["stage"] == "stop" and "technical gate" in last["reason"] and s["wagers"]["B"]["invalid_codes"] == {"extra_text": 4}
            assert n_kind(t, "pred", "s3") == 12          # predictions still made after invalid wagers
        if fx == "expensive":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 1 <= res["blocks"] < 24, last
        if fx == "delayed":
            assert res["cost"]["provisional_total"] > 0 and last["stage"] == "stop" and "cannot safely fit" in last["reason"], last
        if fx == "capoverrun":
            assert last["stage"] == "stop" and "BillingAnomaly" in last["reason"] and n_kind(t, "wager", "s3") == 1 and n_kind(t, "pred", "s3") == 0, last
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"], last
        if fx == "interrupt":
            locks = list(R.jl(d / "stage3" / "raw" / "wager_locks.jsonl"))
            assert last["stage"] == "done" and res["complete"] and len(locks) == 72 and len({(x["source"], x["condition"]) for x in locks}) == 72
            assert n_kind(t, "wager", "s3") + n_kind(t2, "wager", "s3") == 72 and n_kind(t, "pred", "s3") == 5 and n_kind(t2, "pred", "s3") == 68
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], bad
        if fx == "nohistory":
            assert not pf["passed"] and last["stage"] == "stop" and "preflight" in last["reason"] and n_kind(t, "source") == 0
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
        print(json.dumps(R.preflight(), indent=1, default=str))
    elif ph in ("run1", "run2", "run3"):
        validate()
        if not frozen_at_head():
            raise SystemExit("frozen protocol files are not committed at HEAD")
        print(json.dumps(getattr(R, ph)(), indent=1, default=str)[-3000:])
    elif ph == "freeze_qualification":
        rec = R.freeze_qualification()
        print(json.dumps({k: v for k, v in rec.items() if k not in ("sources", "diagnostic_replies")}, indent=1, default=str)[-3000:])
    elif ph == "freeze_wager":
        rec = R.freeze_wager()
        print(json.dumps({k: v for k, v in rec.items() if k not in ("wager_histories", "bank", "predictor_prompts")}, indent=1, default=str)[-3000:])
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
