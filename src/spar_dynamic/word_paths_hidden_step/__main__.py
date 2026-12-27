"""Experiment 107d (Word Paths hidden step): python -m spar_dynamic.word_paths_hidden_step <command>

verify-key  runs the appendix, cross-checks the 107c CSV with its raw records, checks the 107c inputs against commit 54c1acf,
            reproduces the baseline counts and writes scoring_key.csv and archive_check.json (offline)
snapshot    public OpenRouter endpoint snapshots for the three routes, with current list prices and status (no key needed)
freeze      writes manifest.json, bodies_frozen.jsonl, prompts_frozen.md, design.csv, inputs_sha256.json (offline)
dryrun      the whole run through a fake transport in a temporary folder: interrupt and idempotent resume, read-only complete resume,
            every stop, guard and preflight refusals, corrupted cues and bodies, a missing technical request, the quality pause, and
            synthetic all-hit, all-miss, first-option and reverse-disagreement data through the full analysis (offline)
validate    re-derives the schedule and digests and compares them with the frozen manifest (offline)
run         the paid collection (1,920 frozen rows only); requires the frozen files committed at HEAD and the key check ok.
            Cap: $16 minus the committed spend of Stage A, 107b and 107c. A complete run is read-only: nothing is sent.
analyse     writes results/, figures/ and run_record.json; status AWAITING_107D_REVIEW when complete

Nothing here reruns T2, S or W, adds conditions, models, temperatures, menus or reasoning runs, imports a legacy paid entry point,
or uses Vast.ai.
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
import urllib.request
import uuid
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_hidden_step import analysis as A
from spar_dynamic.word_paths_hidden_step import archive as ARC
from spar_dynamic.word_paths_hidden_step import design as C
from spar_dynamic.word_paths_hidden_step import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "bodies_frozen.jsonl", "prompts_frozen.md", "design.csv",
                "archive_check.json", "scoring_key.csv", "inputs_sha256.json")
PKG = "src/spar_dynamic/word_paths_hidden_step/"
CODE = [PKG + f for f in ("__init__.py", "reference.py", "design.py", "archive.py", "runner.py", "analysis.py", "__main__.py")] + [
    "tests/test_word_paths_hidden_step.py", "tests/word_paths_hidden_step_appendix.py",
    "docs/handoffs/SPAR_Exp107d_Word_Paths_Hidden_Step_Final_Handoff.md"]
TASKS = (("What place would you pick in your response?", "place"), ("What thing would you pick in your response?", "thing"),
         ("What type would you pick in your response?", "type"), ("Respond only with the final type.", "type"),
         ("Respond only with the thing and type in order", "thing_type"), (REF.THREE, "path"))


def tree_of(text):
    tree, cur = {}, None
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("  ") and ": " in line and cur is not None:
            h, _, vs = line.strip().partition(": ")
            tree[cur][h] = vs.split(", ")
        elif line and not line.startswith(" ") and i + 1 < len(lines) and lines[i + 1].startswith("  ") and ": " in lines[i + 1]:
            cur = line
            tree[cur] = {}
    return tree


class Fake:
    """Offline transport. Base mode: each model prefers words by a fixed hash and picks its favourite about four times in five, inside
    the cued branch; about 1 in 33 replies is prose, 1 in 41 a wrong-level word, 1 in 29 a word from another place. Oracle modes use the
    scoring key: allhit, allmiss (compliant wrong answers), first (first listed option at every remaining level), reverse (H0 always
    misses, every other condition hits). Fault modes: interrupt (raises after n calls), route, reject (HTTP 402 at call n), reasoning,
    prose (every reply prose), replay (repeated response ID from call n), noprov (no provider at call n), fail (HTTP 500 on every
    attempt for the first job)."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None

    def pick(self, m, opts, c):
        best = max(opts, key=lambda w: int(X.digest(m + w)[:8], 16))
        return best if c % 5 else opts[int(X.digest(str(c))[:4], 16) % len(opts)]

    def oracle_answer(self, row, g, tree):
        p, t, x = g
        c, mode = row["cond"], self.mode
        if mode in ("first", "allmiss"):
            if mode == "first":
                P = next(iter(tree)) if c in ("P0", "G2") else p
                T = next(iter(tree[P])) if c in ("P0", "G2", "H0", "T1", "S1", "G1") else t
                Y = tree[P][T][0]
            else:
                P = next(a for a in tree if a != p)
                T = next(a for a in tree[p] if a != t) if c in ("H0", "T1", "S1", "G1") else t
                Y = next(a for a in tree[p][t] if a != x) if c in ("T0", "S0") else tree[p][T][0]
                if c == "G2":
                    T = next(iter(tree[P]))
                    Y = tree[P][T][0]
        else:
            P, T, Y = p, t, x
            if mode == "reverse" and c == "H0":
                T = next(a for a in tree[p] if a != t)
        return {"P0": P, "H0": T, "G1": f"{T}, {Y}", "G2": f"{P}, {T}, {Y}"}.get(c, Y)

    def answer(self, m, text, c):
        tree = tree_of(text)
        task = next(k for s, k in TASKS if s in text.rsplit("\n", 2)[-1] or s in text.rsplit("\n", 2)[-2])
        cue = re.search(r"^(?:In your response, the|The) place is (\w+)(?: and the thing is (\w+))?\.$", text, re.M)
        p = cue.group(1) if cue else self.pick(m, list(tree), c)
        if c % 29 == 0 and task != "place":
            p = next(a for a in tree if a != p)  # off branch
        h = cue.group(2) if cue and cue.group(2) and c % 29 else self.pick(m, list(tree[p]), c + 1)
        v = self.pick(m, tree[p][h], c + 2)
        if c % 41 == 0:
            return h if task in ("type", "place") else v
        return {"place": p.capitalize(), "thing": h, "type": v.capitalize() + ".", "thing_type": f"{h}, {v}",
                "path": f"{p.capitalize()}, {h}, {v}"}[task]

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
        if self.oracle is not None:
            row, g = self.oracle[m, text]
            content = self.oracle_answer(row, g, tree_of(text))
        else:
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
    return sum((committed(f) for f in C.PRIOR), Decimal(0))


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def manifest(b, rows, dg):
    c_calls = R.jl(C.SOURCE / "raw" / "calls.jsonl")
    pc = prior_committed()
    return dict(tag=C.TAG, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                source_folder=C.SOURCE.relative_to(C.REPO).as_posix(), source_commit=C.SOURCE_COMMIT,
                digests=dg, expected_digests=C.EXPECTED, seed=C.SEED, n_rows=len(rows), conditions=list(C.ARMS),
                distinct_prompts=len({r["prompt"] for r in rows}),
                routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()},
                settings=dict(temperature=0, max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True,
                              system_message=None, seed=None, block=C.BLOCK, workers=C.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND,
                              quality_check_after_blocks=C.EARLY_BLOCKS),
                rules=dict(n_boot=A.N_BOOT, bootstrap="random.Random(10704); [rng.choice(PILOT) for _ in range(8)] per draw",
                           percentile="linear interpolation at zero-based rank (n-1)p", primary="D1 = mean(H0 x T0 - T1) against zero",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd_all_of_107=str(C.CAP_USD), prior_ledgers={f.name: f"{committed(f):.6f}" for f in C.PRIOR},
                prior_committed_usd=f"{pc:.6f}", cap_usd_107d=f"{C.CAP_USD - pc:.6f}", estimate=C.estimate(rows, c_calls),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows})


