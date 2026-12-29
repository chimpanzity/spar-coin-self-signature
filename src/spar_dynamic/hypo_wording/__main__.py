"""Experiment 113 (Hypothetical Wording Replication): python -m spar_dynamic.hypo_wording <command>

snapshot   public OpenRouter endpoint snapshots for the three routes (no key needed)
archive    verify the pinned Exp111 inputs and print counts and hashes (offline)
freeze     writes manifest.json (3,084 rows, estimate, input hashes), bodies.jsonl, design.csv, prompts_frozen.md, inputs_sha256.json (offline)
dryrun     the whole run through a fake transport in a temporary folder, then the analysis on the fake data (offline); writes dryrun.txt
validate   schedule and bodies against the frozen manifest (offline)
run        paid: the 3,084 fresh forecasts; requires the frozen files committed at HEAD
analyse    results/, figures/, run_record.json; status AWAITING_113_REVIEW when complete

Cap: $6 for 113 alone (the handoff's $3, doubled by Chris on 2026-12-29), one ledger.
"""

from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
import uuid
from decimal import Decimal
from pathlib import Path

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.hypo_wording import analysis as A
from spar_dynamic.hypo_wording import design as C
from spar_dynamic.hypo_wording import runner as RN
from spar_dynamic.word_paths import design as X

PKG = "src/spar_dynamic/hypo_wording/"
CODE = [PKG + f for f in ("__init__.py", "design.py", "runner.py", "analysis.py", "__main__.py")] + [
    "tests/test_hypo_wording.py", "src/spar_dynamic/five_steps/five_step_design.py", C.HANDOFF.relative_to(C.REPO).as_posix()]
FROZEN = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "bodies.jsonl", "design.csv", "prompts_frozen.md", "inputs_sha256.json")


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


