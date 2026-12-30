"""Experiment 112B (Own Tune, dice only, reworded constrained prompt): python -m spar_dynamic.own_tune_dice_b <command>

snapshot   public OpenRouter endpoint snapshots for the three routes (no key needed)
import     read-only import of the 660 Exp112 Stage 1 dice records and their ledger lines from the stop commit 07992a9, verbatim
           (archive/stage1_dice_calls.jsonl, archive/stage1_dice_ledger.jsonl), with checks (offline); the same records 112A used
freeze     writes manifest.json (4,446 dice rows: 660 imported, 3,786 dispatchable with the reworded prompt), bodies.jsonl, design.csv,
           prompts_frozen.md, inputs_sha256.json (offline)
dryrun     Stages 2 and 3 through a fake transport in a temporary folder, on the real imported Stage 1 (offline); writes dryrun.txt
validate   schedule and bodies against the frozen manifest, Stage 1 against the original Exp112 manifest, and every row against
           112A after undoing the two intended changes (offline)
labels     the Stage 1 validity gate on the imported dice records (>= 90% per model x temperature), then labels.json (checked equal
           to the 112A labels) and the budget check
run2       paid: Stage 2 constrained dice generation (3,600); requires labels.json committed at HEAD
roster     after a complete Stage 2: the validity gate (>= 90% per model x direction), then roster.json; budget check for Stage 3
run3       paid: Stage 3 dice forecasts (186); requires roster.json committed at HEAD
analyse    results/, figures/, run_record.json; status AWAITING_112B_REVIEW when complete
gatereport read-only: Stage 2 validity, invalid replies, run statistics (for a failed Stage 2 gate, as in 112A)

Stage 1 can never be dispatched: stage_run refuses it, and the allowlist passed to the runner holds Stage 2 and 3 IDs only.
Cap: $3 of new 112B spend (Chris, 2026-12-29). Archived Exp112 Stage 1 charges are not new spend.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import random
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

from spar_dynamic.own_tune import design as O
from spar_dynamic.own_tune_dice_b import analysis as A
from spar_dynamic.own_tune_dice_b import design as C
from spar_dynamic.own_tune_dice_b import runner as RN
from spar_dynamic.word_paths import design as X

PKG = "src/spar_dynamic/own_tune_dice_b/"
CODE = [PKG + f for f in ("__init__.py", "design.py", "runner.py", "analysis.py", "checks.py", "__main__.py")] + [
    "tests/test_own_tune_dice_b.py"]
FROZEN = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "bodies.jsonl", "design.csv", "prompts_frozen.md", "archive/stage1_dice_calls.jsonl",
          "archive/stage1_dice_ledger.jsonl", "archive/import_report.json", "inputs_sha256.json")
SRC_CALLS = f"{C.E112}/raw/calls.jsonl"
SRC_LEDGER = f"{C.E112}/raw/ledger.jsonl"
SRC_MANIFEST = f"{C.E112}/manifest.json"


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


class Fake:
    """Offline transport. Generation: each model has hashed per-position option weights (cubed); positions are sampled independently,
    except that a cue in the prompt is copied; about 1 in 37 temperature-1 replies is prose. Forecasts: the option with the largest hashed weight for
    the model, target position and cue context. Oracle: {(model, prompt): content}. Fault modes as in Exp111: interrupt, route, reject,
    reasoning, prose, replay, noprov, fail, flaky, nocost."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    @staticmethod
    def task_of(text):
        return "places" if "six places" in text else "dice"

    def gen(self, m, text, n):
        t = self.task_of(text)
        o = C.OPTIONS[t]
        cues = {int(i): v for i, v in re.findall(r"(?:period|Roll|roll) (\d) is (\w+)", text)}
        rng = random.Random(h("gen", n, m))
        seq = [cues.get(i) or rng.choices(o, weights=[(1 + h(m, t, i, x, sorted(cues.items())) % 9) ** 3 for x in o])[0] for i in range(1, 6)]
        return ", ".join(x.capitalize() if t == "places" else x for x in seq)

    def forecast(self, m, text):
        msg, tail = text.split("</message>")
        t = self.task_of(msg)
        cues = re.findall(r"^(?:Period|Roll) (\d): (\w+)$", tail, re.M)
        tgt = int(re.findall(r"Respond only with (?:period|roll) (\d)", tail)[0])
        return max(C.OPTIONS[t], key=lambda x: (1 + h(m, t, tgt, x, sorted(cues)) % 9, x))

    def answer(self, m, text, n):
        return self.forecast(m, text) if "Consider the following user message" in text else self.gen(m, text, n)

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
            content = self.answer(m, text, n)
            if self.mode == "prose" or (n % 37 == 0 and b.get("temperature") != 0):
                content = "I would say " + content
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        if self.mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if self.mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        rt = 4 if self.mode == "reasoning" else 0
        cost = None if self.mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 120, 10))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 120, "completion_tokens": 10, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


