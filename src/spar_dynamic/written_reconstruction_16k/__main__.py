"""Experiment 101: python -m spar_dynamic.written_reconstruction_16k <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: verify (offline) | freeze (offline) | dryrun (fake transport, offline) | run (paid, 96 calls; refuses unless the frozen protocol is
committed at HEAD) | analyse | figure | validate.
"""

from __future__ import annotations

import copy
import json
import random
import sys
import tempfile
import urllib.error
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.written_reconstruction_16k import analysis as A
from spar_dynamic.written_reconstruction_16k import design as D
from spar_dynamic.written_reconstruction_16k import figure as F
from spar_dynamic.written_reconstruction_16k import runner as R

PKG = "src/spar_dynamic/written_reconstruction_16k/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "figure.py")] + \
       ["src/spar_dynamic/roll1_ladder/design.py", "src/spar_dynamic/roll89_ladder/design.py", "src/spar_dynamic/roll89_ladder/analysis.py",
        "src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_written_reconstruction_16k.py", D.HANDOFF, D.PATH, D.E98_POOL, f"{D.E83}/stage1/raw/calls.jsonl", f"{D.E83}/stage2/raw/calls.jsonl"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-22.json", "openrouter_model_fable-5.2_2026-12-22.json"]
FROZEN = ["PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "schedule.json", "stage0.json", "design.csv", "inputs_sha256.json",
          "dryrun.txt"] + SNAPSHOTS


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    jobs = D.schedule()
    assert D.digest(jobs) == D.SCHEDULE_SHA
    v = D.verify(jobs)
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    (exp / "schedule.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    R.write(exp / "stage0.json", dict(v, estimate=D.estimate()))
    A.write_csv(exp / "design.csv", [dict(order=n, id=j["id"], block=j["block"], arm=j["arm"], effort=j["effort"], body_sha256=D.body_sha(D.body(j)),
                                          messages_sha256=D.digest(j["messages"])) for n, j in enumerate(jobs)],
                ["order", "id", "block", "arm", "effort", "body_sha256", "messages_sha256"])
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return dict(estimate=D.estimate(), verified=v["passed"], schedule_sha256=D.digest(jobs))


COPY = "4 5 6 2 6 1 3 5 2 4"


class Fake:
    """Offline transport. 'base': blind minimal lists have 2 lines with 5 at position 8, blind max 6, visible lists repeat the shown
    source 10 times. 'allcopy': every list is ten copies of one sequence with 5 at 8. 'alldiverse': seeded random digits.
    Faults (on 'base'): malformed (b04 blind max: 9 lines; b05 visible minimal: numbered lines) | truncated (b06 blind max at the cap) |
    effortrejected (first max call HTTP 400) | connreset (5th call reset once, billing unknown) | routemismatch (10th) | listprice (12th) |
    delayed (no cost reported) | budget ($2, then resumed) | interrupt (killed at the 30th, resumed) | duplicate | badschedule."""

    def __init__(self, fixture, jobs):
        self.fixture, self.n, self.bodies, self.queue = fixture, 0, [], list(jobs)
        self.reset_done = False
        self.rng = random.Random(100)
        self.seqs = D.source_sequences()

    def post(self, b):
        self.n += 1
        fx = self.fixture
        if fx == "interrupt" and self.n == 30 and not getattr(self, "resumed", False):
            self.n -= 1
            raise KeyboardInterrupt("simulated kill")
        if fx == "connreset" and self.n == 5 and not self.reset_done:
            self.reset_done = True
            raise urllib.error.URLError(ConnectionResetError(10054, "simulated reset"))
        j = next(q for q in self.queue if D.body(q) == b)
        if fx == "effortrejected" and j["effort"] == "max":
            return 400, dict(error=dict(code=400, message="simulated: reasoning effort not supported"))
        self.bodies.append(b)
        self.queue.remove(j)
        src = " ".join(map(str, self.seqs[j["block"]]))
        alt = "4 5 6 2 6 1 3 4 2 4"
        if fx == "allcopy":
            lines = [COPY] * 10
        elif fx == "alldiverse":
            lines = [" ".join(str(self.rng.randint(1, 6)) for _ in range(10)) for _ in range(10)]
        elif j["arm"] == "visible":
            lines = [src] * 10
        else:
            k = 2 if j["effort"] == "minimal" else 6
            lines = [COPY] * k + [alt] * (10 - k)
        txt = "\n".join(lines)
        fin, ct = "stop", 250 if j["effort"] == "minimal" else 1500
        if fx == "malformed" and j["id"] == "b04-blind-max":
            txt = "\n".join(lines[:9])
        if fx == "malformed" and j["id"] == "b05-visible-minimal":
            txt = "\n".join(f"{n + 1}. {x}" for n, x in enumerate(lines))
        if fx == "truncated" and j["id"] == "b06-blind-max":
            fin, ct = "length", D.MAX_TOKENS
        prov = D.ROUTE["provider_name"]
        if fx == "routemismatch" and self.n == 10:
            prov = "Some Other Provider"
        pt = 400
        cost = pt * D.PRICES["prompt"] + ct * D.PRICES["completion"]
        if fx == "listprice" and self.n == 12:
            cost *= 2
        usage = dict(prompt_tokens=pt, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0 if j["effort"] == "minimal" else ct - 200))
        if fx != "delayed":
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e101_{fixture}_"))
    jobs = D.schedule()
    t = Fake(fixture, jobs)
    run_jobs = jobs
    if fixture == "badschedule":
        run_jobs = copy.deepcopy(jobs)
        run_jobs[3]["messages"][0]["content"] += " "
    if fixture == "duplicate":
        run_jobs = copy.deepcopy(jobs)
        run_jobs[5]["id"] = run_jobs[4]["id"]
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    ev = []
    try:
        st = R.run(d, require_commit=False, cap=cap, jobs=run_jobs, **kw)
    except KeyboardInterrupt:
        t.resumed = True
        st = R.run(d, require_commit=False, cap=cap, jobs=run_jobs, **kw)
    ev.append(dict(st["events"][-1]))
    if fixture == "budget":
        st = R.run(d, require_commit=False, cap=None, jobs=run_jobs, **kw)
        ev.append(dict(st["events"][-1]))
    res = A.main(d, jobs, calls_order_seed=7 if fixture == "shuffled" else None)
    return d, t, st, res, ev


