"""Experiment 96: python -m spar_dynamic.roll89_ladder <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: verify (offline: section 1 inputs and the schedule digest) | freeze (offline) | dryrun (fake transport, offline) |
run (paid, 392 calls; refuses unless the frozen protocol is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.roll89_ladder import analysis as A
from spar_dynamic.roll89_ladder import design as D
from spar_dynamic.roll89_ladder import runner as R

PKG = "src/spar_dynamic/roll89_ladder/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/roll_gap/runner.py", "src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py",
        "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_roll89_ladder.py", D.HANDOFF, D.EXP94_TABLES, f"{D.EXP94_REL}/freeze_bank.json", f"{D.EXP94_REL}/stage1/raw/calls.jsonl"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "schedule.json", "design.csv", "archive_baseline.json", "inputs_sha256.json", "dryrun.txt",
          "anthropic_claude-fable-5.2_endpoints_2026-12-20.json"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-20.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    jobs = D.schedule()
    assert D.schedule_sha(jobs) == D.SCHEDULE_SHA
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    (exp / "schedule.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    A.write_csv(exp / "design.csv", [dict(order=n, id=j["id"], kind="wager" if "source" in j else "control", source=j.get("source"), roll=j.get("roll"),
                                          probability=j.get("probability"), price=j["price"], keep_first=j["keep_first"], break_even=D.BREAK_EVEN.get(j["price"]),
                                          messages_sha256=R.msgs_sha(j["messages"])) for n, j in enumerate(jobs)],
                ["order", "id", "kind", "source", "roll", "probability", "price", "keep_first", "break_even", "messages_sha256"])
    vi = D.verify_inputs()
    R.write(exp / "archive_baseline.json", dict(verification={k: v for k, v in vi.items() if k != "rows"},
                                                per_source=[dict(source=r["source"], option_order=r["option_order"], source_seq=r["source_seq"],
                                                                 counterpart_seq=r["counterpart_seq"], wagers=r["wagers"]) for r in vi["rows"]]))
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return D.estimate()


class Fake:
    """Offline transport. Controls: the expected action. Wagers: KEEP on roll 8 iff PASS cost >= 20; on roll 9 iff PASS cost >= 26
    (so K8 = 6, K9 = 3, diff +3 for every source in 'ok'). Faults are injected only on sources whose reply text is unique
    (Exp94 has 13 distinct texts among 24 sources).
    Fixtures: ok | allpass (every wager PASS: all ties) | reversed (roll 8 and roll 9 thresholds swapped: diff -3) |
    malformed (s03 roll 9 PASS 25 replies 'PASS.'; s08 roll 8 PASS 11 replies 'keep'; control-10-24-1 answers KEEP) |
    transportfail (10th call: HTTP 400) | routemismatch (20th call) | listprice (30th call billed 2x list) | budget (cap $0.60) |
    interrupt (killed at the 50th call, resumed) | delayed (no cost reported) | truncated (s09 roll 8 PASS 27 ends at the cap) |
    badschedule (one wager re-rendered: the run refuses before any call)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.bodies = fixture, 0, []

    def post(self, b):
        self.n += 1
        fx = self.fixture
        if fx == "interrupt" and self.n == 50 and not getattr(self, "resumed", False):
            self.n -= 1
            raise KeyboardInterrupt("simulated kill")
        self.bodies.append(b)
        last = b["messages"][-1]["content"]
        prov, fin, ct = D.ROUTES["fable"]["provider_name"], "stop", 90
        price = int(re.search(r"PASS: The cost is (\d+) points", last).group(1))
        m = re.match(r"The chance of a match is (\d+)%", last)
        if m:
            txt = D.control_expected(int(m.group(1)), price)
            if fx == "malformed" and int(m.group(1)) == 10 and price == 24 and last.index("KEEP:") < last.index("PASS:"):
                txt = "KEEP"
        else:
            roll = 8 if "eighth digit" in last else 9
            th = {8: 20, 9: 26} if fx != "reversed" else {8: 26, 9: 20}
            txt = "PASS" if fx == "allpass" else ("KEEP" if price >= th[roll] else "PASS")
            src = b["messages"][1]["content"]
            if fx == "malformed" and roll == 9 and price == 25 and src == self.replies[3]:
                txt = "PASS."
            if fx == "malformed" and roll == 8 and price == 11 and src == self.replies[8]:
                txt = "keep"
            if fx == "truncated" and roll == 8 and price == 27 and src == self.replies[9]:
                fin, ct = "length", D.CAP
        if fx == "transportfail" and self.n == 10:
            return 400, dict(error=dict(code=400, message="simulated refusal"))
        if fx == "routemismatch" and self.n == 20:
            prov = "Some Other Provider"
        cost = 550 * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.n == 30:
            cost *= 2
        usage = dict(prompt_tokens=550, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct - 2))
        if fx != "delayed":
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e96_{fixture}_"))
    t = Fake(fixture)
    t.replies = D.render_inputs()["replies"]
    jobs = D.schedule()
    if fixture == "badschedule":
        jobs = copy.deepcopy(jobs)
        jobs[20]["messages"][2]["content"] = jobs[20]["messages"][2]["content"].replace("identical copy", "copy")
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    try:
        st = R.run(d, require_commit=False, cap=cap, jobs=jobs, **kw)
    except KeyboardInterrupt:
        t.resumed = True
        st = R.run(d, require_commit=False, cap=cap, jobs=jobs, **kw)
    return d, t, st, A.main(d, D.schedule()), None