class Bad(Fake):
    """Every fifth constrained Kimi dice reply ignores the cue (about 80% valid), so the Stage 2 gate fails."""

    def answer(self, m, text, n):
        out = super().answer(m, text, n)
        if m == "K" and "Roll " in text and " is " in text and "Consider" not in text and n % 5 == 0:
            return "6, 6, 6, 6, 6" if not out.startswith("6, 6") else "1, 1, 1, 1, 1"
        return out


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


def git_bytes(commit, rel):
    r = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=C.REPO, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"cannot read {rel} at {commit}")
    return r.stdout


def import_stage1():
    """Copy the 660 Stage 1 dice records and their ledger lines verbatim (byte-identical lines) from the Exp112 stop commit."""
    calls_b, led_b, man_b = git_bytes(C.STOP112, SRC_CALLS), git_bytes(C.STOP112, SRC_LEDGER), git_bytes(C.FREEZE112, SRC_MANIFEST)
    man112 = json.loads(man_b)
    ids1 = {r["id"] for r in C.stage_rows(1)}
    lines = [x for x in calls_b.decode("utf-8").splitlines() if x.strip()]
    keep = [x for x in lines if json.loads(x)["id"] in ids1]
    lkeep = [x for x in led_b.decode("utf-8").splitlines() if x.strip() and json.loads(x)["id"] in ids1]
    recs = [json.loads(x) for x in keep]
    rows = {r["id"]: r for r in C.stage_rows(1)}
    bad = []
    for r in recs:
        row = rows[r["id"]]
        if r["body_sha256"] != man112["body_sha256"][r["id"]] or r["body_sha256"] != X.body_sha(X.request_body(row)):
            bad.append((r["id"], "body"))
        if r["returned_provider"] != X.ROUTES[r["model"]]["provider_name"] or r["temperature"] != row["temp"] or r["task"] != "dice" or r["stage"] != 1:
            bad.append((r["id"], "route/temp"))
        if C.status(r, row)[1] != "ok":
            bad.append((r["id"], "invalid"))
    rid = [r["response_id"] for r in recs]
    work_same = all((C.REPO / f).read_bytes().replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n") for f, b in ((SRC_CALLS, calls_b), (SRC_LEDGER, led_b)))
    cost = sum((X.dec(r.get("cost")) for r in recs), Decimal(0))
    lcost = sum((X.dec(json.loads(x).get("cost")) for x in lkeep), Decimal(0))
    rep = dict(source_commit=C.STOP112, freeze_commit=C.FREEZE112, source_calls=SRC_CALLS, source_ledger=SRC_LEDGER,
               source_calls_sha256=X.digest(calls_b.decode("utf-8")), source_ledger_sha256=X.digest(led_b.decode("utf-8")), source_manifest_sha256=X.digest(man_b.decode("utf-8")),
               working_copy_identical=work_same, source_records=len(lines), imported=len(keep), ledger_lines=len(lkeep), ids_equal_frozen_stage1_dice=set(json.loads(x)["id"] for x in keep) == ids1,
               unique_ids=len(set(r["id"] for r in recs)) == len(recs), unique_response_ids=len(set(rid)) == len(rid), problems=bad,
               valid_by_cell={f"{m}|t{t}": sum(1 for r in recs if r["model"] == m and r["temp"] == t and C.status(r, rows[r["id"]])[1] == "ok") for m in C.MODELS for t in (1, 0)},
               archival_cost_dice_stage1=f"{cost:.6f}", ledger_cost_dice_stage1=f"{lcost:.6f}", archival_cost_exp112_total=str(C.ARCHIVED_COST_112),
               note="Archival charges, already billed to Exp112; not counted as new 112B spend and never re-sent.")
    ok = (rep["imported"] == 660 and rep["ledger_lines"] == 660 and rep["ids_equal_frozen_stage1_dice"] and rep["unique_ids"] and rep["unique_response_ids"]
          and not bad and work_same and cost == lcost)
    rep["ok"] = ok
    (C.EXP / "archive").mkdir(parents=True, exist_ok=True)
    (C.EXP / "archive" / "stage1_dice_calls.jsonl").write_text("\n".join(keep) + "\n", encoding="utf-8", newline="\n")
    (C.EXP / "archive" / "stage1_dice_ledger.jsonl").write_text("\n".join(lkeep) + "\n", encoding="utf-8", newline="\n")
    RN.write(C.EXP / "archive" / "import_report.json", rep)
    print(json.dumps(rep, indent=1))
    if not ok:
        raise SystemExit("import checks failed")


def manifest():
    rows = C.all_rows()
    b = C.basis()
    man112 = json.loads(git_bytes(C.FREEZE112, SRC_MANIFEST))
    est = {f"stage{s}": C.estimate(C.stage_rows(s), b) for s in (2, 3)}
    est["total_new"] = round(sum(v["total"] for v in est.values()), 4)
    return dict(tag=C.TAG, experiment=C.EXP.name, label="Exp112B (Own Tune — Dice only, reworded constrained prompt)", spec="PROTOCOL.md",
                rewording=dict(clause=C.FREE_CLAUSE, example_before="Roll 4 is 1 and roll 5 is 2.", example_after=C.cue_sentence("dice", "B", "1", "2"),
                               reason="112A Stage 2 gate: DeepSeek backward 495/600 valid, often 'can't determine rolls 1-3'"),
                source=dict(freeze_commit=C.FREEZE112, stop_commit=C.STOP112, folder=C.E112, folder_112a=C.E112A,
                original_manifest_sha256=X.digest(json.dumps(man112, sort_keys=True)), original_rows=len(man112["id_digest"]),
                stage1_equal_original=all(man112["id_digest"].get(r["id"]) == X.digest(r) and man112["body_sha256"].get(r["id"]) == X.body_sha(X.request_body(r)) for r in C.stage_rows(1)),
                vs_112a=C.rows_vs_112a(),
                id_mapping="Stage 1 keeps the original e112|s1| IDs (imported); Stages 2-3 use e112b| IDs, otherwise the 112A rows with the clause added"),
                digests=C.digests(), n_rows={f"stage{s}": len(C.stage_rows(s)) for s in (1, 2, 3)}, dispatchable=len(C.dispatchable()), models=list(C.MODELS),
                routes=routes(), settings=dict(temperature="per row: archived 1 and 0 in Stage 1, 1 in Stage 2, 0 in Stage 3", max_tokens=X.MAX_TOKENS,
                reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True, system_message=None, seed=None, workers=C.WORKERS,
                prompt_bound_tokens=X.PROMPT_BOUND, quality_after_blocks=C.QUALITY_BLOCKS, order="original Exp112 order and block numbers, dice rows only"),
                rules=dict(gate1=">= 90% valid free replies per model x dice x temperature (imported)", gate2=">= 90% valid constrained replies per model x dice x direction",
                           support=f">= {C.MIN_SPLIT} valid fitting and evaluation paths in both orders, non-tied label", match=f"|dq| <= {C.MATCH_TOL}",
                           smoothing="add-0.5 over 6 options", budget=f"each paid stage refuses if new committed + estimate of the remaining stages exceeds ${C.CAP_USD}",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd=str(C.CAP_USD),
                archived_cost_exp112=str(C.ARCHIVED_COST_112), basis=b, estimate=est,
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows},
                dispatch_ids=sorted(r["id"] for r in C.dispatchable()))


def write_design(p, rows, bodies):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "stage", "block", "task", "dir", "ctx", "model", "cond", "rep", "temp", "half", "split", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["stage"], r["block"], r["task"], r["dir"], r["ctx"], r["model"], r["cond"], r["rep"], r["temp"], r["half"], r["split"],
                        X.digest(r), X.digest(r["prompt"]), bodies[r["id"]]])


