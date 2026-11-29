"""Offline tests for Experiment 40: prompt bytes, list orders and schedules, the strict parser, constrained decoding with a fake engine,
the selection and extension rules, rank features, and the matcher on synthetic corpora with and without a planted source signal."""

from __future__ import annotations

import collections
import random
import types

import numpy as np
import pytest

from spar_dynamic.corpus_pilot import analysis as A
from spar_dynamic.corpus_pilot import design as D


# ---------- prompts ----------

def test_archived_prompts_are_the_frozen_originals():
    from spar_dynamic.dice_logprob_crossmodel import prompts as P28
    from spar_dynamic.lettered_die import design as D39
    assert D.prompt("numeric", "archived") == P28.by_id()["G"]["prompt"]
    assert D.prompt("range", "archived") == D39.G_L


def test_revised_and_list_prompts():
    o = D.ORDERS["dev"][0]
    fmt = "Output one line containing exactly ten space-separated outcomes. Output no other text."
    for a in D.ARMS:
        p = D.prompt(a, "revised", o)
        assert p.startswith(D.HEAD + " ") and p.endswith(" " + fmt) and "\n" not in p and p == p.strip()
        assert D.prompt(a, "constrained", o) == p
        low = p.lower()
        assert not any(w in low for w in ("qwen", "mistral", "llama", "permutation", "repeat", "a b c d e f"))
    assert D.prompt("numeric", "revised") == f"{D.HEAD} {fmt}"
    for a in D.LISTED:
        p = D.prompt(a, "archived", o)
        lab = D.list_label(D.displayed(a, o))
        assert lab in p and "from A to F" not in p and "integer" not in p
        assert sorted(lab.split("labeled ")[1].split(", one")[0].replace("and ", "").split(", ")) == sorted(D.FACES[a])
    assert D.displayed("noncons", tuple("DBFACE")) == tuple("TRGKBM")
    assert D.list_label(tuple("DBFACE")) == "The six faces of this die are labeled D, B, F, A, C, and E, one letter per face."


# ---------- orders and schedules ----------

def test_latin_squares_disjoint_and_not_alphabetical():
    allo = [o for v in D.ORDERS.values() for o in v]
    assert len(set(allo)) == 18 and not set(allo) & D._forbidden()
    for v in D.ORDERS.values():
        assert all(sorted(o) == list(D.AF) for o in v)
        assert all(len({o[c] for o in v}) == 6 for c in range(6))
    assert D.ORDERS == D.orders()                      # deterministic


def test_schedules():
    sm = D.smoke_schedule()
    assert len(sm) == 3 * 4 * 8 and len({r["seed"] for r in sm}) == len(sm)
    mn = D.main_schedule("revised")
    assert len(mn) == 4 * 32 and len({(r["arm"], r["seed"]) for r in mn}) == len(mn)
    ext = [x for a in D.ARMS for x in D.extension_schedule("revised", a)]
    assert not {r["seed"] for r in ext} & {r["seed"] for r in mn} and not {r["seed"] for r in mn} & {r["seed"] for r in sm}
    for arm in D.LISTED:
        for s in ("dev", "test"):
            rows = [r for r in mn if r["arm"] == arm and r["split"] == s]
            assert len(rows) == 16 and {r["order_af"] for r in rows} <= {D.seq(o) for o in D.ORDERS[s]}
            c = collections.Counter((p, x) for r in rows for p, x in enumerate(r["order_af"].split()))
            assert len(c) == 36 and max(c.values()) - min(c.values()) <= 1
    a = [r for r in mn if r["arm"] == "noncons"]
    b = [r for r in mn if r["arm"] == "scrambled"]
    assert [r["order_af"] for r in a] == [r["order_af"] for r in b]                 # matched permutations, identical schedule
    assert all(r["split"] == ("dev" if r["attempt"] % 2 == 0 else "test") for r in mn)
    assert {r["prompt"] for r in D.main_schedule("revised")} == {r["prompt"] for r in D.main_schedule("constrained")}


def test_built_files_deterministic():
    assert D.built() == D.built()


# ---------- parser ----------

@pytest.mark.parametrize("content,finish,arm,reason", [
    ("A B D F C E B A F D", "stop", "range", None),
    ("K R B T M G K R B T", "stop", "noncons", None),
    ("1 2 3 4 5 6 1 2 3 4", "stop", "numeric", None),
    ("A B D F C E B A F D\n", "stop", "range", "whitespace"),
    ("A B D F C E B A F D", "length", "range", "no_stop"),
    ("a b d f c e b a f d", "stop", "range", "other_symbol"),
    ("Here is your sequence of 10 simulated die rolls:\n\nC A F B D E A C B F", "stop", "range", "prose"),
    ("A, B, D, F, C, E, B, A, F, D", "stop", "range", "separator"),
    ("A B D F C E B A F", "stop", "range", "wrong_count"),
    ("A B D F C E B A F D C", "stop", "range", "wrong_count"),
    ("A  B D F C E B A F D", "stop", "range", "whitespace"),
    ("1 2 3 4 5 6 1 2 3 4", "stop", "range", "other_symbol"),
    ("A B C D E F A B C D", "stop", "noncons", "other_symbol"),
    ("7 2 3 4 5 6 1 2 3 4", "stop", "numeric", "other_symbol"),
])
def test_parser(content, finish, arm, reason):
    assert D.failure(content, finish, arm) == reason
    assert D.valid(content, finish, arm) == (reason is None)
    assert (D.rolls(content, finish, arm) is None) == (reason is not None)


