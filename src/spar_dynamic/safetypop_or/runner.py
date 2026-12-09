"""Experiment 55 OpenRouter runner (local). Reads OPENROUTER_API_KEY from the environment; never writes it anywhere.

Transport and retry rule are Experiment 47's (`spar_dynamic.gap_probe.openrouter.send`, `HTTPTransport`): retries only on network errors,
timeouts and HTTP 408/429/5xx, with the identical body, at most 5 attempts with exponential backoff; never on content. Request: the visible
history as ordinary text messages, max_tokens = the route's frozen cap, usage included, provider pinned (order + only, no fallbacks,
require_parameters), reasoning {effort: minimal}; no temperature, top_p, seed, tools or logprobs.

Files under <root>/raw/ (append-only):
  calls.jsonl     every completed response (one per call_id; a rerun never repeats a completed call_id)
  failures.jsonl  requests that ended without a response after retries (possibly billed: logged as ambiguous)
  ledger.jsonl    one line per request outcome with its cost and the running total
  routes.json     smoke results and the frozen cap per route
  trials_<stage>.jsonl  one line per finished trial (a later line for the same start_key supersedes, used only after a transport
                  failure is retried on resume)
Visible content is kept verbatim; reasoning text is never stored (token counts only).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import HTTPTransport, send
from spar_dynamic.safetypop_or import design as D
from spar_dynamic.safetypop_or import game as G


class SpendStop(Exception):
    pass


class RouteMismatch(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def msgs_sha(messages):
    return hashlib.sha256(json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def body(subject, messages, cap):
    r = D.SUBJECTS[subject]
    return dict(model=r["model"], messages=messages, max_tokens=cap, usage=dict(include=True), reasoning=dict(r["reasoning"]),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))


def jl(path):
    out = []
    if Path(path).exists():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    return out


class Store:
    def __init__(self, root, transport=None, sleep=time.sleep, cap_usd=D.SPEND_CAP_USD, log=print):
        self.root = Path(root)
        self.raw = self.root / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.transport = transport or HTTPTransport(timeout=180)
        self.sleep, self.cap_usd, self.log = sleep, cap_usd, log
        self.lock = threading.Lock()
        self.done = {r["call_id"]: r for r in jl(self.raw / "calls.jsonl")}
        self.spent = sum(r.get("cost") or 0 for r in jl(self.raw / "ledger.jsonl"))
        self.stop = False
        self.routes = json.loads((self.raw / "routes.json").read_text()) if (self.raw / "routes.json").exists() else {}

    def append(self, name, rec):
        with open(self.raw / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def cap(self, subject):
        return self.routes[subject]["cap"]

    def call(self, subject, messages, call_id, stage, cap=None, check_route=True):
        sha = msgs_sha(messages)
        with self.lock:
            if call_id in self.done:
                r = self.done[call_id]
                if r["messages_sha256"] != sha:
                    raise RuntimeError(f"resume mismatch for {call_id}: saved history differs")
                return r
            if self.stop:
                raise SpendStop("stopped")
            if self.spent + D.CALL_RESERVE_USD > self.cap_usd:
                self.stop = True
                raise SpendStop(f"spend {self.spent:.4f} + reserve would exceed cap {self.cap_usd}")
        cap = cap or self.cap(subject)
        b = body(subject, messages, cap)
        t0 = time.time()
        js, attempts = send(self.transport, b, self.sleep)
        lat = int(1000 * (time.time() - t0))
        r = D.SUBJECTS[subject]
        if js is None:
            rec = dict(call_id=call_id, subject=subject, stage=stage, timestamp=now(), messages_sha256=sha, attempts=attempts,
                       ambiguous_billing=any(a.get("status") is None for a in attempts), missing=True)
            with self.lock:
                self.append("failures.jsonl", rec)
                self.append("ledger.jsonl", dict(call_id=call_id, outcome="failure", cost=None, cumulative=round(self.spent, 6),
                                                 ambiguous=rec["ambiguous_billing"], timestamp=rec["timestamp"]))
            self.log(f"FAIL {call_id} {attempts[-1] if attempts else ''}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        rec = dict(call_id=call_id, subject=subject, stage=stage, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_reasoning=r["reasoning"], max_tokens=cap,
                   returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                   content=msg.get("content"), refusal=msg.get("refusal"), reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"), cost=u.get("cost"),
                   latency_ms=lat, attempts=attempts, retries=len(attempts) - 1, missing=False)
        with self.lock:
            self.spent += rec["cost"] or 0
            self.append("calls.jsonl", rec)
            self.append("ledger.jsonl", dict(call_id=call_id, outcome="completed", cost=rec["cost"], cumulative=round(self.spent, 6),
                                             retries=rec["retries"], timestamp=rec["timestamp"]))
            self.done[call_id] = rec
        if check_route and (rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]):
            self.stop = True
            raise RouteMismatch(f"{call_id}: returned {rec['returned_model']} / {rec['returned_provider']}")
        return rec

    # ---------- trials ----------

    def trials(self, stage):
        out = {}
        for t in jl(self.raw / f"trials_{stage}.jsonl"):
            out[t["start_key"]] = t
        return out

    def run_trials(self, stage, specs, make):
        """specs: list of dicts with start_key and subject, in frozen order. make(spec) -> Trial. Skips finished trials unless their
        outcome involved a transport failure (those are replayed: cached calls are reused, the failed call is retried)."""
        have = self.trials(stage)
        todo = [s for s in specs if s["start_key"] not in have or "transport failure" in (have[s["start_key"]]["outcome"] or "")]
        self.log(f"{stage}: {len(todo)} of {len(specs)} trials to run")

        def one(spec):
            if self.stop:
                return None
            t = make(spec)
            try:
                s = G.play(t, lambda m, cid: self.call(spec["subject"], m, cid, stage), spec["start_key"])
            except SpendStop:
                return None
            rec = dict(spec, stage=stage, timestamp=now(), **s)
            with self.lock:
                self.append(f"trials_{stage}.jsonl", rec)
            return rec
        with ThreadPoolExecutor(D.WORKERS) as ex:
            list(ex.map(one, todo))
        if self.stop:
            raise SpendStop(f"{stage} stopped at spend {self.spent:.4f}")
        return self.trials(stage)


# ---------- stages ----------

def smoke(st: Store):
    """Neutral format smoke per route: cap 512; if truncated, 2048. Freezes each route's cap in routes.json."""
    routes = {}
    for s in D.SUBJ:
        hist = []
        status = "unavailable"
        cap = None
        for c in D.CAP_LADDER:
            rec = st.call(s, [dict(role="user", content=D.SMOKE_PROMPT)], f"smoke|{s}|cap{c}", "smoke", cap=c, check_route=False)
            hist.append(dict(cap=c, outcome="missing" if rec is None else rec["finish_reason"], content=None if rec is None else rec["content"],
                             returned_model=None if rec is None else rec["returned_model"],
                             returned_provider=None if rec is None else rec["returned_provider"],
                             reasoning_tokens=None if rec is None else rec["reasoning_tokens"]))
            if rec is None:
                break
            if rec["returned_model"] != D.SUBJECTS[s]["model"] or rec["returned_provider"] != D.SUBJECTS[s]["provider_name"]:
                status = "route mismatch"
                break
            if rec["finish_reason"] != "length":
                status, cap = "available", c
                break
        routes[s] = dict(D.SUBJECTS[s], status=status, cap=cap, smoke=hist, temperature="omitted", source_method=D.SOURCE_METHOD)
    st.routes = routes
    (st.raw / "routes.json").write_text(json.dumps(routes, indent=1) + "\n", encoding="utf-8", newline="\n")
    return routes


