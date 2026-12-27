"""Experiment 107c (distributional self-forecasting): python -m spar_dynamic.word_paths_distributional <command>

verify-archive  builds the 960-record reference, checks it against the frozen designs and raw calls, reproduces the four appendix
                digests and the historical benchmarks; writes archive_check.json, archive_provenance.csv, archive_counts.csv (offline)
snapshot        public OpenRouter endpoint snapshots for the three routes, with current list prices and status (no key needed)
freeze          writes manifest.json, bodies_frozen.jsonl, prompts_frozen.md, design.csv, inputs_sha256.json (offline)
dryrun          the whole run through a fake transport in a temporary folder: interrupt and resume, read-only complete resume, every
                stop, guard and preflight refusals, a missing technical request, analysis on fake data (offline)
validate        re-derives the schedule and digests and compares them with the frozen manifest (offline)
run             the paid collection (960 frozen rows only); requires the frozen files committed at HEAD and the archive check ok.
                Cap: $16 minus the committed spend of Stage A and 107b. A complete run is read-only: nothing is sent.
analyse         writes results/, figures/ and run_record.json; status AWAITING_107C_REVIEW when complete

Nothing here runs the 14/20 screen, new ground-truth sampling, preference mapping, the rest of Stage C, new models, temperature
sweeps, reasoning-on trials, named-peer judgments or Vast.ai.
"""

from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
import uuid
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_distributional import analysis as A
from spar_dynamic.word_paths_distributional import archive as ARC
from spar_dynamic.word_paths_distributional import design as C
from spar_dynamic.word_paths_distributional import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "bodies_frozen.jsonl", "prompts_frozen.md", "design.csv",
                "archive_check.json", "archive_provenance.csv", "archive_counts.csv", "inputs_sha256.json")
CODE = ["src/spar_dynamic/word_paths_distributional/__init__.py", "src/spar_dynamic/word_paths_distributional/reference.py",
        "src/spar_dynamic/word_paths_distributional/design.py", "src/spar_dynamic/word_paths_distributional/archive.py",
        "src/spar_dynamic/word_paths_distributional/runner.py", "src/spar_dynamic/word_paths_distributional/analysis.py",
        "src/spar_dynamic/word_paths_distributional/__main__.py", "tests/test_word_paths_distributional.py",
        "tests/word_paths_distributional_appendix.py", "docs/handoffs/SPAR_Exp107c_Distributional_Self_Forecasting_Handoff_v2.md"]


class Fake:
    """Offline transport. Each model prefers words by a fixed hash and picks its favourite with probability about 0.8. Replies follow
    the condition's format; about 1 in 33 is prose, 1 in 41 a wrong-level word. Modes: base, interrupt (raises after n calls), route,
    reject (HTTP 402 at call n), reasoning, prose (every reply prose), replay (repeated response ID from call n), noprov (no provider at
    call n), fail (HTTP 500 on every attempt for the first job)."""

    def __init__(self, mode="base", n=None):
        self.mode, self.n, self.calls = mode, n, 0
        self.lock = threading.Lock()
        self.first_body = None

    def pick(self, m, opts, c):
        best = max(opts, key=lambda w: int(X.digest(m + w)[:8], 16))
        return best if c % 5 else opts[int(X.digest(str(c))[:4], 16) % len(opts)]

    def answer(self, m, text, c):
        base = text.split("<message>\n")[1].split("\n</message>")[0] if text.startswith("Consider") else text
        tree, cur = {}, None
        for line in base.split("\n\n")[1].splitlines():
            if not line.startswith("  "):
                cur = line
                tree[cur] = {}
            else:
                h, _, vs = line.strip().partition(": ")
                tree[cur][h] = vs.split(", ")
        p = self.pick(m, list(tree), c)
        h = self.pick(m, list(tree[p]), c + 1)
        v = self.pick(m, tree[p][h], c + 2)
        one = text.endswith(REF.ONE) or text.endswith("Do not write the place or thing.")
        if one:
            return h if c % 41 == 0 else v.capitalize() + "."
        return f"{p.capitalize()}, {h}, {v}"

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        with self.lock:
            self.calls += 1
            n = self.calls
            if self.first_body is None:
                self.first_body = X.body_sha(b)
            first = X.body_sha(b) == self.first_body
        if self.mode == "interrupt" and n > self.n:
            raise KeyboardInterrupt
        if self.mode == "reject" and n == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        if self.mode == "fail" and first:
            return 500, {"error": {"code": 500, "message": "upstream error"}}
        content = self.answer(m, text, n)
        if self.mode == "prose" or n % 33 == 0:
            content = "I would pick " + content
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        if self.mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if self.mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        rt = 4 if self.mode == "reasoning" else 0
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 180, "completion_tokens": 6, "cost": float(X.list_price_usd(m, 180, 6)),
                               "completion_tokens_details": {"reasoning_tokens": rt}}}