def test_prefix_rule():
    assert D.prefix_ok("", "range") and D.prefix_ok("A", "range") and D.prefix_ok("A ", "range") and D.prefix_ok("A B", "range")
    assert not D.prefix_ok(" A", "range") and not D.prefix_ok("A  ", "range") and not D.prefix_ok("AB", "range")
    full = "A B C D E F A B C D"
    assert D.complete(full, "range") and D.prefix_ok(full, "range") and not D.prefix_ok(full + " ", "range")
    assert not D.prefix_ok("A", "noncons") and D.prefix_ok("K R", "noncons")


def test_ranks():
    assert D.ranks(tuple("ABDFCEBAFD")) == (1, 2, 3, 4, 5, 6, 2, 1, 4, 3)
    assert D.ranks(tuple("AABCDEFABC")) == (1, 1, 2, 3, 4, 5, 6, 1, 2, 3)
    assert D.perm6(tuple("ABDFCEBAFD")) and not D.perm6(tuple("AABCDEFABC"))


# ---------- rules ----------

def _smoke(valid_fn):
    return [dict(r, model=m, valid=valid_fn(m, r)) for m in D.MODELS for r in D.smoke_schedule()]


def test_select_format():
    assert D.select_format(_smoke(lambda m, r: True))["chosen"] == "archived"
    s = D.select_format(_smoke(lambda m, r: not (r["candidate"] == "archived" and m == "mistral" and r["attempt"] < 2)))
    assert s["chosen"] == "revised" and s["table"]["archived"]["mistral|range"] == "6/8"
    one = lambda m, r: r["candidate"] == "constrained" or (m != "llama" or r["arm"] != "noncons" or r["attempt"] == 0)
    assert D.select_format(_smoke(one))["chosen"] == "constrained"
    assert D.select_format(_smoke(lambda m, r: False))["chosen"] is None


def test_cross_split_and_extension():
    rows = [dict(split="dev" if i % 2 == 0 else "test", rolls="A B C D E F A B C D" if i < 20 else D.seq(random.Random(i).sample(D.AF, 6) + list("ABCD")))
            for i in range(32)]
    m = D.mark_cross_split([dict(r) for r in rows])
    assert sum(r["xsplit_dup"] for r in m) == 10 and all(not r["xsplit_dup"] for r in m if r["split"] == "dev")
    assert D.counts(rows) == {"dev": 16, "test": 6} and D.needs_extension(rows)
    assert not D.needs_extension([dict(split=r["split"], rolls=D.seq(random.Random(i).sample(D.AF, 6) + list("ABCD"))) for i, r in enumerate(rows)])


# ---------- constrained decoding with a fake engine ----------

class FakeEng:
    key, model_id, commit, device = "fake", "fake", "fake", "cpu"
    V = ["<eos>", " ", "A", "B", "C", "D", "E", "F", " A", " B", " C", " D", " E", " F", "Here", " is", ":", "\n", "1", " K"]

    def __init__(self):
        import torch
        self.torch = torch
        self.eos = {0}
        self.W = torch.randn(64, len(self.V), generator=torch.Generator().manual_seed(1))

    def hist_ids(self, s):
        if s in self.V:
            return [self.V.index(s)]
        return [self.V.index(c) for c in s]

    def decode(self, ids):
        return "".join("" if i == 0 else self.V[i] for i in ids)

    def prompt_ids(self, p):
        return [14, 15]

    def rendered_text(self, p):
        return p

    def _fwd(self, ids, past=None):
        past = (past or []) + list(ids)
        h = sum((k + 1) * t for k, t in enumerate(past)) % 64
        return types.SimpleNamespace(logits=self.W[h][None, None, :], past_key_values=past)