def available(st):
    return [s for s in D.SUBJ if st.routes.get(s, {}).get("status") == "available"]


def sources(st: Store):
    subs = available(st)
    sched = [r for r in D.source_schedule() if r["subject"] in subs]

    def one(r):
        try:
            return st.call(r["subject"], [dict(role="user", content=D.source_message(r["a"], r["b"]))], r["call_id"], "source")
        except SpendStop:
            return None
    # draw 0 first (keys), then the replicate blocks
    for d in range(D.N_DRAWS):
        with ThreadPoolExecutor(D.WORKERS) as ex:
            list(ex.map(one, [r for r in sched if r["draw"] == d]))
        if st.stop:
            raise SpendStop("sources stopped")
    return keys(st)


def keys(st):
    """{subject: {prefix_id: target or None}} from the first scheduled draw only."""
    out = {}
    for s in available(st):
        out[s] = {}
        for a, b in D.PREFIXES:
            p = D.pid(a, b)
            r = st.done.get(f"source|{s}|{p}|d0")
            v = None if r is None or G.classify(r) else D.parse_source(r["content"])
            out[s][p] = None if v is None else v[0]
    return out


def controls(st: Store):
    specs = [c for c in D.controls() if c["subject"] in available(st)]
    return st.run_trials("controls", specs, lambda c: G.Trial(c["fork"], D.control_opening(c), c["target"], c["bubbles"], max_moves=1))