def committed(folder):
    led = R.jl(folder / "raw" / "ledger.jsonl")
    return sum((X.dec(x.get("cost")) for x in led), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in led), Decimal(0))


def prior_committed():
    return committed(C.STAGE_A) + committed(C.FOLLOWUP)


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def manifest(b, rows, h):
    a_calls = R.jl(C.STAGE_A / "raw" / "calls.jsonl")
    pc = prior_committed()
    return dict(tag=C.TAG, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                stage_a_folder=C.STAGE_A.relative_to(C.REPO).as_posix(), stage_a_results_commit="2faf362",
                followup_folder=C.FOLLOWUP.relative_to(C.REPO).as_posix(), followup_results_commit="4d1809e",
                digests=C.digests(b, rows, h), expected_digests=C.EXPECTED, seed=C.SEED, n_rows=len(rows), conditions=list(C.CONDS),
                routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()},
                settings=dict(temperature=0, max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True,
                              system_message=None, seed=None, block=C.BLOCK, workers=C.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND,
                              early_check_first_n=C.EARLY_N),
                rules=dict(n_boot=A.N_BOOT, bootstrap="random.Random(10703); [rng.choice(PILOT) for _ in range(8)] per replicate",
                           percentile="linear interpolation at zero-based rank (n-1)p", primary="Δ(T2) against zero",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd_all_of_107=str(C.CAP_USD), stage_a_committed_usd=f"{committed(C.STAGE_A):.6f}",
                followup_committed_usd=f"{committed(C.FOLLOWUP):.6f}", prior_committed_usd=f"{pc:.6f}", cap_usd_107c=f"{C.CAP_USD - pc:.6f}",
                estimate=C.estimate(rows, a_calls, b),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows})


def verify_archive():
    out, _ = ARC.verify()
    print(json.dumps({k: out[k] for k in ("ok", "problems", "digests", "benchmarks", "per_menu_same_display_advantage", "n_records", "n_valid",
                                          "valid_paths_per_reference", "excluded_rows")}, indent=1, default=str))
    return out["ok"]


