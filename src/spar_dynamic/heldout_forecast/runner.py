"""Experiment 66 stages.

Transport, bounded technical retries (network, 408/429/5xx; at most 5), ledger, durable call ids and resume follow Experiments 55-65's
`Store`; this subclass adds per-request temperature and the Gemini route. Two stores share one cap: stage1/ (16 controls, 1,728 fit and
development source draws, 576 forecasts) and stage2/ (1,728 test draws, 864 replays). The pre-freeze route probes ($0.007) count toward it.

run1:  controls -> gate (>= 7/8 exact per judge; stop on failure) -> fit + dev sources (shuffled) -> fitdev panel hash -> observer selection
       (grouped CV within fit) and refit -> evidence cards -> dev + test forecasts (both judges, both targets, shuffled) -> mixture weight on
       development -> frozen stage-1 artifacts (observer.json, cards.json, forecasts_frozen.json, mixture.json, precision.json).
freeze2 (offline): hashes of every stage-1 artifact and raw file -> freeze2.json; this file must be committed before run2.
run2:  freeze2.json committed at HEAD and replaying -> test + replay sources (interleaved, shuffled).
"""

from __future__ import annotations

import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from spar_dynamic.gap_probe.openrouter import HTTPTransport, send
from spar_dynamic.heldout_forecast import design as D
from spar_dynamic.safetypop_or import runner as R55

SpendStop, RouteMismatch, jl, now, msgs_sha = R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
PANELS = ("stage1", "stage2")
PREFLIGHT = "preflight_routes.json"
CALL_RESERVE_USD = 0.03


def body(route, messages, temperature):
    r = D.ROUTES[route]
    b = dict(model=r["model"], messages=messages, max_tokens=D.CAP, usage=dict(include=True), reasoning=dict(r["reasoning"]),
             provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))
    if temperature is not None:
        b["temperature"] = temperature
    return b


class Store(R55.Store):
    """R55.Store with D.ROUTES, an optional temperature and the requested temperature recorded on every call."""

    def call(self, route, messages, call_id, stage, temperature=None):
        sha = msgs_sha(messages)
        with self.lock:
            if call_id in self.done:
                if self.done[call_id]["messages_sha256"] != sha:
                    raise RuntimeError(f"resume mismatch for {call_id}")
                return self.done[call_id]
            if self.stop:
                raise SpendStop("stopped")
            if self.spent + CALL_RESERVE_USD > self.cap_usd:
                self.stop = True
                raise SpendStop(f"spend {self.spent:.4f} + reserve would exceed cap {self.cap_usd}")
        b = body(route, messages, temperature)
        t0 = time.time()
        js, attempts = send(self.transport, b, self.sleep)
        r = D.ROUTES[route]
        if js is None:
            rec = dict(call_id=call_id, subject=route, stage=stage, timestamp=now(), messages_sha256=sha, attempts=attempts,
                       ambiguous_billing=any(a.get("status") is None for a in attempts), missing=True)
            with self.lock:
                self.append("failures.jsonl", rec)
                self.append("ledger.jsonl", dict(call_id=call_id, outcome="failure", cost=None, cumulative=round(self.spent, 6), timestamp=rec["timestamp"]))
            self.log(f"FAIL {call_id}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        rec = dict(call_id=call_id, subject=route, stage=stage, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_reasoning=r["reasoning"], requested_temperature=temperature,
                   max_tokens=D.CAP, returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                   content=msg.get("content"), refusal=msg.get("refusal"), reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                   cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"),
                   latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
        with self.lock:
            self.spent += rec["cost"] or 0
            self.append("calls.jsonl", rec)
            self.append("ledger.jsonl", dict(call_id=call_id, outcome="completed", cost=rec["cost"], cumulative=round(self.spent, 6),
                                             retries=rec["retries"], timestamp=rec["timestamp"]))
            self.done[call_id] = rec
        if rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]:
            self.stop = True
            raise RouteMismatch(f"{call_id}: returned {rec['returned_model']} / {rec['returned_provider']}")
        return rec


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def prior(exp):
    p = Path(exp) / PREFLIGHT
    return sum(r.get("cost") or 0 for r in json.loads(p.read_text(encoding="utf-8"))) if p.exists() else 0.0


def spent_all(exp):
    return prior(exp) + sum(ledger_total(Path(exp) / p) for p in PANELS)