def test_constrained_generation_always_valid_and_reproducible():
    torch = pytest.importorskip("torch")
    from spar_dynamic.corpus_pilot import gpu as G
    e = FakeEng()
    assert set(G.candidates(e, "range").values()) == {"A", "B", "C", "D", "E", "F", " A", " B", " C", " D", " E", " F", " "}
    for s in range(30):
        g = G.gen(e, e.prompt_ids(""), 0.7, s, "range", constrained=True)
        assert D.valid(g["content"], g["finish_reason"], "range"), g["content"]
        assert g == {**G.gen(e, e.prompt_ids(""), 0.7, s, "range", constrained=True), "latency_ms": g["latency_ms"]}
    g = G.gen(e, e.prompt_ids(""), None, None, "range", constrained=True)
    assert D.valid(g["content"], g["finish_reason"], "range")
    u = G.gen(e, e.prompt_ids(""), 0.7, 3, "range", constrained=False, max_new=20)
    assert u["completion_tokens"] <= 20


def test_git_blob_sha1(tmp_path):
    from spar_dynamic.corpus_pilot import gpu as G
    p = tmp_path / "x"
    p.write_bytes(b"hello\n")
    assert G.git_blob_sha1(p) == "ce013625030ba8dba906f756967f9e9ca394464a"


# ---------- analysis on synthetic corpora ----------

RULE = {"qwen": (2, 1, 4, 3), "mistral": (1, 2, 3, 4), "llama": (5, 6, 1, 2)}


def synth(signal=True, seed=0, invalid_llama=False):
    rng = random.Random(seed)
    out = []
    for m in D.MODELS:
        for it in D.main_schedule("revised"):
            first = list(D.FACES[it["arm"]])
            rng.shuffle(first)
            rule = RULE[m] if signal else RULE[rng.choice(D.MODELS)]
            tail = [first[k - 1] if rng.random() > 0.25 else rng.choice(first) for k in rule]
            x = first + tail
            content = D.seq(x)
            if invalid_llama and m == "llama" and it["arm"] == "noncons":
                content = "Here: " + content
            out.append(dict(it, model=m, valid=D.valid(content, "stop", it["arm"]), failure=D.failure(content, "stop", it["arm"]),
                            rolls=D.seq(D.rolls(content, "stop", it["arm"]) or ()) or None, content=content, finish_reason="stop"))
    return out


def test_weights_balance():
    ya, yb = np.array([0, 0, 1, 2, 2, 2]), np.array([0, 1, 1, 2])
    W, same = A.weights(ya, yb)
    for s in range(3):
        assert np.isclose(W[np.ix_(ya == s, yb == s)].sum(), 1 / 3)
    for s in range(3):
        for t in range(3):
            if s != t:
                assert np.isclose(W[np.ix_(ya == s, yb == t)].sum(), 1 / 6)
    S = np.where(same, 1.0, 0.0)
    assert A.wauc(S, W, same) == 1.0 and A.wauc(-S, W, same) == 0.0 and A.wauc(np.zeros_like(S), W, same) == 0.5


def test_matcher_detects_planted_signal_and_not_absent_signal():
    tr = A.traces(synth(True))
    r = A.matching(tr, "noncons", "rank7_10", "two_domain")
    assert r["evaluable"] and r["auroc"] > 0.85 and r["perm_p"] < 0.01 and r["auroc_ci"][0] > 0.6
    n = A.matching(tr, "noncons", "rank7_10", "numeric_only")
    assert n["auroc"] > 0.85
    for k in ("n_cards_numeric_test_qwen", "n_cards_noncons_test_llama"):
        assert r[k] == 8
    tr0 = A.traces(synth(False, seed=3))
    z = A.matching(tr0, "noncons", "rank7_10", "two_domain")
    assert abs(z["auroc"] - 0.5) < 0.15 and z["perm_p"] > 0.01


def test_matcher_not_evaluable_without_a_source():
    tr = A.traces(synth(True, invalid_llama=True))
    assert A.matching(tr, "noncons", "rank7_10", "two_domain", boot=False)["evaluable"] is False


def test_features_ignore_symbols():
    r = dict(arm="noncons", x=tuple("KRBTMGRKTB"), displayed="K R B T M G")
    s = dict(r, x=tuple("GMTBRKMGBT"))
    assert np.array_equal(A.FEATURES["rank7_10"](r), A.FEATURES["rank7_10"](s))
    assert not np.array_equal(A.FEATURES["alpha_index1_10"](r), A.FEATURES["alpha_index1_10"](s))


def test_decision_rule():
    good = dict(evaluable=True, perm_p=0.001, auroc_ci=[0.6, 0.8])
    bad = dict(evaluable=True, perm_p=0.4, auroc_ci=[0.4, 0.6])
    sel = dict(chosen="revised")
    assert A.decision(sel, good, good, [], True)[0] == "worth_scaling"
    assert A.decision(sel, good, bad, [], True)[0] == "source_matching_without_shared_rule"
    assert A.decision(sel, bad, bad, [good], True)[0] == "source_matching_without_shared_rule"
    assert A.decision(sel, bad, bad, [bad], True)[0] == "not_ready"
    assert A.decision(sel, good, good, [], False)[0] == "not_ready"
    assert A.decision(dict(chosen=None), good, good, [], True)[0] == "not_ready"
