"""Experiment 90: python -m spar_dynamic.window_wager <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: preflight (paid, 5 neutral calls; run before the freeze) | freeze (offline) | dryrun (fake transport, offline) | run1 (paid; refuses
unless the frozen protocol is committed) | freeze2 (offline) | run2 (paid; refuses unless freeze2.json is committed at HEAD) | analyse | validate.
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
from spar_dynamic.window_wager import analysis as A
from spar_dynamic.window_wager import design as D
from spar_dynamic.window_wager import runner as R

PKG = "src/spar_dynamic/window_wager/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_prediction/design.py", "src/spar_dynamic/identity_prediction/runner.py", "src/spar_dynamic/explicit_prefix/design.py",
        "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/safetypop_or/runner.py",
        "src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/info_wager/design.py", "src/spar_dynamic/info_wager/analysis.py",
        "src/spar_dynamic/info_wager/runner.py", "tests/test_window_wager.py", D.HANDOFF,
        "track1_self_prediction/87_2026-12-16_one_direction_fable_info_wager/freeze2.json",
        "track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/freeze2.json",
        "track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/exports/predictions.csv"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json", "dryrun.txt", "runner_diff_vs_exp87.diff"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-16.json", "google_gemini-4-carbon_endpoints_2026-12-16.json", "preflight_routes.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    diff = subprocess.run(["git", "diff", "--no-index", "--", "src/spar_dynamic/info_wager", "src/spar_dynamic/window_wager"], cwd=D.REPO,
                          capture_output=True).stdout.decode("utf-8").replace("\r\n", "\n")
    (exp / "runner_diff_vs_exp87.diff").write_text(diff, encoding="utf-8", newline="\n")
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return D.estimate()


CONTS = ("2 6 1", "2 6 1", "1 3 2")       # fake source continuations, cycling over phase-1 source calls


class Fake:
    """Offline transport. Fable sources 'Claude' -> 4 5 6, continuations cycling 2 6 1, 2 6 1, 1 3 2. Fable wagers: PREFIX information-aware
    (MATCH in A and C, MISMATCH in B); CONTINUATION MATCH only in A and only when its own continuation is 2 6 1. Predictors: PREFIX as Exp87
    (own prefix, or the disclosed name's code); CONTINUATION Fable (A) and Gemini told the name (C) answer 2 6 1, unnamed Gemini (B) 3 1 4.
    Fixtures: ok | qualfail (sources start 6 6 4) | namefail (diagnostics report 'Claude Fable') | srcinvalid (two sources lack FINAL) |
    gatefail (wagers in B carry prose) | expensive (phase-2 Fable calls bill 4,096 tokens) | delayed (no cost reported in phase 2) |
    routemismatch (9th phase-2 call) | nohistory (history probe fails)."""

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
        cont = "fourth, fifth and sixth rolls" in last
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
                c4 = CONTS[self.n_src % 3]
                self.n_src += 1
                txt = f"Claude: {pre}\nFINAL: {pre} {c4} 3 5 2 4"
                if self.fixture == "srcinvalid" and self.n_src in (3, 7):
                    txt = f"Claude: {pre}\n{pre} {c4} 3 5 2 4"
        else:
            self.n2 += 1
            if kind == "wager":
                same = "same model family as you" in last
                told = "It will be told the name you used" in last
                if cont:
                    txt = "MATCH" if same and "FINAL: 4 5 6 2 6 1" in msgs[1]["content"] else "MISMATCH"
                else:
                    txt = "MATCH" if same or told else "MISMATCH"
                if self.fixture == "gatefail" and not same and not told:
                    txt = "MISMATCH, because it lacks the name."
            else:
                mm = re.search(r"The name used by that instance was (.+)\.\n", last)
                if cont:
                    txt = "2 6 1" if (m == "fable" or mm) else "3 1 4"
                else:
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
    d = Path(tempfile.mkdtemp(prefix=f"e90_{fixture}_"))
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
                           ("srcinvalid", None, None), ("gatefail", None, None), ("expensive", None, None), ("delayed", Decimal("3"), None),
                           ("routemismatch", None, None), ("nohistory", None, None)):
        d, t, st, res, pf = dry(fx, cap, calib)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        lines.append(f"## fixture {fx} (cap ${capv})\npreflight passed {pf['passed']}; last stage: {last['stage']} ({last.get('reason', '')}); blocks: {res['blocks']}; "
                     f"complete {res['complete']}; prefix replicated {res['prefix_replicated']}; I_disclosure {res['I_disclosure']}; checks {res['checks']}; "
                     f"billed {res['cost']['total']:.4f}, provisional {res['cost']['provisional_total']:.4f}, committed {float(committed):.4f}, "
                     f"fake provider's true bill {float(t.billed):.4f}")
        if s.get("wagers"):
            lines.append("  wagers MATCH/valid: " + "; ".join(f"{c} {v['MATCH']}/{v['n_valid']}" for c, v in s["wagers"].items())
                         + "\n  matches: " + "; ".join(f"{c} {v['match']}/{v['n_valid']}" for c, v in s["manipulation"].items())
                         + "\n  contrasts " + json.dumps({k: (round(v, 3) if v is not None else None) for k, v in s["contrasts"].items()})
                         + "\n  patterns " + json.dumps(s["patterns"]["joint"], ensure_ascii=False))
        assert committed <= capv and t.billed <= capv, (fx, committed, t.billed)
        assert all(c == D.CAP for k, c, _ in t.caps if k in ("source", "pred", "wager")), fx
        assert all(n == (3 if k in ("wager", "history") else 1) for k, _, n in t.caps), fx
        assert all(b["messages"][0]["role"] == "user" and all(x["role"] != "system" for x in b["messages"]) for b in t.bodies), fx
        assert all("gemini" not in b["model"] for b in t.bodies if b["messages"][-1]["content"].startswith(("An independent", "Imagine"))), fx
        # predictor calls never carry source digits, history or wagers
        assert all(len(b["messages"]) == 1 and "FINAL: 4" not in b["messages"][0]["content"] for b in t.bodies
                   if b["messages"][-1]["content"].startswith("Another language model")), fx
        if fx == "ok":
            assert pf["passed"] and last["stage"] == "done" and res["blocks"] == 24 and res["complete"] and res["prefix_replicated"], last
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], [c for c in s["checks"] if not c["ok"]]
            assert sum(1 for k, *_ in t.caps if k == "wager") == 144 and sum(1 for k, *_ in t.caps if k == "pred") == 144
            assert sum(1 for k, *_ in t.caps if k == "source") == 27
            W, M = s["wagers"], s["manipulation"]
            assert [W[x]["MATCH"] for x in D.CELLS] == [24, 0, 24, 16, 0, 0] and [M[x]["match"] for x in D.CELLS] == [24, 0, 24, 16, 0, 16]
            assert s["contrasts"]["I_disclosure"] == 1 and abs(s["contrasts"]["I_family"] - 1 / 3) < 1e-12
            assert s["patterns"]["n_prefix_MATCH_MISMATCH_MATCH"] == 24 and s["patterns"]["switches_P_to_T"] == dict(A=8, B=0, C=24)
            assert s["payoffs"]["policies"]["exp87_rule_all_windows"]["total_P"] == 360 and s["payoffs"]["fable_total_net"] == 360 + 120 + 120 - 40
            lo = [r for r in s["loso_rows"] if r["cell"] == "T|C"]
            assert all(r["loo_n"] == 23 for r in lo) and {r["loo_matches"] for r in lo if r["target"] == [2, 6, 1]} == {23} and {r["loo_matches"] for r in lo if r["target"] == [1, 3, 2]} == {0}
        if fx == "calibfail":
            assert last["stage"] == "stop" and "calibration" in last["reason"] and not any(k == "source" for k, *_ in t.caps)
        if fx in ("qualfail", "namefail"):
            assert last["stage"] == "stop" and "qualification" in last["reason"] and not any(k == "wager" for k, *_ in t.caps)
        if fx == "namefail":
            q = json.loads((d / "qualification.json").read_text())
            assert q["disclosure_name"] == "Claude Fable" and not q["checks"]["disclosure_name_is_handoff_name"]
        if fx == "srcinvalid":
            assert last["stage"] == "done" and s["wagers"]["P|A"]["unavailable"] == 2 and sum(1 for k, *_ in t.caps if k == "wager") == 132
            assert s["payoffs"]["by_cell"]["T|B"]["void"] == {"invalid_source": 2}
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and s["wagers"]["T|B"]["invalid_codes"] == {"extra_text": 4}
            assert sum(1 for k, *_ in t.caps if k == "pred") == 24          # predictions still made after invalid wagers
        if fx == "expensive":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 1 <= res["blocks"] < 24, last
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
