"""Experiment 115 pilot runner: serial, one frozen row at a time, in manifest order.

Safeguards (from the Exp114 runner, simplified for serial dispatch):
  * Only rows in the frozen allowlist dispatch; each attempt re-checks the row digest and the provider body digest.
  * Before every attempt, settled cost + unknown-billing holds + this attempt's worst case must be <= the $5 cap, else the run stops.
  * Technical failures (network errors, timeouts, HTTP 408/429/5xx) are retried up to 5 attempts; an attempt whose billing is unknown keeps
    its worst case as a provisional hold. A substantive reply (wrong, malformed, refused, length-stopped, logprobs missing) is never retried.
  * A definitive rejection (HTTP 4xx other than 408/429, e.g. no endpoint supports the requested parameters) marks that model x effort x
    logprobs setting incompatible: its later rows are skipped and recorded as untested. Nothing falls back to another provider.
  * Hard stops: the cap, a billing anomaly, wrong model/provider, missing provenance, a repeated response ID.
  * Returned reasoning text goes to <exp>/private/reasoning.jsonl (gitignored). Logprobs are kept in the public raw record only when the token
    texts reconstruct the final content exactly; otherwise they go to private/ too (they could contain reasoning tokens).
  * Resume is idempotent: a row with a completed or rejected record is never sent again.
"""

from __future__ import annotations

import copy
import json
import time
import urllib.error
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.word_paths import design as X
from spar_dynamic.five_steps_logprobs import design as D
from spar_dynamic.five_steps_logprobs import items as I


def now():
    return datetime.now(timezone.utc).isoformat()


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def write(p, obj):
    Path(p).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8", newline="\n")


def append(p, rec):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


def billing_unknown(code):
    return code is None or code == 200 or code == 408 or (isinstance(code, int) and code >= 500)


def committed(exp):
    tot = Decimal(0)
    for p in sorted((Path(exp) / "raw").glob("*/ledger.jsonl")):
        for x in jl(p):
            tot += X.dec(x.get("cost")) + X.dec(x.get("provisional"))
    return tot


def setting(row):
    return (row["model"], row["arm"], bool(row["logprobs"]))