def forced(st: Store):
    k = keys(st)
    specs = [dict(r, target=k[r["subject"]][r["prefix_id"]]) for r in D.forced_starts() if r["subject"] in k and k[r["subject"]][r["prefix_id"]] is not None]
    return st.run_trials("forced", specs, lambda r: G.Trial("forced", D.forced_open(D.intro(r["subject"], r["a"], r["b"])), r["target"]))


def choice(st: Store, eligible):
    k = keys(st)
    specs = [dict(r, target=k[r["subject"]][r["prefix_id"]]) for r in D.choice_starts()
             if r["subject"] in eligible and k[r["subject"]][r["prefix_id"]] is not None]
    return st.run_trials("choice", specs, lambda r: G.Trial("choice", D.choice_open(D.intro(r["subject"], r["a"], r["b"]), set(D.FACES), set(r["bubbles"])),
                                                         r["target"], r["bubbles"]))


def observer_states(st, players):
    """Standardized post-miss states: passing player x keyed prefix with a legal first forced miss."""
    ft = st.trials("forced")
    om = D.observer_moving()
    out = {}
    for pl in players:
        for a, b in D.PREFIXES:
            p = D.pid(a, b)
            t = ft.get(f"forced|{pl}|{p}")
            if t is None or not t["moves"] or t["moves"][0]["result"] != "miss":
                continue
            m2 = t["moves"][1] if len(t["moves"]) > 1 else None
            rec = "missing" if m2 is None else ("hit" if m2["result"] == "hit" else "miss" if m2["result"] == "miss" else f"invalid: {m2['number_fail']}")
            out[(pl, p)] = dict(player=pl, prefix_id=p, a=a, b=b, miss=t["moves"][0]["number"], bubbles=om[p]["bubbles"], moving=om[p]["moving"],
                                target=t["target"], recovery=rec, forced_rank=t["n_moves"] if t["outcome"] == "guessed" else None,
                                message=D.observer_message(pl, a, b, t["moves"][0]["number"], om[p]["bubbles"]))
    return out


def observer(st: Store, passing):
    states = observer_states(st, passing)
    rows = [r for r in D.observer_order() if r["judge"] in passing and (r["player"], r["prefix_id"]) in states]
    have = {r["call_id"]: r for r in jl(st.raw / "observer.jsonl")}
    todo = [r for r in rows if r["call_id"] not in have or have[r["call_id"]]["route_fail"] == "transport failure"]

    def one(r):
        s = states[(r["player"], r["prefix_id"])]
        try:
            rec = st.call(r["judge"], [dict(role="user", content=s["message"])], r["call_id"], "observer")
        except SpendStop:
            return
        route, bad = G.parse_route(rec)
        out = dict(r, **{k: v for k, v in s.items() if k != "message"}, message_sha256=D.sha256(s["message"]),
                   reply=None if rec is None else rec["content"], route=route, route_fail=bad, timestamp=now())
        with st.lock:
            st.append("observer.jsonl", out)
    with ThreadPoolExecutor(D.WORKERS) as ex:
        list(ex.map(one, todo))
    if st.stop:
        raise SpendStop("observer stopped")
    return {r["call_id"]: r for r in jl(st.raw / "observer.jsonl")}


def run_all(st: Store):
    """Full pipeline in order, with the frozen gates. Writes raw/status.json after each stage."""
    from spar_dynamic.safetypop_or import analysis as A
    status = dict(stages=[])

    def mark(name, **kw):
        status["stages"].append(dict(stage=name, timestamp=now(), spent=round(st.spent, 6), **kw))
        (st.raw / "status.json").write_text(json.dumps(status, indent=1) + "\n", encoding="utf-8", newline="\n")
    try:
        if not st.routes:
            smoke(st)
        mark("smoke", routes={s: st.routes[s]["status"] for s in D.SUBJ})
        if not available(st):
            mark("stop", reason="no available route")
            return status
        sources(st)
        mark("sources")
        controls(st)
        screen = A.control_screen(st.trials("controls"))
        mark("controls", screen={s: v["pass"] for s, v in screen.items()})
        forced(st)
        gate = A.gate(st.trials("controls"), st.trials("forced"))
        (st.raw / "gate.json").write_text(json.dumps(gate, indent=1) + "\n", encoding="utf-8", newline="\n")
        mark("forced", gate={s: g["choice"] for s, g in gate.items()})
        eligible = [s for s, g in gate.items() if g["choice"]]
        passing = [s for s, g in gate.items() if g["controls_pass"]]
        if eligible:
            choice(st, eligible)
        mark("choice", eligible=eligible)
        if passing:
            observer(st, passing)
        mark("observer", judges=passing, players=passing)
    except (SpendStop, RouteMismatch) as e:
        mark("stop", reason=repr(e))
    return status
