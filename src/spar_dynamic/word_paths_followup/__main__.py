"""Experiment 107 Stage A follow-ups (order and branching): python -m spar_dynamic.word_paths_followup <command>

verify-archive  recomputes the archived Stage A Step 5 summary from raw calls and compares it with a_stability.csv and the follow-up
                handoff's quoted figures; writes archive_check.json (offline)
snapshot        public OpenRouter endpoint and model snapshots for the three routes, plus current list prices (no key needed)
freeze          writes manifest.json, stimuli.json, bodies_frozen.jsonl, prompts_frozen.md, design.csv, inputs_sha256.json (offline)
dryrun          the whole follow-up through a fake transport in a temporary folder: crash and resume, read-only complete resume, every
                stop, the guard (offline)
validate        re-derives stimuli and schedule and compares them with the frozen manifest (offline)
run             the paid collection (1,920 frozen rows only); requires the frozen files committed at HEAD. Cap: $16 minus Stage A's
                committed spend. A complete run is read-only: nothing is sent.
analyse         writes results/, figures/ and run_record.json; status AWAITING_STAGE_A_FOLLOWUP_REVIEW when complete

Nothing here runs forecasting, recognition, wagering, a temperature sweep, or Stage E, B or C.
"""

from __future__ import annotations

import csv
import difflib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import uuid
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths.__main__ import Fake as FakeA
from spar_dynamic.word_paths_followup import analysis as A
from spar_dynamic.word_paths_followup import design as F
from spar_dynamic.word_paths_followup import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "stimuli.json", "bodies_frozen.jsonl", "prompts_frozen.md", "design.csv",
                "archive_check.json", "inputs_sha256.json")
CODE = ["src/spar_dynamic/word_paths_followup/__init__.py", "src/spar_dynamic/word_paths_followup/design.py",
        "src/spar_dynamic/word_paths_followup/runner.py", "src/spar_dynamic/word_paths_followup/analysis.py",
        "src/spar_dynamic/word_paths_followup/__main__.py", "tests/test_word_paths_followup.py",
        "docs/handoffs/SPAR_Exp107_Order_and_Branching_Handoff.md"]


class Fake(FakeA):
    """The Stage A fake transport with globally unique response IDs; extra modes: replay (repeats a response ID at call n) and
    noprov (no returned provider at call n)."""

    def post(self, b):
        st, js = super().post(b)
        if st == 200:
            js["id"] = "gen-" + uuid.uuid4().hex
            if self.mode == "replay" and self.calls >= (self.n or 1):
                js["id"] = "gen-replayed"
            if self.mode == "noprov" and self.calls == (self.n or 1):
                js["provider"] = None
        return st, js


def stage_a_committed():
    led = R.jl(F.STAGE_A / "raw" / "ledger.jsonl")
    return sum((X.dec(x.get("cost")) for x in led), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in led), Decimal(0))


def manifest(b, rows, stim):
    a_calls = R.jl(F.STAGE_A / "raw" / "calls.jsonl")
    return dict(tag=F.TAG, experiment=F.EXP.name, handoff=F.HANDOFF.relative_to(F.REPO).as_posix(),
                handoff_sha256=X.digest(F.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n")),
                stage_a_folder=F.STAGE_A.relative_to(F.REPO).as_posix(), stage_a_results_commit="2faf362",
                bank_sha256=X.digest(b), stage_a_schedule_sha256=X.digest(X.schedule(b)), seed=F.SEED,
                stimuli_sha256=X.digest(A.stim_public(stim)), schedule_sha256=X.digest(rows), n_rows=len(rows),
                conditions=list(F.CONDS), routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()},
                settings=dict(step=5, temperature=1, max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True,
                              system_message=None, seed=None, block=F.BLOCK, workers=F.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND),
                rules=dict(stable=A.STABLE_N, sensitivities=list(A.SENS), n_sim=A.N_SIM, n_boot=A.N_BOOT, status_after_analysis=F.STATUS_DONE),
                cap_usd_all_of_107=str(F.CAP_USD), stage_a_committed_usd=f"{stage_a_committed():.6f}",
                followup_cap_usd=f"{F.CAP_USD - stage_a_committed():.6f}", estimate=F.estimate(rows, a_calls),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows})


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def verify_archive():
    v = A.verify_archive()
    R.write(F.EXP / "archive_check.json", v)
    print(json.dumps({k: v[k] for k in v if k != "rows"}, indent=1))
    return v["ok"]


