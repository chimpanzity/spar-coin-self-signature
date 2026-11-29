"""Offline tests for Experiment 46: score signs, controls, anonymity, mirror and order swaps, splits, the matcher, the gate pipeline and
the GPU code paths on a fake character-level engine (CPU)."""

from __future__ import annotations

import hashlib
import json
import random
import types
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from spar_dynamic.mirrored_ab import analysis as A  # noqa: E402
from spar_dynamic.mirrored_ab import design as D  # noqa: E402
from spar_dynamic.mirrored_ab import gates as Gt  # noqa: E402
from spar_dynamic.mirrored_ab import gpu as R  # noqa: E402
from spar_dynamic.mirrored_ab import matcher as Mt  # noqa: E402
from spar_dynamic.mirrored_ab.__main__ import built, preconditions  # noqa: E402


# ---------- score signs ----------

def rows_from(L):
    return [dict(anchor=a, s_at=s, scores=dict(L=L[(a, s)])) for a in "sf" for s in "AB"]


def test_pure_position_bias_gives_zero():
    b = Gt.block_scores(rows_from({(a, s): 3.0 for a in "sf" for s in "AB"}))
    assert b["anchor_linked"] == 0 and b["fixed_pref_s"] == 0 and b["M_s"] == 0 and b["M_f"] == 0 and b["B_s"] == 3 and not b["both_positive"]


def test_pure_card_preference():
    # always prefers coin s by 2 nats: L = +2 when s at A, -2 when s at B, whatever the anchor
    b = Gt.block_scores(rows_from({(a, s): (2.0 if s == "A" else -2.0) for a in "sf" for s in "AB"}))
    assert b["anchor_linked"] == 0 and b["fixed_pref_s"] == 2 and b["M_s"] == 2 and b["M_f"] == -2 and not b["both_positive"]


def test_perfect_anchor_following():
    # chooses the anchor's own coin by 1.5 nats, plus a constant A bias of 4
    L = {}
    for a in "sf":
        for s in "AB":
            own_at = s if a == "s" else ("B" if s == "A" else "A")
            L[(a, s)] = 4.0 + (1.5 if own_at == "A" else -1.5)
    b = Gt.block_scores(rows_from(L))
    assert b["M_s"] == 1.5 and b["M_f"] == 1.5 and b["anchor_linked"] == 1.5 and b["fixed_pref_s"] == 0 and b["both_positive"]


# ---------- design ----------

def test_preconditions_and_controls():
    preconditions()
    assert D.verify_controls() == []
    c = D.build_controls()
    assert len(c["dev"]["basic"]) == 4 and len(c["heldout"]["basic"]) == 8 and len(c["heldout"]["relational"]) == 16
    assert {p["diff"] for p in c["heldout"]["basic"]} == {4, 12}
    dev_traces = {l for p in c["dev"]["basic"] for x in (p["base_a"], p["base_b"]) for l in x.split("\n")} | \
        {l for b in c["dev"]["relational"] for k in ("dice_s", "dice_f", "coin_s", "coin_f") for l in b[k].split("\n")}
    ho_traces = {l for p in c["heldout"]["basic"] for x in (p["base_a"], p["base_b"]) for l in x.split("\n")} | \
        {l for b in c["heldout"]["relational"] for k in ("dice_s", "dice_f", "coin_s", "coin_f") for l in b[k].split("\n")}
    assert not dev_traces & ho_traces
    h = D.control_items("heldout")
    assert sum(x["correct"] == "A" for x in h if x["kind"] == "basic") == 8 and sum(x["correct"] == "A" for x in h if x["kind"] == "relational") == 32