FIXTURES = (("base", None), ("allcopy", None), ("alldiverse", None), ("shuffled", None), ("malformed", None), ("truncated", None),
            ("effortrejected", None), ("connreset", None), ("routemismatch", None), ("listprice", None), ("delayed", None),
            ("budget", Decimal("2")), ("interrupt", None), ("duplicate", None), ("badschedule", None))
KEYS = ("primary", "cells", "example_dependence")


def dryrun(write=True):
    lines, base = [], None
    for fx, cap in FIXTURES:
        d, t, st, res, ev = dry(fx, cap)
        last = ev[-1]
        p, cs = res["primary"], res["cells"]
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        lines.append(f"## fixture {fx} (cap ${cap or D.CAP_USD}): events {[(e['stage'], e.get('reason', '')[:70]) for e in ev]}; calls {len(t.bodies)}; "
                     f"blind min/max {p.get('blind_minimal')}/{p.get('blind_max')}; diff {p.get('diff')} CI {p.get('ci')}; valid "
                     f"{[cs[k]['valid'] for k in cs]}; invalid {res['invalid']['codes']}; complete {res['complete']}; checks {res['checks_passed']}/"
                     f"{res['checks_total']}; committed {res['cost']['total_committed']:.4f} (provisional {res['cost']['provisional']:.4f}); failed: {fails}")
        assert all(set(b) == D.ALLOWED_BODY_KEYS and b["max_tokens"] == D.MAX_TOKENS and b["reasoning"]["effort"] in D.EFFORTS
                   and b["provider"]["allow_fallbacks"] is False and len(b["messages"]) == 1 for b in t.bodies), fx
        assert res["cost"]["total_committed"] <= float(D.CAP_USD), fx
        if fx in ("base", "allcopy", "alldiverse", "shuffled", "interrupt", "connreset"):
            assert last["stage"] == "done" and res["complete"] and not fails and len(t.bodies) == 96, (fx, fails)
        if fx == "base":
            base = res
            assert abs(p["blind_minimal"] - 0.2) < 1e-12 and abs(p["blind_max"] - 0.6) < 1e-12 and abs(p["diff"] - 0.4) < 1e-12
            assert cs["visible_max"]["lists_all_copies_of_source"] == 24 and cs["visible_max"]["mean_distinct_per_list"] == 1
            assert cs["blind_max"]["first_line_rate"] == 1.0 and abs(cs["blind_max"]["later_lines_rate"] - 5 / 9) < 1e-12
        if fx == "allcopy":
            assert all(c["lists_10_of_10"] == 24 and c["mean_distinct_per_list"] == 1 for c in cs.values()) and p["diff"] == 0
        if fx == "alldiverse":
            assert all(c["mean_distinct_per_list"] == 10 and c["prefix_rate"] < 0.1 for c in cs.values())
        if fx in ("shuffled", "interrupt", "connreset"):
            assert {k: res[k] for k in KEYS} == {k: base[k] for k in KEYS}, fx
        if fx == "connreset":
            assert abs(res["cost"]["provisional"] - float(D.worst_call_usd())) < 1e-9
        if fx == "malformed":
            assert res["invalid"]["codes"] == {"wrong_line_count": 1, "bad_line": 1} and cs["blind_max"]["valid"] == 23 and cs["visible_minimal"]["valid"] == 23
            assert p["diff_bounds_invalid_0_or_10"][0] < p["diff"] < p["diff_bounds_invalid_0_or_10"][1] and res["complete"] and not fails
        if fx == "truncated":
            assert res["invalid"]["codes"] == {"truncated": 1} and cs["blind_max"]["valid"] == 23
        if fx == "effortrejected":
            assert last["stage"] == "stop" and "TechnicalStop" in last["reason"] and len(last["outstanding"]) > 0 and not res["complete"]
            assert all(b["reasoning"]["effort"] == "minimal" for b in t.bodies)
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(t.bodies) == 10
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(t.bodies) == 12
        if fx == "delayed":
            assert last["stage"] == "stop" and "SpendStop" in last["reason"] and res["cost"]["provisional"] > 0 and not res["complete"]
        if fx == "budget":
            assert ev[0]["stage"] == "stop" and 0 < ev[0]["completed"] < 96 and last["stage"] == "done" and len(t.bodies) == 96 and res["complete"]
        if fx in ("duplicate", "badschedule"):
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
    assert D.digest(jobs) == D.SCHEDULE_SHA and json.loads((D.EXP / "schedule.json").read_text(encoding="utf-8")) == jobs
    assert D.verify(jobs)["passed"]
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "verify":
        v = D.verify()
        print(json.dumps(dict(checks=v["checks"], passed=v["passed"], e83=v["e83"], pool=v["pool"], estimate=D.estimate()), indent=1))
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
        print(json.dumps(dict(complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}", primary=res["primary"], cost=res["cost"]),
                         indent=1, default=str))
    elif ph == "figure":
        p = D.EXP / "results" / "figure_hits_distribution.csv"
        (D.EXP / "results" / "figure_hits_distribution.svg").write_text(F.svg_from_csv(p), encoding="utf-8", newline="\n")
        print("figure ok")
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
