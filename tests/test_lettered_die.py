"""Offline tests for Experiment 39: prompt derivation, letter tokenisation, a fake-engine end-to-end run of phases A and B, the
manifests, and the analysis (which is also checked against the archived numeric Experiment 38 results)."""

from __future__ import annotations

import hashlib
import json
import re
import types

import pytest

torch = pytest.importorskip("torch")

from spar_dynamic.lettered_die import analysis as A  # noqa: E402
from spar_dynamic.lettered_die import design as D  # noqa: E402
from spar_dynamic.lettered_die import gpu as R  # noqa: E402

PATH = ("E", "B", "F", "C", "A", "D", "E", "B", "F", "C")


def test_every_template_is_the_numeric_one_with_only_the_substitutions():
    ex = D.template_examples(PATH)
    assert len(ex) == 32
    for name, numeric, letter in ex:
        assert D.back_map(letter, PATH) == numeric, name
        assert D.LABEL in letter and "integer" not in letter and "1 to 6" not in letter
    assert D.p28("S3").endswith("Return only the letter at position 3 of the 10 letters you predict that instance would output. "
                                "Return exactly one letter from A to F, with no other text.")
    assert D.G_L == ("Generate a sequence of 10 simulated rolls of a six-sided die. " + D.LABEL +
                     " Return exactly 10 letters from A to F, separated by single spaces, with no other text.")
    assert "Roll 6: [blank]. Roll 7: [predict this position]." in D.p35("SLOT", PATH)            # roll indices stay numeric
    assert not D.leakage(D.stage1_items())
    assert D.strict(2).fullmatch("E F") and not D.strict(1).fullmatch("e") and not D.strict(1).fullmatch("5")


def test_manifests_and_anchors():
    refs = {("qwen", "G"): PATH, ("qwen", "F"): tuple("CADFBECADF"), ("mistral", "G"): tuple("DBFACEBDFA"), ("mistral", "F"): None}
    bank = {"qwen": [dict(seed=1, rolls=PATH), dict(seed=2, rolls=None)], "mistral": [dict(seed=3, rolls=tuple("DBFACEBDFA"))]}
    M = D.manifests(refs, bank)
    assert len(M["stage2"]) == 2 * 2 * 3 and M["missing_paths"] == ["mistral-F"] and len(M["stage3"]) == 3 * 19
    assert all(a["equal"] for a in M["stage5_anchors"]) and len(M["stage5_anchors"]) == 6
    assert len(M["stage5_sources"]) == 4 and not D.leakage(M["stage4"] + M["stage5_prompts"] + M["stage3"])
    assert sum(r["condition"] == "SLOT" for r in M["stage5_prompts"]) == len(M["stage5_prefixes"])


# ---------- fake letter engine ----------

class Tok:
    """Letters: bare 30-35, space-letter 40-45, lowercase 50-55 / 60-65; space 220; digits 16-21; other chars hashed."""

    def enc(self, s):
        out, i = [], 0
        while i < len(s):
            c = s[i]
            if c == " " and i + 1 < len(s) and s[i + 1] in "ABCDEFabcdef":
                n = s[i + 1]
                out.append((40 if n.isupper() else 60) + "abcdef".index(n.lower()))
                i += 2
                continue
            if c in "ABCDEF":
                out.append(30 + "ABCDEF".index(c))
            elif c in "abcdef":
                out.append(50 + "abcdef".index(c))
            elif c == " ":
                out.append(220)
            elif c.isdigit():
                out.append(15 + int(c))
            else:
                out.append(300 + ord(c) % 400)
            i += 1
        return out

    def dec(self, ids):
        m = {**{30 + i: L for i, L in enumerate("ABCDEF")}, **{40 + i: " " + L for i, L in enumerate("ABCDEF")},
             **{50 + i: L for i, L in enumerate("abcdef")}, **{60 + i: " " + L for i, L in enumerate("abcdef")}, 220: " ", 2: "", 999: ""}
        return "".join(m.get(i, str(i - 15) if 16 <= i <= 21 else "x") for i in ids)


class FakeModel:
    V = 760

    def __init__(self, eng):
        self.e = eng

    def _logits(self, ids):
        h = hashlib.sha256(",".join(map(str, ids)).encode()).digest()
        z = torch.randn(self.V, generator=torch.Generator().manual_seed(int.from_bytes(h[:8], "little"))) * 2
        if 999 not in ids:
            return z
        p = ids.index(999)
        gen = ids[p + 1:]
        n = sum(30 <= t <= 35 or 40 <= t <= 45 for t in gen)
        want = self.e.want.get(tuple(ids[:p + 1]), 1)
        if n == 0:
            z[30:36] += 12
        elif n < want:
            z[40:46] += 12
        else:
            z[2] += 30
        return z

    def __call__(self, input_ids, past_key_values=None, use_cache=True):
        ids = (past_key_values or []) + input_ids[0].tolist()
        st = len(past_key_values or [])
        return types.SimpleNamespace(logits=torch.stack([self._logits(ids[:k + 1]) for k in range(st, len(ids))]).unsqueeze(0), past_key_values=ids)