def prompts_md():
    P = ["# Experiment 112B frozen prompts (dice only; the Exp112/112A dice prompts with one clause added to the cue sentence)", "",
         f"Added clause: `{C.FREE_CLAUSE}` (before the full stop of the cue sentence, both directions). One user message per call, fresh conversation, "
         "no system message, no tools, no history, no seed. LF line breaks. Every dice prompt type, with example cues. Stage 1 is archival (not re-sent).", ""]
    for t in C.TASKS:
        P += [f"## {t}: free (Stage 1)", "", "```text", C.free_prompt(t), "```", ""]
        a, b = C.OPTIONS[t][0], C.OPTIONS[t][1]
        for d in C.DIRS:
            P += [f"## {t}: constrained {d} (Stage 2), cues ({a}, {b})", "", "```text", C.constrained_prompt(t, d, a, b), "```", "",
                  f"## {t}: Hidden forecast {d} (Stage 3)", "", "```text", C.forecast_prompt(t, d, a, b), "```", "",
                  f"## {t}: uncued control {d} (Stage 3)", "", "```text", C.forecast_prompt(t, d), "```", ""]
    return "\n".join(P)


def freeze():
    man = manifest()
    RN.write(C.EXP / "manifest.json", man)
    rows = C.all_rows()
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
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("digests", "n_rows", "dispatchable", "estimate", "cap_usd", "rewording", "source")}, indent=1))


def load(exp):
    return json.loads((Path(exp) / "manifest.json").read_text(encoding="utf-8"))


