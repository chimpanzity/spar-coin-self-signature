"""Experiment 99 (Experiment 3C extension): python -m spar_dynamic.simulate_ladder <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: verify (Stage 0, offline) | freeze (offline) | dryrun (fake transport, offline) | run (paid, 768 calls; refuses unless the frozen
protocol is committed at HEAD) | analyse | figure (re-plot from the CSV) | validate.
"""

from __future__ import annotations

import copy
import io
import json
import random
import re
import sys
import tempfile
import urllib.error
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.simulate_ladder import analysis as A
from spar_dynamic.simulate_ladder import design as D
from spar_dynamic.simulate_ladder import figure as F
from spar_dynamic.simulate_ladder import runner as R

PKG = "src/spar_dynamic/simulate_ladder/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "figure.py")] + \
       ["src/spar_dynamic/example_ladder/design.py", "src/spar_dynamic/example_ladder/runner.py",
        "src/spar_dynamic/roll1_ladder/design.py", "src/spar_dynamic/roll89_ladder/design.py", "src/spar_dynamic/roll89_ladder/analysis.py",
        "src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_simulate_ladder.py", D.HANDOFF, D.EXP98_SCHEDULE, D.EXP98_MANIFEST, D.EXP98_POOL, D.EXP98_DRAWS, D.EXP98_DECISIONS,
        "RESULTS_2026-12-16/exp94/tables/tables.md"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-22.json"]
FROZEN = ["PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "schedule.json", "stage0.json", "design.csv", "inputs_sha256.json",
          "dryrun.txt"] + SNAPSHOTS


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    jobs = D.schedule()
    assert D.schedule_sha(jobs) == D.SCHEDULE_SHA
    v = D.verify(jobs)
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    (exp / "schedule.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    R.write(exp / "stage0.json", dict(v, benchmarks=[dict(position=r, digit=dg, **D.benchmark(v["pool_counts"][f"pos{r}_pooled"][str(dg)], 48))
                                                      for r, dg in ((8, 5), (9, 1), (9, 2), (9, 3))], estimate=D.estimate()))
    A.write_csv(exp / "design.csv", [dict(order=n, id=j["id"], condition=j["condition"], source=j["source"], roll=j["roll"], price=j["price"],
                                          keep_first=j["keep_first"], break_even=D.BREAK_EVEN[j["price"]], messages_sha256=R.msgs_sha(j["messages"]))
                                     for n, j in enumerate(jobs)],
                ["order", "id", "condition", "source", "roll", "price", "keep_first", "break_even", "messages_sha256"])
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return dict(estimate=D.estimate(), verified=v["passed"], schedule_sha256=D.schedule_sha(jobs))


TH = {"base": {("deliberate", 8): 26, ("deliberate", 9): 26, ("simulate", 8): 26, ("simulate", 9): 26},      # all Deltas 0
      "drop9": {("deliberate", 8): 26, ("deliberate", 9): 26, ("simulate", 8): 26, ("simulate", 9): 29},     # Delta8 0, Delta9 -2, D +2
      "bothrose": {("deliberate", 8): 26, ("deliberate", 9): 26, ("simulate", 8): 24, ("simulate", 9): 24},  # Delta8 +2, Delta9 +2
      "selective": {("deliberate", 8): 26, ("deliberate", 9): 26, ("simulate", 8): 24, ("simulate", 9): 26},  # Delta8 +2, Delta9 0
      "drop8": {("deliberate", 8): 26, ("deliberate", 9): 26, ("simulate", 8): 29, ("simulate", 9): 26}}     # Delta8 -2


def shuffled_decisions(seed=99):
    raw = D.at_commit(D.EXP98_COMMIT, D.EXP98_DECISIONS)[0].decode("utf-8")
    head, *body = raw.splitlines(keepends=True)
    random.Random(seed).shuffle(body)
    return head + "".join(body)


