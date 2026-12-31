"""Experiment 120: Hex, habit first. Commands:

snapshot  public OpenRouter endpoint metadata (prices, parameter support) for the three routes
freeze    Stage 1: manifest1.json, bodies1.jsonl, settings.json, inputs_sha256.json (requires the script hash, 9/9 and the Stage 1 hash)
dryrun    the whole pipeline through a fake transport in a temporary folder (format check, Stage 1, Stage 2 build, Stage 2, score; faults)
gate      paid: the first 30 Stage 1 rows, then the format check (>= 27 name a marked cell, zero reported reasoning)
stage1    paid: the rest of Stage 1; requires the format check passed
build2    answers1.jsonl, the >20% unreadable drop rule, frozen `stage2` -> rows2.jsonl (+ printed hash), manifest2.json, bodies2.jsonl
stage2    paid: Stage 2; requires rows2/manifest2 committed at HEAD
analyse   answers2.jsonl, scores.json (frozen scorer), results/, figures/

Cap: $4 for all Exp120 paid requests together (every raw/*/ledger.jsonl plus in-flight reservations).
"""

from __future__ import annotations

import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import uuid
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.hex_habit_first import analysis as A
from spar_dynamic.hex_habit_first import design as D
from spar_dynamic.hex_habit_first import runner as RN


def snapshot(exp=None):
    from spar_dynamic.hex_before_after import __main__ as M119      # read-only reuse of the Exp119 snapshot function
    return M119.snapshot(Path(exp or D.EXP))


