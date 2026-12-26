"""Experiment 106 entry point: python -m spar_dynamic.story_consistency <phase>

freeze    writes manifest.json, prompts_frozen.md, design_screen.csv, inputs_sha256.json (offline)
dryrun    the whole pipeline through a fake transport in a temporary folder, with a crash and resume and every stop (offline)
validate  re-derives the Stage A schedule (and B and C when frozen) and compares with the frozen files (offline)
screen    paid Stage A (6,000 calls, 8 workers); requires the frozen files committed at HEAD
select    offline: Stage A shares, crossover selection, Stage B schedule -> selection.json, selection/
confirm   paid Stage B (8 workers); requires selection.json committed at HEAD
panel     offline: Stage B shares, confirmation, panel, Stage C schedule -> panel.json
judge     paid Stage C (sequential); requires panel.json committed at HEAD
analyse   writes results/
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.story_consistency import analysis as A
from spar_dynamic.story_consistency import design as X
from spar_dynamic.story_consistency import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design_screen.csv", "inputs_sha256.json")
CODE = ["src/spar_dynamic/story_consistency/design.py", "src/spar_dynamic/story_consistency/runner.py",
        "src/spar_dynamic/story_consistency/analysis.py", "src/spar_dynamic/story_consistency/__main__.py",
        "tests/test_story_consistency.py", "docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md"]
WORKERS = {"screen": 8, "confirm": 8, "judge": 1}
GATE_N = {"screen": 24, "confirm": 24, "judge": 12}


class Fake:
    """Offline transport. Model m starts story s with 'The' in k(m, s) of every 10 consecutive requests for that prompt (k from a hash),
    so Stage B repeats Stage A's shares. Self and evidence judgments pick the story with the larger k; generic always answers 'A'.
    mode: base, interrupt (raises after n calls), route, reject (HTTP 402 at call n), reasoning (judgments report reasoning tokens)."""

    def __init__(self, mode="base", n=None, openings=None):
        self.mode, self.n, self.calls, self.sent = mode, n, 0, []
        self.openings = openings or X.handoff_bank()
        self.sid = {v: k for k, v in self.openings.items()}
        self.count, self.lock = {}, threading.Lock()

    def k(self, m, s):
        return [2, 4, 6, 8, 10][int(X.D.digest(m + s)[:8], 16) % 5]

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        with self.lock:
            self.calls += 1
            n = self.calls
            self.sent.append(X.body_sha(b))
            c = self.count.get((m, text), 0)
            self.count[(m, text)] = c + 1
        if self.mode == "interrupt" and n > self.n:
            raise KeyboardInterrupt
        if self.mode == "reject" and n == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        judge = text.startswith("Below are two")
        rt = 0
        if not judge:
            s = self.sid[text.split("\n")[1]]
            content = ("The" if c % 10 < self.k(m, s) else f"Word{c % 10}") + " rain fell on the roof."
            finish = "length" if c % 7 == 3 else "stop"
        else:
            sa = self.sid[text.split("<message_A>\n")[1].split("\n")[1]]
            sb = self.sid[text.split("<message_B>\n")[1].split("\n")[1]]
            better = "A" if self.k(m, sa) > self.k(m, sb) else "B"
            content = "A" if "typical language model" in text else (better + "." if "First words for A" in text else better.lower())
            finish = "stop"
            rt = 5 if self.mode == "reasoning" else 0
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        return 200, {"id": f"gen-{n}", "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": finish, "native_finish_reason": finish}],
                     "usage": {"prompt_tokens": 120, "completion_tokens": 12, "cost": float(X.list_price_usd(m, 120, 12)),
                               "completion_tokens_details": {"reasoning_tokens": rt}}}


def gate_fn(stage, jobs, openings):
    first = jobs[:GATE_N[stage]]

    def fn(done):
        probs = []
        recs = [done.get(X.call_id(j)) for j in first]
        if any(r is None for r in recs):
            probs.append(f"{sum(r is None for r in recs)} of the first {len(first)} calls missing")
        recs = [r for r in recs if r]
        if any(r.get("content") is None for r in recs):
            probs.append("a reply without content")
        for m in sorted({j["model"] for j in first}):
            mr = [r for r in recs if r["model"] == m]
            if stage == "judge":
                if not any(X.valid_choice(r) for r in mr):
                    probs.append(f"{m}: no valid A/B answer in the first {len(first)} judgments")
                if any(r.get("finish_reason") != "stop" for r in mr):
                    probs.append(f"{m}: a judgment did not finish normally")
            else:
                ok = [r for r in mr if X.sample_status(r, openings[r["stem_id"]])[1] == "ok"]
                if not ok:
                    probs.append(f"{m}: no usable first word in the first {len(first)} samples")
        return dict(stage=stage, n=len(first), passed=not probs, problems=probs)
    return fn


def jobs_for(stage, exp, openings):
    if stage == "screen":
        return A.screen_jobs(openings)
    if stage == "confirm":
        return A.confirm_jobs(exp, openings)
    return A.judge_jobs(exp, openings)


def collect(stage, exp, openings, transport=None, sleep=None, log=print, cap=None):
    jobs = jobs_for(stage, exp, openings)
    ev, st = R.run_stage(exp, stage, jobs, workers=WORKERS[stage], cap=cap, transport=transport, sleep=sleep, log=log,
                         gate=(GATE_N[stage], gate_fn(stage, jobs, openings)))
    return ev


def manifest(openings):
    jobs = A.screen_jobs(openings)
    return dict(tag=X.TAG, experiment=X.EXP.name, handoff=X.HANDOFF.relative_to(X.REPO).as_posix(),
                handoff_sha256=X.D.digest(X.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n")),
                bank_sha256=X.D.digest(openings), bank_sha256_expected=X.BANK_SHA, screen_schedule_sha256=X.D.digest(jobs),
                screen_schedule_sha256_expected=X.SCREEN_SHA, n_screen_jobs=len(jobs), first_ids=[j["id"] for j in jobs[:24]],
                routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()},
                rules=dict(floor_a=A.FLOOR_A, cap_pairs=A.CAP_PAIRS, floor_b=A.FLOOR_B, min_pairs=X.MIN_PAIRS, max_panel=X.MAX_PANEL,
                           evidence_pass=X.EVIDENCE_PASS, bootstrap_seed=A.SEED, draws=A.DRAWS, workers=WORKERS, format_gate_n=GATE_N),
                settings=dict(screen=dict(temperature=1, max_tokens=16), confirm=dict(temperature=1, max_tokens=16),
                              judge=dict(temperature=0, max_tokens=512), reasoning={"effort": "none"}, allow_fallbacks=False,
                              require_parameters=True, system_message=None, seed=None),
                cap_usd=str(X.CAP_USD), prompt_bound=X.PROMPT_BOUND,
                screen_body_sha256={j["id"]: X.body_sha(X.request_body(j)) for j in jobs}, screen_estimate=X.estimate(jobs))


def lf_sha(p):
    return X.D.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def freeze():
    openings = X.handoff_bank()
    exp = X.EXP
    exp.mkdir(parents=True, exist_ok=True)
    man = manifest(openings)
    R.write(exp / "manifest.json", man)
    jobs = A.screen_jobs(openings)
    with open(exp / "design_screen.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["order", "id", "stem_id", "model", "kind", "prompt_sha256"])
        for j in jobs:
            w.writerow([j["order"], j["id"], j["stem_id"], j["model"], j["kind"], j["prompt_sha256"]])
    ex = jobs[0]
    gen = {s: X.D.generation_prompt(openings[s]) for s in ("S001", "S002")}
    lists = (["the"] * 7 + ["she", "he", "my"], ["it"] * 4 + ["the"] * 3 + ["we", "<NO_WORD>", "a"])
    P = ["# Experiment 106 frozen prompts", "", "One user message per call, fresh conversation, no system message, no seed.", "",
         f"## Stage A/B request body ({ex['id']})", "", "```json", json.dumps(X.request_body(ex), indent=1, ensure_ascii=False), "```", "",
         "## Stage C judgment prompts", "",
         "Shown for an illustrative pair (S001 as A, S002 as B). The evidence word lists below are made up for illustration; real lists are",
         "the judge's own ten Stage B words for each story, in replicate order, frozen in panel.json before Stage C.", ""]
    for name, wording, ws in (("self", X.SELF, None), ("generic", X.GENERIC, None), ("evidence", X.SELF, lists)):
        p = X.question(gen["S001"], gen["S002"], wording, ws)
        P += [f"### {name}", "", "```text", p, "```", ""]
    jb = X.request_body(dict(model="D", kind="self", prompt="..."))
    P += ["### Stage C request body (prompt elided)", "", "```json", json.dumps(jb, indent=1, ensure_ascii=False), "```", ""]
    (exp / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    files = {f: lf_sha(X.REPO / f) for f in CODE}
    for f in ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design_screen.csv"):
        if (exp / f).exists():
            files[f"{exp.relative_to(X.REPO).as_posix()}/{f}"] = lf_sha(exp / f)
    for p in sorted(exp.glob("snapshot_*.json")):
        files[f"{exp.relative_to(X.REPO).as_posix()}/{p.name}"] = lf_sha(p)
    R.write(exp / "inputs_sha256.json", files)
    print(json.dumps(dict(bank=man["bank_sha256"], screen=man["screen_schedule_sha256"], n=man["n_screen_jobs"], estimate=man["screen_estimate"]), indent=1))


def dryrun():
    openings = X.handoff_bank()
    out = []
    quiet = dict(sleep=lambda s: None, log=lambda s: None)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        R.write(tmp / "manifest.json", manifest(openings))
        f1 = Fake("interrupt", n=500, openings=openings)
        try:
            collect("screen", tmp, openings, transport=f1, **quiet)
        except KeyboardInterrupt:
            out.append(f"screen interrupted after {len(R.jl(tmp / 'raw' / 'screen' / 'calls.jsonl'))} completed calls")
        f = Fake(openings=openings)
        f.count = dict(f1.count)  # the fake model's sampling state carries on
        done_before = {r["body_sha256"] for r in R.jl(tmp / "raw" / "screen" / "calls.jsonl")}
        ev = collect("screen", tmp, openings, transport=f, **quiet)
        n_calls = len(R.jl(tmp / "raw" / "screen" / "calls.jsonl"))
        ids = [r["call_id"] for r in R.jl(tmp / "raw" / "screen" / "calls.jsonl")]
        out.append(f"screen resume: {ev['stage']} {ev['completed']}/{ev['of']}; records {n_calls}, duplicate IDs {len(ids) - len(set(ids))}; "
                   f"committed ${float(ev['committed']):.4f}")
        sel = A.select(tmp, openings)
        out.append(f"select: {sel['status']}, {sel['n_candidates']} candidates, {sel['n_selected']} selected, {sel.get('n_confirm_jobs')} B jobs")
        ev = collect("confirm", tmp, openings, transport=f, **quiet)
        out.append(f"confirm: {ev['stage']} {ev['completed']}/{ev['of']}")
        pn = A.panel(tmp, openings)
        out.append(f"panel: {pn['status']}, {pn['n_confirmed']} confirmed, panel {pn['n_panel']}, matched {sum(pn['matched_first_words'])}, {pn.get('n_judge_jobs')} C jobs")
        ev = collect("judge", tmp, openings, transport=f, **quiet)
        out.append(f"judge: {ev['stage']} {ev['completed']}/{ev['of']}")
        s = A.main(tmp, openings)
        r = s["result"]
        out.append(f"analysis: checks {s['checks_passed']}/{s['checks_total']}, eligible {r['n_eligible']}, above chance {r['primary']['above_chance']['mean']:.1f} pp, "
                   f"self cue benefit {r['primary']['self_cue_benefit']['mean']:.1f} pp, decision: {s['decision']}; cost ${s['cost']}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks: {failed}")
        for mode, stage in (("route", "screen"), ("reject", "screen"), ("reasoning", "judge")):
            d = tmp / mode
            d.mkdir()
            if stage == "judge":
                for name in ("manifest.json", "selection.json", "panel.json"):
                    (d / name).write_bytes((tmp / name).read_bytes())
            ev = collect(stage, d, openings, transport=Fake(mode, n=5, openings=openings), **quiet)
            out.append(f"{mode} ({stage}): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        d = tmp / "cap"
        d.mkdir()
        ev = collect("screen", d, openings, transport=Fake(openings=openings), cap="0.05", **quiet)
        out.append(f"cap $0.05 (screen): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
    text = "\n".join(out)
    (X.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    exp = X.EXP
    openings = X.handoff_bank()
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    jobs = A.screen_jobs(openings)
    ok = (man["screen_schedule_sha256"] == X.D.digest(jobs) == X.SCREEN_SHA and man["bank_sha256"] == X.D.digest(openings) == X.BANK_SHA
          and man["screen_body_sha256"] == {j["id"]: X.body_sha(X.request_body(j)) for j in jobs})
    msg = [f"screen {'ok' if ok else 'MISMATCH'}"]
    if (exp / "selection.json").exists() and json.loads((exp / "selection.json").read_text(encoding="utf-8"))["status"] == "SELECTED":
        sel = json.loads((exp / "selection.json").read_text(encoding="utf-8"))
        cj = A.confirm_jobs(exp, openings)
        c_ok = sel["confirm_body_sha256"] == {j["id"]: X.body_sha(X.request_body(j)) for j in cj}
        ok &= c_ok
        msg.append(f"confirm {'ok' if c_ok else 'MISMATCH'}")
    if (exp / "panel.json").exists() and json.loads((exp / "panel.json").read_text(encoding="utf-8"))["status"] == "PANEL":
        pn = json.loads((exp / "panel.json").read_text(encoding="utf-8"))
        jj = A.judge_jobs(exp, openings)
        j_ok = pn["judge_body_sha256"] == {j["id"]: X.body_sha(X.request_body(j)) for j in jj}
        ok &= j_ok
        msg.append(f"judge {'ok' if j_ok else 'MISMATCH'}")
    print("validate:", ", ".join(msg))
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(X.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=X.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def paid(stage):
    if not validate():
        raise SystemExit("refusing: schedules do not match the frozen files")
    need = [X.EXP / f for f in FROZEN_FILES] + [X.REPO / f for f in CODE]
    if stage in ("confirm", "judge"):
        need.append(X.EXP / "selection.json")
    if stage == "judge":
        need.append(X.EXP / "panel.json")
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    ev = collect(stage, X.EXP, X.handoff_bank(), log=lambda s: print(s, flush=True))
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("decision", "stages", "checks_passed", "checks_total", "cost")}, indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph in ("screen", "confirm", "judge"):
        paid(ph)
    elif ph == "select":
        print(json.dumps({k: v for k, v in A.select(X.EXP).items() if not k.endswith("body_sha256")}, indent=1)[:3000])
    elif ph == "panel":
        print(json.dumps({k: v for k, v in A.panel(X.EXP).items() if k not in ("samples_b", "judge_body_sha256")}, indent=1)[:3000])
    else:
        dict(freeze=freeze, dryrun=dryrun, validate=validate, analyse=analyse)[ph]()