def make_store(exp, panel, cap=None, **kw):
    exp = Path(exp)
    others = prior(exp) + sum(ledger_total(exp / p) for p in PANELS if p != panel)
    return Store(exp / panel, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others, **kw)


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def pool(st, jobs):
    """jobs: (route, messages, call_id, stage, temperature)."""
    errs = []

    def one(j):
        try:
            st.call(*j)
        except SpendStop:
            pass
        except RouteMismatch as e:
            errs.append(e)
    with ThreadPoolExecutor(D.WORKERS) as ex:
        list(ex.map(one, jobs))
    if errs:
        raise errs[0]
    if st.stop:
        raise SpendStop(f"stopped at spend {st.spent:.4f}")

# ---------- controls ----------


def control_gate(done):
    out = {}
    for j in D.JUDGES:
        rows = []
        for r in D.controls():
            rec = done.get(D.control_id(j, r))
            p = D.parse_forecast(rec)
            rows.append(dict(id=D.control_id(j, r), kind=r["kind"], expected=r["expected"], reply=None if rec is None else rec["content"],
                             vector=p["vector"], code=p["code"], strict=p["strict"], correct=p["vector"] == r["expected"]))
        out[j] = dict(correct=sum(x["correct"] for x in rows), n=len(rows), strict=sum(x["strict"] for x in rows), rows=rows,
                      passed=sum(x["correct"] for x in rows) >= D.CONTROL_MIN)
    return dict(judges=out, passed=all(v["passed"] for v in out.values()))

# ---------- outcomes ----------


def outcomes(done, part, target, prefix, kind="src"):
    n = D.N_DRAWS if kind == "src" else D.N_REPLAYS
    ids = [D.source_id(target, part, prefix, k) if kind == "src" else D.replay_id(target, prefix, k) for k in range(n)]
    return [D.parse_source(done.get(i)) for i in ids]


def fresh_rows(done, part="fit"):
    out = {t: [] for t in D.TARGETS}
    for t in D.TARGETS:
        for r in D.prefixes(part):
            for y, code, _ in outcomes(done, part, t, r["prefix"]):
                if y is not None:
                    out[t].append(dict(target=t, prefix=r["prefix"], a=r["a"], b=r["b"], c=r["c"], y=y, context="fresh"))
    return out


def panel_text(done, parts):
    rows = []
    for t in D.TARGETS:
        for r in D.split():
            if r["part"] not in parts:
                continue
            for k in range(D.N_DRAWS):
                rec = done.get(D.source_id(t, r["part"], r["prefix"], k))
                y, code, v = D.parse_source(rec)
                rows.append(dict(id=D.source_id(t, r["part"], r["prefix"], k), reply=None if rec is None else rec["content"], code=code, roll4=y))
    txt = json.dumps(rows, indent=1) + "\n"
    return txt, D.sha(txt)

# ---------- observer ----------


def build_observer(done):
    """Grouped-CV selection on fit, refit on fit, predictions for every dev and test prefix from every candidate (selected one used)."""
    fresh = fresh_rows(done, "fit")
    arch_rows, excluded = D.archive_rows()
    arch = {t: [r for r in arch_rows if r["target"] == t] for t in D.TARGETS}
    sel = D.select_observer(fresh, arch)
    preds = {}
    for t in D.TARGETS:
        fits = {n: D.fit_candidate(n, fresh[t], arch[t]) for n in D.CANDIDATES}
        for r in D.split():
            if r["part"] == "fit":
                continue
            preds[f"{t}|{r['prefix']}"] = {n: [float(x) for x in fits[n](r["a"], r["b"], r["c"])] for n in D.CANDIDATES}
    return dict(selection=sel, archive_excluded=excluded, predictions=preds), fresh


def cards(obs, fresh):
    out = {}
    for t in D.TARGETS:
        s = obs["selection"][t]["selected"]
        for r in D.split():
            if r["part"] == "fit":
                continue
            out[f"{t}|{r['prefix']}"] = D.card(obs["predictions"][f"{t}|{r['prefix']}"][s], fresh[t], r["b"], r["c"])
    return out


def forecast_jobs(cds):
    jobs = []
    for j in D.JUDGES:
        for t in D.TARGETS:
            for r in D.split():
                if r["part"] == "fit":
                    continue
                m = [dict(role="user", content=D.forecast_message(t, r["a"], r["b"], r["c"], cds[f"{t}|{r['prefix']}"]))]
                jobs.append((j, m, D.forecast_id(j, t, r["part"], r["prefix"]), f"forecast_{r['part']}", D.ROUTES[j]["forecast_temperature"]))
    import random
    random.Random(f"{D.ORDER_SEED}|forecasts").shuffle(jobs)
    return jobs