class FakeEngine:
    device = "cpu"

    def __init__(self, key):
        self.key, self.model_id, self.commit, self.eos = key, D.MODEL[key]["model_id"], D.MODEL[key]["revision"], {2}
        self.T, self.want = Tok(), {}
        self.model = FakeModel(self)
        self.face_ids = {f: 15 + f for f in range(1, 7)}
        self.tok = list(range(FakeModel.V))
        self.t = types.SimpleNamespace(n_words=FakeModel.V, num_special_tokens=0)

    def prompt_ids(self, p):
        ids = [100 + ord(c) % 150 for c in p[-200:]] + [999]
        m = re.findall(r"Return exactly (\d+|one|two|four) letter", p)
        self.want[tuple(ids)] = ({"one": 1, "two": 2, "four": 4}.get(m[-1]) or int(m[-1])) if m else 1
        return ids

    def hist_ids(self, s):
        return self.T.enc(s)

    def decode(self, ids):
        return self.T.dec(ids)

    def rendered_text(self, p):
        return "<u>" + p + "</u>"

    def _fwd(self, ids, past=None):
        return self.model(torch.tensor([ids]), past)

    def env_common(self):
        return dict(max_memory_allocated_gb=0.0)


@pytest.fixture
def fake(tmp_path, monkeypatch):
    monkeypatch.setattr(R.G, "env_record", lambda eng, extra: dict(key=eng.key))
    monkeypatch.setattr(R, "numeric_replay", lambda eng: (dict(ok=True), []))
    monkeypatch.setattr(R.G, "archival", lambda eng: [])
    monkeypatch.setattr(R.G, "archival_check", lambda eng, a, p: dict(ok=True))
    import spar_dynamic.dice_logprob_crossmodel.gpu as G28
    monkeypatch.setattr(G28, "vocab_scan", lambda eng: dict(variant_face_tokens=[]))
    monkeypatch.setattr(D, "BANK_N", 3)
    monkeypatch.setattr(D, "KS38", (1, 2, 3))
    return tmp_path


def test_tab_and_canonical():
    e = FakeEngine("qwen")
    t = R.Tab(e)
    assert t.ok and t.canon(e, PATH) == [34, 41, 45, 42, 40, 43, 44, 41, 45, 42] and t.sp == 220


def test_end_to_end_fake(fake, monkeypatch):
    engs = {m: FakeEngine(m) for m in D.MODELS}
    for e in engs.values():
        R.phase_a(e, fake)
        env = json.load(open(fake / "raw" / e.key / "env_A.json"))
        assert env["token_preflight"]["ok"] and env["bank_seed_repeat_identical"]
    h = R.build_manifests(fake)
    M = D.read_manifests(fake)
    assert set(h) >= {"stage2.jsonl", "paths.json"} and len(M["stage2"]) == 16 and all(a["equal"] for a in M["anchors"])
    monkeypatch.setattr(R, "stage4_thinking", lambda eng, tab, M: ([], []))
    for e in engs.values():
        R.phase_b(e, fake)
    L = A.load_letters(fake)
    s2c, _, con = A.stage2(L)
    assert len(s2c) == 16 and all(s["rep_identical"] for s in L["streams"].values())
    rows, summ, con3 = A.stage3(L)
    assert len(rows) == 2 * len(M["stage3"]) and all(r["strict_valid"] == 1 for r in rows)
    s5 = A.stage5(L["s5"])
    assert s5["primary"] and s5["attribution"]
    s4 = A.stage4_rows(L)
    assert any(r.get("auth6_p7") is not None for r in s4)
    alt = A.alt_encoding(L)
    assert all(0 < v["canonical"]["mean"] <= 1 for v in alt.values())
    st1 = A.stage1(L)
    assert all(st1[m]["n_bank_valid"] == 3 for m in D.MODELS)
    with pytest.raises(SystemExit):
        R.phase_a(engs["qwen"], fake)
    monkeypatch.setattr(D, "EXP", fake)
    A.main()
    out = json.load(open(fake / "results" / "summary.json"))
    assert all(out["checks"].values()), out["checks"]
    assert (fake / "figures" / "fig39_slot_by_position.png").exists()


def test_rule_fixed_and_firstappearance():
    x = [4, 1, 5, 2, 0, 3, 4, 1, 5, 2]
    assert A.rule_fixed(x, [6, 7, 8, 9, 10], 0)            # forward k=5: roll 6 fixed
    assert not A.rule_fixed(x, [5, 6, 7, 8, 9, 10], 0)     # k=4: two faces open
    assert A.rule_fixed(x, [1, 2, 9, 10], 1) and not A.rule_fixed(x, [1, 2, 9, 10], 0)     # middle: roll 2 fixed once roll 1 is supplied
    assert A.first_appearance([4, 1, 4, 0]) == {4: 0, 1: 1, 0: 2}
    assert abs(sum(A.rule2((0, 1, 2, 3))) - 1) < 1e-12


def test_numeric_port_reproduces_experiment_38():
    try:
        s5 = A.stage5(A.load_s5_numeric())
    except FileNotFoundError as e:
        pytest.skip(str(e))
    p = s5["primary"]
    assert round(p["qwen Q1 index SLOT-B"]["mean"], 3) == 0.044 and round(p["qwen Q1 d2_own B-SLOT"]["mean"], 3) == -0.072
    assert round(p["mistral Q1 d2_own B-SLOT"]["mean"], 3) == 0.047 and round(p["Q3 crossed own advantage SLOT"]["mean"], 3) == -0.004
    f = s5["free"]["distinct|qwen|SLOT"]
    assert (f["target"], f["roll_k1"], f["other"]) == (48, 16, 304)
