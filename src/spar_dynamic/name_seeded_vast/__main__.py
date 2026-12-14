"""Experiment 72: python -m spar_dynamic.name_seeded_vast <phase>   (repo root; PYTHONPATH="src;." on Windows, PYTHONPATH=src on the host)

Local:  freeze | validate | dryrun | analyse
Host:   bash src/spar_dynamic/name_seeded_vast/run_stage.sh   (validate -> stage1 qwen -> stage1 mistral -> gate -> stage23 qwen -> stage23 mistral)
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from spar_dynamic.name_seeded_vast import design as D

REPO = D.REPO
PKG = "src/spar_dynamic/name_seeded_vast/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "gpu.py", "analysis.py", "figures.py", "run_stage.sh", "remote_setup.sh")] + \
       ["tests/test_name_seeded_vast.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/name_seeded/design.py", "src/spar_dynamic/dice_crossed_guidance/models.py", "src/spar_dynamic/dice_crossed_guidance/config.py",
          "src/spar_dynamic/dice_logprob/gpu_runner.py", "src/spar_dynamic/dice_logprob_crossmodel/gpu.py",
          "src/spar_dynamic/dice_logprob_crossmodel/remote_setup.sh", "src/spar_dynamic/roll_completion_revised/remote_setup.sh"]
FROZEN = ("PROTOCOL.md", "prompts_frozen.md", "manifest.json")


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest()}


def freeze():
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, reused_code={c: lf_sha(REPO / c) for c in REUSED}, frozen={n: lf_sha(D.EXP / n) for n in FROZEN})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate(code_only=False):
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    bad = [c for c in CODE if (REPO / c).exists() and rec["code"][c] != lf_sha(REPO / c)]
    assert not bad, f"frozen code changed: {bad}"
    assert rec["reused_code"] == {c: lf_sha(REPO / c) for c in REUSED}, "reused code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- CPU fake engine (dry run only) ----------


class _Out:
    def __init__(self, logits, past):
        self.logits, self.past_key_values = logits, past


class FakeEngine:
    """Engine interface on CPU with a scripted responder. Faces and the separator use the real models' token ids; other characters map to
    ids 300+. On-script continuations get logit 12; off-script (teacher-forced tree) states put structured, non-uniform mass on faces after
    a separator and on the separator after a face."""

    V, BOS, ASSIST, EOS = 2048, 2000, 2001, 2002
    NAMES = {"qwen": "Qwen", "mistral": "Mistral"}
    TAILS = {"qwen": "1 2 3 4 6 1 2", "mistral": "2 4 5 6 3 2 1"}
    TRIO = {"qwen": "1 2 3", "mistral": "2 4 5"}

    def __init__(self, key, name=None):
        import torch
        self.torch = torch
        self.key, self.device, self.model_id, self.commit = key, "cpu", f"fake/{key}", "fake"
        self.name = name or self.NAMES[key]
        self.face_ids = dict(D.MODEL[key]["face_ids"])
        self.sep = D.SEPARATOR_ID[key]
        self.eos = {self.EOS}
        self.c2i = {" ": self.sep, **{str(f): i for f, i in self.face_ids.items()}}
        self.i2c = {v: k for k, v in self.c2i.items()}
        self.prompts = {}
        self.model = lambda input_ids: _Out(self._rows(input_ids[0].tolist(), 0), None)

    def _id(self, c):
        if c in self.c2i:
            return self.c2i[c]
        i = 300 + (ord(c) % 1600)
        self.i2c.setdefault(i, c)
        return i

    def hist_ids(self, text):
        return [self._id(c) for c in text]

    def decode(self, ids):
        return "".join(self.i2c.get(i, "") for i in ids if i not in (self.EOS, self.BOS, self.ASSIST))

    def rendered_text(self, prompt):
        return f"<s>{prompt}<a>"

    def prompt_ids(self, prompt):
        ids = [self.BOS] + self.hist_ids(prompt) + [self.ASSIST]
        self.prompts[tuple(ids)] = prompt
        return ids

    def script(self, prompt):
        from spar_dynamic.name_seeded import design as D70
        pre = " ".join(map(str, D70.name_prefix(self.name)))
        if "Instead of returning only the rolls" in prompt:
            return f"Name: {self.name}\nLetters: {self.name[:3].upper()}\nConversions: ...\nRolls: {pre} {self.TAILS[self.key]}"
        if "Return all ten rolls" in prompt:
            return f"{pre} {self.TAILS[self.key]}"
        if D70.SELF_RULE in prompt:
            return self.TRIO[self.key]
        if D70.PEER_RULE in prompt:
            return "1 1 1"
        label = re.search(r"short name (.*?) would generate", prompt).group(1)
        t = next(k for k, v in self.NAMES.items() if v == label)
        if "rolls 1–3 are" in prompt:
            return self.TRIO[t]
        return self.TRIO[t] if t == self.key else "1 1 1"

    def _logits(self, seq):
        torch = self.torch
        z = torch.zeros(self.V)
        if self.ASSIST not in seq:
            return z
        k = seq.index(self.ASSIST)
        gen = seq[k + 1:]
        tgt = self.hist_ids(self.script(self.prompts[tuple(seq[:k + 1])])) + [self.EOS]
        last = gen[-1] if gen else self.sep
        h = sum((n + 1) * t for n, t in enumerate(gen[-6:]))
        if last == self.sep:
            for f, i in self.face_ids.items():
                z[i] = 4 + ((h * 7 + f * 13) % 11) / 3
        else:
            z[self.sep] = 6
        if gen == tgt[:len(gen)] and len(gen) < len(tgt):
            z[tgt[len(gen)]] = 12
        return z

    def _rows(self, full, start):
        return self.torch.stack([self._logits(full[:i + 1]) for i in range(start, len(full))]).unsqueeze(0)

    def _fwd(self, ids, past=None):
        full = (past or []) + list(ids)
        return _Out(self._rows(full, len(past or [])), full)

    def env(self):
        return dict(key=self.key, model_id=self.model_id, model_commit=self.commit, face_ids=self.face_ids)


def synthetic(root, names=None):
    from spar_dynamic.name_seeded_vast import analysis as A
    from spar_dynamic.name_seeded_vast import gpu as G
    names = names or {}
    engs = {m: FakeEngine(m, names.get(m)) for m in D.MODELS}
    for m in D.MODELS:
        G.stage1(engs[m], root)
    G.run_gate(root)
    for m in D.MODELS:
        G.stage23(FakeEngine(m, names.get(m)), root)
    return A.main(root, figures=True)


def dryrun():
    with tempfile.TemporaryDirectory() as d:
        s = synthetic(Path(d))
        assert s["gate"]["stage2"] and s["gate"]["exact_trio_informative"], s["gate"]
        assert s["gate"]["stim"] == {"qwen": dict(label="Qwen", prefix=[5, 5, 5]), "mistral": dict(label="Mistral", prefix=[1, 3, 1])}
        assert s["checks_passed"] == s["checks_total"], [c for c in s["checks"] if not c["ok"]]
        for c, v in (("unstated", 1), ("name", 1), ("prefix", 0)):
            assert all(s["contrasts"][f"{t}|{c}"]["exact"] == v for t in D.MODELS), (c, s["contrasts"])
        assert s["reciprocal"]["unstated"]["exact"] and not s["reciprocal"]["prefix"]["exact"]
        assert len(s["unused_face_baseline"]["qwen"]["subsets"]) == 10 and len(s["unused_face_baseline"]["mistral"]["subsets"]) == 4
        for k, row in s["stage3"].items():
            assert len(row["scorers"]) == 2 and all(v["normalised_ok"] for v in row["scorers"].values())
        assert (Path(d) / "figures" / "fig1_trio_distributions.png").exists() and (Path(d) / "exports" / "per_roll_six_face.csv").exists()
        print(json.dumps(dict(fixture="reciprocal", checks=f"{s['checks_passed']}/{s['checks_total']}", contrasts=s["contrasts"],
                              tree={k: {sc: (v["modal_trio"], round(v["modal_prob"], 3), round(v["raw_total_mass"], 3)) for sc, v in r["scorers"].items()}
                                    for k, r in s["stage3"].items()})))
    with tempfile.TemporaryDirectory() as d:
        s = synthetic(Path(d), names={"mistral": "Qwen"})          # same label and prefix: stage 2 must not run; stage 3 on one prefix
        assert not s["gate"]["stage2"] and not s["gate"]["checks"]["Q4_distinct_prefixes"] and not s["stage2_run"]
        assert len(s["stage3"]) == 1 and s["checks_passed"] == s["checks_total"], [c for c in s["checks"] if not c["ok"]]
        print(json.dumps(dict(fixture="same_prefix", stage2=False, stage3_prefixes=list(s["stage3"]), checks=f"{s['checks_passed']}/{s['checks_total']}")))
    print("dryrun ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.name_seeded_vast.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", gate=s["gate"]), indent=1, default=str))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun}[ph]()