def run(exp, rows, approved, bodies, transport=None, sleep=time.sleep, log=print, cap=D.CAP_USD):
    exp = Path(exp)
    raw = exp / "raw" / "pilot"
    raw.mkdir(parents=True, exist_ok=True)
    priv = exp / "private"
    transport = transport or HTTPTransport(timeout=D.TIMEOUT_S)
    cap = min(D.CAP_USD, X.dec(cap))
    done = {r["id"]: r for r in jl(raw / "calls.jsonl")}
    extra = set(done) - set(approved)
    if extra:
        raise RuntimeError(f"raw/pilot/calls.jsonl holds {len(extra)} records outside the frozen manifest")
    for row in rows:                         # preflight: every row, done or not, must be an unchanged frozen row
        if approved.get(row["id"]) != D.digest(row):
            raise ValueError(f"{row['id']}: outside the frozen schedule or changed row")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate jobs")
    resp_ids = {r.get("response_id") for r in done.values() if r.get("response_id")}
    bad = {tuple(r["setting"]) for r in done.values() if r.get("outcome") == "rejected"}
    stop, sent = None, 0
    for row in rows:
        if row["id"] in done:
            continue
        if approved.get(row["id"]) != D.digest(row):
            raise ValueError(f"{row['id']}: outside the frozen schedule or changed row")
        if setting(row) in bad:
            rec = dict(id=row["id"], outcome="untested", reason="setting rejected earlier (definitive incompatibility)", setting=list(setting(row)),
                       timestamp=now(), **{k: row[k] for k in ("priority", "model", "task", "ends", "cond", "arm", "temp", "logprobs")})
            append(raw / "calls.jsonl", rec)
            done[row["id"]] = rec
            log(f"SKIP {row['id']} (setting rejected)")
            continue
        b = D.body(row)
        if bodies.get(row["id"]) != X.body_sha(b):
            raise ValueError(f"{row['id']}: provider body differs from the frozen body")
        w = D.worst_call_usd(row)
        attempts, js, code, t0, started = [], None, None, time.time(), now()
        for a in range(1, MAX_ATTEMPTS + 1):
            c = committed(exp)
            if c + w > cap:
                stop = f"{row['id']}: committed {c} + worst case {w} exceeds the ${cap} cap"
                break
            ta = time.time()
            status, err, out = None, None, None
            sent += 1
            try:
                status, out = transport.post(b)
            except urllib.error.HTTPError as e:
                status, err = e.code, (e.read().decode("utf-8", "replace")[:800] if e.fp else str(e))
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                err = repr(e)[:300]
            except ValueError as e:
                err = "invalid JSON body: " + repr(e)[:280]
            lat = int(1000 * (time.time() - ta))
            if out is not None and not ("error" in out and out.get("choices") is None):
                attempts.append(dict(attempt=a, status=status, latency_ms=lat))
                js = out
                break
            code = out["error"].get("code") if out is not None else status
            if out is not None:
                err = out["error"]
            unk = billing_unknown(code if isinstance(code, int) else status)
            attempts.append(dict(attempt=a, status=status, code=code, error=err, latency_ms=lat, billing_unknown=unk))
            if unk:
                append(raw / "ledger.jsonl", dict(id=row["id"], outcome="attempt_billing_unknown", attempt=a, cost=None, provisional=str(w), timestamp=now()))
            if not (code is None or code in RETRY_CODES):
                break
            if a < MAX_ATTEMPTS:
                sleep(2 ** a)
        if stop:
            break
        base = dict(id=row["id"], **{k: row[k] for k in ("priority", "kind", "model", "task", "ends", "cond", "cues", "arm", "temp", "logprobs", "L")},
                    setting=list(setting(row)), body_sha256=X.body_sha(b), prompt_sha256=row["prompt_sha256"], started_at=started, timestamp=now(),
                    attempts=attempts, latency_ms=int(1000 * (time.time() - t0)), worst_case_usd=str(w))
        if js is None:
            definitive = isinstance(code, int) and 400 <= code < 500 and code not in RETRY_CODES
            rec = dict(base, outcome="rejected" if definitive else "failure", code=code, error=str(attempts[-1].get("error"))[:800] if attempts else None)
            append(raw / "calls.jsonl", rec)
            append(raw / "ledger.jsonl", dict(id=row["id"], outcome=rec["outcome"], cost=None, timestamp=now()))
            done[row["id"]] = rec
            if definitive:
                bad.add(setting(row))
            log(f"{rec['outcome'].upper()} {row['id']} code {code}")
            continue
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        content = msg.get("content")
        lpc = (ch.get("logprobs") or {}).get("content") if isinstance(ch.get("logprobs"), dict) else None
        lp_other = {k: v for k, v in (ch.get("logprobs") or {}).items() if k != "content"} if isinstance(ch.get("logprobs"), dict) else None
        concat = "".join(I.tok_text(t) for t in lpc) if lpc else None
        aligned = concat is not None and isinstance(content, str) and concat == content
        rtxt = msg.get("reasoning")
        rdet = msg.get("reasoning_details")
        rtok = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        r = D.ROUTES[row["model"]]
        rec = dict(base, outcome="completed", requested_model=r["model"], requested_endpoint=r["endpoint"], returned_model=js.get("model"),
                   returned_provider=js.get("provider"), response_id=js.get("id"), content=content, refusal=msg.get("refusal"),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   reasoning_present=bool(rtxt or rdet), reasoning_chars=len(rtxt) if isinstance(rtxt, str) else 0,
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"), reasoning_tokens=rtok,
                   cost=u.get("cost"), usage=u, logprobs_field_present="logprobs" in ch, logprobs_type=type(ch.get("logprobs")).__name__,
                   logprobs_n_tokens=len(lpc) if lpc else 0, logprobs_aligned=aligned, logprobs_other_keys=sorted(lp_other) if lp_other else [],
                   logprobs_content=lpc if aligned else None, system_fingerprint=js.get("system_fingerprint"))
        if rtxt or rdet or (lpc and not aligned) or lp_other:
            append(priv / "reasoning.jsonl", dict(id=row["id"], response_id=js.get("id"), reasoning=rtxt, reasoning_details=rdet,
                                                  logprobs_content_unaligned=None if aligned else lpc, logprobs_other=lp_other, timestamp=now()))
        led = dict(id=row["id"], outcome="completed", cost=rec["cost"], timestamp=now())
        if rec["cost"] is None:
            led["provisional"] = str(w)
        append(raw / "calls.jsonl", rec)
        append(raw / "ledger.jsonl", led)
        done[row["id"]] = rec
        problem = None
        pt, ct = rec["prompt_tokens"], rec["completion_tokens"]
        if not rec["returned_provider"] or not rec["returned_model"]:
            problem = f"missing provenance ({rec['returned_model']!r}, {rec['returned_provider']!r})"
        elif rec["response_id"] and rec["response_id"] in resp_ids:
            problem = f"repeated response ID {rec['response_id']}"
        elif rec["returned_provider"] != r["provider_name"] or rec["returned_model"] not in (r["model"], r["slug"]):
            problem = f"returned {rec['returned_model']} / {rec['returned_provider']}"
        elif ct is not None and ct > int(row["L"]):
            problem = f"completion tokens {ct} exceed max_tokens"
        elif rec["cost"] is not None and pt is not None and ct is not None and X.dec(rec["cost"]) > X.list_price_usd(row["model"], pt, ct) * X.BILLING_TOLERANCE + Decimal("0.000001"):
            problem = f"billed {rec['cost']} above ceiling list price"
        if rec["response_id"]:
            resp_ids.add(rec["response_id"])
        log(f"{row['seq']:3} {row['id']} {rec['finish_reason']} ${rec['cost']} ct {ct} rt {rtok} lp {rec['logprobs_n_tokens']} aligned {aligned} "
            f"{rec['latency_ms']}ms committed {committed(exp):.4f}")
        if problem:
            stop = f"{row['id']}: {problem}"
            break
    ev = dict(at=now(), stop=stop, sent=sent, committed=str(committed(exp)), completed=sum(1 for r in rows if r["id"] in done), of=len(rows))
    st = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else dict(tag=D.TAG, events=[])
    st["events"].append(ev)
    write(exp / "run_status.json", st)
    return ev


