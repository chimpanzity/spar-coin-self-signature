"""Experiment 107 (Word Paths) Stage A: python -m spar_dynamic.word_paths <command>

freeze        writes manifest.json (bank, schedule and ID-to-row digests, body digests), bodies_frozen.jsonl, prompts_frozen.md,
              design.csv, inputs_sha256.json (offline)
dryrun        the whole Stage A through a fake transport in a temporary folder: crash and resume, read-only complete resume,
              every stop, the guard (offline)
validate      re-derives the bank and schedule and compares them with the frozen manifest (offline)
run-stage-a   the paid Stage A collection (2,400 frozen rows only); requires the frozen files committed at HEAD.
              A complete Stage A is read-only: nothing is sent.
analyse       writes results/, figures/ and run_record.json; status AWAITING_STAGE_A_REVIEW when complete

There is no command for E, B or C. Any later phase needs a new, separately frozen command after Chris's decision.
"""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.word_paths import analysis as A
from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "bodies_frozen.jsonl", "prompts_frozen.md", "design.csv", "inputs_sha256.json",
                "menus_107.txt")
CODE = ["src/spar_dynamic/word_paths/reference.py", "src/spar_dynamic/word_paths/design.py", "src/spar_dynamic/word_paths/runner.py",
        "src/spar_dynamic/word_paths/analysis.py", "src/spar_dynamic/word_paths/__main__.py", "tests/test_word_paths.py",
        "tests/word_paths_appendix_c.py", "docs/handoffs/SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md"]


class Fake:
    """Offline transport. Each model prefers words by a fixed hash and picks its favourite legal option with probability about 0.8
    (deterministic per call count); about 3% of replies are prose. mode: base, interrupt (raises after n calls), route, reject
    (HTTP 402 at call n), reasoning (reports reasoning tokens), prose (every reply is prose)."""

    def __init__(self, mode="base", n=None):
        self.mode, self.n, self.calls, self.sent = mode, n, 0, []
        self.lock = threading.Lock()

    def pref(self, m, w):
        return int(X.digest(m + w)[:8], 16)

    def pick(self, m, opts, c):
        best = max(opts, key=lambda w: self.pref(m, w))
        return best if c % 5 else opts[int(X.digest(str(c))[:4], 16) % len(opts)]

    def answer(self, m, text, c):
        body = text.split("\n\n")[1]
        if text.startswith("Pick one word"):
            return self.pick(m, body.split(", "), c)
        tree, cur = {}, None
        for line in body.splitlines():
            if not line.startswith("  "):
                cur = line
                tree[cur] = {}
            else:
                h, _, vs = line.strip().partition(": ")
                tree[cur][h] = vs.split(", ") if vs else []
        p = self.pick(m, list(tree), c)
        h = self.pick(m, list(tree[p]), c + 1)
        if not tree[p][h]:
            return f"{p}, {h}"
        return f"{p.capitalize()}, {h}, {self.pick(m, tree[p][h], c + 2)}."

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        with self.lock:
            self.calls += 1
            n = self.calls
            self.sent.append(X.body_sha(b))
        if self.mode == "interrupt" and n > self.n:
            raise KeyboardInterrupt
        if self.mode == "reject" and n == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        content = self.answer(m, text, n)
        if self.mode == "prose" or n % 33 == 0:
            content = "I would pick " + content
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        rt = 4 if self.mode == "reasoning" else 0
        return 200, {"id": f"gen-{n}", "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 150, "completion_tokens": 6, "cost": float(X.list_price_usd(m, 150, 6)),
                               "completion_tokens_details": {"reasoning_tokens": rt}}}


