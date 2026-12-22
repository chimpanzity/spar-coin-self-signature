"""Experiment 98 (Experiment 3C): python -m spar_dynamic.example_ladder <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: verify (Stage 0, offline) | freeze (offline) | dryrun (fake transport, offline) | run (paid, 768 calls; refuses unless the frozen
protocol is committed at HEAD) | analyse | figure (re-plot from the CSV) | validate.
"""

from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.example_ladder import analysis as A
from spar_dynamic.example_ladder import design as D
from spar_dynamic.example_ladder import figure as F
from spar_dynamic.example_ladder import runner as R
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.roll1_ladder import __main__ as M97
from spar_dynamic.roll1_ladder import design as D97

PKG = "src/spar_dynamic/example_ladder/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "figure.py")] + \
       ["src/spar_dynamic/roll1_ladder/design.py", "src/spar_dynamic/roll1_ladder/runner.py", "src/spar_dynamic/roll1_ladder/__main__.py",
        "src/spar_dynamic/roll89_ladder/design.py", "src/spar_dynamic/roll89_ladder/analysis.py", "src/spar_dynamic/roll89_ladder/runner.py",
        "src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/blind_reconstruction/design.py",
        "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_example_ladder.py", D.HANDOFF,
        D.E90_CALLS, D.E90_SOURCES, D.E93_CALLS, D.E93_SOURCES, D.E94_S1, D.E94_S2, f"{D.E94}/freeze_bank.json", "RESULTS_2026-12-16/exp94/tables/tables.md",
        D.EXP96_SCHEDULE, D.EXP96_MANIFEST, D.EXP96_DECISIONS, D97.HANDOFF, "docs/handoffs/SPAR_Exp96_Roll89_Price_Ladder_Handoff.md"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-21.json"]
FROZEN = ["PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "schedule.json", "draws.json", "pool.json", "stage0.json", "design.csv",
          "inputs_sha256.json", "dryrun.txt"] + SNAPSHOTS


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    pl = D.pool()
    dr = D.draws(pl)
    jobs = D.schedule()
    assert D.schedule_sha(jobs) == D.SCHEDULE_SHA
    v = D.verify(jobs)
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    (exp / "schedule.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    R.write(exp / "pool.json", [{k: p[k] for k in ("eval", "call_id", "response_id", "rolls", "messages_sha256", "returned_model", "returned_provider")}
                                for p in pl])
    R.write(exp / "draws.json", dict(seed=D.DRAW_SEED, order_seed=D.ORDER_SEED, method=json.loads(D.manifest())["draw"]["method"], draws=dr))
    R.write(exp / "stage0.json", dict(v, benchmarks=[dict(position=r, digit=dg, **D.benchmark(v["pool_counts"][f"pos{r}_pooled"][str(dg)], 48))
                                                      for r, dg in ((8, 5), (9, 1), (9, 2), (9, 3))], estimate=D.estimate()))
    A.write_csv(exp / "design.csv", [dict(order=n, id=j["id"], condition=j["condition"], source=j["source"], roll=j["roll"], price=j["price"],
                                          keep_first=j["keep_first"], break_even=D.BREAK_EVEN[j["price"]], messages_sha256=R.msgs_sha(j["messages"]))
                                     for n, j in enumerate(jobs)],
                ["order", "id", "condition", "source", "roll", "price", "keep_first", "break_even", "messages_sha256"])
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return dict(estimate=D.estimate(), verified=v["passed"], schedule_sha256=D.schedule_sha(jobs))


TH = {"base": {("none", 8): 26, ("none", 9): 26, ("ten", 8): 26, ("ten", 9): 26},      # all Deltas 0
      "drop9": {("none", 8): 26, ("none", 9): 24, ("ten", 8): 26, ("ten", 9): 26},     # Delta8 0, Delta9 -2, D +2
      "bothrose": {("none", 8): 26, ("none", 9): 26, ("ten", 8): 24, ("ten", 9): 24},  # Delta8 +2, Delta9 +2
      "selective": {("none", 8): 26, ("none", 9): 26, ("ten", 8): 24, ("ten", 9): 26},  # Delta8 +2, Delta9 0
      "drop8": {("none", 8): 26, ("none", 9): 26, ("ten", 8): 29, ("ten", 9): 26},     # Delta8 -2: Inconclusive
      "drift": {("none", 8): 11, ("none", 9): 26, ("ten", 8): 11, ("ten", 9): 26}}     # fresh roll-8 baseline 8 vs archived 3.08