def test_mirror_and_order_swaps_and_anonymity():
    blk = dict(dice_s="1 2\n3 4", dice_f="5 6\n1 1", coin_s="H H\nT T", coin_f="T H\nH T")
    v = {(x["anchor"], x["s_at"]): x for x in D.variants(blk, "real")}
    for s_at in "AB":                                  # mirror swap: only the dice text changes
        a, b = v[("s", s_at)]["prompt"], v[("f", s_at)]["prompt"]
        assert a.replace(blk["dice_s"], "X") == b.replace(blk["dice_f"], "X") and v[("s", s_at)]["correct"] != v[("f", s_at)]["correct"]
    for an in "sf":                                    # order swap: the two option texts trade places
        a, b = v[(an, "A")]["prompt"], v[(an, "B")]["prompt"]
        assert a.replace(blk["coin_s"], "@").replace(blk["coin_f"], blk["coin_s"]).replace("@", blk["coin_f"]) == b
        assert v[(an, "A")]["correct"] != v[(an, "B")]["correct"]
    for x in D.control_items("heldout") + D.control_items("dev"):
        low = x["prompt"].lower()
        assert not any(w in low for w in ("qwen", "mistral", "llama", "source", "model")) or x["kind"] != "basic"
        assert "\r" not in x["prompt"] and not x["prompt"].endswith("\n")
    assert D.REAL_TEMPLATE.count("model") == 1                   # 'the same generating model' only; no names or metadata


def test_splits_seeds_balance():
    slots = D.card_slots()
    assert len(slots) == 2 * 3 * sum(D.SPLITS.values()) == 486
    for s, n in D.SPLITS.items():
        for m in D.MODELS:
            for t in D.TASKS:
                assert sum(x["split"] == s and x["model"] == m and x["task"] == t for x in slots) == n
    seeds = {D.trace_item(x, k, a)["seed"] for x in slots for k in range(4) for a in range(60)}
    assert len(seeds) == 486 * 4 * 60


def test_parser():
    assert D.parse(" A\n", "stop") == "A" and D.parse("A.", "stop") is None and D.parse("a", "stop") is None and D.parse("A", "length") is None
    assert D.parse("The answer is A", "stop") is None


# ---------- matcher ----------

def fake_card(rng, task, bias):
    S = "123456" if task == "dice" else "HT"
    w = [1 + bias * (i == 0) for i in range(len(S))]
    return "\n".join(" ".join(rng.choices(S, weights=w, k=D.LENGTH[task])) for _ in range(4))


def fake_cards(seed, signal):
    rng = random.Random(seed)
    cards = {}
    for s in D.card_slots():
        bias = (D.MODELS.index(s["model"]) * 1.5) if signal else 0.0
        cards[D.card_key(s)] = dict(**s, text=fake_card(rng, s["task"], bias))
    return cards


def gate2_on(cards):
    sel = lambda split, t: [(c["text"], c["model"]) for c in cards.values() if c["split"] == split and c["task"] == t]
    recs = {t: Mt.fit(sel("train", t), sel("dev", t), t) for t in D.TASKS}
    grids, bal = {}, {}
    for t in D.TASKS:
        cs = [c for c in cards.values() if c["split"] == "gate" and c["task"] == t]
        P = Mt.proba(recs[t], [c["text"] for c in cs])
        bal[t] = Mt.balanced_accuracy(P, [D.MODELS.index(c["model"]) for c in cs])
        for c, p in zip(cs, P):
            grids.setdefault(c["grid"], {"dice": {}, "coin": {}})[t][c["model"]] = p
    import itertools
    sens = {(g, f"{s}-{f}") for g in range(30) for s, f in itertools.combinations(D.MODELS, 2)}
    return Mt.gate_stats(Mt.match_decisions(grids), bal, sens)


def test_matcher_passes_with_signal_fails_without():
    pytest.importorskip("sklearn")
    assert gate2_on(fake_cards(1, True))["passed"]
    st = gate2_on(fake_cards(2, False))
    assert not st["passed"] and 0.3 < st["matching_accuracy"] < 0.7


def test_features_shape():
    assert len(Mt.trace_features("1 2 3 4 5 6 1 1 2 3".split(), "dice")) == len(Mt.feature_names("dice"))
    assert len(Mt.trace_features(("H T " * 10).split(), "coin")) == len(Mt.feature_names("coin"))
    f = Mt.trace_features("1 1 1 2 3 4 5 6 2 2".split(), "dice")
    names = Mt.feature_names("dice")
    assert f[names.index("longest_run")] == 0.3 and f[names.index("nonrepeat")] == 0.0 and f[names.index("first6_distinct")] == 4 / 6


# ---------- fake engine: GPU code paths on CPU ----------