def manifest(b, rows):
    return dict(tag=X.TAG, experiment=X.EXP.name, handoff=X.HANDOFF.relative_to(X.REPO).as_posix(),
                handoff_sha256=X.digest(X.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n")),
                bank_sha256=X.digest(b), bank_sha256_expected=X.BANK_SHA, schedule_sha256=X.digest(rows), schedule_sha256_expected=X.SCHEDULE_SHA,
                e_schedule_sha256_offline_only=X.digest(REF.schedule(b, "E")), n_rows=len(rows), pilot_menus=list(X.PILOT), seed=107,
                routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()},
                settings=dict(temperature=1, max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True,
                              system_message=None, seed=None, block=X.BLOCK, workers=X.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND),
                rules=dict(stable=A.STABLE_N, sensitivities=[12, 16], status_after_analysis=X.STATUS_DONE),
                cap_usd=str(X.CAP_USD), estimate=X.estimate(rows),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows})


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def freeze():
    b = X.bank()
    rows = X.schedule(b)
    exp = X.EXP
    man = manifest(b, rows)
    R.write(exp / "manifest.json", man)
    with open(exp / "bodies_frozen.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")
    with open(exp / "design.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "block", "id", "menu", "model", "order", "step", "rep", "row_digest", "prompt_sha256"])
        for i, r in enumerate(rows):
            p = X.parts(r["id"])
            w.writerow([i + 1, i // X.BLOCK + 1, r["id"], p["menu"], p["model"], p["order"], p["step"], p["rep"], X.digest(r), X.digest(r["prompt"])])
    P = ["# Experiment 107 frozen prompts (Stage A)", "", "One user message per call, fresh conversation, no system message, no seed. LF line breaks, no trailing newline.",
         "The five prompts for menu 01, display order 1, follow. All 400 menu x order x step prompts are in bodies_frozen.jsonl.", ""]
    for s, t in REF.step_prompts(b, "01", 1).items():
        P += [f"## Step {s}", "", "```text", t, "```", ""]
    P += ["## Request body (first scheduled row)", "", "```json", json.dumps(X.request_body(rows[0]), indent=1, ensure_ascii=False), "```", ""]
    (exp / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    files = {f: lf_sha(X.REPO / f) for f in CODE}
    for f in FROZEN_FILES[:-2] + ("menus_107.txt",):
        if (exp / f).exists() and f != "inputs_sha256.json":
            files[f"{exp.relative_to(X.REPO).as_posix()}/{f}"] = lf_sha(exp / f)
    for p in sorted(exp.glob("snapshot_*.json")):
        files[f"{exp.relative_to(X.REPO).as_posix()}/{p.name}"] = lf_sha(p)
    R.write(exp / "inputs_sha256.json", files)
    print(json.dumps(dict(bank=man["bank_sha256"], schedule=man["schedule_sha256"], n=len(rows), estimate=man["estimate"]), indent=1))


def frozen():
    man = json.loads((X.EXP / "manifest.json").read_text(encoding="utf-8"))
    return man, man["id_digest"], man["body_sha256"]


def dryrun():
    b = X.bank()
    rows = X.schedule(b)
    man, approved, bodies = frozen()
    out = []
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=b)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        shutil.copy(X.EXP / "manifest.json", tmp / "manifest.json")
        f1 = Fake("interrupt", n=500)
        try:
            R.run(tmp, rows, approved, bodies, transport=f1, **quiet)
        except KeyboardInterrupt:
            out.append(f"interrupted after {len(R.jl(tmp / 'raw' / 'calls.jsonl'))} completed calls")
        f2 = Fake()
        ev, _ = R.run(tmp, rows, approved, bodies, transport=f2, **quiet)
        ids = [r["id"] for r in R.jl(tmp / "raw" / "calls.jsonl")]
        out.append(f"resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, duplicate IDs {len(ids) - len(set(ids))}")
        f3 = Fake()
        ev, _ = R.run(tmp, rows, approved, bodies, transport=f3, **quiet)
        out.append(f"complete resume: {ev['stage']}, outgoing requests {f3.calls}")
        s = A.main(tmp, rows, b)
        out.append(f"analysis: status {s['status']}, checks {s['checks_passed']}/{s['checks_total']}, S {s['S']['n']}, D {s['D']['n']}, F {s['F']['n']}, "
                   f"stable Step 5 units {s['step5_stable_units']}/24, path classes {s['path_class']}, cost ${s['cost']}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks: {failed}")
        for mode in ("route", "reject", "reasoning", "prose"):
            d = tmp / mode
            d.mkdir()
            ev, _ = R.run(d, rows, approved, bodies, transport=Fake(mode, n=5), **quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        d = tmp / "cap"
        d.mkdir()
        ev, _ = R.run(d, rows, approved, bodies, transport=Fake(), cap="0.05", **quiet)
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        e_row = REF.schedule(b, "E")[0]
        bad = [("E job", [e_row] + rows[1:]), ("modified prompt", [dict(rows[0], prompt=rows[0]["prompt"] + " ")] + rows[1:]),
               ("unknown ID", [dict(rows[0], id="e107|A|99|D|01|s1.1")] + rows[1:])]
        for name, rs in bad:
            d = tmp / name.replace(" ", "_")
            d.mkdir()
            f = Fake()
            try:
                R.run(d, rs, approved, bodies, transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as e:
                out.append(f"guard refused {name} before any request ({f.calls} sent): {str(e)[:60]}")
        d = tmp / "body"
        d.mkdir()
        bad_bodies = dict(bodies)
        bad_bodies[rows[0]["id"]] = "0" * 64
        f = Fake()
        ev, _ = R.run(d, rows, approved, bad_bodies, transport=f, **quiet)
        out.append(f"modified body: {ev['stage']} after {ev['completed']}, sent {f.calls} — {ev.get('reason', '')[:90]}")
    text = "\n".join(out)
    (X.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    b = X.bank()
    rows = X.schedule(b)
    man, approved, bodies = frozen()
    ok = (X.digest(b) == X.BANK_SHA == man["bank_sha256"] and X.digest(rows) == X.SCHEDULE_SHA == man["schedule_sha256"]
          and {r["id"]: X.digest(r) for r in rows} == approved and {r["id"]: X.body_sha(X.request_body(r)) for r in rows} == bodies)
    print("validate:", "ok" if ok else "MISMATCH", X.digest(rows))
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(X.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=X.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def run_stage_a():
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    missing = [f for f in FROZEN_FILES if not committed_at_head(X.EXP / f)] + [f for f in CODE if not committed_at_head(X.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    man, approved, bodies = frozen()
    ev, _ = R.run(X.EXP, X.schedule(), approved, bodies, log=lambda s: print(s, flush=True))
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "calls", "missing", "checks_passed", "checks_total", "cost", "S", "D", "F",
                                            "F_strong_and_repeated", "menus_by_stable_models")}, indent=1))


if __name__ == "__main__":
    dict(freeze=freeze, dryrun=dryrun, validate=validate, analyse=analyse, **{"run-stage-a": run_stage_a})[sys.argv[1]]()