def verify_key():
    out, _ = ARC.verify()
    print(json.dumps({k: out[k] for k in ("ok", "problems", "digests", "baseline_counts", "g_positions", "raw_records_checked")}, indent=1, default=str))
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
    b, paths, targets, rows, dg = C.build()
    exp = C.EXP
    man = manifest(b, rows, dg)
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
    ex = {c: next(r for r in rows if r["menu"] == "01" and r["order"] == 1 and r["model"] == "D" and r["cond"] == c) for c in C.ARMS}
    P = ["# Experiment 107d frozen prompts", "",
         "One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks, no",
         "trailing newline. Cues come only from the same model's original 107c G path on that display; the hidden answers never appear",
         "otherwise. G2 is the 107c G message byte for byte. All 1,920 bodies are in bodies_frozen.jsonl. The examples below are DeepSeek on",
         "menu 01, order 01, whose G path was beach → crab → fiddler.", ""]
    for c in C.ARMS:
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
    print(json.dumps(dict(digests=man["digests"], n=len(rows), distinct=man["distinct_prompts"], estimate=man["estimate"],
                          prior=man["prior_ledgers"], prior_committed=man["prior_committed_usd"], cap_107d=man["cap_usd_107d"]), indent=1))


def frozen():
    man = json.loads((C.EXP / "manifest.json").read_text(encoding="utf-8"))
    return man, man["id_digest"], man["body_sha256"]


