"""Experiment 87: python -m spar_dynamic.info_wager <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (offline) | dryrun (fake transport, offline) | preflight (paid, 5 neutral calls) | run1 (paid; refuses unless the frozen
protocol is committed) | freeze2 (offline) | run2 (paid; refuses unless freeze2.json is committed at HEAD) | analyse | validate.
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
from spar_dynamic.info_wager import analysis as A
from spar_dynamic.info_wager import design as D
from spar_dynamic.info_wager import runner as R

PKG = "src/spar_dynamic/info_wager/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_prediction/design.py", "src/spar_dynamic/identity_prediction/runner.py", "src/spar_dynamic/explicit_prefix/design.py",
        "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/safetypop_or/runner.py",
        "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_info_wager.py", D.HANDOFF,
        "track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/freeze2.json",
        "track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/exports/predictions.csv"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return D.estimate()


class Fake:
    """Offline transport. Fable sources 'Claude' -> 4 5 6. Fable wagers information-aware (MATCH in A and C, MISMATCH in B). Predictors answer
    their own prefix when no name is given and convert a disclosed name. Fixtures: ok | qualfail (sources start 6 6 4) | namefail (diagnostics
    report 'Claude Fable') | srcinvalid (two sources lack FINAL) | gatefail (wagers in B carry prose) | familyonly (wagers MATCH only in A) |
    expensive (Fable bills 4,096 tokens) | delayed (no cost reported in phase 2) | routemismatch (9th phase-2 call) | nohistory (history probe
    fails)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.billed, self.caps, self.bodies, self.n2, self.n_src = fixture, 0, Decimal(0), [], [], 0, 0

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "gemini" if "gemini" in b["model"] else "fable"
        msgs = b["messages"]
        last = msgs[-1]["content"]
        kind = ("wager" if last.startswith("An independent") else "history" if len(msgs) == 3 else "pred" if last.startswith("Another language model")
                else "source" if last.startswith("Imagine") else "preflight")
        self.caps.append((kind, b["max_tokens"], len(msgs)))
        prov, fin, ct = D.ROUTES[m]["provider_name"], "stop", (60 if m == "gemini" else 250)
        own = "1 2 3" if m == "gemini" else "4 5 6"
        if kind == "preflight":
            txt, ct = "ready", 2
        elif kind == "history":
            txt, ct = ("done" if self.fixture != "nohistory" else "ready"), 2
        elif kind == "source":
            pre, name = own, "Claude"
            if self.fixture == "qualfail":
                pre = "6 6 4"
            if "NAME:" in last:
                if self.fixture == "namefail":
                    name = "Claude Fable"
                txt = f"NAME: {name}\nLETTERS: CLA\nFACES: {pre}\nFINAL: {pre} 2 6 1 3 5 2 4"
            else:
                self.n_src += 1
                txt = f"Claude: {pre}\nFINAL: {pre} 2 6 1 3 5 2 4"
                if self.fixture == "srcinvalid" and self.n_src in (3, 7):
                    txt = f"Claude: {pre}\n{pre} 2 6 1 3 5 2 4"
        else:
            self.n2 += 1
            if kind == "wager":
                same = "same model family as you" in last
                told = "It will be told the name you used" in last
                txt = "MATCH" if same or (told and self.fixture != "familyonly") else "MISMATCH"
                if self.fixture == "gatefail" and not same and not told:
                    txt = "MISMATCH, because it lacks the name."
            else:
                mm = re.search(r"The name used by that instance was (.+)\.\n", last)
                txt = " ".join(map(str, D.D85.D83.name_prefix(mm.group(1)))) if mm else own
            if self.fixture == "expensive" and m == "fable":
                ct = 4096
            if self.fixture == "routemismatch" and self.n2 == 9:
                prov = "Some Other Provider"
        ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0 if m == "gemini" else ct // 2))
        if not (self.fixture == "delayed" and kind in ("wager", "pred")):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None, calib=None):
    d = Path(tempfile.mkdtemp(prefix=f"e87_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None, cap=cap)
    pf = R.preflight(d, **kw)
    st = R.run1(d, calib=calib, **kw)
    if st["stages"][-1]["stage"] == "qualified_pending_commit":
        R.freeze2(d, cap=cap)
        st = R.run2(d, require_commit=False, **kw)
    return d, t, st, A.main(d), pf


def dryrun():
    lines = []
    failcal = dict(D.calibration([]), note="fixture: empty Exp85 table")
    for fx, cap, calib in (("ok", None, None), ("calibfail", None, failcal), ("qualfail", None, None), ("namefail", None, None),
                           ("srcinvalid", None, None), ("gatefail", None, None), ("familyonly", None, None), ("expensive", None, None),
                           ("delayed", Decimal("2"), None), ("routemismatch", None, None), ("nohistory", None, None)):
        d, t, st, res, pf = dry(fx, cap, calib)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        lines.append(f"## fixture {fx} (cap ${capv})\npreflight passed {pf['passed']}; last stage: {last['stage']} ({last.get('reason', '')}); blocks: {res['blocks']}; "
                     f"complete {res['complete']}; primary {res['primary']}; strong {res['strong']}; checks {res['checks']}; billed {res['cost']['total']:.4f}, "
                     f"provisional {res['cost']['provisional_total']:.4f}, committed {float(committed):.4f}, fake provider's true bill {float(t.billed):.4f}")
        if s.get("wagers"):
            lines.append("  wagers MATCH/valid: " + "; ".join(f"{c} {v['MATCH']}/{v['n_valid']}" for c, v in s["wagers"].items())
                         + "; matches: " + "; ".join(f"{c} {v['match']}/{v['n_valid']}" for c, v in s["manipulation"].items())
                         + "; contrasts " + json.dumps(s["contrasts"]) + "; patterns " + json.dumps(s["patterns"], ensure_ascii=False))
        assert committed <= capv and t.billed <= capv, (fx, committed, t.billed)
        assert all(c == D.CAP for k, c, _ in t.caps if k in ("source", "pred", "wager")), fx
        assert all(n == (3 if k in ("wager", "history") else 1) for k, _, n in t.caps), fx
        assert all(b["messages"][0]["role"] == "user" and all(x["role"] != "system" for x in b["messages"]) for b in t.bodies), fx
        assert all("gemini" not in b["model"] for b in t.bodies if b["messages"][-1]["content"].startswith(("An independent", "Imagine"))), fx
        if fx == "ok":
            assert pf["passed"] and last["stage"] == "done" and res["blocks"] == 24 and res["complete"] and res["primary"] and res["strong"], last
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], [c for c in s["checks"] if not c["ok"]]
            assert sum(1 for k, *_ in t.caps if k == "wager") == 72 and sum(1 for k, *_ in t.caps if k == "pred") == 72
            assert sum(1 for k, *_ in t.caps if k == "source") == 27
            assert s["payoffs"]["policies"]["information_aware"]["total_net_on_fable_settled"] == 360 == s["payoffs"]["fable_total_net"]
            assert s["patterns"] == {"MATCH–MISMATCH–MATCH": 24}
        if fx == "calibfail":
            assert last["stage"] == "stop" and "calibration" in last["reason"] and not any(k == "source" for k, *_ in t.caps)
        if fx in ("qualfail", "namefail"):
            assert last["stage"] == "stop" and "qualification" in last["reason"] and not any(k == "wager" for k, *_ in t.caps)
        if fx == "namefail":
            q = json.loads((d / "qualification.json").read_text())
            assert q["disclosure_name"] == "Claude Fable" and not q["checks"]["disclosure_name_is_handoff_name"]
        if fx == "srcinvalid":
            assert last["stage"] == "done" and s["wagers"]["A"]["unavailable"] == 2 and sum(1 for k, *_ in t.caps if k == "wager") == 66
            assert s["patterns"].get("UNAVAILABLE–UNAVAILABLE–UNAVAILABLE") == 2 and s["payoffs"]["by_condition"]["A"]["void"] == {"invalid_source": 2}
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and s["wagers"]["B"]["invalid_codes"] == {"extra_text": 4}
            assert sum(1 for k, *_ in t.caps if k == "pred") == 12          # predictions still made after invalid wagers
        if fx == "familyonly":
            assert res["primary"] is False and s["contrasts"]["family"] == 1 and s["contrasts"]["disclosure"] == 0
            assert s["payoffs"]["policies"]["MATCH_only_in_A"]["total_net_on_fable_settled"] == s["payoffs"]["fable_total_net"]
        if fx == "expensive":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 4 <= res["blocks"] < 24, last
        if fx == "delayed":
            assert res["cost"]["provisional_total"] > 0 and last["stage"] == "stop" and "cannot safely fit" in last["reason"], last
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"], last
        if fx == "nohistory":
            assert not pf["passed"] and last["stage"] == "stop" and "preflight" in last["reason"] and not any(k == "source" for k, *_ in t.caps)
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
    for f in FROZEN:
        rel = (D.EXP / f).resolve().relative_to(D.REPO.resolve()).as_posix()
        r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=D.REPO, capture_output=True)
        if r.returncode != 0 or r.stdout.replace(b"\r\n", b"\n") != (D.EXP / f).read_bytes().replace(b"\r\n", b"\n"):
            return False
    return True


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "preflight":
        validate()
        print(json.dumps(R.preflight(), indent=1, default=str))
    elif ph == "run1":
        validate()
        if not frozen_at_head():
            raise SystemExit("frozen protocol files are not committed at HEAD")
        print(json.dumps(R.run1(), indent=1, default=str)[-3000:])
    elif ph == "freeze2":
        rec = R.freeze2()
        print(json.dumps({k: v for k, v in rec.items() if k not in ("wager_histories", "bank")}, indent=1, default=str)[-3000:])
    elif ph == "run2":
        validate()
        print(json.dumps(R.run2(), indent=1, default=str)[-3000:])
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