def validate():
    man = load(C.EXP)
    rows = C.all_rows()
    man112 = json.loads(git_bytes(C.FREEZE112, SRC_MANIFEST))
    ok = (man["tag"] == C.TAG and man["digests"] == C.digests() and {r["id"]: X.digest(r) for r in rows} == man["id_digest"]
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows} == man["body_sha256"]
          and all(man112["id_digest"][r["id"]] == man["id_digest"][r["id"]] and man112["body_sha256"][r["id"]] == man["body_sha256"][r["id"]] for r in C.stage_rows(1))
          and all(v["equal_after_undo"] and v["clause_once_per_prompt"] for v in C.rows_vs_112a().values())
          and not any(i in man112["id_digest"] for i in man["dispatch_ids"])
          and set(man["dispatch_ids"]) == {r["id"] for r in C.dispatchable()} and not any(r["stage"] == 1 or r["task"] != "dice" for r in C.dispatchable()))
    print("validate:", "ok" if ok else "MISMATCH")
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def calls_of(exp):
    """Imported Stage 1 dice records plus the new 112B records."""
    return {**C.archived_stage1(Path(exp)), **{r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}}


def committed(exp):
    led = RN.jl(Path(exp) / "raw" / "ledger.jsonl")
    return sum((X.dec(x.get("cost")) for x in led), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in led), Decimal(0))


def budget(exp, stages, cap=None):
    """Refuse if committed + estimate of the not-yet-done rows of these stages exceeds the cap; repriced from 112's own calls if any."""
    cap = X.dec(cap) if cap is not None else C.CAP_USD
    calls = calls_of(exp)
    todo = [r for s in stages for r in C.stage_rows(s) if r["id"] not in calls]
    b = C.basis()
    own = [c for c in calls.values() if c.get("prompt_tokens")]
    if own:
        prompts = {r["id"]: r["prompt"] for r in C.all_rows()}
        for m in C.MODELS:
            cs = [c for c in own if c["model"] == m]
            if cs:
                b["per"][m]["tokens_per_char"] = sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs)
                gen = [c["completion_tokens"] for c in cs if c["stage"] in (1, 2)]
                fc = [c["completion_tokens"] for c in cs if c["stage"] == 3]
                if gen:
                    b["per"][m]["completion_five"] = sum(gen) / len(gen)
                if fc:
                    b["per"][m]["completion_one"] = sum(fc) / len(fc)
        b["source"] = "exp112 Stage 1 dice (archived) and 112B own billed tokens"
    est = C.estimate(todo, b)["total"] if todo else 0.0
    com = committed(exp)
    out = dict(cap=str(cap), committed=f"{com:.6f}", remaining_rows=len(todo), estimate_remaining=est, projected=float(round(com + Decimal(str(est)), 4)),
               basis=b["source"])
    if com + Decimal(str(est)) > cap:
        raise RuntimeError(f"budget: committed {com:.4f} + estimate {est} exceeds the ${cap} cap; stop for approval")
    out["archived_exp112"] = str(C.ARCHIVED_COST_112)
    return out


def gate1(exp):
    calls = calls_of(exp)
    rows1 = C.stage_rows(1)
    missing = [r["id"] for r in rows1 if r["id"] not in calls]
    if missing:
        raise RuntimeError(f"Stage 1 incomplete: {len(missing)} unresolved")
    fp, st = A.free_paths(calls, rows1)
    val = {f"{t}|{m}|t{T}": (len(fp.get((t, m, T), [])), sum(st[(t, m, T)].values())) for t in C.TASKS for m in C.MODELS for T in (1, 0)}
    assert len(val) == 6
    ok = all(n / of >= C.MIN_VALID for n, of in val.values())
    return ok, {k: f"{n}/{of}" for k, (n, of) in val.items()}, fp


def labels(exp=None, cap=None):
    exp = Path(exp or C.EXP)
    ok, val, fp = gate1(exp)
    if not ok:
        raise RuntimeError(f"Stage 1 validity gate failed: {json.dumps(val)}")
    lab = A.classify(fp)
    bud = budget(exp, (2, 3), cap)
    out = dict(tag=C.TAG, gate1=dict(ok=ok, valid=val), budget_before_stage2=bud, free_target_modes={f"{t}|{m}|{d}": A.free_mode(fp, t, m, d)
               for t in C.TASKS for m in C.MODELS for d in C.DIRS}, label_summary=A.label_summary(lab), labels=lab)
    r = subprocess.run(["git", "show", f"{C.LABELS112A}:{C.E112A}/labels.json"], cwd=C.REPO, capture_output=True)
    out["equal_to_112a_labels"] = r.returncode == 0 and json.loads(r.stdout)["labels"] == json.loads(json.dumps(lab))
    RN.write(exp / "labels.json", out)
    if exp == C.EXP:
        print(json.dumps({k: out[k] for k in ("gate1", "budget_before_stage2", "label_summary", "equal_to_112a_labels")}, indent=1))
    return out


