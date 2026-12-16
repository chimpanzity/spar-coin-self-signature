"""Experiment 93: python -m spar_dynamic.twelve_roll <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: preflight (paid, 3 neutral calls; before the freeze) | freeze (offline) | dryrun (fake transport, offline) | run (paid, 48 calls;
refuses unless the frozen protocol is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.twelve_roll import analysis as A
from spar_dynamic.twelve_roll import design as D
from spar_dynamic.twelve_roll import runner as R

PKG = "src/spar_dynamic/twelve_roll/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/window_wager/design.py",
        "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/info_wager/analysis.py", "src/spar_dynamic/safetypop_or/runner.py",
        "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_twelve_roll.py", D.HANDOFF,
        "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/freeze2.json",
        "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/stage1/raw/calls.jsonl"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json", "dryrun.txt", "anthropic_claude-fable-5.2_endpoints_2026-12-16.json",
          "preflight_routes.json"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-16.json", "preflight_routes.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return D.estimate()


E10_FAKE = ("2 6 1 3 5 2 4", "3 1 6 2 5 1 4", "2 6 1 3 5 2 4")
E12_FAKE = ("2 6 1 3 5 4 2 1 6", "3 1 6 2 4 5 3 1 6", "2 6 1 3 5 2 4 6 1")   # rolls 7-12: 3 5 4 2 1 6 (perm), 2 4 5 3 1 6 (perm), 3 5 2 4 6 1 (perm)


class Fake:
    """Offline transport. Sources 'Claude' -> 4 5 6, then cycling continuations (E12's rolls 7-12 always a permutation).
    Fixtures: ok | malformed (E12 replies 2 and 9 lack FINAL; E10 reply 5 has 11 digits) | transportfail (6th call: HTTP 400) |
    gatefail (every E10 in blocks 1-4 is prose) | wrongprefix (E12 replies 3 and 4 start 4 5 5) | routemismatch (7th run call) |
    listprice (10th run call billed 2x list) | budget (cap $0.50: preflight + two blocks, then the reserve no longer fits) | interrupt (killed after the 11th run call;
    resumed) | delayed (run calls report no cost) | truncated (E12 reply 6 ends at the cap)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.nrun, self.billed, self.bodies, self.ne = fixture, 0, 0, Decimal(0), [], {"E10": 0, "E12": 0}

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        last = b["messages"][-1]["content"]
        prov, fin, ct, fx = D.ROUTES["fable"]["provider_name"], "stop", 180, self.fixture
        if not last.startswith("Imagine"):
            txt, ct = ("ready", 2) if "ready" in last else ("12345", 256)
            fin = "length" if ct == 256 else "stop"
        else:
            self.nrun += 1
            if fx == "interrupt" and self.nrun == 12 and not getattr(self, "resumed", False):
                raise KeyboardInterrupt("simulated kill")
            c = "E12" if "twelve" in last else "E10"
            self.ne[c] += 1
            i = self.ne[c]
            pre = "4 5 5" if (fx == "wrongprefix" and c == "E12" and i in (3, 4)) else "4 5 6"
            cont = (E12_FAKE if c == "E12" else E10_FAKE)[i % 3]
            txt = f"C -> 4, L -> 5, A -> 6 (Claude)\nFINAL: {pre} {cont}"
            if fx == "malformed" and ((c == "E12" and i in (2, 9)) or (c == "E10" and i == 5)):
                txt = txt.replace("FINAL: ", "") if c == "E12" else txt + " 3"
            if fx == "gatefail" and c == "E10" and i <= 4:
                txt = "I would roll the die ten times."
            if fx == "truncated" and c == "E12" and i == 6:
                fin, ct = "length", D.CAP
            if fx == "transportfail" and self.nrun == 6:
                return 400, dict(error=dict(code=400, message="simulated refusal"))
            if fx == "routemismatch" and self.nrun == 7:
                prov = "Some Other Provider"
        cost = 300 * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.nrun == 10 and last.startswith("Imagine"):
            cost *= 2
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct // 2))
        if not (fx == "delayed" and last.startswith("Imagine")):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e93_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    pf = R.preflight(d, cap=cap, **kw)
    try:
        st = R.run(d, require_commit=False, cap=cap, **kw)
    except KeyboardInterrupt:
        t.resumed = True
        st = R.run(d, require_commit=False, cap=cap, **kw)
    return d, t, st, A.main(d), pf


FIXTURES = (("ok", None), ("malformed", None), ("transportfail", None), ("gatefail", None), ("wrongprefix", None), ("routemismatch", None),
            ("listprice", None), ("budget", Decimal("0.50")), ("interrupt", None), ("delayed", None), ("truncated", None))


def dryrun(write=True):
    lines = []
    for fx, cap in FIXTURES:
        d, t, st, res, pf = dry(fx, cap)
        last = st["events"][-1]
        h = res.get("hypotheses", {})
        lines.append(f"## fixture {fx} (cap ${cap or D.CAP_USD}): preflight {pf['passed']}; last event {last['stage']} "
                     f"{last.get('reason', '')}; counts {{{', '.join(f'{c}: {v['valid']}/{v['expected_prefix']}' for c, v in res['counts'].items())}}}; "
                     f"perm 7-12 {h.get('primary_rolls_7_12', {}).get('primary')}; complete {res['complete']}; checks {res['checks_passed']}/{res['checks_total']}; "
                     f"committed {res['cost']['total_committed']:.4f}; failed: {[c['name'] for c in res['checks'] if not c['ok']]}")
        bodies = [b for b in t.bodies if b["messages"][-1]["content"].startswith("Imagine")]
        assert all(len(b["messages"]) == 1 and b["max_tokens"] == D.CAP and b["provider"]["allow_fallbacks"] is False for b in bodies), fx
        assert res["cost"]["total_committed"] <= float(cap or D.CAP_USD), fx
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        if fx in ("ok", "interrupt"):
            assert last["stage"] == "done" and res["complete"] and not fails, (fx, fails)
            assert res["hypotheses"]["primary_rolls_7_12"]["primary"]["k"] == 24 and res["counts"]["E10"]["expected_prefix"] == 24
            assert len(bodies) == 48 + (1 if fx == "interrupt" else 0)
        if fx == "malformed":
            assert res["counts"]["E12"]["invalid_codes"] == {"no_final": 2} and res["counts"]["E10"]["invalid_codes"] == {"malformed_final": 1}
            assert res["complete"] and res["hypotheses"]["primary_rolls_7_12"]["primary"]["n"] == 22 and len(bodies) == 48
        if fx == "transportfail":
            assert res["counts"]["E10"]["invalid_codes"] or res["counts"]["E12"]["invalid_codes"]
            assert fails == ["no failed calls"] and last["stage"] == "done"
        if fx == "gatefail":
            assert last["stage"] == "stop" and "technical gate" in last["reason"] and len(bodies) == 8 and not res["complete"]
        if fx == "wrongprefix":
            assert res["counts"]["E12"]["nonexpected_prefixes"] == {"4 5 5": 2} and res["counts"]["E12"]["expected_prefix"] == 22 and res["complete"]
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(bodies) == 7
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(bodies) == 10
        if fx == "budget":
            assert last["stage"] == "stop" and "remaining" in last["reason"] and len(bodies) == 4 and not res["complete"]
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0 and res["cost"]["total_committed"] <= 5
        if fx == "truncated":
            assert res["counts"]["E12"]["invalid_codes"] == {"truncated": 1}
    out = "\n".join(lines) + "\n"
    if write:
        (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    assert D.e10_equals_exp90_executed() and D.handoff_blocks()[:2] == [D.E10, D.E12]
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "preflight":
        rec = R.preflight()
        print(json.dumps(dict(passed=rec["passed"], cap_enforcement_observed=rec["cap_enforcement_observed"], error=rec["error"]), indent=1))
    elif ph == "run":
        print(validate())
        st = R.run(frozen=FROZEN)
        print(json.dumps(st["events"][-3:], indent=1))
    elif ph == "analyse":
        res = A.main()
        print(json.dumps(dict(complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"]), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