def snapshot():
    date = "2026-12-27"
    for d, r in X.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (F.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{date}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        eps = js.get("data", {}).get("endpoints", [])
        for e in eps:
            if e.get("tag") == r["endpoint"] or e.get("provider_name") == r["provider_name"]:
                p = e.get("pricing", {})
                print(d, e.get("tag"), e.get("provider_name"), "prompt/M", float(p.get("prompt", 0)) * 1e6, "completion/M", float(p.get("completion", 0)) * 1e6,
                      "status", e.get("status"))


def freeze():
    b = X.bank()
    rows, stim = F.schedule(b)
    exp = F.EXP
    man = manifest(b, rows, stim)
    R.write(exp / "manifest.json", man)
    R.write(exp / "stimuli.json", A.stim_public(stim))
    with open(exp / "bodies_frozen.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")
    slots = F.slot_of(rows, stim)
    with open(exp / "design.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "dispatch_block", "id", "wave", "block", "menu", "model", "cond", "display_slot", "row_digest", "prompt_sha256"])
        for i, r in enumerate(rows):
            p = F.parts(r["id"])
            w.writerow([i + 1, i // F.BLOCK + 1, r["id"], p["wave"], p["block"], p["menu"], p["model"], p["cond"], slots[r["id"]], X.digest(r), X.digest(r["prompt"])])
    m = "01"
    t = F.prompt_of(stim[m]["displays"]["3F"][0])
    bi = F.prompt_of(stim[m]["displays"]["2F"][0])
    P = ["# Experiment 107 follow-up frozen prompts", "",
         "One user message per call, fresh conversation, no system message, no seed. LF line breaks, no trailing newline.",
         "Ternary prompts are the archived Stage A Step 5 prompts, byte for byte. Binary prompts use the same template; only the displayed",
         "options differ (no counts or labels in the template needed changing). All 1,920 bodies are in bodies_frozen.jsonl.", "",
         f"## Menu {m}, ternary fixed display (Stage A order {stim[m]['fixed_order']})", "", "```text", t, "```", "",
         f"## Menu {m}, binary fixed display (the same display filtered to the pruned subset)", "", "```text", bi, "```", "",
         "## Template diff (ternary fixed → binary fixed, menu 01)", "", "```diff"] + \
        [l.rstrip("\n") for l in difflib.unified_diff(t.splitlines(), bi.splitlines(), "ternary", "binary", lineterm="")] + ["```", ""]
    P += ["## Pruned subsets and deletions (seeded, before any response)", ""]
    for mm in F.PILOT:
        s = stim[mm]
        P.append(f"- Menu {mm} (fixed order {s['fixed_order']}): dropped " + ", ".join(f"{x['level']} {x['word']} ({x['id']})" for x in s["deletions"]) +
                 f". Filtered rotating duplicates: {s['filtered_duplicates']}; replacements: {len(s['replacements'])}.")
    P += ["", "## Request body (first scheduled row)", "", "```json", json.dumps(X.request_body(rows[0]), indent=1, ensure_ascii=False), "```", ""]
    (exp / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    files = {f: lf_sha(F.REPO / f) for f in CODE}
    rel = exp.relative_to(F.REPO).as_posix()
    for f in FROZEN_FILES[:-1]:
        if (exp / f).exists():
            files[f"{rel}/{f}"] = lf_sha(exp / f)
    for p in sorted(exp.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    R.write(exp / "inputs_sha256.json", files)
    print(json.dumps(dict(stimuli=man["stimuli_sha256"], schedule=man["schedule_sha256"], n=len(rows), estimate=man["estimate"],
                          stage_a_committed=man["stage_a_committed_usd"], followup_cap=man["followup_cap_usd"]), indent=1))


def frozen():
    man = json.loads((F.EXP / "manifest.json").read_text(encoding="utf-8"))
    return man, man["id_digest"], man["body_sha256"]


def dryrun():
    b = X.bank()
    rows, stim = F.schedule(b)
    man, approved, bodies = frozen()
    cap = man["followup_cap_usd"]
    out = []
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=b)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        shutil.copy(F.EXP / "manifest.json", tmp / "manifest.json")
        try:
            R.run(tmp, rows, approved, bodies, cap, stim, transport=Fake("interrupt", n=500), **quiet)
        except KeyboardInterrupt:
            out.append(f"interrupted after {len(R.jl(tmp / 'raw' / 'calls.jsonl'))} completed calls")
        ev, _ = R.run(tmp, rows, approved, bodies, cap, stim, transport=Fake(), **quiet)
        ids = [r["id"] for r in R.jl(tmp / "raw" / "calls.jsonl")]
        out.append(f"resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, duplicate IDs {len(ids) - len(set(ids))}")
        f3 = Fake()
        ev, _ = R.run(tmp, rows, approved, bodies, cap, stim, transport=f3, **quiet)
        out.append(f"complete resume: {ev['stage']}, outgoing requests {f3.calls}")
        s = A.main(tmp, rows, stim, b)
        out.append(f"analysis: status {s['status']}, checks {s['checks_passed']}/{s['checks_total']}, invalid {s['invalid']}, "
                   f"max modal by condition {s['max_modal_by_cond']}, cost ${s['followup_cost']}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks: {failed}")
        for mode in ("route", "reject", "reasoning", "prose", "replay", "noprov"):
            d = tmp / mode
            d.mkdir()
            ev, _ = R.run(d, rows, approved, bodies, cap, stim, transport=Fake(mode, n=5), **quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        d = tmp / "cap"
        d.mkdir()
        ev, _ = R.run(d, rows, approved, bodies, "0.05", stim, transport=Fake(), **quiet)
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        a_row = X.schedule(b)[0]
        bad = [("Stage A job", [a_row] + rows[1:]), ("modified prompt", [dict(rows[0], prompt=rows[0]["prompt"] + " ")] + rows[1:]),
               ("unknown ID", [dict(rows[0], id="e107f|w3|b01|01|D|3F")] + rows[1:])]
        for name, rs in bad:
            d = tmp / name.replace(" ", "_")
            d.mkdir()
            f = Fake()
            try:
                R.run(d, rs, approved, bodies, cap, stim, transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as e:
                out.append(f"guard refused {name} before any request ({f.calls} sent): {str(e)[:60]}")
        d = tmp / "body"
        d.mkdir()
        bad_bodies = dict(bodies)
        bad_bodies[rows[0]["id"]] = "0" * 64
        f = Fake()
        ev, _ = R.run(d, rows, approved, bad_bodies, cap, stim, transport=f, **quiet)
        out.append(f"modified body: {ev['stage']} after {ev['completed']}, sent {f.calls} — {ev.get('reason', '')[:90]}")
    text = "\n".join(out)
    (F.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    b = X.bank()
    rows, stim = F.schedule(b)
    man, approved, bodies = frozen()
    ok = (X.digest(b) == X.BANK_SHA == man["bank_sha256"] and X.digest(rows) == man["schedule_sha256"]
          and X.digest(A.stim_public(stim)) == man["stimuli_sha256"] and {r["id"]: X.digest(r) for r in rows} == approved
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows} == bodies and f"{stage_a_committed():.6f}" == man["stage_a_committed_usd"])
    print("validate:", "ok" if ok else "MISMATCH", X.digest(rows))
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(F.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=F.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def run():
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    if not json.loads((F.EXP / "archive_check.json").read_text(encoding="utf-8"))["ok"]:
        raise SystemExit("refusing: the archived Stage A Step 5 summary did not verify")
    missing = [f for f in FROZEN_FILES if not committed_at_head(F.EXP / f)] + [f for f in CODE if not committed_at_head(F.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    man, approved, bodies = frozen()
    rows, stim = F.schedule()
    ev, _ = R.run(F.EXP, rows, approved, bodies, man["followup_cap_usd"], stim, log=lambda s: print(s, flush=True))
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "calls", "missing", "checks_passed", "checks_total", "followup_cost", "cumulative_107",
                                            "remaining_of_16", "invalid", "max_modal_by_cond", "mean_modal_by_model_cond", "screen")}, indent=1, default=str))


if __name__ == "__main__":
    dict(freeze=freeze, dryrun=dryrun, validate=validate, run=run, analyse=analyse, snapshot=snapshot,
         **{"verify-archive": verify_archive})[sys.argv[1]]()