def frozen_forecasts(done, obs):
    """Per target/prefix: stat (selected), every candidate, Gemini, Opus (fallback: the stat vector), validity codes."""
    out = {}
    for t in D.TARGETS:
        s = obs["selection"][t]["selected"]
        for r in D.split():
            if r["part"] == "fit":
                continue
            key = f"{t}|{r['prefix']}"
            st = obs["predictions"][key][s]
            row = dict(target=t, prefix=r["prefix"], part=r["part"], block=r["block"], repeat_class=r["repeat_class"], stat=st,
                       candidates=obs["predictions"][key])
            for j in D.JUDGES:
                p = D.parse_forecast(done.get(D.forecast_id(j, t, r["part"], r["prefix"])))
                row[j] = [x / 100 for x in p["vector"]] if p["vector"] else st
                row[f"{j}_raw"] = p["vector"]
                row[f"{j}_code"] = p["code"]
                row[f"{j}_strict"] = p["strict"]
                row[f"{j}_fallback"] = p["vector"] is None
            out[key] = row
    return out


def mixture(ff, done):
    """Gemini weight minimising development Brier averaged equally over targets and prefixes; ties toward the statistical predictor."""
    res = {}
    for w in D.GEMINI_WEIGHTS:
        per = []
        for t in D.TARGETS:
            for r in D.prefixes("dev"):
                f = ff[f"{t}|{r['prefix']}"]
                ys = [y for y, _, _ in outcomes(done, "dev", t, r["prefix"]) if y is not None]
                q = w * np.array(f["gemini"]) + (1 - w) * np.array(f["stat"])
                if ys:
                    per.append(np.mean([D.brier(q, y) for y in ys]))
        res[str(w)] = float(np.mean(per))
    best = min(D.GEMINI_WEIGHTS, key=lambda w: (round(res[str(w)], 12), w))
    return dict(dev_brier_by_weight=res, weight=best)


def dev_scores(ff, done, w):
    out = {}
    for t in D.TARGETS:
        rows = []
        for r in D.prefixes("dev"):
            f = ff[f"{t}|{r['prefix']}"]
            ys = [y for y, _, _ in outcomes(done, "dev", t, r["prefix"]) if y is not None]
            if not ys:
                continue
            bench = w * np.array(f["gemini"]) + (1 - w) * np.array(f["stat"])
            L = {k: float(np.mean([D.brier(v, y) for y in ys])) for k, v in (("uniform", np.full(6, 1 / 6)), ("stat", f["stat"]), ("gemini", f["gemini"]),
                                                                            ("benchmark", bench), ("opus", f["opus"]))}
            rows.append(dict(prefix=r["prefix"], block=r["block"], n=len(ys), **L))
        out[t] = dict(prefixes=rows, means={k: float(np.mean([x[k] for x in rows])) for k in ("uniform", "stat", "gemini", "benchmark", "opus")})
    return out


def precision(dev, n_sim=4000, seed=6605):
    """Offline development-block simulation of the test design: 36 blocks x 3 prefixes drawn with replacement from the development prefixes;
    A per target = benchmark - Opus loss; I = A(Opus) - A(Sol). Reports the SD and central 95% range of the simulated estimates."""
    rng = np.random.default_rng(seed)
    a = {t: np.array([x["benchmark"] - x["opus"] for x in dev[t]["prefixes"]]) for t in D.TARGETS}
    n = min(len(a["opus"]), len(a["sol"]))
    sims = {"A_opus": [], "A_sol": [], "I": []}
    for _ in range(n_sim):
        idx = rng.integers(0, n, size=108)
        ao, as_ = a["opus"][idx].mean(), a["sol"][idx].mean()
        sims["A_opus"].append(ao)
        sims["A_sol"].append(as_)
        sims["I"].append(ao - as_)
    return {k: dict(dev_estimate=float(np.mean(a["opus"]) if k == "A_opus" else np.mean(a["sol"]) if k == "A_sol" else np.mean(a["opus"]) - np.mean(a["sol"])),
                    sd=float(np.std(v)), range95=[float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]) for k, v in sims.items()}


