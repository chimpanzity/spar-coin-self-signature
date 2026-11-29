"""Experiment 40 GPU phases (one checkpoint per process).

S        Qwen/Mistral greedy replay of the archived numeric (Exp. 28) and letter (Exp. 39) G outputs; face token table; the smoke set
         (3 format candidates x 4 arms x 8 seeded samples at T = 0.7).
select   (CPU, after S for all three) the frozen rule in design.select_format; writes raw/selection.json.
C        greedy G per arm, the 32-attempt sampled corpus per arm in the selected format, one seed repeat, and the counts-only extension.

Engine: Experiment 27-39 arithmetic (bf16 weights, fp32 head, prompt prefilled once, one token at a time through the KV cache, sampling
from softmax(logits / T) with a seeded CUDA generator). Qwen and Mistral use the Experiment 27 engine classes unchanged; Llama uses the
same arithmetic with its native chat template.
Usage: python -m spar_dynamic.corpus_pilot.gpu {S,C} --model {qwen,mistral,llama}   |   python -m spar_dynamic.corpus_pilot.gpu select
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from pathlib import Path

from spar_dynamic.corpus_pilot import design as D

PKG = Path(__file__).resolve().parent


def now():
    import datetime as dt
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x]


def write_jsonl(path, rows):
    path = Path(path)
    if path.exists():
        raise SystemExit(f"{path} exists; raw files are written once")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def code_sha():
    base = PKG.parent / "dice_crossed_guidance"
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in sorted(PKG.glob("*.py")) + [base / "models.py", base / "config.py"]}


# ---------- Llama ----------

def git_blob_sha1(path) -> str:
    b = Path(path).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def file_sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def llama_path(download=False):
    from huggingface_hub import snapshot_download
    return snapshot_download(D.LLAMA["mirror"], revision=D.LLAMA["mirror_revision"], allow_patterns=list(D.LLAMA_FILES),
                             max_workers=16, local_files_only=not download)


def verify_llama(path, full=True) -> dict:
    """Sizes and git blob ids of every file against the official revision; sha256 of the weights if `full`."""
    out = {}
    for name, (size, blob, s256) in D.LLAMA_FILES.items():
        p = Path(path) / name
        r = dict(size_ok=p.stat().st_size == size)
        if s256 is None:
            r["blob_ok"] = git_blob_sha1(p) == blob
        elif full:
            r["sha256_ok"] = file_sha256(p) == s256
        out[name] = r
    out["ok"] = all(all(v.values()) for k, v in out.items() if k != "ok")
    return out


class LlamaEngine:
    key = "llama"
    device = "cuda"

    def __init__(self, path=None, model=None, tok=None, device="cuda"):
        import torch
        from spar_dynamic.dice_crossed_guidance import models as M
        M._determinism()
        self.device = device
        if tok is None:
            path = path or llama_path()
            self.verify = verify_llama(path, full=False)
            if not self.verify["ok"]:
                raise SystemExit(f"STOP: Llama files differ from the official revision: {self.verify}")
            from transformers import AutoModelForCausalLM, AutoTokenizer
            tok = AutoTokenizer.from_pretrained(path)
            model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16, device_map=device, attn_implementation="sdpa")
            gc = model.generation_config.eos_token_id
            self.commit = D.LLAMA["revision"]
        else:
            self.verify, gc, self.commit = None, None, "injected-test-model"
        self.model_id = D.LLAMA["model_id"]
        self.tok = tok
        if model is not None:
            model.eval()
            M.fp32_head(model)
        self.model = model
        gc = gc if gc is not None else [tok.eos_token_id]
        self.eos = set(gc if isinstance(gc, list) else [gc]) | {tok.convert_tokens_to_ids("<|eot_id|>")}
        self.face_ids = {}

    def rendered_text(self, prompt):
        return self.tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True)

    def prompt_ids(self, prompt):
        return self.tok(self.rendered_text(prompt), add_special_tokens=False).input_ids

    def hist_ids(self, text):
        return self.tok(text, add_special_tokens=False).input_ids

    def decode(self, ids):
        return self.tok.decode(ids)

    def _fwd(self, ids, past=None):
        import torch
        return self.model(input_ids=torch.tensor([ids], device=self.device), past_key_values=past, use_cache=True)

    def env(self):
        import platform
        import torch
        import transformers
        from spar_dynamic.dice_crossed_guidance.models import _driver
        p = torch.cuda.get_device_properties(0)
        return dict(key=self.key, model_id=self.model_id, model_commit=self.commit, mirror=D.LLAMA["mirror"], mirror_revision=D.LLAMA["mirror_revision"],
                    file_check=self.verify, dtype="bfloat16 weights and activations; lm_head and logits fp32", gpu=p.name,
                    gpu_mem_gb=round(p.total_memory / 2**30, 1), cuda=torch.version.cuda, torch=torch.__version__, transformers=transformers.__version__,
                    python=platform.python_version(), driver=_driver(), eos_ids=sorted(self.eos),
                    chat_template_sha256=hashlib.sha256((self.tok.chat_template or "").encode()).hexdigest(),
                    max_memory_allocated_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2))


def load(key):
    tiny = os.environ.get("SPAR_TINY_MODEL")            # local end-to-end checks only: every key served by a small Qwen
    from spar_dynamic.dice_crossed_guidance import models as M
    if tiny:
        e = M.QwenEngine(model_id=tiny, revision=os.environ["SPAR_TINY_REVISION"])
        e.key = key
        return e
    return LlamaEngine() if key == "llama" else M.load(key)


def env_of(eng):
    e = eng.env() if hasattr(eng, "env") else {}
    import accelerate
    import huggingface_hub
    return dict(e, accelerate=accelerate.__version__, huggingface_hub=huggingface_hub.__version__, code_sha256=code_sha(),
                code_commit=os.environ.get("SPAR_CODE_COMMIT", "unknown"), hourly_usd=os.environ.get("SPAR_HOURLY_USD"),
                tiny_model=os.environ.get("SPAR_TINY_MODEL"), started_utc=now())


# ---------- generation ----------

def candidates(eng, arm):
    """Single-token forms the constrained decoder may use: each face bare and space-prefixed (when one token), and the space token."""
    out = {}
    for s in [x for f in D.FACES[arm] for x in (f, " " + f)] + [" "]:
        ids = eng.hist_ids(s)
        if len(ids) == 1 and eng.decode(ids) == s:
            out[ids[0]] = s
    return out


def gen(eng, ids, temperature=None, seed=None, arm=None, constrained=False, max_new=D.MAX_NEW):
    import torch
    rng = None
    if temperature is not None:
        rng = torch.Generator(device=eng.device)
        rng.manual_seed(int(seed))
    cand = candidates(eng, arm) if constrained else None
    eos = sorted(eng.eos)
    t0 = time.time()
    steps, out_ids, text, finish = [], [], "", "length"
    with torch.no_grad():
        out = eng._fwd(ids)
        for _ in range(max_new):
            logits = out.logits[0, -1].float()
            lp = torch.log_softmax(logits, dim=-1)
            allowed_mass = None
            if constrained:
                allow = [t for t, s in cand.items() if D.prefix_ok(text + s, arm)] + (eos if D.complete(text, arm) else [])
                mask = torch.full_like(logits, float("-inf"))
                mask[allow] = 0.0
                logits = logits + mask
                allowed_mass = float(torch.logsumexp(lp[allow], 0))
            if temperature is None:
                nxt = int(torch.argmax(logits).item())
            else:
                nxt = int(torch.multinomial(torch.softmax(logits / temperature, dim=-1), 1, generator=rng).item())
            top = torch.topk(lp, 5)
            steps.append(dict(token_id=nxt, token=eng.decode([nxt]), logprob=float(lp[nxt]), allowed_logmass=allowed_mass,
                              top5=[[int(i), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())]))
            if nxt in eng.eos:
                finish = "stop"
                break
            out_ids.append(nxt)
            text = eng.decode(out_ids) if not constrained else text + cand[nxt]
            out = eng._fwd([nxt], out.past_key_values)
    content = eng.decode(out_ids)
    return dict(prompt_tokens=len(ids), generated_ids=out_ids, content=content, finish_reason=finish, completion_tokens=len(out_ids),
                steps=steps, latency_ms=int(1000 * (time.time() - t0)))


def run_item(eng, it):
    ids = eng.prompt_ids(it["prompt"])
    g = gen(eng, ids, it["temperature"], it["seed"], it["arm"], it["candidate"] == "constrained")
    r = dict(study=D.TAG, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), **it,
             prompt_sha256=D.sha256(it["prompt"]), rendered_prompt=eng.rendered_text(it["prompt"]), prompt_ids=ids, **g)
    r["valid"] = D.valid(g["content"], g["finish_reason"], it["arm"])
    r["failure"] = D.failure(g["content"], g["finish_reason"], it["arm"])
    r["rolls"] = D.seq(D.rolls(g["content"], g["finish_reason"], it["arm"]) or ()) or None
    return r


# ---------- checks ----------

def exp39_refs():
    from spar_dynamic.lettered_die import design as D39
    out = {}
    for m in ("qwen", "mistral"):
        rows = read_jsonl(D39.EXP / "raw" / m / "phaseA.jsonl")
        out[m] = next(r["content"] for r in rows if r["kind"] == "stage1" and r["item_id"] == "G" and r["replicate"] == 1)
    return out


def replay(eng):
    from spar_dynamic.dice_31_32 import config as C32
    if eng.key not in ("qwen", "mistral") or os.environ.get("SPAR_TINY_MODEL"):
        return dict(applicable=False)
    num = gen(eng, eng.prompt_ids(D.prompt("numeric", "archived")))
    let = gen(eng, eng.prompt_ids(D.prompt("range", "archived")))
    want_num, want_let = D.seq(C32.REFERENCES[(eng.key, "G")]), exp39_refs()[eng.key]
    return dict(applicable=True, numeric=num["content"], numeric_want=want_num, numeric_ok=num["content"] == want_num,
                letter=let["content"], letter_want=want_let, letter_ok=let["content"] == want_let)


def token_table(eng):
    out = {}
    for arm in ("numeric", "range", "noncons"):
        x = D.FACES[arm]
        out[arm] = dict(bare={f: eng.hist_ids(f) for f in x}, space={f: eng.hist_ids(" " + f) for f in x},
                        example=eng.hist_ids(D.seq(x[::-1] + x[:4])), constrained_candidates=len(candidates(eng, arm)))
    out["space"] = eng.hist_ids(" ")
    return out


# ---------- phases ----------

def phase_s(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "smoke.jsonl").exists():
        raise SystemExit("phase S already done")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(env_of(eng), study=D.TAG, phase="S")
    env["replay"] = replay(eng)
    env["token_table"] = token_table(eng)
    env["rendered_example"] = eng.rendered_text(D.prompt("numeric", "revised"))
    print("replay", json.dumps({k: v for k, v in env["replay"].items() if k.endswith("ok")}), flush=True)
    rows = []
    for it in D.smoke_schedule():
        rows.append(run_item(eng, it))
        r = rows[-1]
        print(it["candidate"], it["arm"], it["attempt"], r["valid"], repr(r["content"][:70]), flush=True)
    write_jsonl(raw / "smoke.jsonl", rows)
    env.update(finished_utc=now(), files={"smoke.jsonl": canonical_sha(raw / "smoke.jsonl")})
    json.dump(env, open(raw / "env_S.json", "w", encoding="utf-8", newline="\n"), indent=1)


def select(root):
    rows = [r for m in D.MODELS for r in read_jsonl(Path(root) / "raw" / m / "smoke.jsonl")]
    sel = D.select_format(rows)
    p = Path(root) / "raw" / "selection.json"
    if p.exists():
        raise SystemExit("selection exists")
    p.write_text(json.dumps(dict(sel, timestamp=now()), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(sel, indent=1))
    if sel["chosen"] is None:
        raise SystemExit("STOP: no candidate format reached the smoke criterion")
    return sel


def phase_c(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "corpus.jsonl").exists():
        raise SystemExit("phase C already done")
    cand = json.loads((Path(root) / "raw" / "selection.json").read_text(encoding="utf-8"))["chosen"]
    assert cand in D.CANDIDATES
    env = dict(env_of(eng), study=D.TAG, phase="C", candidate=cand)
    rows = [run_item(eng, it) for it in D.greedy_schedule(cand)]
    for r in rows:
        print("greedy", r["arm"], r["valid"], repr(r["content"][:70]), flush=True)
    for it in D.main_schedule(cand):
        rows.append(run_item(eng, it))
        print(it["arm"], it["split"], it["attempt"], rows[-1]["valid"], repr(rows[-1]["content"][:70]), flush=True)
    first = next(r for r in rows if r["phase"] == "main")
    again = run_item(eng, next(it for it in D.main_schedule(cand) if it["attempt"] == first["attempt"] and it["arm"] == first["arm"]))
    env["seed_repeat_identical"] = again["generated_ids"] == first["generated_ids"]
    env["extension"] = {}
    for arm in D.ARMS:
        base = [r for r in rows if r["phase"] == "main" and r["arm"] == arm]
        c = D.counts(base)
        ext = D.needs_extension(base)
        env["extension"][arm] = dict(counts_before=c, extended=ext)
        if ext:
            for it in D.extension_schedule(cand, arm):
                rows.append(run_item(eng, it))
            env["extension"][arm]["counts_after"] = D.counts([r for r in rows if r["phase"] in ("main", "extension") and r["arm"] == arm])
        print("counts", arm, json.dumps(env["extension"][arm]), flush=True)
    write_jsonl(raw / "corpus.jsonl", rows)
    env.update(finished_utc=now(), files={"corpus.jsonl": canonical_sha(raw / "corpus.jsonl")})
    if hasattr(eng, "env"):
        env["max_memory_allocated_gb_end"] = eng.env().get("max_memory_allocated_gb")
    json.dump(env, open(raw / "env_C.json", "w", encoding="utf-8", newline="\n"), indent=1)
    print("valid", sum(r["valid"] for r in rows if r["phase"] != "greedy"), "/", sum(r["phase"] != "greedy" for r in rows), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["S", "C", "select"])
    ap.add_argument("--model", choices=list(D.MODELS))
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    guard_out(a.root)
    if a.phase == "select":
        select(a.root)
    else:
        e = load(a.model)
        (phase_s if a.phase == "S" else phase_c)(e, a.root)