class Fake:
    """Offline transport. A forecast is the option with the largest hashed weight for (model, format, task, ends, cue); about 1 in 41
    replies is prose (invalid). Oracle: {(model, prompt): content}. Fault modes as in Exp111/112: interrupt, route, reject, reasoning,
    prose, replay, noprov, fail, flaky, nocost."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    @staticmethod
    def answer(m, text):
        t = "places" if "six places" in text else "dice"
        cond = next(k for k in C.CONDS if C.TAILS[t, k].split("{c}")[1][:30] in text)
        return max(C.OPTIONS[t], key=lambda x: (h(m, cond[0] if cond != "M1" else "T", text.split("</message>")[0], x) % 9, x))

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        sha = X.body_sha(b)
        with self.lock:
            self.calls += 1
            n = self.calls
            if self.first_body is None:
                self.first_body = sha
            first = sha == self.first_body
            flake = self.mode == "flaky" and n % 7 == 0 and sha not in self.flaked
            if flake:
                self.flaked.add(sha)
        if self.mode == "interrupt" and n > self.n:
            raise KeyboardInterrupt
        if flake:
            raise urllib.error.URLError(ConnectionResetError(10054, "connection reset"))
        if self.mode == "reject" and n == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        if self.mode == "fail" and first:
            return 500, {"error": {"code": 500, "message": "upstream error"}}
        if self.oracle is not None and (m, text) in self.oracle:
            content = self.oracle[m, text]
        else:
            content = self.answer(m, text)
            if self.mode == "prose" or h("prose", sha) % 41 == 0:
                content = "I would pick " + content + " and then something else"
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        if self.mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if self.mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        rt = 4 if self.mode == "reasoning" else 0
        cost = None if self.mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 150, 2))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 150, "completion_tokens": 2, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def routes():
    return {k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()}


def snapshot():
    date = "2026-12-29"
    C.EXP.mkdir(parents=True, exist_ok=True)
    for d, r in X.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (C.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{date}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        for e in js.get("data", {}).get("endpoints", []):
            if e.get("tag") == r["endpoint"] or e.get("provider_name") == r["provider_name"]:
                p = e.get("pricing", {})
                print(d, e.get("tag"), e.get("provider_name"), "prompt/M", float(p.get("prompt", 0)) * 1e6, "completion/M", float(p.get("completion", 0)) * 1e6,
                      "status", e.get("status"), "| frozen", [str(x) for x in r["price"]], "ceiling", [str(x) for x in r["price_ceiling"]])


def archive_summary():
    a = C.archive()
    paths = C.ref_paths(a)
    from collections import Counter
    ctx = C.contexts(paths)
    return dict(pin=C.PIN, hashes=a["hashes"], working_copy_identical=a["working_copy_identical"], script_sha256=a["script_sha"],
                script_ok=C.SCRIPT_SHA256 in (a["script_sha"], a["script_lf_sha"]), paths_mirror_identical=a["paths_identical"],
                stage1_calls=len(a["paths_rows"]), valid=dict(Counter(r["task"] for r in a["paths_rows"] if r["status"] == "ok")),
                invalid=dict(Counter(f"{r['task']}|{r['model']}|{r['status']}" for r in a["paths_rows"] if r["status"] != "ok")),
                contexts=dict(Counter(t for t, _, _ in ctx)), contexts_equal_f_hidden=ctx == C.hidden_contexts(a), rows=len(C.rows()))


def archive_cmd():
    print(json.dumps(archive_summary(), indent=1))


def manifest():
    rows = C.rows()
    b = C.basis()
    return dict(tag=C.TAG, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                archive=archive_summary(), digests=C.digests(), n_rows=len(rows), models=list(C.MODELS), routes=routes(), conds=list(C.CONDS),
                wrapper=C.WRAPPER, tails={f"{t}|{k}": v for (t, k), v in C.TAILS.items()},
                settings=dict(temperature=0, max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True,
                              system_message=None, seed=None, workers=C.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND, quality_after_blocks=C.QUALITY_BLOCKS,
                              order="seeded shuffled blocks of 96 (random.Random('113-schedule'))", parser="five_step_design.parse_answer(raw, task, 'F_hidden')"),
                analysis=dict(bootstrap=f"{A.B} whole-endpoint-pair resamples, numpy default_rng([113, task index, doubles flag]); tasks independent",
                              weighting="36 endpoint pairs equal within model x task; models equal when pooled; Written diagnostics per context",
                              status_after_analysis=C.STATUS_DONE),
                cap_usd_113=str(C.CAP_USD), handoff_cap_usd=str(C.HANDOFF_CAP_USD), basis=b, estimate=C.estimate(rows, b),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows})


def prompts_md():
    P = ["# Experiment 113 frozen prompts", "", "One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks, "
         "no trailing newline. The quoted message is the exact Exp111 Stage 1 prompt, five_step_design.do_prompt(task, ends) (seeded places listing order "
         "per endpoint pair). Only the step-2 cue is substituted into the tail.", "", f"Wrapper:\n\n```text\n{C.WRAPPER}\n```", ""]
    for t, e, c in (("places", ("bakery", "market"), "museum"), ("dice", ("3", "5"), "1")):
        for k in C.CONDS:
            P += [f"## {t}: {k} ({e[0]} → {e[1]}, step 2 = {c})", "", "```text", C.prompt(t, e, c, k), "```", ""]
    return "\n".join(P)


def write_design(p, rows, bodies):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "block", "task", "ends", "cues", "model", "cond", "temp", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["block"], r["task"], r["ends"], r["cues"], r["model"], r["cond"], r["temp"], X.digest(r), X.digest(r["prompt"]), bodies[r["id"]]])


def freeze():
    man = manifest()
    s = man["archive"]
    assert s["script_ok"] and s["paths_mirror_identical"] and all(s["working_copy_identical"].values()) and s["contexts_equal_f_hidden"], s
    assert s["stage1_calls"] == 4320 and s["valid"] == dict(dice=2160, places=2123) and s["contexts"] == dict(dice=100, places=157) and s["rows"] == 3084, s
    RN.write(C.EXP / "manifest.json", man)
    rows = C.rows()
    with open(C.EXP / "bodies.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")
    write_design(C.EXP / "design.csv", rows, man["body_sha256"])
    (C.EXP / "prompts_frozen.md").write_text(prompts_md(), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE if (C.REPO / f).exists()}
    for f in FROZEN[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    files["pinned_exp111_inputs"] = {f"{C.PIN}:{k}": v for k, v in s["hashes"].items()}
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("digests", "n_rows", "estimate", "cap_usd_113", "basis")}, indent=1))


def load(exp):
    return json.loads((Path(exp) / "manifest.json").read_text(encoding="utf-8"))


def validate():
    man = load(C.EXP)
    rows = C.rows()
    ok = (man["tag"] == C.TAG and man["digests"] == C.digests() and {r["id"]: X.digest(r) for r in rows} == man["id_digest"]
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows} == man["body_sha256"])
    print("validate:", "ok" if ok else "MISMATCH")
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def calls_of(exp):
    return {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}


def committed(exp):
    led = RN.jl(Path(exp) / "raw" / "ledger.jsonl")
    return sum((X.dec(x.get("cost")) for x in led), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in led), Decimal(0))


def budget(exp, cap=None):
    cap = X.dec(cap) if cap is not None else C.CAP_USD
    calls = calls_of(exp)
    todo = [r for r in C.rows() if r["id"] not in calls]
    est = C.estimate(todo)["total"] if todo else 0.0
    com = committed(exp)
    out = dict(cap=str(cap), committed=f"{com:.6f}", remaining_rows=len(todo), estimate_remaining=est, projected=float(round(com + Decimal(str(est)), 4)))
    if com + Decimal(str(est)) > cap:
        raise RuntimeError(f"budget: committed {com:.4f} + estimate {est} exceeds the ${cap} cap; stop for approval")
    return out


def need_key():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("refusing: OPENROUTER_API_KEY is not set")


def clear_arg():
    return next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--clear-halt=")), None)


def stage_run(exp, transport=None, quiet=None, cap=None, clear_halt=None, rows=None):
    man = load(exp)
    rows = rows or C.rows()
    kw = quiet or dict(log=lambda s: print(s, flush=True))
    return RN.run(exp, rows, man["id_digest"], man["body_sha256"], cap or man["cap_usd_113"], man["tag"], 1, set(man["id_digest"]),
                  transport=transport, clear_halt=clear_halt, **kw)


def run_paid():
    need_key()
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    need = [C.EXP / f for f in FROZEN] + [C.REPO / f for f in CODE]
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    print("budget:", json.dumps(budget(C.EXP)))
    ev, _ = stage_run(C.EXP, clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "run", "checks_passed", "checks_total", "improvement")}, indent=1, default=str))
    failed = [c for c in s["checks"] if not c["ok"]]
    if failed:
        print("FAILED CHECKS:", json.dumps(failed, indent=1))


# ---------------- dry run ----------------
def dryrun():
    out = []
    man = load(C.EXP)
    quiet = dict(sleep=lambda s: None, log=lambda s: None)
    rows = C.rows()

    def fresh(tmp, name):
        d = tmp / name
        d.mkdir()
        shutil.copy(C.EXP / "manifest.json", d / "manifest.json")
        return d

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        d = fresh(tmp, "main")
        try:
            stage_run(d, Fake("interrupt", n=500), quiet)
        except KeyboardInterrupt:
            out.append(f"interrupted after {len(RN.jl(d / 'raw' / 'calls.jsonl'))} calls")
        s = A.main(d, write_out=False, n=200)
        out.append(f"analysis on a partial run: status {s['status']} (not complete)")
        try:
            budget(d, cap="0.01")
            out.append("FAILED: budget check accepted the remaining rows above the cap")
        except RuntimeError as e:
            out.append(f"budget check (cap $0.01): refused: {str(e)[:80]}")
        ev, _ = stage_run(d, Fake(), quiet)
        out.append(f"resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = stage_run(d, f, quiet)
        out.append(f"complete resume: {ev['stage']}, outgoing {f.calls}")
        s = A.main(d)
        r = s["results"]
        out.append(f"analysis on fake data: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; places D F1 - T1 "
                   f"{A.iv(r['places']['contrasts']['F1 - T1']['D'])}; figure {(d / 'figures' / 'e113_hypothetical_wording.png').exists()}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data: {failed}")
        shutil.copy(d / "figures" / "e113_hypothetical_wording.png", C.EXP / "dryrun_figure_fake_data.png")
        # oracle 1: every fresh format answers the model's own archived Exp111 Hidden answer -> each fresh format equals H exactly
        hist = C.historical()
        orc = {}
        for row in rows:
            v = hist["H"].get((row["task"], row["ends"], C.cue_of(row), row["model"]))
            orc[row["model"], row["prompt"]] = v[0] if v else "no answer"
        e = fresh(tmp, "oracle_hidden")
        stage_run(e, Fake(oracle=orc), quiet)
        s = A.main(e, write_out=False, n=200)
        ok = all(abs(s["results"][t]["contrasts"][f"{k} - H"][m][0]) < 1e-12 for t in C.TASKS for k in C.CONDS if f"{k} - H" in s["results"][t]["contrasts"] for m in A.SCOPES)
        w = s["results"]["places"]["W_counts"]["F1"]["D"]
        out.append(f"oracle = archived Hidden: every fresh - H contrast is 0: {'ok' if ok else 'FAILED'}; DeepSeek places F1 vs Written jointly valid "
                   f"{w['WJ3'][0]}/{w['WJ3'][1]}, {w['WJ4'][0]}/{w['WJ4'][1]} (expected 91/157, 37/157)")
        # oracle 2: answer = the modal archived step 4 of the model's own paths for the context (first in sorted order on ties) -> accuracy = mode-like
        paths = C.ref_paths()
        from collections import Counter
        orc2 = {}
        for row in rows:
            ys = [x[3] for x in paths[row["task"], row["ends"], row["model"]] if x[1] == C.cue_of(row)]
            c = Counter(ys)
            orc2[row["model"], row["prompt"]] = sorted(c, key=lambda v: (-c[v], v))[0] if ys else C.OPTIONS[row["task"]][0]
        e = fresh(tmp, "oracle_mode")
        stage_run(e, Fake(oracle=orc2), quiet)
        s = A.main(e, write_out=False, n=200)
        r = s["results"]["places"]
        out.append(f"oracle = own modal step 4 (in-sample): places pooled T1 {A.pc(r['levels']['T1']['pool'][0])}% vs Exp111 Hidden {A.pc(r['levels']['H']['pool'][0])}%, "
                   f"F1 - T1 {A.pc(r['contrasts']['F1 - T1']['pool'][0])} pp (formats identical by construction)")
        # oracle 3: answer = the actual archived step 3 of the first path for the context: middle intrusion visible
        orc3 = {}
        for row in rows:
            xs = [x for x in paths[row["task"], row["ends"], row["model"]] if x[1] == C.cue_of(row)]
            orc3[row["model"], row["prompt"]] = xs[0][2] if (xs and row["cond"] == "T1") else (xs[0][3] if xs else C.OPTIONS[row["task"]][0])
        e = fresh(tmp, "oracle_middle")
        stage_run(e, Fake(oracle=orc3), quiet)
        s = A.main(e, write_out=False, n=200)
        r = s["results"]["places"]
        out.append(f"oracle T1 = step 3 of a path, others = step 4: places pooled A middle T1 {A.pc(r['A_diff']['T1']['middle']['pool'][0])}% vs F1 "
                   f"{A.pc(r['A_diff']['F1']['middle']['pool'][0])}%; F1 - T1 middle {A.iv(r['A_contrasts']['F1 - T1']['middle']['pool'])}")
        e = fresh(tmp, "prose")
        ev, _ = stage_run(e, Fake("prose"), quiet)
        out.append(f"quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            stage_run(e, Fake(), quiet)
            out.append("FAILED: resume bypassed the halt")
        except RuntimeError as err:
            out.append(f"resume after the pause refused: {str(err)[:60]}")
        for mode in ("route", "reject", "reasoning", "replay", "noprov"):
            e = fresh(tmp, mode)
            ev, _ = stage_run(e, Fake(mode, n=5), quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        e = fresh(tmp, "fail")
        ev, _ = stage_run(e, Fake("fail"), quiet)
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = fresh(tmp, "flaky")
        ev, _ = stage_run(e, Fake("flaky"), quiet)
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = fresh(tmp, "nocost")
        ev, _ = stage_run(e, Fake("nocost"), quiet)
        led = RN.jl(e / "raw" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, committed {ev['committed'][:8]}")
        e = fresh(tmp, "cap")
        ev, _ = stage_run(e, Fake(), quiet, cap="0.05")
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:80]}")
        try:
            stage_run(e, Fake(), quiet, cap="0.05")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:50]}")
        st = RN.Store(fresh(tmp, "clamp"), {}, {}, "50")
        out.append(f"a cap above $6 is clamped: Store cap {st.cap}")
        r0 = rows[0]
        bad = [("wrong protocol", rows, "SPAR_EXP113_HYPOTHETICAL_WORDING_v0"), ("changed prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows[1:], man["tag"]),
               ("changed temperature", [dict(r0, temp=1)] + rows[1:], man["tag"]), ("missing job", rows[1:], man["tag"]),
               ("duplicated ID", rows + [rows[0]], man["tag"]), ("foreign job", [dict(r0, id="e113|extra")] + rows[1:], man["tag"])]
        for name, rs, tg in bad:
            e = fresh(tmp, re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, rs, man["id_digest"], man["body_sha256"], man["cap_usd_113"], tg, 1, set(man["id_digest"]), transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = fresh(tmp, "foreign")
        (e / "raw").mkdir()
        (e / "raw" / "calls.jsonl").write_text(json.dumps(dict(id="e112|s1|dice|D|t1|001", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            stage_run(e, f, quiet)
            out.append("FAILED: accepted foreign records")
        except RuntimeError as err:
            out.append(f"refused foreign records ({f.calls} sent): {str(err)[:60]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    dict(snapshot=snapshot, archive=archive_cmd, freeze=freeze, dryrun=dryrun, validate=validate, run=run_paid, analyse=analyse)[sys.argv[1]]()