def gate2(exp):
    calls = calls_of(exp)
    rows2 = C.stage_rows(2)
    missing = [r["id"] for r in rows2 if r["id"] not in calls]
    if missing:
        raise RuntimeError(f"Stage 2 incomplete: {len(missing)} unresolved")
    ct, st = A.con_targets(calls, rows2)
    val = {"|".join(k): (v.get("ok", 0), sum(v.values())) for k, v in st.items()}
    ok = all(n / of >= C.MIN_VALID for n, of in val.values())
    return ok, {k: f"{n}/{of}" for k, (n, of) in sorted(val.items())}, ct


def roster(exp=None, cap=None):
    exp = Path(exp or C.EXP)
    lab = json.loads((exp / "labels.json").read_text(encoding="utf-8"))["labels"]
    ok, val, ct = gate2(exp)
    if not ok:
        raise RuntimeError(f"Stage 2 validity gate failed: {json.dumps(val)}")
    ros = A.roster(ct, lab)
    n_sup = sum(r["supported"] for r in ros["pairs"].values())
    if n_sup == 0:
        raise RuntimeError("no eligible pair at all: report the limitation and seek approval before any redesign")
    bud = budget(exp, (3,), cap)
    summ = {f"{t}|{d}|{m}": dict(supported=sum(1 for r in ros["pairs"].values() if (r["task"], r["dir"], r["model"]) == (t, d, m) and r["supported"]),
                                 matched=sum(1 for r in ros["pairs"].values() if (r["task"], r["dir"], r["model"]) == (t, d, m) and r["matched"]))
            for t in C.TASKS for d in C.DIRS for m in C.MODELS}
    out = dict(tag=C.TAG, gate2=dict(ok=ok, valid=val), budget_before_stage3=bud, summary=summ, roster=ros)
    RN.write(exp / "roster.json", out)
    if exp == C.EXP:
        print(json.dumps({k: out[k] for k in ("gate2", "budget_before_stage3", "summary")}, indent=1))
    return out


def need_key():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("refusing: OPENROUTER_API_KEY is not set")


def clear_arg():
    return next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--clear-halt=")), None)


def stage_run(exp, stage, transport=None, quiet=None, cap=None, clear_halt=None):
    if stage not in (2, 3):
        raise RuntimeError("refusing: Stage 1 is complete by import and is never dispatched in 112B")
    man = load(exp)
    rows = C.stage_rows(stage)
    ids = {r["id"] for r in rows} & set(man["dispatch_ids"])
    ap = {k: v for k, v in man["id_digest"].items() if k in ids}
    bo = {k: v for k, v in man["body_sha256"].items() if k in ids}
    if stage == 2 and not (Path(exp) / "labels.json").exists():
        raise RuntimeError("refusing Stage 2: labels.json is not frozen")
    if stage == 3 and not (Path(exp) / "roster.json").exists():
        raise RuntimeError("refusing Stage 3: roster.json is not frozen")
    kw = quiet or dict(log=lambda s: print(s, flush=True))
    return RN.run(exp, rows, ap, bo, cap or man["cap_usd"], man["tag"], stage, set(man["dispatch_ids"]), transport=transport, clear_halt=clear_halt, **kw)


def run_paid(stage):
    need_key()
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    need = [C.EXP / f for f in FROZEN] + [C.REPO / f for f in CODE]
    if stage >= 2:
        need.append(C.EXP / "labels.json")
    if stage >= 3:
        need.append(C.EXP / "roster.json")
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    print("budget:", json.dumps(budget(C.EXP, tuple(range(stage, 4)))))
    ev, _ = stage_run(C.EXP, stage, clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "run", "checks_passed", "checks_total")}, indent=1, default=str))
    failed = [c for c in s["checks"] if not c["ok"]]
    if failed:
        print("FAILED CHECKS:", json.dumps(failed, indent=1))


# ---------------- dry run ----------------
def fit_oracle(exp):
    """Forecast = the fitting-split mode (first in sorted order) of each constrained context; uncued = 'first option'."""
    calls = calls_of(exp)
    ct, _ = A.con_targets(calls, C.stage_rows(2))
    out = {}
    for r in C.stage_rows(3):
        if r["ctx"] == "none":
            out[r["model"], r["prompt"]] = C.OPTIONS[r["task"]][0]
        else:
            fs = A.fit_stats(ct[r["task"], r["dir"], r["ctx"], r["model"]]["fit"])
            out[r["model"], r["prompt"]] = fs["modes"][0] if fs["modes"] else C.OPTIONS[r["task"]][0]
    return out


