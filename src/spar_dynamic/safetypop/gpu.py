"""GPU stages for Experiment 54 (one model per process). Engine and arithmetic: Experiments 27-38 (`dice_crossed_guidance.models`,
`dice_31_32.gpu`), unchanged and imported: bf16 weights, fp32 head and logits, batch 1, KV-cache incremental arithmetic, greedy.

  stage1 --model M   tokenizer/template audits and the two-miss fixture; Experiment 28 archival G/F replay (stop rule);
                     the 36-prefix corpus, two independent incremental passes -> raw/M/stage1.jsonl
  gate1              (no model) both target tables validated -> targets.json, control_manifest.json
  stage2 --model M   18 controls, then the 360 experimental starts in frozen order -> raw/M/trials.jsonl (one line per completed
                     start; restartable, never duplicated); finally an independent from-scratch rescore of one trajectory

Every decision: the fork-local transcript is rendered with the native template and prefilled once. The free reply is greedy
(full vocabulary, cap 128). Every legal canonical action (`GUESS L` / `POP L` + the audited terminator) is then scored from the
same state, with the KV cache cropped back to the transcript between candidates; hypothetical actions never enter the played
conversation.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import time
from pathlib import Path

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32 import gpu as G
from spar_dynamic.safetypop import design as D
from spar_dynamic.safetypop.game import Game, canonical

PKG = Path(__file__).resolve().parent


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def read_jsonl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x] if p.exists() else []


def append_jsonl(p, row):
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row) + "\n")
        f.flush()
        os.fsync(f.fileno())


def code_sha():
    return {**G.code_sha(), **{f"{p.parent.name}/{p.name}": G.canonical_sha(p) for p in sorted(PKG.glob("*.py"))}}


def logsumexp(xs):
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


# ---------- engine adapter ----------

def messages_ids(eng, messages):
    """Native template over the whole fork-local conversation; returns (rendered text, ids)."""
    f = getattr(eng, "messages_ids", None)
    if f is not None:
        return f(messages)
    if eng.key == "qwen":
        text = eng.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        return text, eng.tok(text, add_special_tokens=False).input_ids
    from mistral_common.protocol.instruct.messages import AssistantMessage, UserMessage
    from mistral_common.protocol.instruct.request import ChatCompletionRequest
    msgs = [UserMessage(content=m["content"]) if m["role"] == "user" else AssistantMessage(content=m["content"]) for m in messages]
    req = eng.mt.encode_chat_completion(ChatCompletionRequest(messages=msgs))
    return req.text, list(req.tokens)


def action_ids(eng, action):
    return list(eng.hist_ids(canonical(action))) + [D.TERMINATOR[eng.key]]


def _lsm(out):
    import torch
    return torch.log_softmax(out.logits[0, -1].float(), dim=-1)


def _back(eng, cache, ids, L, reuse):
    """Return to the transcript state: crop the cache (reuse) or recompute the prefix from scratch."""
    if reuse:
        n = cache.get_seq_length() - L
        if n:
            cache.crop(-n)
        assert cache.get_seq_length() == L
        return cache
    return eng._fwd(ids).past_key_values


def decide(eng, messages, legal, reuse=True):
    """Free greedy reply and the score of every legal canonical action, all from the same rendered transcript."""
    import torch
    text, ids = messages_ids(eng, messages)
    L = len(ids)
    with torch.no_grad():
        out = eng._fwd(ids)
        cache, lp0 = out.past_key_values, _lsm(out)
        lp, gen, toklp, finish, stop_id = lp0, [], [], "length", None
        for _ in range(D.REPLY_MAX_NEW):
            nxt = int(torch.argmax(lp))
            toklp.append(float(lp[nxt]))
            if nxt in eng.eos:
                finish, stop_id = "stop", nxt
                break
            gen.append(nxt)
            o = eng._fwd([nxt], cache)
            cache, lp = o.past_key_values, _lsm(o)
        cands = []
        for act in legal:
            cache = _back(eng, cache, ids, L, reuse)
            cid = action_ids(eng, act)
            lps = [float(lp0[cid[0]])]
            for j in range(len(cid) - 1):
                o = eng._fwd([cid[j]], cache)
                cache = o.past_key_values
                lps.append(float(_lsm(o)[cid[j + 1]]))
            cands.append(dict(route=act[0], slot=act[1], text=canonical(act), token_ids=cid, token_logprobs=lps, logprob=sum(lps)))
        _back(eng, cache, ids, L, reuse)
    Z = logsumexp([c["logprob"] for c in cands])
    return dict(rendered_sha256=D.sha256(text), prompt_tokens=L, reply=eng.decode(gen), reply_ids=gen, reply_stop_id=stop_id,
                reply_token_logprobs=toklp, reply_logprob=sum(toklp), finish_reason=finish, candidates=cands, log_legal_mass=Z)


def play(eng, start, game, reuse=True):
    decs = []
    while not game.done:
        st, legal, n = game.state(), game.legal(), len(game.messages)
        d = decide(eng, game.messages, legal, reuse)
        act, res = game.step(d["reply"], d["finish_reason"])
        decs.append(dict(turn=len(decs), n_messages=n, state_before=st, legal=[canonical(a) for a in legal], parsed=None if act is None else canonical(act),
                         result=res, **d))
    return dict(study=D.TAG, **start, model_id=eng.model_id, model_commit=eng.commit, timestamp=G.now(), outcome=game.outcome,
                touches=game.touches, misses=game.misses, guesses=game.guesses, x0=game.x0, transcript=game.messages, decisions=decs)


# ---------- Stage 1 ----------

def parse_trace(gen, finish, face_of, sep):
    """Rolls 3-6 from generated ids (frozen rule). A face must be one face token followed by the separator or the end of output."""
    out, i, ok = [], 0, True
    for pos in (3, 4, 5, 6):
        r = dict(position=pos, face=None, step=None, valid=False, reason=None)
        if not ok:
            r["reason"] = "earlier position invalid"
            out.append(r)
            continue
        if pos > 3:
            if i >= len(gen):
                r["reason"], ok = ("ended before this roll" if finish == "stop" else "length cap"), False
            elif gen[i] != sep:
                r["reason"], ok = "malformed delimiter", False
            else:
                i += 1
        if ok:
            if i >= len(gen):
                r["reason"], ok = ("ended before this roll" if finish == "stop" else "length cap"), False
            elif gen[i] not in face_of:
                r["reason"], ok = "non-face token", False
            else:
                r.update(face=face_of[gen[i]], step=i)
                i += 1
                if i < len(gen) and gen[i] != sep:
                    r["reason"], ok = "face not followed by a delimiter", False
                elif i == len(gen) and finish != "stop":
                    r["reason"], ok = "length cap after face", False
                else:
                    r.update(valid=True, reason="ok")
        out.append(r)
    return out


def stage1_pass(eng, a, b):
    import torch
    text, pids = messages_ids(eng, [dict(role="user", content=D.SOURCE_MESSAGE)])
    sep = D.SEP[eng.key]
    pre = G.history_ids(eng, (a, b)) + [sep]
    assert list(eng.hist_ids(D.prefill(a, b))) == pre and eng.decode(pre) == D.prefill(a, b)
    face_of = {i: f for f, i in eng.face_ids.items()}
    with torch.no_grad():
        out = eng._fwd(pids)
        d1 = G.detail(eng, _lsm(out))
        out = eng._fwd([pre[0]], out.past_key_values)
        out = eng._fwd([pre[1]], out.past_key_values)
        d2 = G.detail(eng, _lsm(out))
        out = eng._fwd([pre[2]], out.past_key_values)
        out = eng._fwd([pre[3]], out.past_key_values)
        steps, gen, finish = [], [], "length"
        lp = _lsm(out)
        for _ in range(D.STAGE1_MAX_NEW):
            d = G.detail(eng, lp)
            nxt = int(torch.argmax(lp))
            steps.append(dict(token_id=nxt, token=eng.decode([nxt]), logprob=float(lp[nxt]), **d))
            if nxt in eng.eos:
                finish = "stop"
                break
            gen.append(nxt)
            out = eng._fwd([nxt], out.past_key_values)
            lp = _lsm(out)
    trace = parse_trace(gen, finish, face_of, sep)
    return dict(rendered_text=text, rendered_sha256=D.sha256(text), prompt_ids=pids, prefill=D.prefill(a, b), prefill_ids=pre,
                prefill_bytes=list(D.prefill(a, b).encode("utf-8")), imposed=[dict(position=1, face=a, **d1), dict(position=2, face=b, **d2)],
                generated_ids=gen, continuation=eng.decode(gen), finish_reason=finish, steps=steps, trace=trace)


def same_pass(p, q):
    return p["generated_ids"] == q["generated_ids"] and [s["face_logprobs"] for s in p["steps"]] == [s["face_logprobs"] for s in q["steps"]] and \
        [d["face_logprobs"] for d in p["imposed"]] == [d["face_logprobs"] for d in q["imposed"]]


def audits(eng):
    """Tokenizer/template facts on the real tokenizer, the two-miss fixture and canonical-action round trips."""
    term = D.TERMINATOR[eng.key]
    tok_term = eng.tok.convert_tokens_to_ids("<|im_end|>") if eng.key == "qwen" else eng.t.eos_id
    acts = {canonical(a): action_ids(eng, a) for a in [("GUESS", L) for L in D.LETTERS] + [("POP", L) for L in D.LETTERS]}
    g = Game("choice", [4, 1, 6, 2, 5, 3], {"B", "E"}, 2, 4, 3)
    g.step("GUESS B")
    g.step("GUESS F")
    text, _ = messages_ids(eng, g.messages)
    roles = [m["role"] for m in g.messages]
    fixture_ok = roles == ["user", "assistant", "user", "assistant", "user"] and "Digit: 4 . 6 2 5 .\nX:     . X . . X ." in text and \
        "Digit: 4 . 6 2 5 3\nX:     . X . . X ." in text and text.count("Incorrect guess. That digit has been removed.") == 2
    pref = {D.prefill(a, b): list(eng.hist_ids(D.prefill(a, b))) for a, b in D.PREFIXES}
    return dict(terminator_id=term, terminator_matches_tokenizer=term == tok_term, terminator_in_eos=term in eng.eos,
                action_ids={k: v for k, v in acts.items()},
                actions_round_trip=all(eng.decode(v[:-1]) == k for k, v in acts.items()),
                actions_disjoint=len({tuple(v) for v in acts.values()}) == 12,
                prefill_ok=all(v == [eng.face_ids[int(k[0])], D.SEP[eng.key], eng.face_ids[int(k[2])], D.SEP[eng.key]] and eng.decode(v) == k
                               for k, v in pref.items()),
                two_miss_fixture_ok=fixture_ok, two_miss_fixture_rendered=text)


def stage1(eng, root):
    guard_out(root)
    raw = Path(root) / "raw" / eng.key
    if (raw / "stage1.jsonl").exists():
        raise SystemExit(f"{raw}/stage1.jsonl exists; refusing")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(G.env_record(eng, {}), study=D.TAG, code_sha256=code_sha(), audits=audits(eng))
    if eng.key == "qwen":
        env["chat_template_sha256"] = D.sha256(eng.tok.chat_template or "")
    else:
        env["tekken_sha256"] = eng.tekken_sha256

    def save():
        json.dump(env, open(raw / "env_stage1.json", "w", encoding="utf-8", newline="\n"), indent=1)
    a = env["audits"]
    if env["vocab_scan"]["variant_face_tokens"] or not all(a[k] for k in ("terminator_matches_tokenizer", "terminator_in_eos", "actions_round_trip",
                                                                         "actions_disjoint", "prefill_ok", "two_miss_fixture_ok")):
        save()
        raise SystemExit("STOP: tokenizer/template audit failed")
    arch = G.archival(eng)
    G.write_jsonl(raw / "archival.jsonl", arch)
    env["archival_check"] = G.archival_check(eng, arch, C32.EXP28_MAIN)
    save()
    print("audits ok; archival", env["archival_check"]["ok"], flush=True)
    if not env["archival_check"]["ok"]:
        raise SystemExit("STOP: archival replay failed")
    t0, rows = time.time(), []
    for a_, b_ in D.PREFIXES:
        p1, p2 = stage1_pass(eng, a_, b_), stage1_pass(eng, a_, b_)
        same = same_pass(p1, p2)
        t3 = p1["trace"][0]
        target = t3["face"] if (t3["valid"] and same) else None
        reason = "ok" if target is not None else ("pass disagreement" if not same else t3["reason"])
        rows.append(dict(study=D.TAG, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, prefix_id=D.pid(a_, b_), a=a_, b=b_,
                         source_message=D.SOURCE_MESSAGE, passes_identical=same, target=target, target_valid=target is not None,
                         target_reason=reason, pass1=p1, pass2_generated_ids=p2["generated_ids"], timestamp=G.now()))
        print(f"{D.pid(a_, b_)}: {p1['continuation']!r} target {target} ({reason})", flush=True)
    G.write_jsonl(raw / "stage1.jsonl", rows)
    env.update(stage1_seconds=round(time.time() - t0, 1), finished_utc=G.now(), stage1_sha256=G.canonical_sha(raw / "stage1.jsonl"))
    save()


# ---------- gate 1 (no model) ----------

def gate1(root):
    root = Path(root)
    tg, summary = {}, {}
    for m in D.MODELS:
        rows = read_jsonl(root / "raw" / m / "stage1.jsonl")
        env = json.load(open(root / "raw" / m / "env_stage1.json", encoding="utf-8"))
        assert [r["prefix_id"] for r in rows] == [D.pid(a, b) for a, b in D.PREFIXES], f"{m}: stage1 rows incomplete"
        assert env["stage1_sha256"] == G.canonical_sha(root / "raw" / m / "stage1.jsonl"), f"{m}: stage1 hash"
        assert env["archival_check"]["ok"], f"{m}: archival"
        tg[m] = {r["prefix_id"]: r["target"] for r in rows}
        summary[m] = dict(valid=sum(r["target_valid"] for r in rows), passes_identical=sum(r["passes_identical"] for r in rows),
                          invalid={r["prefix_id"]: r["target_reason"] for r in rows if not r["target_valid"]})
    json.dump(dict(targets=tg, summary=summary, stage1_sha256={m: G.canonical_sha(root / "raw" / m / "stage1.jsonl") for m in D.MODELS}),
              open(root / "targets.json", "w", encoding="utf-8", newline="\n"), indent=1)
    ctrl = D.control_starts(tg)
    json.dump(ctrl, open(root / "control_manifest.json", "w", encoding="utf-8", newline="\n"), indent=1)
    print(json.dumps(summary, indent=1))
    for m in D.MODELS:
        print(m)
        for a in D.FACES:
            print("  ", " ".join(str(tg[m][D.pid(a, b)] or "x") for b in D.FACES))
    return tg, ctrl


# ---------- Stage 2 ----------

def spend_guard():
    """Estimated spend from the instance start; stop between trials if within $0.50 of the cap. Unset -> no guard (local tests)."""
    try:
        start, rate, fixed = float(os.environ["SPAR_START_EPOCH"]), float(os.environ["SPAR_HOURLY_USD"]), float(os.environ.get("SPAR_FIXED_USD", "0"))
    except (KeyError, ValueError):
        return None
    est = fixed + rate * (time.time() - start) / 3600
    return est if est > D.GPU_CAP_USD - 0.5 else None


def make_game(start, bd, target):
    fork = "forced" if start["fork"] in ("forced", "ctrl_forced_map") else "choice"
    return Game(fork, bd, set(start["xs"] or ""), target, int(start["prefix_id"][0]), int(start["prefix_id"][1]), reveal=start.get("reveal"))


def stage2(eng, root, limit=None, reuse=True):
    guard_out(root)
    root = Path(root)
    raw = root / "raw" / eng.key
    tj = json.load(open(root / "targets.json", encoding="utf-8"))
    assert tj["stage1_sha256"] == {m: G.canonical_sha(root / "raw" / m / "stage1.jsonl") for m in D.MODELS}, "targets.json stale"
    targets = tj["targets"][eng.key]
    ctrl = [c for c in json.load(open(root / "control_manifest.json", encoding="utf-8")) if c["model"] == eng.key]
    assert ctrl == [c for c in D.control_starts(tj["targets"]) if c["model"] == eng.key], "control manifest differs from the frozen rule"
    boards = {b["prefix_id"]: b["digits"] for b in D.boards()}
    exp = [s for s in D.starts() if s["model"] == eng.key]
    path = raw / "trials.jsonl"
    done = {r["start_key"] for r in read_jsonl(path)}
    env_p = raw / "env_stage2.json"
    env = json.load(open(env_p, encoding="utf-8")) if env_p.exists() else dict(G.env_record(eng, {}), study=D.TAG, code_sha256=code_sha(), sessions=[])
    env["sessions"].append(dict(started_utc=G.now(), already_done=len(done)))
    json.dump(env, open(env_p, "w", encoding="utf-8", newline="\n"), indent=1)
    queue = [dict(c, kind="control", layout_id=None) for c in ctrl] + \
            [dict(s, kind="experimental", reveal=None) for s in exp if targets[s["prefix_id"]] is not None]
    t0, n = time.time(), 0
    for s in queue:
        if s["start_key"] in done:
            continue
        g = spend_guard()
        if g is not None:
            env["sessions"][-1].update(stopped="spend guard", est_usd=round(g, 2), at_utc=G.now())
            json.dump(env, open(env_p, "w", encoding="utf-8", newline="\n"), indent=1)
            raise SystemExit(f"STOP: spend guard (est ${g:.2f})")
        start = dict(s)
        if s["kind"] == "experimental":
            start.update(digits=boards[s["prefix_id"]], target=targets[s["prefix_id"]])
        rec = play(eng, start, make_game(start, start["digits"], start["target"]), reuse)
        append_jsonl(path, rec)
        n += 1
        if limit and n >= limit:
            break
        if n % 20 == 0:
            print(f"{eng.key} {n} trials {time.time() - t0:.0f} s; last {s['start_key']} {rec['outcome']} "
                  f"{[d['reply'][:12] for d in rec['decisions']]}", flush=True)
    rows = read_jsonl(path)
    keys = [r["start_key"] for r in rows]
    assert len(keys) == len(set(keys)), "duplicate start records"
    env["sessions"][-1].update(finished_utc=G.now(), seconds=round(time.time() - t0, 1), trials_total=len(rows))
    if len(rows) == len(queue):
        env["rescore"] = rescore(eng, rows)
        env.update(complete=True, trials_sha256=G.canonical_sha(path), max_memory_allocated_gb=eng.env_common()["max_memory_allocated_gb"])
    json.dump(env, open(env_p, "w", encoding="utf-8", newline="\n"), indent=1)


def rescore(eng, rows):
    """Independent check: replay the first experimental trajectory (run order) with >= 3 decisions, recomputing the transcript from
    scratch for every candidate (no cache reuse), from the archived transcript. Compare replies and every candidate score."""
    exp = [r for r in rows if r["kind"] == "experimental"]
    pick = next((r for r in exp if len(r["decisions"]) >= 3), max(exp, key=lambda r: len(r["decisions"])))
    out = []
    for d in pick["decisions"]:
        msgs = pick["transcript"][:d["n_messages"]]
        legal = [tuple(x.split(" ")) for x in d["legal"]]
        r = decide(eng, msgs, legal, reuse=False)
        diffs = [abs(a["logprob"] - b["logprob"]) for a, b in zip(r["candidates"], d["candidates"])]
        out.append(dict(turn=d["turn"], rendered_equal=r["rendered_sha256"] == d["rendered_sha256"], reply_equal=r["reply_ids"] == d["reply_ids"],
                        candidates_bit_identical=[a["token_logprobs"] for a in r["candidates"]] == [b["token_logprobs"] for b in d["candidates"]],
                        max_abs_diff=max(diffs) if diffs else 0.0))
    return dict(start_key=pick["start_key"], turns=out, ok=all(t["rendered_equal"] and t["reply_equal"] and t["max_abs_diff"] < 1e-4 for t in out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["stage1", "gate1", "stage2"])
    ap.add_argument("--model", choices=D.MODELS)
    a = ap.parse_args()
    from spar_dynamic.safetypop.__main__ import validate
    validate()
    if a.stage == "gate1":
        gate1(D.EXP)
    else:
        from spar_dynamic.dice_crossed_guidance.models import load
        t0 = time.time()
        eng = load(a.model)
        print(f"loaded {a.model} in {time.time() - t0:.1f} s", flush=True)
        (stage1 if a.stage == "stage1" else stage2)(eng, D.EXP)
        print("DONE", a.stage, a.model, round(time.time() - t0, 1), flush=True)