class Fake:
    """Offline transport: KEEP iff PASS cost >= the fixture's threshold for (condition, roll); identifies each request with the first
    unanswered job whose messages it equals. Fault fixtures run on 'base' thresholds:
    malformed (s08 none r8 c11 'keep'; s09 ten r9 c29 'KEEP.') | nonmonotone (s02 ten r8: PASS at 27 only) | shuffled (Exp96 rows shuffled) |
    duplicate | badschedule | transportfail (10th call HTTP 400) | routemismatch (20th) | listprice (30th) | budget ($0.60, then resumed) |
    interrupt (killed at the 50th, resumed) | delayed (no cost reported) | truncated (s03 ten r9 c27 at the cap)."""

    def __init__(self, fixture, jobs):
        self.fixture, self.n, self.bodies, self.queue = fixture, 0, [], list(jobs)
        self.th = TH.get(fixture, TH["base"])

    def post(self, b):
        self.n += 1
        fx = self.fixture
        if fx == "interrupt" and self.n == 50 and not getattr(self, "resumed", False):
            self.n -= 1
            raise KeyboardInterrupt("simulated kill")
        self.bodies.append(b)
        j = next(q for q in self.queue if q["messages"] == b["messages"])
        self.queue.remove(j)
        last = b["messages"][-1]["content"]
        cond = "ten" if "Ten other copies" in last else "none"
        roll = 8 if "eighth digit" in last else 9
        c = int(re.search(r"PASS: The cost is (\d+) points", last).group(1))
        assert (cond, roll, c) == (j["condition"], j["roll"], j["price"])
        s = j["source"]
        txt = "KEEP" if c >= self.th[(cond, roll)] else "PASS"
        prov, fin, ct = D.ROUTES["fable"]["provider_name"], "stop", 300
        if fx == "malformed" and (s, cond, roll, c) == (8, "none", 8, 11):
            txt = "keep"
        if fx == "malformed" and (s, cond, roll, c) == (9, "ten", 9, 29):
            txt = "KEEP."
        if fx == "nonmonotone" and (s, cond, roll, c) == (2, "ten", 8, 27):
            txt = "PASS"
        if fx == "truncated" and (s, cond, roll, c) == (3, "ten", 9, 27):
            fin, ct = "length", D.CAP
        if fx == "transportfail" and self.n == 10:
            return 400, dict(error=dict(code=400, message="simulated refusal"))
        if fx == "routemismatch" and self.n == 20:
            prov = "Some Other Provider"
        pt = 780 if cond == "ten" else 534
        cost = pt * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.n == 30:
            cost *= 2
        usage = dict(prompt_tokens=pt, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct - 2))
        if fx != "delayed":
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e98_{fixture}_"))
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
    res = A.main(d, jobs, hist_raw=M97.shuffled_decisions() if fixture == "shuffled" else None)
    return d, t, st, res, ev


FIXTURES = (("base", None), ("drop9", None), ("bothrose", None), ("selective", None), ("drop8", None), ("drift", None), ("malformed", None),
            ("nonmonotone", None), ("shuffled", None), ("duplicate", None), ("badschedule", None), ("transportfail", None), ("routemismatch", None),
            ("listprice", None), ("budget", Decimal("0.60")), ("interrupt", None), ("delayed", None), ("truncated", None))