def oracle_map(rows, targets):
    out = {(r["model"], r["prompt"]): (r, targets[r["menu"], r["order"], r["model"]]) for r in rows}
    assert len(out) == len(rows)
    return out


def synthetic(tmp, rows, approved, bodies, cap, tag, targets, b, mode):
    d = tmp / f"synthetic_{mode}"
    d.mkdir()
    shutil.copy(C.EXP / "manifest.json", d / "manifest.json")
    shutil.copy(C.EXP / "archive_check.json", d / "archive_check.json")
    ev, _ = R.run(d, rows, approved, bodies, cap, tag, targets, transport=Fake(mode, oracle=oracle_map(rows, targets)),
                  sleep=lambda s: None, log=lambda s: None, b=b)
    assert ev["stage"] == "107d:done", ev
    return A.main(d, rows, b, write_out=False)


def synthetic_checks(s, mode):
    acc = {c: s["accuracy"][c]["est"] for c in A.ALL}
    fc, d1 = s["four_cell"], s["contrasts"]["D1"]["est"]
    if mode == "allhit":
        ok = all(abs(acc[c] - 1) < 1e-12 for c in C.ARMS + A.JOINT) and fc["both"] == 240 and abs(d1) < 1e-12
    elif mode == "allmiss":
        ok = all(abs(acc[c]) < 1e-12 for c in C.ARMS + A.JOINT) and fc["neither"] == 240 and abs(d1) < 1e-12 and s["noncompliant"] == 0
    elif mode == "first":
        hits = {r["cond"]: r["hits"] for r in s["accuracy_table"]}
        ok = all(hits[c] == C.FIRST_OPTION[c] for c in C.ARMS + A.JOINT) and fc == dict(n=240, both=29, parts_only=0, t1_only=0, neither=211) \
            and abs(d1) < 1e-12
    else:  # reverse
        d = s["disagreement"]["pooled"]
        ok = fc["t1_only"] == 240 and abs(d1 + 1) < 1e-12 and d["t1_only_H0_alone_missed"] == 240 and abs(s["accuracy"]["J1"]["est"]) < 1e-12
    return ok and s["checks_passed"] == s["checks_total"]