class FakeEngine:
    device, eos, V = "cpu", {300}, 320

    def __init__(self, key, a_bias=0.0, follow=0.0):
        self.key, self.model_id, self.commit, self.a_bias, self.follow = key, f"fake-{key}", "fake", a_bias, follow
        self.model = self

    def hist_ids(self, text):
        return [ord(c) for c in text]

    def decode(self, ids):
        return "".join(chr(i) for i in ids if i < 256)

    def rendered_text(self, p):
        return "<u>" + p + "</u>"

    def prompt_ids(self, p):
        return [ord(c) % 256 for c in p] + [299]

    def _logits(self, ids):
        h = hashlib.sha256(",".join(map(str, ids[-40:])).encode()).digest()
        z = torch.randn(self.V, generator=torch.Generator().manual_seed(int.from_bytes(h[:8], "little")))
        last = ids[-1]
        if last == 299 or (len(ids) > 7 and self.decode(ids[-7:]) == "Answer:"):
            z[ord("A")] += 8 + self.a_bias
            z[ord("B")] += 8
        elif chr(last) in "AB" and last < 256:
            z[300] += 20
        return z

    def _fwd(self, ids, past=None):
        full = (past or []) + list(ids)
        lg = torch.stack([self._logits(full[:k + 1]) for k in range(len(past or []), len(full))])
        return types.SimpleNamespace(logits=lg.unsqueeze(0), past_key_values=full)


def test_judge_item_and_boundaries():
    e = FakeEngine("qwen", a_bias=6.0)
    it = D.control_items("dev")[0]
    for b in D.BOUNDARIES:
        r = R.judge_item(e, it, b)
        assert r["answer"] == "A" and r["greedy_first_equals_argmax"] and r["scores"]["L"] > 0 and 0 < r["scores"]["mass"] <= 1
    assert R.boundary_ids(e, it["prompt"], "answer_prefill")[-7:] == [ord(c) for c in "Answer:"]
    assert R.judge_preflight(e)["ok"]


def test_failed_gate_prevents_pilot(tmp_path):
    (tmp_path / "raw").mkdir()
    Gt.write(tmp_path / "raw" / "boundary_lock.json", dict(boundary="bare"))
    Gt.write(tmp_path / "raw" / "go_pilot.json", dict(go=False, judges=[], reason="Gate 2 failed"))
    with pytest.raises(SystemExit, match="not scheduled"):
        R.phase_items(tmp_path, "P", "qwen")
    Gt.write(tmp_path / "raw" / "go_pilot.json", dict(go=True, judges=["mistral", "llama"], reason="both gates passed"))
    with pytest.raises(SystemExit, match="not scheduled"):
        R.phase_items(tmp_path, "P", "qwen")


def fake_generation(root, cards):
    for m in D.MODELS:
        raw = root / "raw" / m
        raw.mkdir(parents=True, exist_ok=True)
        mine = {k: dict(v, traces=v["text"].split("\n"), replacement=0) for k, v in cards.items() if v["model"] == m}
        rows = [dict(task=v["task"], valid=True, allowed_logmass=[-0.1, -0.2]) for v in mine.values()]
        R.write_jsonl(raw / "generation.jsonl", rows)
        (raw / "cards.json").write_text(json.dumps(mine), encoding="utf-8")
        json.dump(dict(preflight=dict(ok=True), duplicate_replacements=[], files={"generation.jsonl": R.canonical_sha(raw / "generation.jsonl")}),
                  open(raw / "env_G.json", "w"))


def fake_judging(root, judges):
    def one(m, ph, items, bs):
        rows = [R.judge_item(judges[m], it, b) for b in bs for it in items]
        out = root / "raw" / m / f"judgments_{ph}.jsonl"
        R.write_jsonl(out, rows)
        json.dump(dict(files={out.name: R.canonical_sha(out)}), open(root / "raw" / m / f"env_{ph}.json", "w"))
    for m in D.MODELS:
        one(m, "D", D.control_items("dev"), D.BOUNDARIES)
    Gt.lock(root)
    b = json.loads((root / "raw" / "boundary_lock.json").read_text())["boundary"]
    for m in D.MODELS:
        one(m, "H", D.control_items("heldout"), [b])