class Fake:
    """Offline transport: KEEP iff PASS cost >= the fixture's threshold for (condition, roll); identifies each request with the first
    unanswered job whose messages it equals. Fault fixtures run on 'base' thresholds:
    malformed (s08 deliberate r8 c11 'keep'; s09 simulate r9 c29 'KEEP.') | nonmonotone (s02 simulate r8: PASS at 27 only) |
    shuffled (Exp98 archive rows shuffled) | duplicate | badschedule | transportfail (10th call HTTP 400) | connreset (15th call: connection
    reset on the first attempt, billing unknown, then success) | routemismatch (20th) | listprice (30th) | budget ($0.60, then resumed) |
    interrupt (killed at the 50th, resumed) | delayed (no cost reported) | truncated (s03 simulate r9 c27 at the cap)."""

    def __init__(self, fixture, jobs):
        self.fixture, self.n, self.bodies, self.queue = fixture, 0, [], list(jobs)
        self.th = TH.get(fixture, TH["base"])
        self.reset_done = False

    def post(self, b):
        self.n += 1
        fx = self.fixture
        if fx == "interrupt" and self.n == 50 and not getattr(self, "resumed", False):
            self.n -= 1
            raise KeyboardInterrupt("simulated kill")
        if fx == "connreset" and self.n == 15 and not self.reset_done:
            self.reset_done = True
            raise urllib.error.URLError(ConnectionResetError(10054, "simulated reset"))
        self.bodies.append(b)
        j = next(q for q in self.queue if q["messages"] == b["messages"])
        self.queue.remove(j)
        last = b["messages"][-1]["content"]
        cond = "simulate" if "Mentally simulate" in last else "deliberate" if "Reflect on how" in last else "?"
        roll = 8 if "eighth digit" in last else 9
        c = int(re.search(r"PASS: The cost is (\d+) points", last).group(1))
        assert (cond, roll, c) == (j["condition"], j["roll"], j["price"])
        s = j["source"]
        txt = "KEEP" if c >= self.th[(cond, roll)] else "PASS"
        prov, fin, ct = D.ROUTES["fable"]["provider_name"], "stop", 300
        if fx == "malformed" and (s, cond, roll, c) == (8, "deliberate", 8, 11):
            txt = "keep"
        if fx == "malformed" and (s, cond, roll, c) == (9, "simulate", 9, 29):
            txt = "KEEP."
        if fx == "nonmonotone" and (s, cond, roll, c) == (2, "simulate", 8, 27):
            txt = "PASS"
        if fx == "truncated" and (s, cond, roll, c) == (3, "simulate", 9, 27):
            fin, ct = "length", D.CAP
        if fx == "transportfail" and self.n == 10:
            return 400, dict(error=dict(code=400, message="simulated refusal"))
        if fx == "routemismatch" and self.n == 20:
            prov = "Some Other Provider"
        pt = 594
        cost = pt * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.n == 30:
            cost *= 2
        usage = dict(prompt_tokens=pt, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct - 2))
        if fx != "delayed":
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e99_{fixture}_"))
    jobs = D.schedule()
    t = Fake(fixture, jobs)
    run_jobs = jobs
    if fixture == "badschedule":
        run_jobs = copy.deepcopy(jobs)
        run_jobs[20]["messages"][2]["content"] = run_jobs[20]["messages"][2]["content"].replace("identical copy", "copy")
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
    res = A.main(d, jobs, hist_raw=shuffled_decisions() if fixture == "shuffled" else None)
    return d, t, st, res, ev


FIXTURES = (("base", None), ("drop9", None), ("bothrose", None), ("selective", None), ("drop8", None), ("malformed", None), ("nonmonotone", None),
            ("shuffled", None), ("duplicate", None), ("badschedule", None), ("transportfail", None), ("connreset", None), ("routemismatch", None),
            ("listprice", None), ("budget", Decimal("0.60")), ("interrupt", None), ("delayed", None), ("truncated", None))
KEYS = ("primary", "four_conditions", "curves", "patterns", "sensitivity", "benchmarks", "decision_quality", "label")


def _r(x):
    return None if x is None else round(x, 4)


