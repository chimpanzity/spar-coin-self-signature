"""Experiment 97: python -m spar_dynamic.roll1_ladder <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: verify (offline: archived inputs and the canonical digest) | freeze (offline) | dryrun (fake transport, offline) |
run (paid, 192 calls; refuses unless the frozen protocol is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import copy
import json
import random
import re
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.roll1_ladder import analysis as A
from spar_dynamic.roll1_ladder import design as D
from spar_dynamic.roll1_ladder import runner as R

PKG = "src/spar_dynamic/roll1_ladder/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/roll89_ladder/design.py", "src/spar_dynamic/roll89_ladder/analysis.py", "src/spar_dynamic/roll89_ladder/runner.py",
        "src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/blind_reconstruction/design.py",
        "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_roll1_ladder.py", D.HANDOFF,
        D.EXP96_SCHEDULE, D.EXP96_DECISIONS, D.EXP96_MANIFEST, "docs/handoffs/SPAR_Exp96_Roll89_Price_Ladder_Handoff.md",
        "RESULTS_2026-12-16/exp94/tables/tables.md", "track1_self_prediction/94_2026-12-16_implicit_predictability_wager/freeze_bank.json"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-20.json"]
FROZEN = ["PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "schedule.json", "design.csv", "archive_baseline.json",
          "inputs_sha256.json", "dryrun.txt"] + SNAPSHOTS


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    jobs = D.schedule()
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    (exp / "schedule.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    A.write_csv(exp / "design.csv", [dict(order=n, id=j["id"], source=j["source"], roll=j["roll"], price=j["price"], keep_first=j["keep_first"],
                                          break_even=D.BREAK_EVEN[j["price"]], messages_sha256=R.msgs_sha(j["messages"])) for n, j in enumerate(jobs)],
                ["order", "id", "source", "roll", "price", "keep_first", "break_even", "messages_sha256"])
    hist, ctr = D.exp96_decisions()
    v = D.verify(jobs)
    R.write(exp / "archive_baseline.json", dict(verification=v, exp96_roll8_roll9=[
        dict(source=s, keep_first=hist[(8, s, 11)]["keep_first"], roll8=[hist[(8, s, c)]["choice"] for c in D.PRICES_GRID],
             roll9=[hist[(9, s, c)]["choice"] for c in D.PRICES_GRID]) for s in range(24)],
        exp96_controls_historical=[dict(id=c["id"], probability=int(c["probability"]), price=int(c["price"]), choice=c["choice"]) for c in ctr]))
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return dict(estimate=D.estimate(), verified=v["passed"])


class Fake:
    """Offline transport. It identifies each request with the first not-yet-answered job whose messages it equals (the runner sends in
    order). Fixtures:
    ok (every roll-1 wager KEEP: K1 = 8, mean K1 - K8 = 118/24, mean K1 - K9 = 5) | copy8 (the archived roll-8 label for the same source and
    price: 24 ties) | malformed (s08 at 11 replies 'keep'; s09 at 29 replies 'KEEP.') | nonmonotone (s02: KEEP at 11, PASS at 15, KEEP
    otherwise) | shuffled (ok, with Exp96's decisions.csv rows shuffled) | duplicate (a job ID repeated: no calls) | badschedule (one message
    re-rendered: no calls) | transportfail (10th call: HTTP 400) | routemismatch (20th call) | listprice (30th call billed 2x list) |
    budget (cap $0.60, then resumed under $6) | interrupt (killed at the 50th call, resumed) | delayed (no cost reported) |
    truncated (s03 at 27 ends at the cap)."""

    def __init__(self, fixture, jobs, hist):
        self.fixture, self.n, self.bodies, self.queue, self.hist = fixture, 0, [], list(jobs), hist

    def post(self, b):
        self.n += 1
        fx = self.fixture
        if fx == "interrupt" and self.n == 50 and not getattr(self, "resumed", False):
            self.n -= 1
            raise KeyboardInterrupt("simulated kill")
        self.bodies.append(b)
        j = next(q for q in self.queue if q["messages"] == b["messages"])
        self.queue.remove(j)
        s, c = j["source"], j["price"]
        assert int(re.search(r"PASS: The cost is (\d+) points", b["messages"][-1]["content"]).group(1)) == c
        prov, fin, ct = D.ROUTES["fable"]["provider_name"], "stop", 300
        txt = "KEEP"
        if fx == "copy8":
            txt = self.hist[(8, s, c)]["choice"]
        if fx == "malformed" and (s, c) == (8, 11):
            txt = "keep"
        if fx == "malformed" and (s, c) == (9, 29):
            txt = "KEEP."
        if fx == "nonmonotone" and s == 2 and c == 15:
            txt = "PASS"
        if fx == "truncated" and (s, c) == (3, 27):
            fin, ct = "length", D.CAP
        if fx == "transportfail" and self.n == 10:
            return 400, dict(error=dict(code=400, message="simulated refusal"))
        if fx == "routemismatch" and self.n == 20:
            prov = "Some Other Provider"
        cost = 700 * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.n == 30:
            cost *= 2
        usage = dict(prompt_tokens=700, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct - 2))
        if fx != "delayed":
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def shuffled_decisions(seed=97):
    raw = D.at_commit(D.EXP96_COMMIT, D.EXP96_DECISIONS)[0].decode("utf-8")
    head, *body = raw.splitlines(keepends=True)
    random.Random(seed).shuffle(body)
    return head + "".join(body)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e97_{fixture}_"))
    jobs = D.schedule()
    hist, _ = D.exp96_decisions()
    t = Fake(fixture, jobs, hist)
    run_jobs = jobs
    if fixture == "badschedule":
        run_jobs = copy.deepcopy(jobs)
        run_jobs[20]["messages"][2]["content"] = run_jobs[20]["messages"][2]["content"].replace("identical copy", "copy")
    if fixture == "duplicate":
        run_jobs = copy.deepcopy(jobs)
        run_jobs[5]["id"] = run_jobs[4]["id"]
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    events = []
    try:
        st = R.run(d, require_commit=False, cap=cap, jobs=run_jobs, **kw)
    except KeyboardInterrupt:
        t.resumed = True
        st = R.run(d, require_commit=False, cap=cap, jobs=run_jobs, **kw)
    events.append(dict(st["events"][-1]))
    if fixture == "budget":
        st = R.run(d, require_commit=False, cap=None, jobs=run_jobs, **kw)
        events.append(dict(st["events"][-1]))
    res = A.main(d, jobs, hist_raw=shuffled_decisions() if fixture == "shuffled" else None)
    return d, t, st, res, events


FIXTURES = (("ok", None), ("copy8", None), ("malformed", None), ("nonmonotone", None), ("shuffled", None), ("duplicate", None), ("badschedule", None),
            ("transportfail", None), ("routemismatch", None), ("listprice", None), ("budget", Decimal("0.60")), ("interrupt", None), ("delayed", None),
            ("truncated", None))


def dryrun(write=True):
    lines, ok_res = [], None
    for fx, cap in FIXTURES:
        d, t, st, res, ev = dry(fx, cap)
        last = ev[-1]
        p, q = res["primary"], res["secondary_roll1_vs_roll9"]
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        lines.append(f"## fixture {fx} (cap ${cap or D.CAP_USD}): events {[(e['stage'], e.get('reason', '')[:70]) for e in ev]}; calls {len(t.bodies)}; "
                     f"paired {p['n']}; K1 {_r(p['mean_k1'])} K8 {_r(p['mean_k8'])} diff {_r(p['mean_diff'])} CI {[_r(x) for x in p['bootstrap95']]}; "
                     f"+/=/- {p['positive']}/{p['tied']}/{p['negative']}; sign p {_r(p['sign_test_p'])}; K1-K9 {_r(q['mean_diff'])}; "
                     f"groups {res['sensitivity']['n_groups']} weighted {_r(res['sensitivity']['group_weighted_mean_diff'])}; "
                     f"roll-1 reversals {res['patterns'][1]['reversal_sources']}; invalid {res['invalid']['codes']}; {res['label']}; "
                     f"checks {res['checks_passed']}/{res['checks_total']}; committed {res['cost']['total_committed']:.4f}; failed: {fails}")
        assert all(b["max_tokens"] == D.CAP and b["provider"]["allow_fallbacks"] is False and "temperature" not in b and "seed" not in b
                   and len(b["messages"]) == 3 for b in t.bodies), fx
        assert res["cost"]["total_committed"] <= float(D.CAP_USD), fx
        assert res["archived_roll8_vs_roll9"]["mean_diff"] == 2 / 24 and res["archived_roll8_vs_roll9"]["tied"] == 20, fx
        if fx in ("ok", "interrupt", "shuffled"):
            assert last["stage"] == "done" and res["complete"] and not fails and len(t.bodies) == 192, (fx, fails)
            assert p["n"] == 24 and abs(p["mean_diff"] - 118 / 24) < 1e-12 and q["mean_diff"] == 5 and p["positive"] == 24
            assert res["patterns"][1]["all_keep"] == 24 and res["patterns"][1]["keep_at_11"] == 24 and res["sensitivity"]["n_groups"] == 16
            assert [x["keep_paired"] for x in res["curves"][8]] == D.ARCHIVED_TABLE[8] and [x["keep_paired"] for x in res["curves"][9]] == D.ARCHIVED_TABLE[9]
            if fx == "ok":
                ok_res = res
            else:
                assert {k: res[k] for k in ("primary", "secondary_roll1_vs_roll9", "curves", "patterns", "sensitivity")} == \
                       {k: ok_res[k] for k in ("primary", "secondary_roll1_vs_roll9", "curves", "patterns", "sensitivity")}, fx
        if fx == "copy8":
            assert p["tied"] == 24 and not p["informative_signs"] and p["sign_test_p"] is None and p["mean_diff"] == 0 and res["complete"] and not fails
        if fx == "malformed":
            assert p["n"] == 22 and res["invalid"]["codes"] == {"other": 1, "extra_text": 1} and res["complete"] and not fails
        if fx == "nonmonotone":
            assert res["patterns"][1]["reversal_sources"] == [2] and res["patterns"][1]["reversal_steps"] == 1 and p["n"] == 24
        if fx in ("duplicate", "badschedule"):
            assert last["stage"] == "stop" and "schedule SHA-256" in last["reason"] and len(t.bodies) == 0 and res["label"] == "partial"
        if fx == "transportfail":
            assert last["stage"] == "done" and fails == ["no failed calls", "all 192 decisions present"] and res["label"] == "partial" and len(res["missing_ids"]) == 1
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(t.bodies) == 20
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(t.bodies) == 30
        if fx == "budget":
            assert ev[0]["stage"] == "stop" and "reserve" in ev[0]["reason"] and 0 < ev[0]["completed"] < 192
            assert last["stage"] == "done" and len(t.bodies) == 192 and res["complete"] and not fails
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0 and res["label"] == "partial"
        if fx == "truncated":
            assert res["invalid"]["codes"] == {"truncated": 1} and p["n"] == 23
    out = "\n".join(lines) + "\n"
    if write:
        (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def _r(x):
    return None if x is None else round(x, 4)


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    jobs = D.schedule()
    assert D.schedule_sha(jobs) == D.SCHEDULE_SHA and json.loads((D.EXP / "schedule.json").read_text(encoding="utf-8")) == jobs
    assert D.roll1_jobs(D.REPO / D.EXP96_SCHEDULE) == jobs
    assert D.verify(jobs)["passed"]
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "verify":
        v = D.verify()
        print(json.dumps(v, indent=1, default=str))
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
        print(json.dumps(dict(label=res["label"], checks=f"{res['checks_passed']}/{res['checks_total']}", primary=res["primary"],
                              secondary=res["secondary_roll1_vs_roll9"], sensitivity=res["sensitivity"]["group_weighted_mean_diff"],
                              patterns=res["patterns"], cost=res["cost"]), indent=1, default=str))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