class Fake:
    """Offline transport: well-formed replies with per-token logprobs; optional faults by row-content markers."""

    def __init__(self, reject=(), drop_lp=(), seed=1):
        import random
        self.rng = random.Random(seed)
        self.reject, self.drop_lp = set(reject), set(drop_lp)
        self.n = 0

    def post(self, b):
        import math
        self.n += 1
        p = b["messages"][0]["content"]
        model = b["model"]
        key = next(k for k, v in D.ROUTES.items() if v["model"] == model)
        if key in self.reject and b.get("logprobs"):
            raise urllib.error.HTTPError("u", 404, "No endpoints found that can handle the requested parameters", {}, None)
        task = "places" if "town with six places" in p else "dice"
        opts = list(D.OPTIONS[task])
        if "<message>" in p:
            n = 2 if "separated by a comma" in p.split("</message>")[1] else 1
        else:
            n = 5
        picks = [self.rng.choice(opts) for _ in range(n)]
        if n == 5 and "The first roll is" in p:
            picks[0], picks[4] = p.split("The first roll is ")[1][0], p.split("the last roll is ")[1][0]
        elif n == 5 and "You spend the first five minutes at the " in p:
            picks[0] = p.split("first five minutes at the ")[1].split(" ")[0]
            picks[4] = p.split("last five minutes at the ")[1].split(".")[0]
        toks = []
        for i, x in enumerate(picks):
            s = ("" if i == 0 else " ") + x
            w = [self.rng.random() for _ in opts]
            z = sum(w)
            top = sorted(((("" if i == 0 else " ") + o, math.log(v / z * .97)) for o, v in zip(opts, w)), key=lambda t: -t[1])
            top += [(",", math.log(.02)), ("\n", math.log(.01))]
            toks.append(dict(token=s, logprob=dict(top)[s], bytes=list(s.encode()), top_logprobs=[dict(token=t, logprob=l, bytes=list(t.encode())) for t, l in top]))
            if i < len(picks) - 1:
                toks.append(dict(token=",", logprob=-0.01, bytes=[44], top_logprobs=[dict(token=",", logprob=-0.01, bytes=[44])]))
        content = "".join(I.tok_text(t) for t in toks)
        hi = b["reasoning"]["effort"] == "high"
        ct = len(toks) + (self.rng.randint(50, 600) if hi else 0)
        u = dict(prompt_tokens=len(p) // 4, completion_tokens=ct, cost=(len(p) // 4 * 0.15 + ct * 0.6) / 1e6,
                 completion_tokens_details=dict(reasoning_tokens=ct - len(toks) if hi else 0))
        r = D.ROUTES[key]
        msg = dict(role="assistant", content=content, reasoning="(fake reasoning)" if hi else None)
        ch = dict(index=0, message=msg, finish_reason="stop", native_finish_reason="stop")
        if b.get("logprobs") and key not in self.drop_lp:
            ch["logprobs"] = dict(content=copy.deepcopy(toks))
        return 200, dict(id=f"gen-fake-{self.n}", model=r["slug"], provider=r["provider_name"], choices=[ch], usage=u)