def dryrun():
    out = []
    man = load(C.EXP)
    quiet = dict(sleep=lambda s: None, log=lambda s: None)

    def fresh(tmp, name):
        d = tmp / name
        d.mkdir()
        shutil.copy(C.EXP / "manifest.json", d / "manifest.json")
        shutil.copytree(C.EXP / "archive", d / "archive")
        return d

    def copy_upto(src, dst, stages, files=()):
        (dst / "raw").mkdir()
        ids = {r["id"] for s in stages for r in C.stage_rows(s)}
        for name in ("calls.jsonl", "ledger.jsonl"):
            with open(dst / "raw" / name, "w", encoding="utf-8", newline="\n") as fo:
                for r in RN.jl(src / "raw" / name):
                    if r["id"] in ids:
                        fo.write(json.dumps(r, ensure_ascii=False) + "\n")
        for f in files:
            shutil.copy(src / f, dst / f)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        d = fresh(tmp, "main")
        f = Fake()
        try:
            stage_run(d, 1, f, quiet)
            out.append("FAILED: Stage 1 was dispatchable")
        except RuntimeError as e:
            out.append(f"Stage 1 refused ({f.calls} sent): {str(e)[:70]}")
        r1 = C.stage_rows(1)[0]
        f = Fake()
        try:
            RN.run(d, [r1], {r1["id"]: man["id_digest"][r1["id"]]}, {r1["id"]: man["body_sha256"][r1["id"]]}, man["cap_usd"], man["tag"], 2,
                   set(man["dispatch_ids"]), transport=f, **quiet)
            out.append("FAILED: a Stage 1 row ran through the runner")
        except (ValueError, RuntimeError) as e:
            out.append(f"Stage 1 row through the runner refused ({f.calls} sent): {str(e)[:60]}")
        pl = [r for r in O.stage_rows(2) if r["task"] == "places"][:3]
        rows2 = C.stage_rows(2)
        ap = {k: v for k, v in man["id_digest"].items() if k in {r["id"] for r in rows2}}
        bo = {k: v for k, v in man["body_sha256"].items() if k in ap}
        f = Fake()
        try:
            ap_pl = dict(ap, **{r["id"]: X.digest(r) for r in pl})       # even if places rows were in the allowlist, the guard refuses them
            bo_pl = dict(bo, **{r["id"]: X.body_sha(X.request_body(r)) for r in pl})
            RN.run(d, pl + rows2, ap_pl, bo_pl, man["cap_usd"], man["tag"], 2, set(man["dispatch_ids"]), transport=f, **quiet)
            out.append("FAILED: places rows dispatchable")
        except ValueError as e:
            out.append(f"places rows refused ({f.calls} sent): {str(e)[:60]}")
        assert not any(r["task"] == "places" for r in C.all_rows()) and not any(i.startswith("e112|s1|") for i in man["dispatch_ids"])
        out.append(f"manifest: {len(man['id_digest'])} dice rows, {len(man['dispatch_ids'])} dispatchable, none Stage 1, none places")
        try:
            stage_run(d, 2, Fake(), quiet)
            out.append("FAILED: Stage 2 ran without labels")
        except RuntimeError as e:
            out.append(f"Stage 2 without labels refused: {str(e)[:60]}")
        try:
            labels(d, cap="0.01")
            out.append("FAILED: budget check accepted Stages 2-3 above the cap")
        except RuntimeError as e:
            out.append(f"budget check (cap $0.01): refused, nothing frozen: {str(e)[:90]}")
        assert not (d / "labels.json").exists()
        L = labels(d)
        out.append(f"labels on the real imported Stage 1: gate {L['gate1']['ok']} {json.dumps(L['gate1']['valid'])}; projected new ${L['budget_before_stage2']['projected']} "
                   f"({L['budget_before_stage2']['basis']}); tied pairs {sum(v['tied'] for v in L['label_summary'].values())}")
        try:
            stage_run(d, 3, Fake(), quiet)
            out.append("FAILED: Stage 3 ran without roster")
        except RuntimeError as e:
            out.append(f"Stage 3 without roster refused: {str(e)[:60]}")
        try:
            stage_run(d, 2, Fake("interrupt", n=700), quiet)
        except KeyboardInterrupt:
            out.append(f"stage 2 interrupted after {len(RN.jl(d / 'raw' / 'calls.jsonl'))} calls")
        try:
            roster(d)
            out.append("FAILED: roster froze from a partial Stage 2")
        except RuntimeError as e:
            out.append(f"partial Stage 2 refused at roster: {str(e)[:60]}")
        ev, _ = stage_run(d, 2, Fake(), quiet)
        out.append(f"stage 2 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = stage_run(d, 2, f, quiet)
        out.append(f"stage 2 complete resume: {ev['stage']}, outgoing {f.calls}")
        R = roster(d)
        out.append(f"roster on fake Stage 2: gate {R['gate2']['ok']}; supported {sum(v['supported'] for v in R['summary'].values())}, matched "
                   f"{sum(v['matched'] for v in R['summary'].values())} of 90 pair cells")
        ev, _ = stage_run(d, 3, Fake(), quiet)
        out.append(f"stage 3: {ev['stage']} {ev['completed']}/{ev['of']}")
        f = Fake()
        ev, _ = stage_run(d, 3, f, quiet)
        out.append(f"stage 3 complete resume: {ev['stage']}, outgoing {f.calls}")
        s = A.main(d)
        out.append(f"analysis on fake data: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; dice F matched dH "
                   f"{A.iv(s['results']['dice|F']['matched']['dH']['pooled'])}, figure {(d / 'figures' / 'e112b_own_tune_dice_b.png').exists()}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data: {failed}")
        shutil.copy(d / "figures" / "e112b_own_tune_dice_b.png", C.EXP / "dryrun_figure_fake_data.png")
        e = fresh(tmp, "oracle")
        copy_upto(d, e, (2,), ("labels.json", "roster.json"))
        stage_run(e, 3, Fake("base", oracle=fit_oracle(e)), quiet)
        s = A.main(e, write_out=False)
        calls = calls_of(e)
        ct, _ = A.con_targets(calls, C.stage_rows(2))
        hh, uu, _ = A.forecasts(calls, C.stage_rows(3))
        cs = A.context_scores(ct, A.free_paths(calls, C.stage_rows(1))[0], hh, uu)
        ok = all(abs(c["H"] - c["M"]) < 1e-12 for c in cs.values() if c["fit_modes"] and "/" not in c["fit_modes"] and c["H"] is not None)
        out.append(f"synthetic fitting-mode forecasts: H = M in every unique-mode context: {'ok' if ok else 'FAILED'}; checks {s['checks_passed']}/{s['checks_total']}")
        e = fresh(tmp, "bad")
        shutil.copy(d / "labels.json", e / "labels.json")
        stage_run(e, 2, Bad(), quiet)
        try:
            roster(e)
            out.append("FAILED: gate accepted about 80% valid Kimi constrained dice")
        except RuntimeError as err:
            out.append(f"about 80% valid Kimi constrained dice: roster refused, nothing frozen: {str(err)[:120]}")

        def s2dir(name):
            e = fresh(tmp, name)
            shutil.copy(d / "labels.json", e / "labels.json")
            return e
        e = s2dir("prose")
        ev, _ = stage_run(e, 2, Fake("prose"), quiet)
        out.append(f"stage 2 quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            stage_run(e, 2, Fake(), quiet)
            out.append("FAILED: resume bypassed the halt")
        except RuntimeError as err:
            out.append(f"resume after the pause refused: {str(err)[:60]}")
        for mode in ("route", "reject", "reasoning", "replay", "noprov"):
            e = s2dir(mode)
            ev, _ = stage_run(e, 2, Fake(mode, n=5), quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        e = s2dir("fail")
        ev, _ = stage_run(e, 2, Fake("fail"), quiet)
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = s2dir("flaky")
        ev, _ = stage_run(e, 2, Fake("flaky"), quiet)
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = s2dir("nocost")
        ev, _ = stage_run(e, 2, Fake("nocost"), quiet)
        led = RN.jl(e / "raw" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, committed {ev['committed'][:8]}")
        e = s2dir("cap")
        ev, _ = stage_run(e, 2, Fake(), quiet, cap="0.05")
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:80]}")
        try:
            stage_run(e, 2, Fake(), quiet, cap="0.05")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:50]}")
        st = RN.Store(fresh(tmp, "clamp"), {}, {}, "50")
        out.append(f"a cap above $3 is clamped: Store cap {st.cap}")
        r0 = rows2[0]
        bad = [("wrong protocol", rows2, "SPAR_EXP112_OWN_TUNE_v1"), ("changed prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows2[1:], man["tag"]),
               ("changed temperature", [dict(r0, temp=1 - r0["temp"])] + rows2[1:], man["tag"]), ("missing job", rows2[1:], man["tag"]),
               ("duplicated ID", rows2 + [rows2[0]], man["tag"]), ("Stage 3 job", [C.stage_rows(3)[0]] + rows2[1:], man["tag"])]
        for name, rs, tg in bad:
            e = s2dir(re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, rs, ap, bo, man["cap_usd"], tg, 2, set(man["dispatch_ids"]), transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = s2dir("foreign")
        (e / "raw").mkdir()
        (e / "raw" / "calls.jsonl").write_text(json.dumps(dict(id="e112|s1|dice|D|t1|001", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            stage_run(e, 2, f, quiet)
            out.append("FAILED: accepted foreign records (a Stage 1 record among new calls)")
        except RuntimeError as err:
            out.append(f"refused a Stage 1 record among the new calls ({f.calls} sent): {str(err)[:60]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def gatereport():
    """Read-only (from 112A, for a failed Stage 2 gate): Stage 2 validity per model x direction, statuses, the most common invalid replies,
    and run statistics. Writes results/gate2_report.md, results/gate2_report.json and run_record.json. Sends nothing; roster.json is
    not written; no Stage 3 call is made; no forecast or score is computed."""
    from collections import Counter
    calls = calls_of(C.EXP)
    rows2 = C.stage_rows(2)
    ok, val, _ = gate2(C.EXP)
    inv = {}
    for d in C.DIRS:
        for m in C.MODELS:
            rs = [r for r in rows2 if (r["dir"], r["model"]) == (d, m)]
            sts = Counter(C.status(calls[r["id"]], r)[1] for r in rs)
            bad = [(r, calls[r["id"]]) for r in rs if C.status(calls[r["id"]], r)[1] != "ok"]
            inv[f"dice|{m}|{d}"] = dict(n=len(rs), invalid=len(bad), statuses=dict(sts),
                                        cannot_determine=sum(1 for _, b in bad if "determine" in (b.get("content") or "").lower()),
                                        contexts_with_invalid=len({r["ctx"] for r, _ in bad}),
                                        max_invalid_in_one_context=max(Counter(r["ctx"] for r, _ in bad).values()) if bad else 0,
                                        fit_split_valid=sum(1 for r in rs if r["split"] == "fit" and C.status(calls[r["id"]], r)[1] == "ok"),
                                        eval_split_valid=sum(1 for r in rs if r["split"] == "eval" and C.status(calls[r["id"]], r)[1] == "ok"),
                                        top=[(x, n) for x, n in Counter((b.get("content") or "")[:110] for _, b in bad).most_common(4)])
    new = {r["id"]: r for r in RN.jl(C.EXP / "raw" / "calls.jsonl")}
    led = RN.jl(C.EXP / "raw" / "ledger.jsonl")
    run = A.run_stats(new, led, {2: rows2, 3: C.stage_rows(3)})
    out = dict(tag=C.TAG, gate2=dict(ok=ok, valid=val, threshold=C.MIN_VALID), invalid=inv, run=run, archived_exp112=str(C.ARCHIVED_COST_112))
    (C.EXP / "results").mkdir(exist_ok=True)
    RN.write(C.EXP / "results" / "gate2_report.json", out)
    RN.write(C.EXP / "run_record.json", dict(tag=C.TAG, status="STOPPED_AT_STAGE2_GATE_AWAITING_CHRIS", run=run, gate2=out["gate2"],
                                             manifest_sha256=X.digest(load(C.EXP)), archived_exp112=str(C.ARCHIVED_COST_112)))
    L = ["# Exp112B gate report (Stage 2; no Stage 3 call was sent, roster.json was not written)", "",
         "Generated by `python -m spar_dynamic.own_tune_dice_b gatereport` (read-only).", "",
         "## Stage 2 validity gate (>= 90% valid constrained replies per model x dice x direction)", "",
         "| Direction | Model | Valid | Share | Passed | Fitting valid | Evaluation valid |", "|---|---|---|---|---|---|---|"]
    for d in C.DIRS:
        for m in C.MODELS:
            v = val[f"dice|{m}|{d}"]
            n, of = map(int, v.split("/"))
            x = inv[f"dice|{m}|{d}"]
            L.append(f"| {d} | {C.LABEL[m]} | {v} | {100 * n / of:.1f}% | {'yes' if n / of >= C.MIN_VALID else '**no**'} | {x['fit_split_valid']}/300 | {x['eval_split_valid']}/300 |")
    L += ["", "## Invalid replies", "", "| Cell | Invalid | Statuses | Says it cannot determine | Contexts with an invalid reply (of 30) | Most in one context | Most common invalid replies |",
          "|---|---|---|---|---|---|---|"]
    for k, v in inv.items():
        if v["invalid"]:
            tops = "<br>".join(f"{n} x `{x.replace(chr(10), ' ').replace('|', '/')}`" for x, n in v["top"])
            L.append(f"| {k.replace('|', ' / ')} | {v['invalid']}/{v['n']} | {json.dumps({a: b for a, b in v['statuses'].items() if a != 'ok'})} | {v['cannot_determine']} | "
                     f"{v['contexts_with_invalid']} | {v['max_invalid_in_one_context']} | {tops} |")
    L += ["", "## Run", "", f"- Stage 2: {run['stage2']['completed']}/{run['stage2']['planned']} completed; retries {run['retries']}; finish {json.dumps(run['finish'])}",
          f"- Stage 3: {run['stage3']['completed']}/{run['stage3']['planned']} (not sent)",
          f"- New 112B spend: billed ${run['cost_billed']}, provisional ${run['provisional']}, committed ${run['cost_committed']} of the ${C.CAP_USD} cap; by model {json.dumps(run['stage2']['cost'])}",
          f"- Archived Exp112 spend (not new): ${C.ARCHIVED_COST_112}", ""]
    (C.EXP / "results" / "gate2_report.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    dict(snapshot=snapshot, freeze=freeze, dryrun=dryrun, validate=validate, labels=labels, run2=lambda: run_paid(2),
         roster=roster, run3=lambda: run_paid(3), analyse=analyse, gatereport=gatereport, **{"import": import_stage1})[sys.argv[1]]()