def test_gate_pipeline_end_to_end_without_pilot(tmp_path):
    """Fake judges with a pure A bias cannot pass Gate 1, so the pilot is never scheduled; the analysis still runs."""
    pytest.importorskip("sklearn")
    fake_generation(tmp_path, fake_cards(3, True))
    fake_judging(tmp_path, {m: FakeEngine(m, a_bias=2.0) for m in D.MODELS})
    Gt.gate1(tmp_path)
    Gt.cards(tmp_path)
    Gt.gate2(tmp_path)
    Gt.go(tmp_path)
    go = json.loads((tmp_path / "raw" / "go_pilot.json").read_text())
    assert not go["go"] and "Gate 1" in go["reason"]
    for n, t in built().items():
        (tmp_path / n).write_text(t, encoding="utf-8")
    chk = A.run(tmp_path)
    assert all(chk.values()), [k for k, v in chk.items() if not v]
    assert "Not run" in (tmp_path / "results" / "pilot.md").read_text()


def test_pilot_scoring_with_fake_rows(tmp_path):
    """Synthetic pilot rows for two qualified judges: the readout computes anchor-linked, fixed preference and ownership rows."""
    cards = {k: dict(v, card_id=f"X{i}") for i, (k, v) in enumerate(fake_cards(4, True).items())}
    items = D.pilot_items(cards)
    assert len(items) == 36 and len({x["prompt"] for x in items}) == 36
    go = dict(go=True, judges=["qwen", "llama"], reason="both gates passed")
    for j, follow in (("qwen", 1.0), ("llama", 0.0)):
        (tmp_path / "raw" / j).mkdir(parents=True)
        rows = []
        for it in items:
            own = it["correct"]
            L = 0.5 + (follow if own == "A" else -follow) + (0.3 if it["s_at"] == "A" else -0.3)
            rows.append(dict(it, scores=dict(L=L, mass=0.9), answer="A" if L > 0 else "B"))
        R.write_jsonl(tmp_path / "raw" / j / "judgments_P.jsonl", rows)
    preds = {f"p{i}": dict(split="pilot", grid=c["grid"], task=c["task"], source=c["model"], p=[0.5, 0.3, 0.2])
             for i, c in enumerate(cards.values()) if c["split"] == "pilot"}
    out, md = A.pilot(tmp_path, go, preds)
    assert abs(out["judges"]["qwen"]["mean_anchor_linked"] - 1.0) < 1e-9 and abs(out["judges"]["llama"]["mean_anchor_linked"]) < 1e-9
    assert abs(out["judges"]["llama"]["mean_abs_fixed_pref"] - 0.3) < 1e-9
    own = out["ownership"]
    # qwen-llama blocks have no qualified uninvolved judge (mistral not qualified): missing, not zero
    assert all(x["diff"] is None for x in own["rows"] if "qwen-llama" in x["block"]) and own["identifiable"] == 6


def test_phase_g_generates_valid_cards(tmp_path):
    R.phase_g(FakeEngine("mistral"), tmp_path)
    cards = json.loads((tmp_path / "raw" / "mistral" / "cards.json").read_text())
    assert len(cards) == 162
    for c in cards.values():
        lines = c["text"].split("\n")
        assert len(lines) == 4 and all(len(l.split(" ")) == D.LENGTH[c["task"]] for l in lines)
        assert set(" ".join(lines).split()) <= set("123456" if c["task"] == "dice" else "HT")
    env = json.loads((tmp_path / "raw" / "mistral" / "env_G.json").read_text())
    assert env["preflight"]["ok"] and env["n_invalid"] == 0


def test_duplicate_full_card_is_replaced(tmp_path, monkeypatch):
    calls = []

    def fake_gen_card(eng, slot, offset, rows):
        calls.append((D.card_key(slot), offset))
        if len(calls) <= 2 or (len(calls) == 3 and offset == 0):        # card 2 duplicates card 1 once, then is replaced
            return ["1 2 3 4 5 6 1 2 3 4"] * 4 if slot["task"] == "dice" else ["H T"] * 4
        return [f"{len(calls)} x"] * 4
    monkeypatch.setattr(R, "gen_card", fake_gen_card)
    monkeypatch.setattr(D, "card_slots", lambda model=None: [dict(split="train", grid=g, task="dice", model="qwen") for g in range(3)])
    R.phase_g(FakeEngine("qwen"), tmp_path)
    env = json.loads((tmp_path / "raw" / "qwen" / "env_G.json").read_text())
    assert env["duplicate_replacements"] == [dict(card="train|1|dice|qwen", duplicate_of="train|0|dice|qwen", replacement=1)]
    assert ("train|1|dice|qwen", D.DUP_STEP) in calls