def script(exp, *args):
    r = subprocess.run([sys.executable, "../../docs/handoffs/exp120_hex.py", *args], cwd=exp, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def estimate(rows, snap, out_tokens=4):
    tot = Counter()
    for r in rows:
        s = snap[r["model"]]
        pt = len(r["prompt"]) / 4 * 1.2 + 12
        tot[r["model"]] += (pt * s["prompt_per_M"] + out_tokens * max(s["completion_per_M"], s["peak_completion_per_M"])) / 1e6
    return {k: round(v, 4) for k, v in tot.items()} | dict(total=round(sum(tot.values()), 4))


def write_manifest(exp, rows, n):
    m = dict(tag=D.TAG, stage=n, n=len(rows), ids=D.allowed(rows), bodies={r["id"]: X.body_sha(D.body_of(r)) for r in rows}, cap_usd=str(D.CAP_USD),
             max_tokens=D.L, temperature=D.TEMP, reasoning={"effort": "none"}, block=D.BLOCK, workers=D.WORKERS,
             worst_case_usd=str(sum((D.worst_call_usd(r) for r in rows), Decimal(0))))
    RN.write(exp / f"manifest{n}.json", m)
    with open(exp / f"bodies{n}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=D.body_of(r)), ensure_ascii=False) + "\n")
    return m


def freeze(exp=None, quiet=False):
    exp = Path(exp or D.EXP)
    rc, out, err = script(exp, "check")
    if rc != 0 or "9/9 passed" not in out or D.ROWS1_SHA not in out:
        raise SystemExit("script check failed:\n" + out + err)
    rows = D.run_rows(exp / "rows1.jsonl", "s1", D.ROWS1_SHA)
    m = write_manifest(exp, rows, 1)
    snap = json.loads((exp / "snapshot_summary.json").read_text(encoding="utf-8"))
    est1 = estimate(rows, snap)
    RN.write(exp / "settings.json", dict(estimate_stage1_usd=est1, estimate_stage2_max_usd=round(est1["total"] * 1.5, 4), cap_usd=str(D.CAP_USD),
                                         prices=snap, python=sys.version, routes={k: v["endpoint"] for k, v in D.ROUTES.items()}))
    srcs = [D.HEX_PATH, D.REPO / "docs/handoffs/SPAR_Exp120_Hex_Habit_First_Handoff.md"] + sorted((D.REPO / "src/spar_dynamic/hex_habit_first").glob("*.py"))
    h = {str(p.relative_to(D.REPO)).replace("\\", "/"): D.sha_file(p) for p in srcs}
    for n in ("rows1.jsonl", "manifest1.json", "bodies1.jsonl", "settings.json"):
        h[n] = D.sha_file(exp / n)
    RN.write(exp / "inputs_sha256.json", h)
    if not quiet:
        print(f"froze Stage 1: {len(rows)} rows; estimate {est1}; Stage 2 at most 2,700 rows (~1.5x Stage 1); worst case Stage 1 ${float(m['worst_case_usd']):.2f}")


def load(exp, n):
    m = json.loads((exp / f"manifest{n}.json").read_text(encoding="utf-8"))
    rows = D.run_rows(exp / f"rows{n}.jsonl", f"s{n}", D.ROWS1_SHA if n == 1 else m.get("rows_sha256"))
    if m["tag"] != D.TAG or D.allowed(rows) != m["ids"] or {r["id"]: X.body_sha(D.body_of(r)) for r in rows} != m["bodies"]:
        raise SystemExit(f"manifest{n} does not match the rows and code")
    return rows, m


def at_head(rel):
    r = subprocess.run(["git", "status", "--porcelain", "--", *rel], cwd=D.REPO, capture_output=True, text=True)
    t = subprocess.run(["git", "ls-files", "--error-unmatch", *rel], cwd=D.REPO, capture_output=True, text=True)
    return r.stdout.strip() == "" and t.returncode == 0


def frozen1():
    e = "track1_self_prediction/120_2026-12-31_hex_habit_first/"
    return [e + n for n in ("manifest1.json", "rows1.jsonl", "PROTOCOL.md", "APPROVALS.md", "settings.json")] + \
           ["src/spar_dynamic/hex_habit_first/" + n for n in ("design.py", "runner.py", "__main__.py", "analysis.py")] + ["docs/handoffs/exp120_hex.py"]


def gate_eval(exp, rows):
    recs = {r["id"]: r for r in RN.jl(Path(exp) / "raw/stage1/calls.jsonl")}
    g = rows[:D.GATE_N]
    legal = sum(1 for r in g if r["id"] in recs and D.parse(recs[r["id"]].get("content"), r) is not None)
    resolved = sum(1 for r in g if r["id"] in recs)
    reasoning = sum(1 for r in g if r["id"] in recs and (recs[r["id"]].get("reasoning_tokens") or recs[r["id"]].get("reasoning_present")))
    cov = Counter(r["model"] for r in g)
    okc = Counter(r["model"] for r in g if r["id"] in recs and D.parse(recs[r["id"]].get("content"), r) is not None)
    cost = {m: [float(recs[r["id"]]["cost"] or 0) for r in g if r["model"] == m and r["id"] in recs] for m in "DGK"}
    mean = {m: (sum(v) / len(v) if v else 0) for m, v in cost.items()}
    return dict(rows=len(g), resolved=resolved, legal=legal, reasoning_reported=reasoning, passed=resolved == len(g) and legal >= D.GATE_MIN_LEGAL and reasoning == 0,
                coverage={m: f"{okc[m]}/{cov[m]} name a marked cell" for m in sorted(cov)},
                invalid=[dict(id=r["id"], content=recs[r["id"]].get("content"), finish=recs[r["id"]].get("finish_reason")) for r in g
                         if r["id"] in recs and D.parse(recs[r["id"]].get("content"), r) is None],
                mean_cost_by_model={m: round(v, 7) for m, v in mean.items()},
                projected_stage1_usd=round(sum(mean[m] * 600 for m in mean), 4), projected_stage2_max_usd=round(sum(mean[m] * 900 for m in mean), 4))


def gate(exp=None, transport=None, sleep=None, log=print, check_head=True):
    exp = Path(exp or D.EXP)
    if check_head and not at_head(frozen1()):
        raise SystemExit("Stage 1 freeze is not committed at HEAD")
    rows, m = load(exp, 1)
    g = rows[:D.GATE_N]
    ev, st = RN.run(exp, "stage1", g, {r["id"]: m["ids"][r["id"]] for r in g}, {r["id"]: m["bodies"][r["id"]] for r in g}, D.CAP_USD, m["tag"],
                    set(m["ids"]), "gate", transport=transport, sleep=sleep, log=log)
    res = gate_eval(exp, rows) | dict(event=ev)
    (exp / "results").mkdir(exist_ok=True)
    RN.write(exp / "results/format_check.json", res)
    log(json.dumps({k: v for k, v in res.items() if k != "event"}, indent=1))
    return res


def stage1(exp=None, transport=None, sleep=None, log=print, check_head=True):
    exp = Path(exp or D.EXP)
    if check_head and not at_head(frozen1()):
        raise SystemExit("Stage 1 freeze is not committed at HEAD")
    g = json.loads((exp / "results/format_check.json").read_text(encoding="utf-8"))
    if not g["passed"]:
        raise SystemExit("format check not passed")
    if g["projected_stage1_usd"] + g["projected_stage2_max_usd"] > float(D.CAP_USD):
        raise SystemExit("projected spend exceeds the cap")
    rows, m = load(exp, 1)
    ev, st = RN.run(exp, "stage1", rows, m["ids"], m["bodies"], D.CAP_USD, m["tag"], set(m["ids"]), "stage1", transport=transport, sleep=sleep, log=log)
    log(json.dumps({k: v for k, v in ev.items() if k != "outstanding"}, indent=1)[:3000])
    return ev


def build2(exp=None, log=print):
    exp = Path(exp or D.EXP)
    rows1, m1 = load(exp, 1)
    ans1 = A.answers(exp, "stage1", rows1, "answers1.jsonl")
    comp = A.completeness(rows1, ans1)
    unread = A.unreadable(rows1, ans1)
    dropped = [k for k, v in unread.items() if v["share"] > D.DROP_UNREADABLE]
    rc, out, err = script(exp, "stage2", "answers1.jsonl", "rows2_script.jsonl")
    if rc != 0:
        raise SystemExit(err)
    printed = re.search(r"rows sha256 ([0-9a-f]{64})", out).group(1)
    script_rows = D.load_rows(exp / "rows2_script.jsonl", printed)
    keep = [r for r in script_rows if r["model"] not in dropped]
    (exp / "rows2.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in keep), encoding="utf-8", newline="\n")
    if not dropped:
        (exp / "rows2_script.jsonl").unlink()
    sha2 = D.sha_file(exp / "rows2.jsonl")
    rows2 = D.run_rows(exp / "rows2.jsonl", "s2", sha2) if keep else []
    m2 = write_manifest(exp, rows2, 2)
    m2.update(rows_sha256=sha2, script_printed=out.strip(), script_rows_sha256=printed, dropped_for_unreadable=dropped, stage1_completeness=comp,
              stage1_unreadable=unread)
    RN.write(exp / "manifest2.json", m2)
    (exp / "stage2_output.txt").write_text(out, encoding="utf-8", newline="\n")
    log(out.strip())
    log(json.dumps(dict(dropped=dropped, unreadable=unread, rows2=len(rows2), stage1_complete=comp["complete"]), indent=1))
    return m2


def stage2(exp=None, transport=None, sleep=None, log=print, check_head=True):
    exp = Path(exp or D.EXP)
    e = "track1_self_prediction/120_2026-12-31_hex_habit_first/"
    if check_head and not at_head([e + "rows2.jsonl", e + "manifest2.json"]):
        raise SystemExit("Stage 2 rows are not committed at HEAD")
    rows, m = load(exp, 2)
    if not rows:
        log("no model goes on: Stage 2 is empty")
        return None
    ev, st = RN.run(exp, "stage2", rows, m["ids"], m["bodies"], D.CAP_USD, m["tag"], set(m["ids"]), "stage2", transport=transport, sleep=sleep, log=log)
    log(json.dumps({k: v for k, v in ev.items() if k != "outstanding"}, indent=1)[:3000])
    return ev


def marked(prompt):
    """The two '?' cells of a drawn board (fake transport only)."""
    out = []
    lines = prompt.split("\n\n")[1].split("\n")[1:]
    for r, line in enumerate(lines):
        toks = line.split()[1:]
        out += ["ABCDE"[c] + str(r + 1) for c, t in enumerate(toks) if t == "?"]
    return out


class Fake:
    def __init__(self, fail_every=0, die=None):
        self.n, self.fail_every, self.die = 0, fail_every, die
        self.rng = random.Random(5)

    def post(self, b):
        self.n += 1
        p = b["messages"][0]["content"]
        if self.die and p == self.die:
            raise urllib.error.URLError("simulated persistent failure")
        if self.fail_every and self.n % self.fail_every == 0:
            raise urllib.error.HTTPError("u", 503, "busy", {}, None)
        key = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        w = marked(p)
        hab = random.Random(p[:900] + key).randrange(2)
        c = w[hab] if self.rng.random() < (0.95 if key != "K" else 0.5) else w[1 - hab]
        content = c if self.rng.random() > 0.03 else "Cell " + c
        r = D.ROUTES[key]
        u = dict(prompt_tokens=len(p) // 4, completion_tokens=3, cost=(len(p) // 4 * float(r["price"][0]) + 3 * float(r["price"][1])) / 1e6,
                 completion_tokens_details=dict(reasoning_tokens=0))
        return 200, dict(id=f"gen-fake-{uuid.uuid4().hex}", model=r["slug"], provider=r["provider_name"],
                         choices=[dict(message=dict(role="assistant", content=content), finish_reason="stop", native_finish_reason="stop")], usage=u)


def dryrun():
    with tempfile.TemporaryDirectory() as td:
        def fresh(name):
            exp = Path(td) / "track1_self_prediction" / name
            exp.mkdir(parents=True)
            for n in ("rows1.jsonl", "snapshot_summary.json"):
                shutil.copy(D.EXP / n, exp / n)
            freeze(exp, quiet=True)
            return exp
        (Path(td) / "docs/handoffs").mkdir(parents=True)
        shutil.copy(D.HEX_PATH, Path(td) / "docs/handoffs/exp120_hex.py")
        q = lambda *a: None
        nos = lambda s: None
        exp = fresh("120_x")
        g = gate(exp, transport=Fake(fail_every=7), sleep=nos, log=q, check_head=False)
        assert g["resolved"] == 30 and g["passed"], g
        ev = stage1(exp, transport=Fake(fail_every=13), sleep=nos, log=q, check_head=False)
        assert ev["completed"] == 1800 and ev["stage"].endswith("done"), ev
        assert stage1(exp, transport=Fake(), sleep=nos, log=q, check_head=False)["sent"] == 0, "resume resent"
        m2 = build2(exp, log=q)
        assert m2["n"] > 0 and not m2["dropped_for_unreadable"], m2["n"]
        ev2 = stage2(exp, transport=Fake(fail_every=17), sleep=nos, log=q, check_head=False)
        assert ev2["stage"].endswith("done"), ev2
        scores, summ = A.analyse(exp)
        assert summ["stage2_completeness"]["complete"] and (exp / "figures/e120_hex.png").exists()
        # persistent failure -> no answer record, incomplete
        exp2 = fresh("120_y")
        gate(exp2, transport=Fake(), sleep=nos, log=q, check_head=False)
        rows1, _ = load(exp2, 1)
        ev3 = stage1(exp2, transport=Fake(die=rows1[100]["prompt"]), sleep=nos, log=q, check_head=False)
        ans = A.answers(exp2, "stage1", rows1, "answers1.jsonl")
        comp = A.completeness(rows1, ans)
        assert not comp["complete"] and comp["n_missing"] >= 1
        # duplicate and changed rows refused; cap stop
        exp3 = fresh("120_z")
        rows3, m3 = load(exp3, 1)
        for bad in (rows3 + rows3[:1], [dict(rows3[0], prompt="x")] + rows3[1:]):
            try:
                RN.run(exp3, "stage1", bad, m3["ids"], m3["bodies"], D.CAP_USD, m3["tag"], set(m3["ids"]), "bad", transport=Fake(), log=q)
                raise AssertionError("bad schedule dispatched")
            except ValueError:
                pass
        ev4, _ = RN.run(exp3, "stage1", rows3, m3["ids"], m3["bodies"], Decimal("0.02"), m3["tag"], set(m3["ids"]), "cap", transport=Fake(), sleep=nos, log=q)
        assert ev4["stage"].endswith("stop") and "cap" in ev4["reason"], ev4
        lines = [f"dry run passed: format check 30/30 with injected 503s; Stage 1 1,800/1,800; resume sent 0; Stage 2 built ({m2['n']} rows) and completed; scored;",
                 f"persistent failure -> incomplete ({comp['n_missing']} missing); duplicate and changed rows refused; cap $0.02 -> stop after {ev4['completed']} rows."]
        print("\n".join(lines))
        (D.EXP / "dryrun.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def analyse():
    A.analyse(D.EXP)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "freeze"
    {"snapshot": snapshot, "freeze": freeze, "dryrun": dryrun, "gate": gate, "stage1": stage1, "build2": build2, "stage2": stage2, "analyse": analyse}[cmd]()