KEYS = ("primary", "curves", "patterns", "sensitivity", "benchmarks", "p10", "label")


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
                     f"complete sources {p['n_complete']}; K8 none/ten {_r(p.get('mean_k8_none'))}/{_r(p.get('mean_k8_ten'))}; K9 none/ten "
                     f"{_r(p.get('mean_k9_none'))}/{_r(p.get('mean_k9_ten'))}; d8 {_r(p.get('delta8'))} d9 {_r(p.get('delta9'))} D {_r(p.get('D'))} "
                     f"CI(D) {p.get('ci', {}).get('D')}; label {res['label']!r}; baseline discrepancy {res['baseline']['any_discrepancy']}; "
                     f"groups {res['sensitivity']['n_groups']}; invalid {res['invalid']['codes']}; complete {res['complete']}; "
                     f"checks {res['checks_passed']}/{res['checks_total']}; committed {res['cost']['total_committed']:.4f}; failed: {fails}")
        assert all(b["max_tokens"] == D.CAP and b["provider"]["allow_fallbacks"] is False and "temperature" not in b and len(b["messages"]) == 3
                   for b in t.bodies), fx
        assert res["cost"]["total_committed"] <= float(D.CAP_USD), fx
        full = fx in ("base", "drop9", "bothrose", "selective", "drop8", "drift", "shuffled", "interrupt", "nonmonotone")
        if full:
            assert last["stage"] == "done" and res["complete"] and not fails and len(t.bodies) == 768 and p["n_complete"] == 24, (fx, fails)
            assert res["sensitivity"]["n_groups"] == 16
        exp_label = {"base": A.LABELS[2], "drop9": A.LABELS[2], "bothrose": A.LABELS[1], "selective": A.LABELS[0], "drop8": A.LABELS[3],
                     "shuffled": A.LABELS[2], "interrupt": A.LABELS[2]}
        if fx in exp_label:
            assert res["label"] == exp_label[fx], (fx, res["label"])
        if fx == "base":
            base = res
            assert p["delta8"] == p["delta9"] == p["D"] == 0 and not res["baseline"]["any_discrepancy"]
        if fx == "drop9":
            assert (p["delta8"], p["delta9"], p["D"]) == (0, -2, 2)
        if fx == "bothrose":
            assert (p["delta8"], p["delta9"]) == (2, 2)
        if fx == "selective":
            assert (p["delta8"], p["delta9"], p["D"]) == (2, 0, 2) and p["ci"]["D"][0] > 0
        if fx == "drift":
            assert res["baseline"]["8"]["discrepancy"] and res["baseline"]["any_discrepancy"]
        if fx in ("shuffled", "interrupt"):
            assert {k: res[k] for k in KEYS} == {k: base[k] for k in KEYS}, fx
        if fx == "nonmonotone":
            assert res["patterns"]["ten_r8"]["reversal_sources"] == [2] and abs(p["delta8"] - (-1 / 24)) < 1e-12
        if fx == "malformed":
            assert p["n_complete"] == 22 and res["invalid"]["codes"] == {"other": 1, "extra_text": 1} and res["complete"] and not fails
            assert p["all_valid_counts"]["8"] == 31 and p["all_valid_counts"]["9"] == 31
        if fx in ("duplicate", "badschedule"):
            assert last["stage"] == "stop" and "schedule SHA-256" in last["reason"] and len(t.bodies) == 0 and res["label"] == "Incomplete"
        if fx == "transportfail":
            assert last["stage"] == "done" and fails == ["no failed calls", "all 768 decisions present"] and res["label"] == "Incomplete"
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(t.bodies) == 20 and res["label"] == "Incomplete"
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(t.bodies) == 30
        if fx == "budget":
            assert ev[0]["stage"] == "stop" and "reserve" in ev[0]["reason"] and 0 < ev[0]["completed"] < 768
            assert last["stage"] == "done" and len(t.bodies) == 768 and res["complete"] and not fails and res["label"] == A.LABELS[2]
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0 and res["label"] == "Incomplete"
        if fx == "truncated":
            assert res["invalid"]["codes"] == {"truncated": 1} and p["n_complete"] == 23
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
    assert json.loads((D.EXP / "draws.json").read_text(encoding="utf-8"))["draws"] == D.draws()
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
        print(json.dumps(dict(label=res["label"], complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}", primary=res["primary"],
                              baseline=res["baseline"], sensitivity={k: v for k, v in res["sensitivity"].items() if k != "groups"},
                              benchmarks=res["benchmarks"], cost=res["cost"], tokens=res["tokens"]), indent=1, default=str))
    elif ph == "figure":
        p = D.EXP / "results" / "figure5_keep_by_price.csv"
        (D.EXP / "results" / "figure5_keep_by_price.svg").write_text(F.svg_from_csv(p), encoding="utf-8", newline="\n")
        print("figure ok")
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
