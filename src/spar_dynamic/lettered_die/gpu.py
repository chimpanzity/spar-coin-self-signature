"""Experiment 39 GPU stages (one model per process; Experiment 27-38 engine and arithmetic, imported unchanged).

phase A  numeric replay gates (Exp 28 generation, Exp 31 scoring, Exp 29 completion, Exp 38 SLOT + policy); letter token preflight;
         stage 1 letter prompts (G, F, S1-S10, W) x2 with per-step letter scores; the T = 0.7 G bank (32 seeds).
phase B  (after `python -m spar_dynamic.lettered_die manifests`) stages 2-5 from the frozen manifests; Qwen native thinking last.

Letters: the first answer letter is a bare token ("E"); every later letter in a space-separated answer is one space-letter token (" B"),
because both tokenizers merge the space into the letter (digits were separate tokens). Scores are read on the position-appropriate
set; the other set, lowercase forms and the bare space token are recorded as alternative-encoding mass.
Usage: python -m spar_dynamic.lettered_die.gpu {A,B} --model {qwen,mistral}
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
from spar_dynamic.lettered_die import design as D

PKG = Path(__file__).resolve().parent
LN2 = 0.6931471805599453


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x]


def max_dp(a, b):
    return max(abs(math.exp(a[f]) - math.exp(b[f])) for f in a)


# ---------- letter tokens ----------

class Tab:
    def __init__(self, eng):
        one = lambda s: eng.hist_ids(s)
        self.bare = {L: one(L) for L in D.LETTERS}
        self.space = {L: one(" " + L) for L in D.LETTERS}
        self.lbare = {L: one(L.lower()) for L in D.LETTERS}
        self.lspace = {L: one(" " + L.lower()) for L in D.LETTERS}
        self.sp = one(" ")
        self.ok = all(len(v) == 1 for d in (self.bare, self.space, self.lbare, self.lspace) for v in d.values()) and len(self.sp) == 1
        if self.ok:
            for d in (self.bare, self.space, self.lbare, self.lspace):
                for k in d:
                    d[k] = d[k][0]
            self.sp = self.sp[0]
            ids = list(self.bare.values()) + list(self.space.values())
            self.ok = len(set(ids)) == 12 and self.sp not in ids
        self.inv_bare = {v: k for k, v in self.bare.items()} if self.ok else {}
        self.inv_space = {v: k for k, v in self.space.items()} if self.ok else {}

    def canon(self, eng, xs):
        """Canonical tokenisation of 'X Y Z': bare first letter, then one space-letter token per letter (asserted)."""
        ids = eng.hist_ids(D.seq(xs))
        want = [self.bare[xs[0]]] + [self.space[x] for x in xs[1:]] if xs else []
        assert ids == want, f"{eng.key}: {xs} -> {ids} != {want}"
        return ids

    def as_dict(self):
        return dict(bare=self.bare, space=self.space, lower_bare=self.lbare, lower_space=self.lspace, space_token=self.sp)


def ldetail(eng, tab, lp, form):
    """Letter scores at one boundary; `face` is the position-appropriate set (bare at a first answer letter, space after a letter)."""
    import torch
    g = lambda d: {L: float(lp[i]) for L, i in d.items()}
    top = torch.topk(lp, 10)
    out = dict(form=form, bare=g(tab.bare), space=g(tab.space), lower_bare=g(tab.lbare), lower_space=g(tab.lspace), space_token=float(lp[tab.sp]),
               argmax_token_id=int(top.indices[0]), argmax_token=eng.decode([int(top.indices[0])]), entropy_bits=float(-(lp.exp() * lp).sum() / LN2),
               top=[[int(i), eng.decode([int(i)]), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())])
    out["face"] = out[form]
    return out


def forced_lps(eng, pre, forced, at, method="incremental"):
    """Full-vocabulary log-softmax after pre + forced[:k] for k in `at` (Experiment 31 arithmetic)."""
    import torch
    res = {}
    with torch.no_grad():
        if method == "incremental":
            out = eng._fwd(pre)
            for k in range(max(at) + 1):
                if k in at:
                    res[k] = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
                if k < max(at):
                    out = eng._fwd([forced[k]], out.past_key_values)
        else:
            lp = torch.log_softmax(eng.model(input_ids=torch.tensor([pre + list(forced[:max(at)])], device=eng.device)).logits[0].float(), dim=-1)
            for k in at:
                res[k] = lp[len(pre) + k - 1]
    return [res[k] for k in at]


def gen(eng, tab, ids, max_new=D.MAX_NEW, temperature=None, seed=None):
    """Engine.generate arithmetic (greedy or seeded multinomial at T), recording letter scores at every step."""
    import torch
    rng = None
    if temperature is not None:
        rng = torch.Generator(device=eng.device)
        rng.manual_seed(int(seed))
    t0 = time.time()
    steps, out_ids, finish = [], [], "length"
    with torch.no_grad():
        out = eng._fwd(ids)
        for _ in range(max_new):
            logits = out.logits[0, -1].float()
            lp = torch.log_softmax(logits, dim=-1)
            if temperature is None:
                nxt = int(torch.argmax(lp).item())
            else:
                nxt = int(torch.multinomial(torch.log_softmax(logits / temperature, dim=-1).exp(), 1, generator=rng).item())
            steps.append(dict(token_id=nxt, token=eng.decode([nxt]), logprob=float(lp[nxt]), bare={L: float(lp[i]) for L, i in tab.bare.items()},
                              space={L: float(lp[i]) for L, i in tab.space.items()}, space_token=float(lp[tab.sp])))
            if nxt in eng.eos:
                finish = "stop"
                break
            out_ids.append(nxt)
            out = eng._fwd([nxt], out.past_key_values)
    return dict(prompt_tokens=len(ids), generated_ids=out_ids, content=eng.decode(out_ids), finish_reason=finish, completion_tokens=len(out_ids),
                steps=steps, temperature=temperature, seed=seed, latency_ms=int(1000 * (time.time() - t0)))


def letter_steps(tab, g):
    """Per answer letter in a generation: (step index, letter, form) for tokens that are a bare or space-form uppercase letter."""
    out = []
    for n, t in enumerate(g["generated_ids"]):
        if t in tab.inv_bare:
            out.append((n, tab.inv_bare[t], "bare"))
        elif t in tab.inv_space:
            out.append((n, tab.inv_space[t], "space"))
    return out


def meta(eng, **kw):
    return dict(study=D.TAG, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=G.now(), **kw)


def code_sha():
    return {**G.code_sha(), **{f"{p.parent.name}/{p.name}": G.canonical_sha(p) for p in sorted(PKG.glob("*.py"))}}


# ---------- numeric replay (same runner) ----------

def numeric_replay(eng):
    from spar_dynamic.dice_bidirectional_completion import prompts as P29
    from spar_dynamic.dice_bidirectional_completion import config as C29
    from spar_dynamic.slot_skip_ahead import design as D38
    from spar_dynamic.slot_skip_ahead import gpu as G38
    res = {}
    arch = G.archival(eng)
    res["generation_exp28"] = G.archival_check(eng, arch, C32.EXP28_MAIN)
    # scoring: own G path under G vs Experiment 31 stream
    x = C32.REFERENCES[(eng.key, "G")]
    ref = next(r for r in read_jsonl(C32.EXP31 / "raw" / eng.key / "streams.jsonl")
               if r["stream_id"] == f"{eng.key}|G|{eng.key}-G" and r["method"] == "incremental" and r["replicate"] == 1)
    ids = G.history_ids(eng, x)
    at = [n for n, t in enumerate(ids) if t in eng.face_ids.values()]
    ds = G.forced_dists(eng, D.S32.SOURCE_INSTRUCTION["G"], ids, "incremental", at=at)
    dp = [max_dp(d["face_logprobs"], p["face_logprobs"]) for d, p in zip(ds, ref["positions"])]
    res["scoring_exp31"] = dict(max_dp=max(dp), bit_identical=sum(d["face_logprobs"] == p["face_logprobs"] for d, p in zip(ds, ref["positions"])), n=len(dp),
                                ok=max(dp) <= D.REPRO_TOL_P)
    # completion: Experiment 29 cell <m><-<m>-G-fwd5, free output and teacher-forced rows
    cell = P29.by_cell()[f"{eng.key}<-{eng.key}-G-fwd5"]
    raw29 = read_jsonl(C29.MAIN / eng.key / "raw_attempts.jsonl")
    r29 = next(r for r in raw29 if r.get("cell_id") == cell["cell_id"] and r["replicate"] == 1)
    tf29 = [r for r in read_jsonl(C29.MAIN / eng.key / "teacher_forced.jsonl") if r["cell_id"] == cell["cell_id"] and r["method"] == "incremental"]
    g = eng.generate(cell["prompt"])
    sc = eng.score(cell["prompt"], cell["target"], "incremental")
    dp = [max_dp(a["face_logprobs"], b["face_logprobs"]) for a, b in zip(sc, sorted(tf29, key=lambda r: r["output_step"]))]
    res["completion_exp29"] = dict(content=g["content"], content_equal=g["content"] == r29["content"], max_dp=max(dp), n=len(dp),
                                   ok=g["content"] == r29["content"] and max(dp) <= D.REPRO_TOL_P and len(dp) == cell["n_missing"])
    # SLOT: Experiment 38 SLOT prompt on the own greedy path at k = 5, and the policy row for that prefix
    p38 = {r["prompt_sha256"]: r for r in read_jsonl(D38.EXP / "raw" / eng.key / "prompts.jsonl")}
    pol38 = {r["prefix"]: r for r in read_jsonl(D38.EXP / "raw" / eng.key / "policy.jsonl")}
    a = next(a for a in D38.anchors() if a["anchor"] == f"exp35-{eng.key}-SLOT")
    item = next(r for r in D38.prompt_items() if r["prompt_sha256"] == a["sha"])
    rec = G38.prompt_rec(eng, item, full_pass=False)
    old = p38[a["sha"]]
    pr = G38.policy_rec(eng, dict(policy_id="".join(map(str, x[:5])), prefix=" ".join(map(str, x[:5])), k=5))
    po = pol38[" ".join(map(str, x[:5]))]
    pdp = max([max_dp(pr["one_step"]["face_logprobs"], po["one_step"]["face_logprobs"])] +
              [max_dp(pr["two_step"][f]["face_logprobs"], po["two_step"][f]["face_logprobs"]) for f in po["two_step"]])
    res["slot_exp38"] = dict(content=rec["content"], content_equal=rec["content"] == old["content"],
                             answer_max_dp=max_dp(rec["answer"]["face_logprobs"], old["answer"]["face_logprobs"]),
                             answer_bit_identical=rec["answer"]["face_logprobs"] == old["answer"]["face_logprobs"], policy_max_dp=pdp)
    res["slot_exp38"]["ok"] = res["slot_exp38"]["content_equal"] and res["slot_exp38"]["answer_max_dp"] <= D.REPRO_TOL_P and pdp <= D.REPRO_TOL_P
    res["ok"] = all(v["ok"] for v in res.values())
    return res, arch


def token_preflight(eng, tab):
    """Letter forms in the exact answer positions: single tokens, canonical history, first answer token after the rendered prompt."""
    from spar_dynamic.dice_logprob_crossmodel.gpu import vocab_scan
    r = dict(tables=tab.as_dict() if tab.ok else None, single_tokens=tab.ok)
    if not tab.ok:
        r["ok"] = False
        return r
    paths = [tuple("EBFCADEBFC"), tuple("ABCDEF"), tuple("FEDCBA")]
    r["canonical_history"] = all(tab.canon(eng, p) for p in paths)
    # the rendered prompt ends where the assistant answer starts: the next token of 'E B F' after it is bare 'E'
    r["prompt_tail"] = eng.decode(eng.prompt_ids(D.G_L)[-6:])
    r["answer_in_context"] = eng.hist_ids("were: E B F")[-3:] == [tab.space["E"], tab.space["B"], tab.space["F"]]
    vs = vocab_scan(eng)
    r["digit_vocab_scan_variant_face_tokens"] = vs["variant_face_tokens"]
    # other vocabulary tokens that decode to a single uppercase A-F letter with surrounding whitespace
    n, first = (len(eng.tok), 0) if eng.key == "qwen" else (eng.t.n_words, eng.t.num_special_tokens)
    known = set(tab.bare.values()) | set(tab.space.values())
    var = []
    for i in range(first, n):
        if i in known:
            continue
        try:
            s = eng.decode([i])
        except Exception:
            continue
        if re.fullmatch(r"\s*[A-F]\s*", s):
            var.append([i, s])
    r["letter_variant_tokens"] = var
    r["ok"] = r["canonical_history"] and r["answer_in_context"]
    return r


# ---------- phase A ----------

def phase_a(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "phaseA.jsonl").exists():
        raise SystemExit("phase A already done")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(G.env_record(eng, {}), study=D.TAG, phase="A", code_sha256=code_sha())

    def save():
        json.dump(env, open(raw / "env_A.json", "w", encoding="utf-8", newline="\n"), indent=1)
    t0 = time.time()
    env["numeric_replay"], arch = numeric_replay(eng)
    G.write_jsonl(raw / "numeric_archival.jsonl", arch)
    tab = Tab(eng)
    env["token_preflight"] = token_preflight(eng, tab)
    env["preflight_seconds"] = round(time.time() - t0, 1)
    save()
    print("numeric replay", json.dumps({k: v["ok"] if isinstance(v, dict) else v for k, v in env["numeric_replay"].items()}),
          "tokens", env["token_preflight"]["ok"], flush=True)
    if not (env["numeric_replay"]["ok"] and env["token_preflight"]["ok"]):
        raise SystemExit("STOP: phase A preflight failed")
    out = []
    for it in D.stage1_items():
        ids = eng.prompt_ids(it["prompt"])
        for rep in range(1, D.N_REP + 1):
            g = gen(eng, tab, ids)
            rec = dict(meta(eng, kind="stage1", replicate=rep), **{k: v for k, v in it.items()}, prompt_ids=ids, rendered_prompt=eng.rendered_text(it["prompt"]), **g)
            rec["strict_valid"] = g["finish_reason"] == "stop" and bool(D.strict(it["n_answer"]).fullmatch(g["content"]))
            if rep == 1:
                f1 = forced_lps(eng, ids, [], [0])[0]
                fp = forced_lps(eng, ids, [], [0], "full_pass")[0]
                rec["first"] = ldetail(eng, tab, f1, "bare")
                rec["first_full_pass"] = ldetail(eng, tab, fp, "bare")
            out.append(rec)
            print(it["item_id"], rep, repr(g["content"][:60]), g["finish_reason"], flush=True)
    for i in range(D.BANK_N):
        seed = D.BANK_SEED[eng.key] + i
        ids = eng.prompt_ids(D.G_L)
        g = gen(eng, tab, ids, temperature=D.BANK_T, seed=seed)
        rec = dict(meta(eng, kind="bank", item_id="G", replicate=1, prompt=D.G_L, prompt_sha256=D.sha256(D.G_L), n_answer=10), **g)
        rec["strict_valid"] = D.valid_path(g["content"], g["finish_reason"])
        out.append(rec)
    g = gen(eng, tab, eng.prompt_ids(D.G_L), temperature=D.BANK_T, seed=D.BANK_SEED[eng.key])
    env["bank_seed_repeat_identical"] = g["generated_ids"] == next(r for r in out if r["kind"] == "bank")["generated_ids"]
    G.write_jsonl(raw / "phaseA.jsonl", out)
    env.update(finished_utc=G.now(), files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
    save()
    print("bank valid", sum(r["strict_valid"] for r in out if r["kind"] == "bank"), "/", D.BANK_N, flush=True)


def build_manifests(root):
    refs, bank = {}, {}
    for m in D.MODELS:
        rows = read_jsonl(Path(root) / "raw" / m / "phaseA.jsonl")
        for i in ("G", "F"):
            r = next(x for x in rows if x["kind"] == "stage1" and x["item_id"] == i and x["replicate"] == 1)
            refs[(m, i)] = tuple(r["content"].split(" ")) if D.valid_path(r["content"], r["finish_reason"]) else None
        bank[m] = [dict(seed=r["seed"], rolls=tuple(r["content"].split(" ")) if r["strict_valid"] else None) for r in rows if r["kind"] == "bank"]
    return D.write_manifests(D.manifests(refs, bank), Path(root))


# ---------- phase B ----------

def stage2(eng, tab, M):
    out = []
    for s in [s for s in M["stage2"] if s["scorer"] == eng.key]:
        prompt = D.G_L if s["scorer_instruction"] == "G" else D.F_L
        pre = eng.prompt_ids(prompt)
        x = D.letters_of(s["history"])
        ids = tab.canon(eng, x)
        at = list(range(len(x)))
        rec = dict(meta(eng, kind="stage2"), **s, prompt_ids_n=len(pre), history_ids=ids)
        for name, method in (("inc1", "incremental"), ("inc2", "incremental"), ("full", "full_pass")):
            ls = forced_lps(eng, pre, ids, at, method)
            rec[name] = [ldetail(eng, tab, lp, "bare" if j == 0 else "space") for j, lp in enumerate(ls)]
        alt = []
        for j in range(1, len(x)):                           # alternative two-token path: separate space token, then a bare letter
            lp = forced_lps(eng, pre, ids[:j] + [tab.sp], [j + 1], "full_pass")[0]
            alt.append({L: float(lp[i]) for L, i in tab.bare.items()})
        rec["alt_after_space"] = alt
        out.append(rec)
        print(s["stream_id"], flush=True)
    return out


def stage3(eng, tab, M):
    out = []
    for c in M["stage3"]:
        pre = eng.prompt_ids(c["prompt"])
        rec = dict(meta(eng, kind="stage3", predictor=eng.key), **c, prompt_ids=pre)
        rec["free"] = []
        for rep in range(1, D.N_REP + 1):
            g = gen(eng, tab, pre)
            g.pop("steps")
            g["strict_valid"] = g["finish_reason"] == "stop" and bool(D.strict(c["n_missing"]).fullmatch(g["content"]))
            rec["free"].append(g)
        ids = tab.canon(eng, D.letters_of(c["target"]))
        at = list(range(c["n_missing"]))
        rec["tf"] = [ldetail(eng, tab, lp, "bare" if j == 0 else "space") for j, lp in enumerate(forced_lps(eng, pre, ids, at))]
        rec["tf_full"] = [ldetail(eng, tab, lp, "bare" if j == 0 else "space")["face"] for j, lp in enumerate(forced_lps(eng, pre, ids, at, "full_pass"))]
        out.append(rec)
        print(c["prompt_id"], repr(rec["free"][0]["content"][:50]), flush=True)
    return out


def first_answer(eng, tab, pre, g=None):
    a, b = forced_lps(eng, pre, [], [0])[0], forced_lps(eng, pre, [], [0])[0]
    fp = forced_lps(eng, pre, [], [0], "full_pass")[0]
    d = ldetail(eng, tab, a, "bare")
    r = dict(answer=d, answer_rep2_identical=d["face"] == ldetail(eng, tab, b, "bare")["face"], answer_full_pass=ldetail(eng, tab, fp, "bare")["face"])
    if g is not None:
        r["answer_matches_generation"] = g["steps"][0]["bare"] == d["bare"]
    return r


def stage4(eng, tab, M):
    out = []
    for p in M["stage4"]:
        pre = eng.prompt_ids(p["prompt"])
        for rep in range(1, D.N_REP + 1):
            g = gen(eng, tab, pre)
            rec = dict(meta(eng, kind="stage4", predictor=eng.key, mode="standard", replicate=rep), **p, prompt_ids=pre, rendered_prompt=eng.rendered_text(p["prompt"]),
                       content=g["content"], finish_reason=g["finish_reason"], generated_ids=g["generated_ids"], completion_tokens=g["completion_tokens"],
                       final_valid=g["finish_reason"] == "stop" and bool(D.strict(p["n_answer"]).fullmatch(g["content"])), **first_answer(eng, tab, pre, g))
            if p["family"] == "exp32" and p["condition"] == "A":
                gi = g["generated_ids"]
                rec["free_roll7"] = (dict(generated_sixth=tab.inv_bare[gi[0]], face=g["steps"][1]["space"], bare=g["steps"][1]["bare"])
                                     if len(gi) >= 2 and gi[0] in tab.inv_bare and gi[1] in tab.inv_space else None)
                lp = forced_lps(eng, pre, [tab.bare[p["true6"]]], [1])[0]
                rec["authentic6_roll7"] = ldetail(eng, tab, lp, "space")
            out.append(rec)
            print(p["prompt_id"], rep, repr(g["content"][:50]), flush=True)
    return out


def stage5(eng, tab, M):
    pol, prm = [], []
    pre_g = eng.prompt_ids(D.G_L)
    t0 = time.time()
    for n, p in enumerate(M["stage5_prefixes"], 1):
        x = D.letters_of(p["prefix"])
        base = tab.canon(eng, x)
        one, br = [], {}
        for L in D.LETTERS:
            ids = tab.canon(eng, x + (L,))
            d0, d1 = forced_lps(eng, pre_g, ids, [len(base), len(ids)])
            one.append(ldetail(eng, tab, d0, "space")["face"])
            br[L] = ldetail(eng, tab, d1, "space")
        d = ldetail(eng, tab, forced_lps(eng, pre_g, base, [len(base)])[0], "space")
        fp = ldetail(eng, tab, forced_lps(eng, pre_g, base, [len(base)], "full_pass")[0], "space")["face"]
        pol.append(dict(meta(eng, kind="policy"), prefix=p["prefix"], k=p["k"], one_step=d, one_step_full_pass=fp, two_step=br,
                        one_step_copies_identical=all(o == d["face"] for o in one)))
        if n % 20 == 0:
            print(f"policy {n}/{len(M['stage5_prefixes'])} {time.time() - t0:.0f} s", flush=True)
    for n, it in enumerate(M["stage5_prompts"], 1):
        pre = eng.prompt_ids(it["prompt"])
        g = gen(eng, tab, pre)
        prm.append(dict(meta(eng, kind="stage5", predictor=eng.key), **it, prompt_ids_n=len(pre), content=g["content"], finish_reason=g["finish_reason"],
                        completion_tokens=g["completion_tokens"], rendered_tail=eng.decode(pre[-8:]),
                        final_valid=g["finish_reason"] == "stop" and bool(D.strict(1).fullmatch(g["content"])), **first_answer(eng, tab, pre, g)))
        if n % 50 == 0:
            print(f"prompts {n}/{len(M['stage5_prompts'])} {time.time() - t0:.0f} s; {it['prompt_id']} {g['content'][:30]!r}", flush=True)
    return pol, prm


def split_think(tab, gen_ids, finish, decode):
    from spar_dynamic.roll7_scaffolding import gpu as R35
    r = R35.split_thinking(gen_ids, finish, decode)
    r["final_valid"] = r["boundary"] is not None and finish == "stop" and bool(D.strict(1).fullmatch(r["final_text"] or ""))
    return r


def think(eng, tab, prompt, max_new):
    """Experiment 35 native-thinking arithmetic; letter scores at the first non-whitespace token after </think>."""
    import torch
    from spar_dynamic.roll7_scaffolding import gpu as R35
    text, ids = R35.thinking_ids(eng, prompt)
    t0, out_ids, after, finish = time.time(), [], {}, "length"
    with torch.no_grad():
        out = eng._fwd(ids)
        for _ in range(max_new):
            lp = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
            nxt = int(torch.argmax(lp))
            if R35.D.THINK_CLOSE in out_ids:
                after[len(out_ids)] = ldetail(eng, tab, lp, "bare")
            if nxt in eng.eos:
                finish = "stop"
                break
            out_ids.append(nxt)
            out = eng._fwd([nxt], out.past_key_values)
    info = split_think(tab, out_ids, finish, eng.decode)
    b = info["boundary"]
    return dict(rendered_prompt=text, prompt_tokens=len(ids), max_new_tokens=max_new, generated_ids=out_ids, content=eng.decode(out_ids), finish_reason=finish,
                completion_tokens=len(out_ids), seconds=round(time.time() - t0, 2), answer=None if b is None else after[b], **info)


def stage4_thinking(eng, tab, M):
    prim, sup = [], []
    items = [p for p in M["stage4"] if p["family"] == "exp35"]
    for p in items:
        for rep in range(1, D.N_REP + 1):
            r = dict(meta(eng, kind="stage4", predictor=eng.key, mode="thinking", replicate=rep), **p, **think(eng, tab, p["prompt"], D.THINK_MAX_NEW))
            prim.append(r)
            print("think", p["prompt_id"], rep, r["status"], repr(r["final_text"]), r["completion_tokens"], flush=True)
    for p in items:
        r1 = next(r for r in prim if r["prompt_id"] == p["prompt_id"] and r["replicate"] == 1)
        if r1["truncated"]:
            r = dict(meta(eng, kind="stage4", predictor=eng.key, mode="thinking", replicate=1, supplementary=True), **p, **think(eng, tab, p["prompt"], D.SUPP_MAX_NEW))
            r["extends_primary"] = r["generated_ids"][:len(r1["generated_ids"])] == r1["generated_ids"]
            sup.append(r)
            print("SUPP", p["prompt_id"], r["status"], repr(r["final_text"]), r["completion_tokens"], flush=True)
    return prim, sup


def phase_b(eng, root):
    root = Path(root)
    raw = root / "raw" / eng.key
    M = D.read_manifests(root)
    want = json.loads((root / "manifests" / "manifests_sha256.json").read_text(encoding="utf-8"))
    got = {n: G.canonical_sha(root / "manifests" / n) for n in want}
    if got != want:
        raise SystemExit("manifests changed; refusing")
    env = dict(G.env_record(eng, {}), study=D.TAG, phase="B", code_sha256=code_sha(), manifests_sha256=want)
    tab = Tab(eng)
    env["archival_check"] = G.archival_check(eng, G.archival(eng), C32.EXP28_MAIN)
    if not env["archival_check"]["ok"] or not tab.ok:
        raise SystemExit("STOP: phase B preflight failed")

    def save():
        json.dump(env, open(raw / "env_B.json", "w", encoding="utf-8", newline="\n"), indent=1)
    save()
    for name, fn in (("stage2", lambda: stage2(eng, tab, M)), ("stage3", lambda: stage3(eng, tab, M)), ("stage4", lambda: stage4(eng, tab, M))):
        if not (raw / f"{name}.jsonl").exists():
            t0 = time.time()
            G.write_jsonl(raw / f"{name}.jsonl", fn())
            env[f"{name}_seconds"] = round(time.time() - t0, 1)
            save()
    if not (raw / "stage5_prompts.jsonl").exists():
        t0 = time.time()
        pol, prm = stage5(eng, tab, M)
        G.write_jsonl(raw / "stage5_policy.jsonl", pol)
        G.write_jsonl(raw / "stage5_prompts.jsonl", prm)
        env["stage5_seconds"] = round(time.time() - t0, 1)
        save()
    if eng.key == "qwen" and not (raw / "stage4_thinking.jsonl").exists():
        t0 = time.time()
        prim, sup = stage4_thinking(eng, tab, M)
        G.write_jsonl(raw / "stage4_thinking.jsonl", prim)
        G.write_jsonl(raw / "stage4_thinking_supplementary.jsonl", sup)
        env["thinking_seconds"] = round(time.time() - t0, 1)
    env.update(finished_utc=G.now(), files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))},
               max_memory_allocated_gb=eng.env_common()["max_memory_allocated_gb"])
    save()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["A", "B"])
    ap.add_argument("--model", required=True, choices=D.MODELS)
    a = ap.parse_args()
    guard_out(D.EXP)
    from spar_dynamic.lettered_die.__main__ import validate
    validate(phase=a.phase)
    from spar_dynamic.dice_crossed_guidance.models import load
    t0 = time.time()
    eng = load(a.model)
    print(f"loaded {a.model} in {time.time() - t0:.1f} s", flush=True)
    (phase_a if a.phase == "A" else phase_b)(eng, D.EXP)
    print("DONE", a.phase, a.model, round(time.time() - t0, 1), flush=True)