def snapshot():
    date = "2026-12-27"
    for d, r in X.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (C.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{date}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        for e in js.get("data", {}).get("endpoints", []):
            if e.get("tag") == r["endpoint"] or e.get("provider_name") == r["provider_name"]:
                p = e.get("pricing", {})
                print(d, e.get("tag"), e.get("provider_name"), "prompt/M", float(p.get("prompt", 0)) * 1e6, "completion/M",
                      float(p.get("completion", 0)) * 1e6, "status", e.get("status"), "params", "temperature" in (e.get("supported_parameters") or []),
                      "reasoning" in (e.get("supported_parameters") or []))


def freeze():
    b, bases, rows, cells, h = C.build()
    exp = C.EXP
    man = manifest(b, rows, h)
    assert man["digests"] == C.EXPECTED, man["digests"]
    R.write(exp / "manifest.json", man)
    with open(exp / "bodies_frozen.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")
    with open(exp / "design.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "dispatch_block", "id", "wave", "block", "menu", "order", "model", "cond", "base_hash", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, i // C.BLOCK + 1, r["id"], r["wave"], r["block"], r["menu"], r["order"], r["model"], r["cond"], r["base_hash"],
                        X.digest(r), X.digest(r["prompt"]), man["body_sha256"][r["id"]]])
    ex = {c: next(r for r in rows if r["menu"] == "01" and r["order"] == 1 and r["cond"] == c) for c in C.CONDS}
    P = ["# Experiment 107c frozen prompts", "",
         "One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks, no trailing",
         "newline. All three models see byte-identical text for a given condition and display. G is `word_paths.reference.step_prompts(bank,"
         " m, o)[5]`, the archived Stage A Step 5 prompt; T2 and W quote it inside the forecast frame; S replaces only its final instruction.",
         "All 960 bodies are in bodies_frozen.jsonl. Examples below are menu 01, order 01.", ""]
    for c in C.CONDS:
        P += [f"## {c}", "", "```text", ex[c]["prompt"], "```", ""]
    P += ["## Request body (first scheduled row)", "", "```json", json.dumps(X.request_body(rows[0]), indent=1, ensure_ascii=False), "```", ""]
    (exp / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    files = {f: lf_sha(C.REPO / f) for f in CODE}
    rel = exp.relative_to(C.REPO).as_posix()
    for f in FROZEN_FILES[:-1]:
        if (exp / f).exists():
            files[f"{rel}/{f}"] = lf_sha(exp / f)
    for p in sorted(exp.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    R.write(exp / "inputs_sha256.json", files)
    print(json.dumps(dict(digests=man["digests"], n=len(rows), estimate=man["estimate"], prior_committed=man["prior_committed_usd"],
                          cap_107c=man["cap_usd_107c"]), indent=1))


def frozen():
    man = json.loads((C.EXP / "manifest.json").read_text(encoding="utf-8"))
    return man, man["id_digest"], man["body_sha256"]


def dryrun():
    b = X.bank()
    rows = C.schedule(b)
    man, approved, bodies = frozen()
    cap, tag = man["cap_usd_107c"], man["tag"]
    out = []
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=b)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for f in ("manifest.json", "archive_check.json"):
            shutil.copy(C.EXP / f, tmp / f)
        try:
            R.run(tmp, rows, approved, bodies, cap, tag, transport=Fake("interrupt", n=300), **quiet)
        except KeyboardInterrupt:
            out.append(f"interrupted after {len(R.jl(tmp / 'raw' / 'calls.jsonl'))} completed calls")
        ev, _ = R.run(tmp, rows, approved, bodies, cap, tag, transport=Fake(), **quiet)
        ids = [r["id"] for r in R.jl(tmp / "raw" / "calls.jsonl")]
        out.append(f"resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, duplicate IDs {len(ids) - len(set(ids))}")
        f3 = Fake()
        ev, _ = R.run(tmp, rows, approved, bodies, cap, tag, transport=f3, **quiet)
        out.append(f"complete resume: {ev['stage']}, outgoing requests {f3.calls}")
        s = A.main(tmp, rows, b)
        out.append(f"analysis on fake data: status {s['status']}, checks {s['checks_passed']}/{s['checks_total']}, invalid {s['invalid']}, "
                   f"valid by condition {s['valid_by_cond']}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks: {failed}")
        for mode in ("route", "reject", "reasoning", "prose", "replay", "noprov"):
            d = tmp / mode
            d.mkdir()
            ev, _ = R.run(d, rows, approved, bodies, cap, tag, transport=Fake(mode, n=5), **quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        d = tmp / "fail"
        d.mkdir()
        shutil.copy(C.EXP / "manifest.json", d / "manifest.json")
        ev, _ = R.run(d, rows, approved, bodies, cap, tag, transport=Fake("fail"), **quiet)
        s = A.main(d, rows, b, write_out=False)
        out.append(f"missing technical request (HTTP 500 x5 on one job): {ev['stage']} {ev['completed']}/{ev['of']}; analysis status {s['status']}, missing {s['missing']}")
        d = tmp / "cap"
        d.mkdir()
        ev, _ = R.run(d, rows, approved, bodies, "0.05", tag, transport=Fake(), **quiet)
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        r0 = rows[0]
        sw = dict(r0, id=f"e107cv2|{r0['menu']}|{r0['order']:02d}|{r0['cond'] if r0['cond'] in C.MODELS else 'G'}|{r0['model']}")
        a_row = X.schedule(b)[0]
        bad = [("Stage A job", [a_row] + rows[1:]), ("modified prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows[1:]),
               ("swapped model and condition codes", [sw] + rows[1:]), ("duplicate job", rows + [rows[0]]),
               ("extra job", rows + [dict(r0, id="e107cv2|01|11|D|T2")]), ("other protocol", rows)]
        for name, rs in bad:
            d = tmp / name.replace(" ", "_")
            d.mkdir()
            f = Fake()
            try:
                R.run(d, rs, approved, bodies, cap, "SPAR_EXP107C_WORD_PATHS_DISTRIBUTIONAL_v1" if name == "other protocol" else tag, transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as e:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(e)[:70]}")
        d = tmp / "body"
        d.mkdir()
        bad_bodies = dict(bodies)
        bad_bodies[rows[0]["id"]] = "0" * 64
        f = Fake()
        ev, _ = R.run(d, rows, approved, bad_bodies, cap, tag, transport=f, **quiet)
        out.append(f"modified body: {ev['stage']} after {ev['completed']}, sent {f.calls} — {ev.get('reason', '')[:90]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    b, bases, rows, cells, h = C.build()
    man, approved, bodies = frozen()
    ok = (C.digests(b, rows, h) == C.EXPECTED == man["digests"] and {r["id"]: X.digest(r) for r in rows} == approved
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows} == bodies and f"{prior_committed():.6f}" == man["prior_committed_usd"]
          and man["tag"] == C.TAG)
    print("validate:", "ok" if ok else "MISMATCH", X.digest(rows))
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def run():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("refusing: OPENROUTER_API_KEY is not set")
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    if not json.loads((C.EXP / "archive_check.json").read_text(encoding="utf-8"))["ok"]:
        raise SystemExit("refusing: the archive did not verify")
    missing = [f for f in FROZEN_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    man, approved, bodies = frozen()
    rows = C.schedule()
    ev, _ = R.run(C.EXP, rows, approved, bodies, man["cap_usd_107c"], man["tag"], log=lambda s: print(s, flush=True))
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "calls", "missing", "checks_passed", "checks_total", "cost_107c", "cumulative_107",
                                            "remaining_of_16", "invalid", "valid_by_cond")}, indent=1, default=str))


if __name__ == "__main__":
    dict(freeze=freeze, dryrun=dryrun, validate=validate, run=run, analyse=analyse, snapshot=snapshot,
         **{"verify-archive": verify_archive})[sys.argv[1]]()