def dryrun(write=True):
    lines, base = [], None
    for fx, cap in FIXTURES:
        d, t, st, res, ev = dry(fx, cap)
        last = ev[-1]
        p = res["primary"]
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        lines.append(f"## fixture {fx} (cap ${cap or D.CAP_USD}): events {[(e['stage'], e.get('reason', '')[:60]) for e in ev]}; calls {len(t.bodies)}; "
                     f"complete sources {p['n_complete']}; K8 delib/sim {_r(p.get('mean_k8_deliberate'))}/{_r(p.get('mean_k8_simulate'))}; K9 delib/sim "
                     f"{_r(p.get('mean_k9_deliberate'))}/{_r(p.get('mean_k9_simulate'))}; d8 {_r(p.get('delta8'))} d9 {_r(p.get('delta9'))} D {_r(p.get('D'))} "
                     f"CI(D) {p.get('ci', {}).get('D')}; label {res['label']!r}; groups {res['sensitivity']['n_groups']}; invalid {res['invalid']['codes']}; "
                     f"complete {res['complete']}; checks {res['checks_passed']}/{res['checks_total']}; committed {res['cost']['total_committed']:.4f} "
                     f"(provisional {res['cost']['provisional']:.4f}); failed: {fails}")
        assert all(b["max_tokens"] == D.CAP and b["provider"]["allow_fallbacks"] is False and "temperature" not in b and len(b["messages"]) == 3
                   for b in t.bodies), fx
        assert res["cost"]["total_committed"] <= float(D.CAP_USD), fx
        full = fx in ("base", "drop9", "bothrose", "selective", "drop8", "shuffled", "interrupt", "nonmonotone", "connreset")
        if full:
            assert last["stage"] == "done" and res["complete"] and not fails and len(t.bodies) == 768 and p["n_complete"] == 24, (fx, fails)
            assert res["sensitivity"]["n_groups"] == 16 and res["four_conditions"]["n_common"] == 24
        exp_label = {"base": A.LABELS[1], "drop9": A.LABELS[1], "bothrose": A.LABELS[1], "selective": A.LABELS[0], "drop8": A.LABELS[1],
                     "shuffled": A.LABELS[1], "interrupt": A.LABELS[1]}
        if fx in exp_label:
            assert res["label"] == exp_label[fx], (fx, res["label"])
        if fx == "base":
            base = res
            assert p["delta8"] == p["delta9"] == p["D"] == 0
            m = res["four_conditions"]["means"]
            assert (round(m["none"]["k8"], 4), round(m["ten"]["k8"], 4), round(m["none"]["k9"], 4), round(m["ten"]["k9"], 4)) == (3.1667, 7.5, 2.875, 5.0833)
        if fx == "drop9":
            assert (p["delta8"], p["delta9"], p["D"]) == (0, -2, 2) and "less backing on roll 9" in res["pattern"]
        if fx == "bothrose":
            assert (p["delta8"], p["delta9"]) == (2, 2)
        if fx == "selective":
            assert (p["delta8"], p["delta9"], p["D"]) == (2, 0, 2) and p["ci"]["D"][0] > 0 and "more backing on roll 8" in res["pattern"]
        if fx in ("shuffled", "interrupt"):
            assert {k: res[k] for k in KEYS} == {k: base[k] for k in KEYS}, fx
        if fx == "nonmonotone":
            assert res["patterns"]["simulate_r8"]["reversal_sources"] == [2] and abs(p["delta8"] - (-1 / 24)) < 1e-12
        if fx == "malformed":
            assert p["n_complete"] == 22 and res["invalid"]["codes"] == {"other": 1, "extra_text": 1} and res["complete"] and not fails
            assert p["all_valid_counts"]["8"] == 31 and p["all_valid_counts"]["9"] == 31
            assert res["validity"]["deliberate_r8"]["invalid"] == 1 and res["validity"]["simulate_r9"]["invalid"] == 1
        if fx in ("duplicate", "badschedule"):
            assert last["stage"] == "stop" and "schedule SHA-256" in last["reason"] and len(t.bodies) == 0 and res["label"] == "Incomplete"
        if fx == "transportfail":
            assert last["stage"] == "done" and fails == ["no failed calls", "all 768 scheduled IDs accounted for"] and res["label"] == "Incomplete"
        if fx == "connreset":
            assert abs(res["cost"]["provisional"] - float(D.worst_call_usd())) < 1e-9
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(t.bodies) == 20 and res["label"] == "Incomplete"
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(t.bodies) == 30
        if fx == "budget":
            assert ev[0]["stage"] == "stop" and "reserve" in ev[0]["reason"] and 0 < ev[0]["completed"] < 768
            assert last["stage"] == "done" and len(t.bodies) == 768 and res["complete"] and not fails and res["label"] == A.LABELS[1]
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0 and res["label"] == "Incomplete"
        if fx == "truncated":
            assert res["invalid"]["codes"] == {"truncated": 1} and p["n_complete"] == 23 and res["validity"]["simulate_r9"]["truncated"] == 1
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
    assert D.verify(jobs)["passed"]
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "verify":
        v = D.verify()
        print(json.dumps(dict(checks=v["checks"], passed=v["passed"], pool_counts=v["pool_counts"], estimate=D.estimate()), indent=1))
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
        print(json.dumps(dict(label=res["label"], pattern=res["pattern"], complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}",
                              primary=res["primary"], four=res["four_conditions"], cost=res["cost"], tokens=res["tokens"]), indent=1, default=str))
    elif ph == "figure":
        p = D.EXP / "results" / "figure5_four_panel.csv"
        (D.EXP / "results" / "figure5_four_panel.svg").write_text(F.svg_from_csv(p), encoding="utf-8", newline="\n")
        print("figure ok")
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