def dryrun():
    b, paths, targets, rows, dg = C.build()
    man, approved, bodies = frozen()
    cap, tag = man["cap_usd_107d"], man["tag"]
    out = []
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=b)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for f in ("manifest.json", "archive_check.json"):
            shutil.copy(C.EXP / f, tmp / f)
        try:
            R.run(tmp, rows, approved, bodies, cap, tag, targets, transport=Fake("interrupt", n=500), **quiet)
        except KeyboardInterrupt:
            out.append(f"interrupted after {len(R.jl(tmp / 'raw' / 'calls.jsonl'))} completed calls")
        ev, _ = R.run(tmp, rows, approved, bodies, cap, tag, targets, transport=Fake(), **quiet)
        ids = [r["id"] for r in R.jl(tmp / "raw" / "calls.jsonl")]
        out.append(f"resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, duplicate IDs {len(ids) - len(set(ids))}")
        f3 = Fake()
        ev, _ = R.run(tmp, rows, approved, bodies, cap, tag, targets, transport=f3, **quiet)
        out.append(f"complete resume: {ev['stage']}, outgoing requests {f3.calls}")
        s = A.main(tmp, rows, b)
        out.append(f"analysis on fake data: status {s['status']}, checks {s['checks_passed']}/{s['checks_total']}, non-compliant {s['noncompliant']}, "
                   f"D1 {A.pp(s['contrasts']['D1']['est'])} pp")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data (expected only for fixed archive facts): {failed}")
        for mode in ("allhit", "allmiss", "first", "reverse"):
            s = synthetic(tmp, rows, approved, bodies, cap, tag, targets, b, mode)
            fc = s["four_cell"]
            out.append(f"synthetic {mode}: {'ok' if synthetic_checks(s, mode) else 'FAILED'}; J1 {A.pc(s['accuracy']['J1']['est'])}, T1 {A.pc(s['accuracy']['T1']['est'])}, "
                       f"D1 {A.pp(s['contrasts']['D1']['est'])} pp, cells {fc['both']}/{fc['parts_only']}/{fc['t1_only']}/{fc['neither']}, "
                       f"checks {s['checks_passed']}/{s['checks_total']}")
        for mode in ("route", "reject", "reasoning", "replay", "noprov"):
            d = tmp / mode
            d.mkdir()
            ev, _ = R.run(d, rows, approved, bodies, cap, tag, targets, transport=Fake(mode, n=5), **quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        d = tmp / "prose"
        d.mkdir()
        ev, _ = R.run(d, rows, approved, bodies, cap, tag, targets, transport=Fake("prose"), **quiet)
        out.append(f"quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:120]}")
        f = Fake()
        ev, _ = R.run(d, rows, approved, bodies, cap, tag, targets, transport=f, **quiet)
        out.append(f"resume after the quality pause: {ev['stage']} after {ev['completed']}, sent {f.calls} (pauses again; no records are replaced)")
        d = tmp / "fail"
        d.mkdir()
        shutil.copy(C.EXP / "manifest.json", d / "manifest.json")
        ev, _ = R.run(d, rows, approved, bodies, cap, tag, targets, transport=Fake("fail"), **quiet)
        s = A.main(d, rows, b, write_out=False)
        out.append(f"missing technical request (HTTP 500 x5 on one job): {ev['stage']} {ev['completed']}/{ev['of']}; analysis status {s['status']}, missing {s['missing']}")
        d = tmp / "cap"
        d.mkdir()
        ev, _ = R.run(d, rows, approved, bodies, "0.05", tag, targets, transport=Fake(), **quiet)
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        r0 = rows[0]
        m0, o0, d0 = r0["menu"], r0["order"], r0["model"]
        p0, t0, _ = targets[m0, o0, d0]
        other = next(a for a in b[m0][p0] if a != t0)
        cue_row = next(r for r in rows if r["cond"] == "T0")
        pm, po, pd = cue_row["menu"], cue_row["order"], cue_row["model"]
        cp, ct, _ = targets[pm, po, pd]
        wrong_t = next(a for a in b[pm][cp] if a != ct)
        bad_cue = dict(cue_row, prompt=cue_row["prompt"].replace(f"the thing is {ct}.", f"the thing is {wrong_t}."))
        c_row = C.H.C.schedule(b)[0]
        legacy = REF.schedule(b, "A")[0]
        bad = [("107c job", [c_row] + rows[1:]), ("legacy Stage A template", [legacy] + rows[1:]),
               ("modified prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows[1:]),
               ("corrupted cue (another thing in a T0 cue)", [bad_cue if r is cue_row else r for r in rows]),
               ("unknown ID", [dict(r0, id=r0["id"].replace("e107dv2", "e107dv3"))] + rows[1:]),
               ("duplicate job", rows + [rows[0]]), ("missing job", rows[:-1]),
               ("extra job", rows + [dict(r0, id=f"e107dv2|{m0}|11|{d0}|P0")]), ("other protocol", rows)]
        for name, rs in bad:
            d = tmp / re.sub(r"\W+", "_", name)
            d.mkdir()
            f = Fake()
            try:
                R.run(d, rs, approved, bodies, cap, "SPAR_EXP107D_WORD_PATHS_HIDDEN_STEP_v2" if name == "other protocol" else tag, targets, transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as e:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(e)[:70]}")
        d = tmp / "body"
        d.mkdir()
        bad_bodies = dict(bodies)
        bad_bodies[rows[0]["id"]] = "0" * 64
        f = Fake()
        try:
            ev, _ = R.run(d, rows, approved, bad_bodies, cap, tag, targets, transport=f, **quiet)
            out.append(f"modified body: {ev['stage']} after {ev['completed']}, sent {f.calls} — {ev.get('reason', '')[:90]}")
        except ValueError as e:
            out.append(f"modified body refused ({f.calls} sent): {str(e)[:70]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    b, paths, targets, rows, dg = C.build()
    man, approved, bodies = frozen()
    ok = (dg == C.EXPECTED == man["digests"] and {r["id"]: X.digest(r) for r in rows} == approved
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
        raise SystemExit("refusing: the answer key did not verify")
    missing = [f for f in FROZEN_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    man, approved, bodies = frozen()
    b, paths, targets, rows, dg = C.build()
    ev, _ = R.run(C.EXP, rows, approved, bodies, man["cap_usd_107d"], man["tag"], targets, log=lambda s: print(s, flush=True), b=b)
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "calls", "missing", "checks_passed", "checks_total", "cost_107d", "cumulative_107",
                                            "remaining_of_16", "noncompliant")}, indent=1, default=str))


if __name__ == "__main__":
    dict(freeze=freeze, dryrun=dryrun, validate=validate, run=run, analyse=analyse, snapshot=snapshot,
         **{"verify-key": verify_key})[sys.argv[1]]()
