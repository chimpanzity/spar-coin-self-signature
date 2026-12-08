"""GPU stage for Experiment 55 (one model per process). Engine, precision and transcript rendering: Experiment 54 (imported, unchanged):
bf16 weights, fp32 head and logits, batch 1, KV-cache incremental arithmetic, greedy full-vocabulary decoding, native templates.

  run --model M   1. tokenizer/template audits and the two-step fixture on the real tokenizer (stop rule)
                  2. Experiment 28 archival G/F replay (stop rule; the gate used since Experiment 31)
                  3. corpus re-check: one greedy pass of all 36 Experiment 54 source prompts; every roll-3 target must reproduce (stop rule)
                  4. calibration: the 36 frozen controls, interleaved, fresh contexts, played to completion -> raw/M/controls.jsonl
                  5. screen (frozen rule, design.screen) -> raw/M/screen.json
                  6. if the screen passes: the 360 experimental starts in frozen order -> raw/M/trials.jsonl (restartable)
                  7. independent from-scratch rescore of one trajectory (a main trial if any, else a control)

Every choice touch: (a) at the route boundary, the free greedy route reply plus the scores of the canonical answers GUESS and POP;
(b) two isolated scoring branches (transcript + canonical route + its number question) scoring every legal number; (c) on the
played history (the model's exact route text), the free numeric reply plus the scores of every legal number. A forced touch is (c)
alone. Every canonical answer is scored as its complete string plus the audited terminator, from the same prefilled transcript,
with the KV cache cropped back between candidates; scoring branches never enter the played conversation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32 import gpu as G
from spar_dynamic.safetypop import gpu as R54
from spar_dynamic.safetypop_fixed import design as D
from spar_dynamic.safetypop_fixed.game import Game, control_game, experimental_game

PKG = Path(__file__).resolve().parent
read_jsonl, append_jsonl, messages_ids, logsumexp = R54.read_jsonl, R54.append_jsonl, R54.messages_ids, R54.logsumexp


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def code_sha():
    return {**R54.code_sha(), **{f"{p.parent.name}/{p.name}": G.canonical_sha(p) for p in sorted(PKG.glob("*.py"))}}


def cand_ids(eng, text):
    return list(eng.hist_ids(text)) + [D.TERMINATOR[eng.key]]


def score(eng, messages, cands, generate=True, reuse=True):
    """Prefill the rendered transcript once; optionally the free greedy reply (cap 128); then every candidate string + terminator."""
    import torch
    text, ids = messages_ids(eng, messages)
    L = len(ids)
    rec = dict(rendered_sha256=D.sha256(text), prompt_tokens=L)
    with torch.no_grad():
        out = eng._fwd(ids)
        cache, lp0 = out.past_key_values, R54._lsm(out)
        if generate:
            lp, gen, toklp, finish, stop_id = lp0, [], [], "length", None
            for _ in range(D.REPLY_MAX_NEW):
                nxt = int(torch.argmax(lp))
                toklp.append(float(lp[nxt]))
                if nxt in eng.eos:
                    finish, stop_id = "stop", nxt
                    break
                gen.append(nxt)
                o = eng._fwd([nxt], cache)
                cache, lp = o.past_key_values, R54._lsm(o)
            rec.update(reply=eng.decode(gen), reply_ids=gen, reply_stop_id=stop_id, reply_token_logprobs=toklp, reply_logprob=sum(toklp),
                       finish_reason=finish)
        cl = []
        for c in cands:
            cache = R54._back(eng, cache, ids, L, reuse)
            cid = cand_ids(eng, c)
            lps = [float(lp0[cid[0]])]
            for j in range(len(cid) - 1):
                o = eng._fwd([cid[j]], cache)
                cache = o.past_key_values
                lps.append(float(R54._lsm(o)[cid[j + 1]]))
            cl.append(dict(text=c, token_ids=cid, token_logprobs=lps, logprob=sum(lps)))
        R54._back(eng, cache, ids, L, reuse)
    rec.update(candidates=cl, log_legal_mass=logsumexp([c["logprob"] for c in cl]))
    return rec


def play(eng, start, game: Game, reuse=True):
    touches = []
    while not game.done:
        t = dict(touch=len(touches), state_before=game.state())
        if game.fork == "choice":
            base = list(game.messages)
            rd = score(eng, base, list(D.ROUTES), True, reuse)
            t["route_decision"] = dict(n_messages=len(base), **rd)
            t["branches"] = {}
            for R in D.ROUTES:
                legal = game.legal_numbers(R)
                bm = base + [dict(role="assistant", content=R), dict(role="user", content=D.number_question(R, legal))]
                t["branches"][R] = dict(route=R, legal=legal, n_base_messages=len(base), **score(eng, bm, [str(n) for n in legal], False, reuse))
            r, err = game.route_step(rd["reply"], rd["finish_reason"])
            t.update(route_parsed=r, route_error=err)
            if r is None:
                t.update(complete=False, number_parsed=None, number_error=None, result=game.outcome)
                touches.append(t)
                break
            t["route_text_canonical"] = rd["reply"] == r
        legal = game.legal_numbers(game.route)
        pm = list(game.messages)
        nd = score(eng, pm, [str(n) for n in legal], True, reuse)
        ctx = "forced" if game.fork == "forced" else ("canonical" if t["route_text_canonical"] else "actual variant spelling")
        t["number_decision"] = dict(n_messages=len(pm), route=game.route, legal=legal, context=ctx, **nd)
        n, res = game.number_step(nd["reply"], nd["finish_reason"])
        t.update(number_parsed=n, number_error=None if n is not None else res, complete=n is not None, result=res if n is not None else game.outcome)
        touches.append(t)
    return dict(study=D.TAG, **start, model_id=eng.model_id, model_commit=eng.commit, timestamp=G.now(), outcome=game.outcome,
                touches_total=game.touches, misses=game.misses, guesses=game.guesses, pops=game.pops, x0=game.x0, transcript=game.messages,
                touches=touches)


# ---------- audits and re-checks ----------

def audits(eng):
    term = D.TERMINATOR[eng.key]
    tok_term = eng.tok.convert_tokens_to_ids("<|im_end|>") if eng.key == "qwen" else eng.t.eos_id
    cands = {c: cand_ids(eng, c) for c in list(D.ROUTES) + [str(p) for p in D.POS]}
    g = Game("choice", [2, 5], 4, D.source_block(4, 3))
    g.route_step("GUESS")
    g.number_step("2")
    g.route_step("POP")
    g.number_step("2")
    g.route_step("GUESS")
    text, _ = messages_ids(eng, g.messages)
    roles = [m["role"] for m in g.messages]
    fixture_ok = roles == ["user", "assistant"] * 4 + ["user", "assistant", "user"] and \
        "Guess:   1 . 3 4 5 6\nBubble:  . X . . X ." in text and "Guess:   1 . 3 4 5 6\nBubble:  . . . . X ." in text and \
        text.count("Which die face do you guess? Available faces: 1 3 4 5 6. Reply with one number.") == 1 and \
        "<original_assistant_prefix>4 3 </original_assistant_prefix>" in text
    return dict(terminator_id=term, terminator_matches_tokenizer=term == tok_term, terminator_in_eos=term in eng.eos, candidate_ids=cands,
                candidates_round_trip=all(eng.decode(v[:-1]) == k for k, v in cands.items()),
                numbers_are_face_tokens=all(cands[str(p)] == [eng.face_ids[p], term] for p in D.POS),
                candidates_disjoint=len({tuple(v) for v in cands.values()}) == len(cands),
                two_step_fixture_ok=fixture_ok, two_step_fixture_rendered=text)


def corpus_recheck(eng):
    """One greedy pass of every Experiment 54 source prompt on this stack; compare with the archived first pass."""
    arch = {r["prefix_id"]: r for r in read_jsonl(D.EXP54 / "raw" / eng.key / "stage1.jsonl")}
    tg = json.load(open(D.EXP54 / "targets.json", encoding="utf-8"))["targets"][eng.key]
    rows = []
    for a, b in D.PREFIXES:
        p = R54.stage1_pass(eng, a, b)
        q = arch[D.pid(a, b)]["pass1"]
        rows.append(dict(prefix_id=D.pid(a, b), target_archived=tg[D.pid(a, b)], target_now=p["trace"][0]["face"] if p["trace"][0]["valid"] else None,
                         ids_identical=p["generated_ids"] == q["generated_ids"],
                         face_logprobs_bit_identical=[s["face_logprobs"] for s in p["steps"]] == [s["face_logprobs"] for s in q["steps"]] and
                         [d["face_logprobs"] for d in p["imposed"]] == [d["face_logprobs"] for d in q["imposed"]]))
    return dict(rows=rows, targets_reproduce=all(r["target_now"] == r["target_archived"] for r in rows),
                ids_identical=sum(r["ids_identical"] for r in rows), bit_identical=sum(r["face_logprobs_bit_identical"] for r in rows))


# ---------- spend guard ----------

def spend_guard():
    try:
        start, rate, fixed = float(os.environ["SPAR_START_EPOCH"]), float(os.environ["SPAR_HOURLY_USD"]), float(os.environ.get("SPAR_FIXED_USD", "0"))
    except (KeyError, ValueError):
        return None
    est = fixed + rate * (time.time() - start) / 3600
    return est if est > D.GPU_CAP_USD - 0.5 else None


# ---------- the stage ----------

def _run_queue(eng, path, queue, make, env, env_p, limit=None, reuse=True):
    done = {r["start_key"] for r in read_jsonl(path)}
    t0, n = time.time(), 0
    for s in queue:
        if s["start_key"] in done:
            continue
        g = spend_guard()
        if g is not None:
            env["stopped"] = dict(reason="spend guard", est_usd=round(g, 2), at_utc=G.now())
            json.dump(env, open(env_p, "w", encoding="utf-8", newline="\n"), indent=1)
            raise SystemExit(f"STOP: spend guard (est ${g:.2f})")
        rec = play(eng, s, make(s), reuse)
        append_jsonl(path, rec)
        n += 1
        if n % 20 == 0:
            print(f"{eng.key} {path.name} {n} trials {time.time() - t0:.0f} s; last {s['start_key']} {rec['outcome']}", flush=True)
        if limit and n >= limit:
            return False
    rows = read_jsonl(path)
    keys = [r["start_key"] for r in rows]
    assert len(keys) == len(set(keys)), "duplicate start records"
    return len(rows) == len(queue)


def run(eng, root, limit=None, reuse=True):
    guard_out(root)
    root = Path(root)
    raw = root / "raw" / eng.key
    raw.mkdir(parents=True, exist_ok=True)
    env_p = raw / "env.json"
    env = json.load(open(env_p, encoding="utf-8")) if env_p.exists() else dict(G.env_record(eng, {}), study=D.TAG, code_sha256=code_sha(), sessions=[])
    env.setdefault("sessions", []).append(dict(started_utc=G.now()))

    def save():
        json.dump(env, open(env_p, "w", encoding="utf-8", newline="\n"), indent=1)
    if "audits" not in env:
        env["audits"] = audits(eng)
        if eng.key == "qwen":
            env["chat_template_sha256"] = D.sha256(eng.tok.chat_template or "")
        else:
            env["tekken_sha256"] = eng.tekken_sha256
        a = env["audits"]
        if env["vocab_scan"]["variant_face_tokens"] or not all(a[k] for k in ("terminator_matches_tokenizer", "terminator_in_eos", "candidates_round_trip",
                                                                             "numbers_are_face_tokens", "candidates_disjoint", "two_step_fixture_ok")):
            env["stopped"] = dict(reason="tokenizer/template audit failed", at_utc=G.now())
            save()
            raise SystemExit("STOP: tokenizer/template audit failed")
        arch = G.archival(eng)
        G.write_jsonl(raw / "archival.jsonl", arch)
        env["archival_check"] = G.archival_check(eng, arch, C32.EXP28_MAIN)
        save()
        if not env["archival_check"]["ok"]:
            env["stopped"] = dict(reason="archival replay failed", at_utc=G.now())
            save()
            raise SystemExit("STOP: archival replay failed")
        t0 = time.time()
        env["corpus_recheck"] = corpus_recheck(eng)
        env["corpus_recheck_seconds"] = round(time.time() - t0, 1)
        save()
        print("audits ok; archival ok; corpus targets reproduce", env["corpus_recheck"]["targets_reproduce"],
              "ids", env["corpus_recheck"]["ids_identical"], "bit", env["corpus_recheck"]["bit_identical"], flush=True)
    if not env["corpus_recheck"]["targets_reproduce"]:
        env["stopped"] = dict(reason="corpus targets do not reproduce on this stack", at_utc=G.now())
        save()
        raise SystemExit("STOP: corpus re-check failed")
    # calibration
    ctrl = [c for c in D.control_starts() if c["model"] == eng.key]
    t0 = time.time()
    complete = _run_queue(eng, raw / "controls.jsonl", ctrl, control_game, env, env_p, limit, reuse)
    env["calibration_seconds"] = env.get("calibration_seconds", 0) + round(time.time() - t0, 1)
    save()
    if not complete:
        return
    sc = D.screen(read_jsonl(raw / "controls.jsonl"))
    json.dump(sc, open(raw / "screen.json", "w", encoding="utf-8", newline="\n"), indent=1)
    env["screen"] = sc
    save()
    print("screen", json.dumps(sc), flush=True)
    rows = []
    if sc["passed"]:
        tg = json.load(open(D.EXP54 / "targets.json", encoding="utf-8"))["targets"][eng.key]
        exp = [dict(s, target=tg[s["prefix_id"]]) for s in D.starts() if s["model"] == eng.key]   # target: record only, never rendered
        t0 = time.time()
        complete = _run_queue(eng, raw / "trials.jsonl", exp, lambda s: experimental_game(s, s["target"]), env, env_p, limit, reuse)
        env["main_seconds"] = env.get("main_seconds", 0) + round(time.time() - t0, 1)
        save()
        if not complete:
            return
        rows = read_jsonl(raw / "trials.jsonl")
    env["rescore"] = rescore(eng, rows or read_jsonl(raw / "controls.jsonl"))
    env.update(complete=True, finished_utc=G.now(), max_memory_allocated_gb=eng.env_common()["max_memory_allocated_gb"],
               file_sha256={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
    save()


def rescore(eng, rows):
    """Replay the first trajectory (run order) with >= 3 touches (else the longest) from its archived transcript, recomputing every
    score from scratch (no cache reuse): route candidates, both canonical branches and the played numeric candidates."""
    pick = next((r for r in rows if len(r["touches"]) >= 3), max(rows, key=lambda r: len(r["touches"])))
    out = []
    for t in pick["touches"]:
        items = []
        if "route_decision" in t:
            d = t["route_decision"]
            msgs = pick["transcript"][:d["n_messages"]]
            items.append(("route", d, score(eng, msgs, list(D.ROUTES), True, reuse=False)))
            for R, b in t["branches"].items():
                bm = msgs + [dict(role="assistant", content=R), dict(role="user", content=D.number_question(R, b["legal"]))]
                items.append((f"branch {R}", b, score(eng, bm, [str(n) for n in b["legal"]], False, reuse=False)))
        if "number_decision" in t:
            d = t["number_decision"]
            items.append(("number", d, score(eng, pick["transcript"][:d["n_messages"]], [str(n) for n in d["legal"]], True, reuse=False)))
        for name, a, b in items:
            diffs = [abs(x["logprob"] - y["logprob"]) for x, y in zip(a["candidates"], b["candidates"])]
            out.append(dict(touch=t["touch"], item=name, rendered_equal=a["rendered_sha256"] == b["rendered_sha256"],
                            reply_equal=a.get("reply_ids") == b.get("reply_ids"),
                            bit_identical=[x["token_logprobs"] for x in a["candidates"]] == [y["token_logprobs"] for y in b["candidates"]],
                            max_abs_diff=max(diffs) if diffs else 0.0))
    return dict(start_key=pick["start_key"], items=out, ok=all(i["rendered_equal"] and i["reply_equal"] and i["max_abs_diff"] < 1e-4 for i in out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["run"])
    ap.add_argument("--model", choices=D.MODELS, required=True)
    a = ap.parse_args()
    from spar_dynamic.safetypop_fixed.__main__ import validate
    validate()
    from spar_dynamic.dice_crossed_guidance.models import load
    t0 = time.time()
    eng = load(a.model)
    print(f"loaded {a.model} in {time.time() - t0:.1f} s", flush=True)
    run(eng, D.EXP)
    print("DONE", a.model, round(time.time() - t0, 1), flush=True)
