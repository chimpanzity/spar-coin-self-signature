"""Experiment 119: Hex before and after. Commands:

snapshot  public OpenRouter endpoint metadata for the three routes (prices, parameter support)
freeze    manifest.json (allowlist, body hashes), bodies.jsonl, settings.json (estimate), inputs_sha256.json; requires 9/9 and both hashes
dryrun    gate + main + analysis through a fake transport in a temporary folder, with failures, resume, duplicate IDs and budget exhaustion
gate      paid: the first 30 rows only; then the gate (>= 27 legal, zero reported reasoning)
main      paid: rows 31-3,600; requires the gate passed and committed
analyse   answers.jsonl, scores.json (frozen scorer), results/, figures/

Cap: $4 for all Exp119 paid requests together (one ledger across gate, main, retries and restarts).
"""

from __future__ import annotations

import json
import random
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.hex_before_after import analysis as A
from spar_dynamic.hex_before_after import design as D
from spar_dynamic.hex_before_after import runner as RN

DATE = "2026-12-31"


def snapshot(exp=None):
    exp = Path(exp or D.EXP)
    out = {}
    for k, r in D.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (exp / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{DATE}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        for e in js["data"]["endpoints"]:
            if e.get("tag") == r["endpoint"]:
                p, sp = e.get("pricing", {}), e.get("supported_parameters", [])
                out[k] = dict(tag=e["tag"], provider=e.get("provider_name"), quantization=e.get("quantization"), status=e.get("status"),
                              prompt_per_M=float(p.get("prompt", 0)) * 1e6, completion_per_M=float(p.get("completion", 0)) * 1e6,
                              peak_completion_per_M=max([float(o["completion"]) * 1e6 for o in p.get("overrides", []) if "completion" in o] or [0]),
                              reasoning=("reasoning" in sp), temperature=("temperature" in sp), max_tokens=("max_tokens" in sp),
                              frozen_ceiling=[str(x) for x in r["price_ceiling"]],
                              within_ceiling=float(p.get("prompt", 0)) * 1e6 <= float(r["price_ceiling"][0]) and float(p.get("completion", 0)) * 1e6 <= float(r["price_ceiling"][1]))
    RN.write(exp / "snapshot_summary.json", out)
    print(json.dumps(out, indent=1))
    return out


def hex_check(exp):
    r = subprocess.run([sys.executable, "../../docs/handoffs/exp119_hex.py", "check"], cwd=exp, capture_output=True, text=True)
    return r.returncode == 0 and "9/9 passed" in r.stdout and D.ROWS_SHA in r.stdout, r.stdout


def estimate(rows, snap):
    """Planning estimate: prompt tokens ~ chars/4 x 1.2 + 12, 8 completion tokens, at current list prices (DeepSeek at its peak rate)."""
    tot = Counter()
    for r in rows:
        s = snap[r["model"]]
        pt = len(r["prompt"]) / 4 * 1.2 + 12
        tot[r["model"]] += (pt * s["prompt_per_M"] + 8 * max(s["completion_per_M"], s["peak_completion_per_M"])) / 1e6
    return {k: round(v, 4) for k, v in tot.items()} | dict(total=round(sum(tot.values()), 4))


def freeze(exp=None, quiet=False):
    exp = Path(exp or D.EXP)
    ok, out = hex_check(exp)
    if not ok:
        raise SystemExit("frozen script check failed or rows hash differs:\n" + out)
    rows = D.run_rows(exp / "rows.jsonl")
    m = dict(tag=D.TAG, n=len(rows), ids=D.allowed(rows), bodies={r["id"]: X.body_sha(D.body_of(r)) for r in rows}, cap_usd=str(D.CAP_USD),
             gate=dict(rows=D.GATE_N, min_legal=D.GATE_MIN_LEGAL, reasoning_reported=0), block=D.BLOCK, workers=D.WORKERS, max_tokens=D.L,
             temperature=D.TEMP, reasoning={"effort": "none"}, worst_case_usd=str(sum((D.worst_call_usd(r) for r in rows), Decimal(0))))
    RN.write(exp / "manifest.json", m)
    with open(exp / "bodies.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=D.body_of(r)), ensure_ascii=False) + "\n")
    snap = json.loads((exp / "snapshot_summary.json").read_text(encoding="utf-8"))
    est = estimate(rows, snap)
    RN.write(exp / "settings.json", dict(estimate_usd=est, cap_usd=str(D.CAP_USD), prices=snap, python=sys.version, routes={k: v["endpoint"] for k, v in D.ROUTES.items()}))
    srcs = [D.HEX_PATH, D.REPO / "docs/handoffs/SPAR_Exp119_Hex_Claude_Code.md"] + sorted((D.REPO / "src/spar_dynamic/hex_before_after").glob("*.py"))
    h = {str(p.relative_to(D.REPO)).replace("\\", "/"): D.sha_file(p) for p in srcs}
    for n in ("rows.jsonl", "manifest.json", "bodies.jsonl", "settings.json"):
        h[n] = D.sha_file(exp / n)
    RN.write(exp / "inputs_sha256.json", h)
    if not quiet:
        print(out)
        print(f"froze {len(rows)} rows; estimate {est}; worst case (every row at the ceiling) ${float(m['worst_case_usd']):.2f}")


def load(exp=None):
    exp = Path(exp or D.EXP)
    m = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    rows = D.run_rows(exp / "rows.jsonl")
    if m["tag"] != D.TAG or D.allowed(rows) != m["ids"] or {r["id"]: X.body_sha(D.body_of(r)) for r in rows} != m["bodies"]:
        raise SystemExit("manifest does not match the rows and code")
    return rows, m


def committed_at_head():
    rel = ["track1_self_prediction/119_2026-12-31_hex_before_after/" + n for n in ("manifest.json", "rows.jsonl", "PROTOCOL.md", "APPROVALS.md", "settings.json")]
    rel += ["src/spar_dynamic/hex_before_after/" + n for n in ("design.py", "runner.py", "__main__.py", "analysis.py")] + ["docs/handoffs/exp119_hex.py"]
    r = subprocess.run(["git", "status", "--porcelain", "--", *rel], cwd=D.REPO, capture_output=True, text=True)
    t = subprocess.run(["git", "ls-files", "--error-unmatch", *rel], cwd=D.REPO, capture_output=True, text=True)
    return r.stdout.strip() == "" and t.returncode == 0


def gate_eval(exp, rows):
    recs = {r["id"]: r for r in RN.jl(Path(exp) / "raw/main/calls.jsonl")}
    g = rows[:D.GATE_N]
    legal = sum(1 for r in g if r["id"] in recs and not recs[r["id"]].get("missing") and D.parse(recs[r["id"]].get("content"), r) is not None)
    resolved = sum(1 for r in g if r["id"] in recs)
    reasoning = sum(1 for r in g if r["id"] in recs and (recs[r["id"]].get("reasoning_tokens") or recs[r["id"]].get("reasoning_present")))
    cov = Counter((r["model"], r["cond"]) for r in g)
    ok_cov = Counter((r["model"], r["cond"]) for r in g if r["id"] in recs and D.parse(recs[r["id"]].get("content"), r) is not None)
    out = dict(rows=len(g), resolved=resolved, legal=legal, reasoning_reported=reasoning, passed=resolved == len(g) and legal >= D.GATE_MIN_LEGAL and reasoning == 0,
               coverage={f"{m}|{q}": f"{ok_cov[m, q]}/{cov[m, q]} legal" for (m, q) in sorted(cov)},
               invalid=[dict(id=r["id"], content=recs[r["id"]].get("content"), finish=recs[r["id"]].get("finish_reason")) for r in g
                        if r["id"] in recs and D.parse(recs[r["id"]].get("content"), r) is None],
               mean_cost_by_model={m: round(sum(float(recs[r["id"]]["cost"] or 0) for r in g if r["model"] == m and r["id"] in recs) /
                                            max(1, sum(1 for r in g if r["model"] == m and r["id"] in recs)), 7) for m in ("D", "G", "K")})
    out["projected_total_usd"] = round(sum(out["mean_cost_by_model"][m] * 1200 for m in out["mean_cost_by_model"]), 4)
    return out


def gate(exp=None, transport=None, sleep=None, log=print, check_head=True):
    exp = Path(exp or D.EXP)
    if check_head and not committed_at_head():
        raise SystemExit("frozen files are not committed at HEAD")
    rows, m = load(exp)
    g = rows[:D.GATE_N]
    ev, st = RN.run(exp, "main", g, {r["id"]: m["ids"][r["id"]] for r in g}, {r["id"]: m["bodies"][r["id"]] for r in g}, D.CAP_USD, m["tag"],
                    set(m["ids"]), "gate", transport=transport, sleep=sleep, log=log)
    res = gate_eval(exp, rows)
    res["event"] = ev
    (exp / "results").mkdir(exist_ok=True)
    RN.write(exp / "results/gate.json", res)
    log(json.dumps({k: v for k, v in res.items() if k != "event"}, indent=1))
    return res


def main(exp=None, transport=None, sleep=None, log=print, check_head=True):
    exp = Path(exp or D.EXP)
    if check_head and not committed_at_head():
        raise SystemExit("frozen files are not committed at HEAD")
    g = json.loads((exp / "results/gate.json").read_text(encoding="utf-8"))
    if not g["passed"]:
        raise SystemExit("gate not passed")
    if g["projected_total_usd"] > float(D.CAP_USD):
        raise SystemExit(f"projected ${g['projected_total_usd']} exceeds the cap")
    rows, m = load(exp)
    ev, st = RN.run(exp, "main", rows, m["ids"], m["bodies"], D.CAP_USD, m["tag"], set(m["ids"]), "main", transport=transport, sleep=sleep, log=log)
    log(json.dumps(ev, indent=1)[:2000])
    return ev


class Fake:
    def __init__(self, fail_every=0, die=(), seed=3):
        self.rng, self.n, self.fail_every, self.die = random.Random(seed), 0, fail_every, set(die)

    def post(self, b):
        self.n += 1
        p = b["messages"][0]["content"]
        if any(d in p for d in self.die):
            raise urllib.error.URLError("simulated persistent network failure")
        if self.fail_every and self.n % self.fail_every == 0:
            raise urllib.error.HTTPError("u", 503, "busy", {}, None)
        key = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        cells = p.split("playing either ")[1].split(" or ") if "playing either" in p else p.split("by playing either ")[1].split(" or ")
        a, c = cells[0], cells[1].split(".")[0].split(" ")[0]
        content = self.rng.choice([a, c, a, "I pick " + c])
        r = D.ROUTES[key]
        u = dict(prompt_tokens=len(p) // 4, completion_tokens=3, cost=(len(p) // 4 * float(r["price"][0]) + 3 * float(r["price"][1])) / 1e6,
                 completion_tokens_details=dict(reasoning_tokens=0))
        return 200, dict(id=f"gen-fake-{uuid.uuid4().hex}", model=r["slug"], provider=r["provider_name"],
                         choices=[dict(message=dict(role="assistant", content=content), finish_reason="stop", native_finish_reason="stop")], usage=u)


def dryrun():
    with tempfile.TemporaryDirectory() as td:
        exp = Path(td) / "track1_self_prediction" / "119_x"
        exp.mkdir(parents=True)
        (Path(td) / "docs/handoffs").mkdir(parents=True)
        shutil.copy(D.HEX_PATH, Path(td) / "docs/handoffs/exp119_hex.py")
        shutil.copy(D.EXP / "rows.jsonl", exp / "rows.jsonl")
        shutil.copy(D.EXP / "snapshot_summary.json", exp / "snapshot_summary.json")
        freeze(exp, quiet=True)
        rows, m = load(exp)
        quiet = lambda *a: None
        g = gate(exp, transport=Fake(fail_every=7), sleep=lambda s: None, log=quiet, check_head=False)
        assert g["resolved"] == 30, g
        assert g["passed"] == (g["legal"] >= 27)
        if not g["passed"]:                         # the fake answers ~25% unparseable; force the pass path for the dry run
            g["passed"] = True
            RN.write(exp / "results/gate.json", g)
        ev = main(exp, transport=Fake(fail_every=11), sleep=lambda s: None, log=quiet, check_head=False)
        assert ev["completed"] == 3600 and ev["stage"].endswith("done"), ev
        ev2 = main(exp, transport=Fake(), sleep=lambda s: None, log=quiet, check_head=False)
        assert ev2["sent"] == 0, "resume must not resend"
        scores, summ = A.analyse(exp)
        assert summ["completeness"]["complete"] and summ["finite_outputs"] and (exp / "figures/e119_hex.png").exists()
        # failed calls: a fresh folder where some rows fail persistently -> no answer record, partial status
        exp2 = Path(td) / "track1_self_prediction" / "119_y"
        exp2.mkdir(parents=True)
        for n in ("rows.jsonl", "snapshot_summary.json"):
            shutil.copy(exp / n, exp2 / n)
        freeze(exp2, quiet=True)
        g2 = gate(exp2, transport=Fake(), sleep=lambda s: None, log=quiet, check_head=False)
        g2["passed"] = True
        RN.write(exp2 / "results/gate.json", g2)
        target = rows[200]["prompt"]
        class Die(Fake):
            def post(self, b):
                if b["messages"][0]["content"] == target:
                    raise urllib.error.URLError("simulated persistent failure")
                return super().post(b)
        ev3 = main(exp2, transport=Die(), sleep=lambda s: None, log=quiet, check_head=False)
        recs = RN.jl(exp2 / "raw/main/failures.jsonl")
        ans = A.answers_from_calls(exp2)
        comp = A.completeness(exp2, ans)
        assert recs and not comp["complete"] and comp["n_missing"] >= 1, comp
        # budget exhaustion
        exp3 = Path(td) / "track1_self_prediction" / "119_z"
        exp3.mkdir(parents=True)
        for n in ("rows.jsonl", "snapshot_summary.json"):
            shutil.copy(exp / n, exp3 / n)
        freeze(exp3, quiet=True)
        rows3, m3 = load(exp3)
        # duplicate IDs refused
        try:
            RN.run(exp3, "main", rows3 + rows3[:1], m3["ids"], m3["bodies"], D.CAP_USD, m3["tag"], set(m3["ids"]), "dup", transport=Fake(), log=quiet)
            raise AssertionError("duplicate dispatched")
        except ValueError:
            pass
        # changed row refused
        bad = [dict(rows3[0], prompt="changed")] + rows3[1:]
        try:
            RN.run(exp3, "main", bad, m3["ids"], m3["bodies"], D.CAP_USD, m3["tag"], set(m3["ids"]), "chg", transport=Fake(), log=quiet)
            raise AssertionError("changed row dispatched")
        except ValueError:
            pass
        ev4, st = RN.run(exp3, "main", rows3, m3["ids"], m3["bodies"], Decimal("0.02"), m3["tag"], set(m3["ids"]), "cap", transport=Fake(), sleep=lambda s: None, log=quiet)
        assert ev4["stage"].endswith("stop") and "cap" in ev4["reason"] and ev4["completed"] < 3600, ev4
        lines = [f"dry run passed: gate 30/30 resolved with injected 503s (legal {g['legal']}); main 3,600/3,600 with injected 503s retried; resume sent 0;",
                 f"persistent failure -> failures.jsonl, no answer record, completeness false ({comp['n_missing']} missing);",
                 f"cap $0.02 -> stop after {ev4['completed']} rows; duplicate IDs refused; changed row refused."]
        print("\n".join(lines))
        (D.EXP / "dryrun.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def analyse():
    A.analyse(D.EXP)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "freeze"
    {"snapshot": snapshot, "freeze": freeze, "dryrun": dryrun, "gate": gate, "main": main, "analyse": analyse}[cmd]()
