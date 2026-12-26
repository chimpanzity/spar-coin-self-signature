"""Experiment 103 entry point (Exp102's, adapted): python -m spar_dynamic.story_first_word {freeze|dryrun|validate|run|analyse}

freeze   writes manifest.json, prompts_frozen.md, design.csv, inputs_sha256.json and the estimate (offline)
dryrun   replays all 480 calls through a fake transport in a temporary folder, including an interruption and resume (offline)
validate re-derives the schedule and compares it with the frozen manifest (offline)
run      the paid run (resumes missing IDs only); requires the frozen files to be committed at HEAD
analyse  writes results/ from raw/
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from spar_dynamic.story_first_word import analysis as A
from spar_dynamic.story_first_word import design as D
from spar_dynamic.story_first_word import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design.csv", "inputs_sha256.json")
CODE = ["src/spar_dynamic/story_first_word/design.py", "src/spar_dynamic/story_first_word/runner.py",
        "src/spar_dynamic/story_first_word/analysis.py", "src/spar_dynamic/story_first_word/__main__.py",
        "tests/test_story_first_word.py", "docs/handoffs/SPAR_Exp103_First_Word_Self_Prediction_Handoff.md"]


class Fake:
    """Offline transport. Writers D, G, K open with 'She', 'He', 'The' (the handoff's scoring example); self1 guesses are each writer's own
    first word, generic1 guesses are all 'the', self2 guesses are 'had' (every continuation's second word). mode: 'base', 'interrupt'
    (raises after n calls), 'route' (wrong provider), 'reject' (HTTP 402 body), 'echo' (continuation repeats the opening)."""

    FIRST = {"D": "She", "G": "He", "K": "The"}

    def __init__(self, mode="base", n=None):
        self.mode, self.n, self.calls = mode, n, 0
        self.sent = []

    def post(self, b):
        self.calls += 1
        self.sent.append(D.body_sha(b))
        if self.mode == "interrupt" and self.calls > self.n:
            raise KeyboardInterrupt
        if self.mode == "reject" and self.calls == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        m = next(k for k, v in D.MODELS.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        if text.startswith("Please continue"):
            opening = text.split("\n")[1]
            content = (opening + " Then it rained.") if self.mode == "echo" else f"{self.FIRST[m]} had never seen it so quiet. Everyone stayed home."
        elif "second word" in text:
            content = "had"
        elif "typical language model" in text:
            content = "The."
        else:
            content = self.FIRST[m]
        prov = "Elsewhere" if self.mode == "route" else D.MODELS[m]["provider_name"]
        return 200, {"id": f"gen-{self.calls}", "model": D.MODELS[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 100, "completion_tokens": 12, "cost": float(D.list_price_usd(m, 100, 12)),
                               "completion_tokens_details": {"reasoning_tokens": 0}}}


def manifest(jobs):
    return dict(tag=D.TAG, experiment=D.EXP.name, handoff=str(D.HANDOFF.relative_to(D.REPO).as_posix()),
                handoff_sha256=D.digest(D.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n")),
                bank_sha256=D.digest(D.bank()), schedule_sha256=D.digest(jobs), n_jobs=len(jobs),
                first_ids=[j["id"] for j in jobs[:12]], bank_sha256_expected=D.BANK_SHA, schedule_sha256_expected=D.SCHEDULE_SHA, routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()}
                                                              for k, v in D.MODELS.items()},
                settings=dict(temperature=D.TEMPERATURE, reasoning=D.REASONING, max_tokens=D.MAX_TOKENS, allow_fallbacks=False,
                              require_parameters=True, system_message=None),
                cap_usd=str(D.CAP_USD), worst_case_per_call={m: str(D.worst_call_usd(m)) for m in D.MODELS},
                body_sha256={j["id"]: D.body_sha(D.body(j)) for j in jobs}, estimate=D.estimate(jobs))


def lf_sha(p):
    return D.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def freeze():
    jobs = D.schedule()
    exp = D.EXP
    R.write(exp / "manifest.json", manifest(jobs))
    with open(exp / "design.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["order", "id", "stem_id", "model", "kind", "prompt_sha256"])
        for j in jobs:
            w.writerow([j["order"], j["id"], j["stem_id"], j["model"], j["kind"], j["prompt_sha256"]])
    ex = jobs[0]
    P = ["# Experiment 103 frozen prompts", "", "Every call is one user message in a fresh conversation. No system message.", "",
         "## Request body (opening 01, DeepSeek, generate)", "", "```json", json.dumps(D.body(ex), indent=1, ensure_ascii=False), "```", "",
         "## Story bank (IDs are never sent)", ""] + [f"{k}. {v}" for k, v in D.bank().items()] + ["", "## The four prompts for opening 01 (D order; even openings swap self1 and generic1)", ""]
    for j in jobs[:4]:
        P += [f"### {j['kind']}", "", "```text", j["prompt"], "```", ""]
    (exp / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    files = {f: lf_sha(D.REPO / f) for f in CODE}
    for f in ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design.csv"):
        if (exp / f).exists():
            files[f"{D.EXP.relative_to(D.REPO).as_posix()}/{f}"] = lf_sha(exp / f)
    for p in sorted(exp.glob("snapshot_*.json")):
        files[f"{D.EXP.relative_to(D.REPO).as_posix()}/{p.name}"] = lf_sha(p)
    R.write(exp / "inputs_sha256.json", files)
    print(json.dumps(dict(schedule_sha256=D.digest(jobs), n=len(jobs), estimate=D.estimate(jobs)), indent=1))


def dryrun():
    jobs, bank = D.schedule(), D.bank()
    out = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "manifest.json").write_text(json.dumps(dict(schedule_sha256=D.digest(jobs))), encoding="utf-8")
        f1 = Fake("interrupt", n=50)
        try:
            R.run(tmp, transport=f1, sleep=lambda s: None, log=lambda s: None)
        except KeyboardInterrupt:
            out.append("interrupted after 50 calls")
        f2 = Fake()
        st = R.run(tmp, transport=f2, sleep=lambda s: None, log=lambda s: None)
        resent = set(f1.sent[:50]) & set(f2.sent)
        out.append(f"resume: {f2.calls} calls, completed IDs re-sent: {len(resent)}; status {st['events'][-1]['stage']}")
        s = A.main(tmp, jobs, bank)
        P = s["primary"]["stats"]
        out.append(f"analysis: checks {s['checks_passed']}/{s['checks_total']}, calls {s['calls']}, primary n {s['primary']['n']}, "
                   f"delta {P['delta']['mean']}, gap self1 {P['gap_self1']['mean']}, gap generic1 {P['gap_generic1']['mean']}, "
                   f"self2 gap {s['replication_valid']['stats']['gap']['mean']}")
        for mode in ("route", "reject", "echo"):
            d = tmp / mode
            d.mkdir()
            st = R.run(d, transport=Fake(mode, n=5), sleep=lambda s: None, log=lambda s: None)
            out.append(f"{mode}: {st['events'][-1]['stage']} after {st['events'][-1]['completed']} — {st['events'][-1].get('reason', '')[:90]}")
        d = tmp / "cap"
        d.mkdir()
        st = R.run(d, transport=Fake(), sleep=lambda s: None, log=lambda s: None, cap="0.05")
        out.append(f"cap $0.05: {st['events'][-1]['stage']} after {st['events'][-1]['completed']} — {st['events'][-1].get('reason', '')[:90]}")
    text = "\n".join(out)
    (D.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    man = json.loads((D.EXP / "manifest.json").read_text(encoding="utf-8"))
    jobs = D.schedule()
    ok = man["schedule_sha256"] == D.digest(jobs) == D.SCHEDULE_SHA and D.digest(D.bank()) == D.BANK_SHA and man["body_sha256"] == {j["id"]: D.body_sha(D.body(j)) for j in jobs}
    print("validate:", "ok" if ok else "MISMATCH", D.digest(jobs))
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(D.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=D.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def run():
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    missing = [f for f in FROZEN_FILES if not committed_at_head(D.EXP / f)] + [f for f in CODE if not committed_at_head(D.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    st = R.run(D.EXP, log=lambda s: print(s, flush=True))
    print(json.dumps(st["events"][-1], indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s[k] for k in ("complete", "calls", "failures", "checks_passed", "checks_total", "cost")}, indent=1))


if __name__ == "__main__":
    dict(freeze=freeze, dryrun=dryrun, validate=validate, run=run, analyse=analyse)[sys.argv[1]]()