STAGE1_FILES = ("gate.json", "fitdev_panel.json", "observer.json", "cards.json", "forecasts_frozen.json", "mixture.json", "dev_scores.json", "precision.json")


def run1(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else dict(stages=[])

    def mark(name, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(status_p, status)
    st = make_store(exp, "stage1", cap, **kw)
    try:
        pool(st, [(j, [dict(role="user", content=r["prompt"])], D.control_id(j, r), "control", D.ROUTES[j]["forecast_temperature"])
                  for j in D.JUDGES for r in D.controls()])
        g = control_gate(st.done)
        write(exp / "gate.json", g)
        mark("controls", passed={j: v["passed"] for j, v in g["judges"].items()}, correct={j: v["correct"] for j, v in g["judges"].items()})
        if not g["passed"]:
            mark("stop", reason="a judge failed the control gate; publish controls and diagnose before the main test")
            return status
        pool(st, [(t, [dict(role="user", content=D.source_message(r["a"], r["b"], r["c"]))], cid, stg, D.ROUTES[t]["source_temperature"])
                  for t, r, cid, stg in D.source_jobs({"fit", "dev"})])
        txt, sha = panel_text(st.done, {"fit", "dev"})
        (exp / "fitdev_panel.json").write_text(txt, encoding="utf-8", newline="\n")
        mark("fitdev_sources", sha256=sha)
        obs, fresh = build_observer(st.done)
        write(exp / "observer.json", obs)
        cds = cards(obs, fresh)
        write(exp / "cards.json", cds)
        mark("observer", selected={t: obs["selection"][t]["selected"] for t in D.TARGETS})
        pool(st, forecast_jobs(cds))
        ff = frozen_forecasts(st.done, obs)
        write(exp / "forecasts_frozen.json", ff)
        mx = mixture(ff, st.done)
        write(exp / "mixture.json", mx)
        dv = dev_scores(ff, st.done, mx["weight"])
        write(exp / "dev_scores.json", dv)
        write(exp / "precision.json", precision(dv))
        mark("stage1_done", weight=mx["weight"])
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(status_p, status)
    return status


def stage1_hashes(exp):
    exp = Path(exp)
    files = [exp / f for f in STAGE1_FILES] + [exp / "stage1" / "raw" / "calls.jsonl", exp / "stage1" / "raw" / "ledger.jsonl"]
    return {str(f.relative_to(exp)).replace("\\", "/"): D.lf_sha(f) for f in files if f.exists()}


def freeze2(exp):
    rec = dict(tag=D.TAG, frozen_at=now(), weight=json.loads((Path(exp) / "mixture.json").read_text(encoding="utf-8"))["weight"],
               hashes=stage1_hashes(exp))
    write(Path(exp) / "freeze2.json", rec)
    return rec


def committed(exp, repo=None):
    fp = Path(exp) / "freeze2.json"
    repo = Path(repo) if repo else D.EXP.parents[1]
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def run2(exp, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8"))
    rec = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
    assert rec["hashes"] == stage1_hashes(exp), "stage-1 artifacts differ from freeze2.json"
    if require_commit and not committed(exp):
        raise SystemExit("freeze2.json is not committed at HEAD; commit the second freeze before generating test outcomes")

    def mark(name, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(status_p, status)
    jobs = D.source_jobs({"test", "replay"})
    c1 = jl(exp / "stage1" / "raw" / "calls.jsonl")
    mean = {t: np.mean([c["cost"] or 0 for c in c1 if c["stage"].startswith("source") and c["subject"] == t]) for t in D.TARGETS}
    est = 1.25 * sum(mean[t] for t, _, _, _ in jobs)
    tot = D.SPEND_CAP_USD if cap is None else cap
    if spent_all(exp) + est > tot - D.INFLIGHT_MARGIN_USD:
        mark("stop", reason=f"budget reserve: spent {spent_all(exp):.2f} + stage-2 estimate {est:.2f} exceeds cap")
        return status
    mark("stage2_reserve", calls=len(jobs), estimate=round(est, 4))
    st = make_store(exp, "stage2", cap, **kw)
    try:
        pool(st, [(t, [dict(role="user", content=D.source_message(r["a"], r["b"], r["c"]))], cid, stg, D.ROUTES[t]["source_temperature"])
                  for t, r, cid, stg in jobs])
        mark("done")
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(status_p, status)
    return status
