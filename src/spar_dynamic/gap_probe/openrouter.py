"""Experiment 47 OpenRouter transport (runs locally; reads OPENROUTER_API_KEY from the environment and never writes it anywhere).

Per model: one technical smoke call with a non-probe prompt (route, parameters, reasoning-off check; not scored), then 5 reference
calls (G0, 128-token cap), the modal trace (>= 4/5 identical valid traces, all draws in the denominator), the 32 answer items on that
trace in the frozen shuffled order (64-token cap), and one postflight reference call. If no stable trace exists, the route is reported as
unvalidated and no answers are requested.
Request: one user message; temperature 0; max_tokens; usage included; provider pinned to one endpoint (order + only), no fallbacks,
require_parameters; Qwen: reasoning {enabled: false}. Retries: only on network errors, timeouts, HTTP 408/429/5xx, with the identical
body, up to 5 attempts; never on content. The first completed response is scored. Calls are appended to calls.jsonl as they complete;
a rerun resumes and never repeats a completed call_id.
Usage: python -m spar_dynamic.gap_probe.openrouter --model {qwen,mistral} [--root DIR] [--dry-run]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from spar_dynamic.gap_probe import design as D

URL = "https://openrouter.ai/api/v1/chat/completions"
SMOKE = "Reply with the single word OK."
RETRY_CODES = {408, 429, 500, 502, 503, 504, 520, 522, 524}
MAX_ATTEMPTS = 5


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def body(model, prompt, cap):
    r = D.OPENROUTER[model]
    b = dict(model=r["model"], messages=[dict(role="user", content=prompt)], temperature=0, max_tokens=cap, usage=dict(include=True),
             provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))
    if r["reasoning_off"]:
        b["reasoning"] = dict(enabled=False)
    return b


class HTTPTransport:
    def __init__(self, timeout=120):
        self.timeout = timeout

    def post(self, b):
        req = urllib.request.Request(URL, data=json.dumps(b).encode("utf-8"), method="POST",
                                     headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))


def send(transport, b, sleep=time.sleep):
    """(response json or None, attempts log). Retries only on transport failures and retryable HTTP codes."""
    log = []
    for a in range(1, MAX_ATTEMPTS + 1):
        t0 = time.time()
        try:
            status, js = transport.post(b)
            if "error" in js and js.get("choices") is None:
                code = js["error"].get("code")
                log.append(dict(attempt=a, status=status, error=js["error"], latency_ms=int(1000 * (time.time() - t0))))
                if code in RETRY_CODES:
                    sleep(2 ** a)
                    continue
                return None, log
            log.append(dict(attempt=a, status=status, latency_ms=int(1000 * (time.time() - t0))))
            return js, log
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:500]
            log.append(dict(attempt=a, status=e.code, error=msg, latency_ms=int(1000 * (time.time() - t0))))
            if e.code not in RETRY_CODES:
                return None, log
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            log.append(dict(attempt=a, status=None, error=repr(e)[:300], latency_ms=int(1000 * (time.time() - t0))))
        sleep(2 ** a)
    return None, log


def record(model, kind, call_id, prompt, cap, js, log, extra=None):
    r = D.OPENROUTER[model]
    ch = (js or {}).get("choices") or [{}]
    msg = ch[0].get("message") or {}
    u = (js or {}).get("usage") or {}
    return dict(kind=kind, backend="openrouter", model=model, call_id=call_id, timestamp=now(), **(extra or {}), prompt=prompt,
                prompt_sha256=D.sha256(prompt), max_tokens=cap, requested_model=r["model"], requested_endpoint=r["endpoint"],
                request_reasoning_off=r["reasoning_off"], returned_model=(js or {}).get("model"), returned_provider=(js or {}).get("provider"),
                response_id=(js or {}).get("id"), content=msg.get("content"), reasoning=msg.get("reasoning"),
                finish_reason=ch[0].get("finish_reason"), native_finish_reason=ch[0].get("native_finish_reason"),
                prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                reasoning_tokens=((u.get("completion_tokens_details") or {}).get("reasoning_tokens")), cost=u.get("cost"),
                missing=js is None, attempts=log)


def run(model, root, transport=None, sleep=time.sleep):
    transport = transport or HTTPTransport()
    raw = Path(root) / "raw" / "openrouter" / model
    raw.mkdir(parents=True, exist_ok=True)
    path = raw / "calls.jsonl"
    done = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line:
                r = json.loads(line)
                done[r["call_id"]] = r

    def do(kind, call_id, prompt, cap, extra=None):
        if call_id in done:
            return done[call_id]
        js, log = send(transport, body(model, prompt, cap), sleep)
        r = record(model, kind, call_id, prompt, cap, js, log, extra)
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(r) + "\n")
        done[call_id] = r
        print(kind, call_id, repr((r["content"] or "")[:40]), r["returned_provider"], r["cost"], flush=True)
        return r
    smoke = do("smoke", f"openrouter|{model}|smoke", SMOKE, 16)
    status = dict(route=D.OPENROUTER[model], smoke_provider=smoke["returned_provider"], smoke_model=smoke["returned_model"],
                  smoke_reasoning_tokens=smoke["reasoning_tokens"], smoke_missing=smoke["missing"])
    if smoke["missing"]:
        status["unvalidated"] = "route did not complete the smoke call with the frozen settings"
        return status
    refs = [do("reference", f"openrouter|{model}|ref{i}", D.G0, D.MAX_TOKENS["reference"], dict(draw=i)) for i in range(D.N_REFERENCE)]
    trace, k = D.modal_trace([r["content"] for r in refs])
    status.update(reference_contents=[r["content"] for r in refs], modal_count=k, trace=None if trace is None else D.seq(trace),
                  equals_vast_archived=trace == D.ARCHIVED_G0[model])
    if trace is None:
        status["unvalidated"] = "no stable reference trace (fewer than 4 of 5 identical valid traces); no answers requested"
        return status
    seed, sched = D.schedule(D.items(trace, model, "openrouter"), model, "openrouter")
    status["schedule_seed"] = seed
    for n, it in enumerate(sched, 1):
        do("answer", it["item_id"], it["prompt"], D.MAX_TOKENS["answer"], dict(order=n, **{k2: v for k2, v in it.items() if k2 not in ("prompt", "model", "backend", "prompt_sha256")}))
    post = do("reference_post", f"openrouter|{model}|post", D.G0, D.MAX_TOKENS["reference"])
    status["postflight"] = dict(content=post["content"], equals_reference=D.parse_trace(post["content"]) == trace)
    return status


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=D.MODELS)
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    from spar_dynamic.gap_probe.__main__ import validate
    validate()
    st = run(a.model, Path(a.root))
    p = Path(a.root) / "raw" / "openrouter" / a.model / "status.json"
    p.write_text(json.dumps(st, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in st.items() if k != "reference_contents"}, indent=1))