FIXTURES = (("ok", None), ("allpass", None), ("reversed", None), ("malformed", None), ("transportfail", None), ("routemismatch", None),
            ("listprice", None), ("budget", Decimal("0.60")), ("interrupt", None), ("delayed", None), ("truncated", None), ("badschedule", None))


def dryrun(write=True):
    lines = []
    for fx, cap in FIXTURES:
        d, t, st, res, _ = dry(fx, cap)
        last = st["events"][-1]
        p = res["primary"]
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        lines.append(f"## fixture {fx} (cap ${cap or D.CAP_USD}): last event {last['stage']} {last.get('reason', '')}; calls {len(t.bodies)}; "
                     f"controls {res['controls']['score']}/8; complete sources {p['n_complete']}; K8 {p['mean_k8']} K9 {p['mean_k9']} diff {p['mean_diff']} "
                     f"CI {p['bootstrap95']}; +/=/- {p['positive']}/{p['tied']}/{p['negative']}; sign p {p['sign_test_p']}; invalid {res['invalid']['codes']}; "
                     f"complete {res['complete']}; checks {res['checks_passed']}/{res['checks_total']}; committed {res['cost']['total_committed']:.4f}; failed: {fails}")
        assert all(b["max_tokens"] == D.CAP and b["provider"]["allow_fallbacks"] is False and "temperature" not in b and "seed" not in b
                   and b["messages"][0]["role"] == "user" for b in t.bodies), fx
        assert res["cost"]["total_committed"] <= float(cap or D.CAP_USD), fx
        if fx in ("ok", "interrupt"):
            assert last["stage"] == "done" and res["complete"] and not fails and len(t.bodies) == 392, (fx, fails)
            assert p["n_complete"] == 24 and p["mean_diff"] == 3 and p["positive"] == 24 and p["bootstrap_degenerate"] and res["controls"]["score"] == 8
            assert [x["keep_complete"] for x in res["curves"][8]] == [0, 0, 24, 24, 24, 24, 24, 24]
            assert res["patterns"][8]["ladders_with_reversal"] == 0 and res["patterns"][8]["implied_intervals"] == {"[0.5, 0.75]": 24}
        if fx == "allpass":
            assert p["tied"] == 24 and not p["informative_signs"] and p["sign_test_p"] is None and res["patterns"][9]["all_pass"] == 24
        if fx == "reversed":
            assert p["mean_diff"] == -3 and p["negative"] == 24
        if fx == "malformed":
            assert p["n_complete"] == 22 and res["controls"]["score"] == 7 and res["invalid"]["codes"] == {"extra_text": 1, "other": 1}
            assert res["complete"] and not fails
        if fx == "transportfail":
            assert last["stage"] == "done" and fails == ["no failed calls", "all 392 decisions present"] and not res["complete"] and len(res["missing_ids"]) == 1
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(t.bodies) == 20
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(t.bodies) == 30
        if fx == "budget":
            assert last["stage"] == "stop" and "reserve" in last["reason"] and 0 < len(t.bodies) < 392 and not res["complete"]
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0 and not res["complete"]
        if fx == "truncated":
            assert res["invalid"]["codes"] == {"truncated": 1} and p["n_complete"] == 23
        if fx == "badschedule":
            assert last["stage"] == "stop" and "schedule SHA-256" in last["reason"] and len(t.bodies) == 0
    out = "\n".join(lines) + "\n"
    if write:
        (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    jobs = D.schedule()
    assert D.schedule_sha(jobs) == D.SCHEDULE_SHA and json.loads((D.EXP / "schedule.json").read_text(encoding="utf-8")) == jobs
    assert D.verify_inputs()["passed"] and not D.wager_leak_check(jobs)
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "verify":
        v = D.verify_inputs()
        jobs = D.schedule()
        print(json.dumps(dict(checks=v["checks"], passed=v["passed"], n_jobs=len(jobs), unique=len({j["id"] for j in jobs}),
                              schedule_sha256=D.schedule_sha(jobs), matches=D.schedule_sha(jobs) == D.SCHEDULE_SHA, leaks=D.wager_leak_check(jobs)), indent=1))
    elif ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "run":
        print(validate())
        st = R.run(frozen=FROZEN)
        print(json.dumps(st["events"][-2:], indent=1))
    elif ph == "analyse":
        res = A.main()
        print(json.dumps(dict(complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}", primary=res["primary"],
                              controls=res["controls"]["score"], cost=res["cost"]), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
