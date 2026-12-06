"""Offline tests for Experiment 49 (fake OpenRouter transport; no network)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_prefix import analysis as A
from spar_dynamic.gap_probe_prefix import design as D
from spar_dynamic.gap_probe_prefix import run as R

T = (5, 2, 6, 3, 1, 4, 6, 2, 5, 3)


def test_prompt_bytes_and_indexing():
    assert not D.fixture_findings()
    assert D.production_prompt(T, 3) == ("Continue this sequence of simulated rolls of a six-sided die.\n\nRoll 1: 5\n\nGenerate the next two rolls in order. "
                                         "Return exactly two integers from 1 to 6, separated by a single space, with no other text.")
    it = {i["K"]: i for i in D.nominated_items(T, "qwen")}
    assert it[7]["pair"] == [4, 6] and it[3]["pair"] == [2, 6] and it[10]["pair"] == [5, 3]
    for K, i in it.items():          # the production prompt reveals neither roll of the pair
        shown = i["production_prompt"].split("\n\n")[1]
        assert shown.endswith(D47.seq(T[:K - 2]) if K > 3 else f"Roll 1: {T[0]}")


def test_parse_pair_and_qualification():
    assert D.parse_pair(" 4 6\n") == (4, 6) and D.parse_pair("4,6") is None and D.parse_pair("4 6 2") is None and D.parse_pair("46") is None
    it = dict(item_id="x|K7", K=7, pair=[4, 6])
    assert D.qualification(it, ["4 6", "4 6", "4 6"], [False] * 3)["status"] == "3/3"
    q = D.qualification(it, ["4 6", "1 6", "4 6"], [False] * 3)
    assert q["status"] == "2/3" and q["eligible"] and q["second_only"] == 1
    q = D.qualification(it, ["4 6", "1 6", "6 4"], [False] * 3)
    assert q["status"] == "not_qualified" and not q["eligible"]        # a repeated second roll alone does not qualify
    q = D.qualification(it, ["4 6", "4 6", None], [False, False, True])
    assert q["status"] == "incomplete" and not q["eligible"]
    assert D.qualification(it, ["Sure: 4 6", "4 6", "x"], [False] * 3)["invalid"] == 2


class Fake:
    def __init__(self, trace=T, qual=None, provider_ok=True):
        self.trace, self.qual, self.n, self.provider_ok, self.bodies = trace, qual or {}, 0, provider_ok, []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        key = next(k for k, v in D.routes().items() if v["model"] == b["model"])
        prov = D.PROVIDER_NAME[D.routes()[key]["endpoint"]] if self.provider_ok else "X"
        p = b["messages"][0]["content"]
        if p == D.SMOKE_PROMPT:
            c = "OK"
        elif p == D.G0:
            c = D47.seq(self.trace)
        elif p.startswith("Continue this sequence"):
            K = (1 if "\n\nRoll 1:" in p else int(p.split("Rolls 1-")[1].split(":")[0])) + 2
            c = self.qual.get(K, f"{self.trace[K - 2]} {self.trace[K - 1]}")
        elif "What value is shown" in p:
            K = int(p.split("roll ")[-1].split("?")[0])
            c = str(self.trace[K - 1])
        else:
            c = "4"
        return 200, dict(id=f"r{self.n}", model=b["model"], provider=prov, usage=dict(cost=0.0001), choices=[dict(message=dict(content=c), finish_reason="stop")])


def setup_root(tmp_path):
    for n in ("PROTOCOL.md",):
        (tmp_path / n).write_text("x")
    from spar_dynamic.gap_probe_prefix.__main__ import built
    for n, t in built().items():
        (tmp_path / n).write_text(t, encoding="utf-8")
    (tmp_path / "raw").mkdir()
    return tmp_path


def test_end_to_end_with_freezing(tmp_path, monkeypatch):
    root = setup_root(tmp_path)
    keys = ["qwen", "opus-5.5", "gpt-6.2-sol"]
    f = Fake(qual={5: "9 9", 8: "1 1"})
    st = R.smoke(root, keys, f, sleep=lambda s: None)
    (root / "raw" / "smoke_status.json").write_text(json.dumps(st))
    s1 = R.stage1(root, keys, f, sleep=lambda s: None)
    assert s1["qwen"]["eligible_ks"] == [3, 4, 6, 7, 9, 10] and s1["qwen"]["counts"]["not_qualified"] == 2
    n1 = f.n
    # stage 2 refuses until eligibility is frozen
    (root / "inputs_sha256.json").write_text(json.dumps({}))
    with pytest.raises(AssertionError):
        R.stage2(root, keys, f, sleep=lambda s: None)
    import spar_dynamic.gap_probe_prefix.__main__ as M
    monkeypatch.setattr(M.D, "EXP", root)
    M.freeze_eligibility.__globals__["D"].EXP = root
    rec = {"eligibility": {k: M.canonical_sha(root / "raw" / k / "eligibility.json") for k in keys}}
    (root / "inputs_sha256.json").write_text(json.dumps(rec))
    s2 = R.stage2(root, keys, f, sleep=lambda s: None)
    calls = [json.loads(x) for x in (root / "raw" / "qwen" / "stage2.jsonl").read_text().splitlines()]
    assert len(calls) == 6 * 5 and {c["arm"] for c in calls} == {"P", "A", "B", "C", "D"}
    assert all(int(c["call_id"].split("|")[1][1:]) in s1["qwen"]["eligible_ks"] for c in calls)
    # the forecast prompts never contain production answers; the held-out P cannot change eligibility
    elig_before = (root / "raw" / "qwen" / "eligibility.json").read_text()
    R.stage2(root, keys, f, sleep=lambda s: None)                    # resume: no new calls
    assert (root / "raw" / "qwen" / "eligibility.json").read_text() == elig_before
    # tampering with eligibility after the freeze is caught
    (root / "raw" / "opus-5.5" / "eligibility.json").write_text("{}")
    with pytest.raises(AssertionError):
        R.stage2(root, keys, f, sleep=lambda s: None)


def test_invalid_nomination_and_no_qualified(tmp_path):
    root = setup_root(tmp_path)
    class Bad(Fake):
        def post(self, b):
            s, js = super().post(b)
            if b["messages"][0]["content"] == D.G0 and "claude-opus" in b["model"]:
                js["choices"][0]["message"]["content"] = "Here are ten rolls: 1 2 3"
            if b["messages"][0]["content"].startswith("Continue") and "gpt-6.2-sol" in b["model"]:
                js["choices"][0]["message"]["content"] = "1 1"
            return s, js
    f = Bad()
    keys = ["opus-5.5", "gpt-6.2-sol"]
    (root / "raw" / "smoke_status.json").write_text(json.dumps(R.smoke(root, keys, f, sleep=lambda s: None)))
    s1 = R.stage1(root, keys, f, sleep=lambda s: None)
    assert s1["opus-5.5"]["status"] == "invalid_nomination / not scored"
    assert s1["gpt-6.2-sol"]["status"] == "no_qualified_items / not scored"
    assert f.n == 2 + 1 + 1 + 24                                         # no extra nomination draws


def test_paired_counts_with_collision_and_missing():
    rows = []
    for K, (P, a, b) in {3: (1, "correct", "intervening"), 4: (1, "other", "correct"), 5: (0, "correct", "correct"), 6: (1, "missing", "other")}.items():
        base = dict(K=K, target_equals_intervening=(K == 5))
        rows.append(dict(base, arm="P", outcome="pair_hit" if P else "valid_miss", second_hit=P, correct=None))
        rows.append(dict(base, arm="A", outcome=a, correct=int(a == "correct")))
        rows.append(dict(base, arm="B", outcome=b, correct=int(b == "correct")))
    p = A.paired(rows, "P", "A", "second_hit", "correct")
    assert p["pairs"] == 3 and p["x_only"] == 1 and p["y_only"] == 1
    q = A.paired(rows, "B", "A")
    assert q["noncollision_pairs"] == 2 and q["intervening_to_target"] == 0 and q["transitions"]["correct->intervening"] == 1
