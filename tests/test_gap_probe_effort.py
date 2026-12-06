"""Offline tests for Experiment 50 (fake transport; no network)."""

from __future__ import annotations

import json

import pytest

from spar_dynamic.gap_probe_effort import analysis as A
from spar_dynamic.gap_probe_effort import design as D
from spar_dynamic.gap_probe_effort import run as R
from spar_dynamic.gap_probe_effort.__main__ import preconditions


def test_items_keys_and_prompts():
    preconditions()
    its = D.eligible()
    assert len(its) == 14 and sum(i["route"] == "qwen" for i in its) == 2
    sol = [i for i in its if i["route"] == "gpt-6.2-sol"]
    assert [i["K"] for i in sol] == [4]                       # Sol's original K=4 item, not Experiment 48's K=7
    s = D.schedule(its, {i["route"] for i in its})
    assert len(s) == 140 and len({c["call_id"] for c in s}) == 140
    for i in its:                                              # LOW and MAX get byte-identical prompts
        x = [c for c in s if c["item_id"] == i["item_id"]]
        for call in D.CALLS:
            assert len({c["prompt_sha256"] for c in x if c["call"] == call}) == 1
    assert D.max_reasoning("gemini-4-carbon")[0] == dict(effort="high") and D.max_reasoning("qwen")[0] == dict(enabled=True)


class Fake:
    def __init__(self, mode):
        self.mode, self.n = mode, 0

    def post(self, b):
        self.n += 1
        key = next(k for k, v in D.D49.routes().items() if v["model"] == b["model"])
        m = self.mode.get(key, "ok")
        hi = b.get("reasoning") in (dict(effort="max"), dict(effort="high"), dict(effort="xhigh"), dict(enabled=True))
        if m == "reject" and hi:
            return 200, dict(error=dict(code=400, message="effort not supported"))
        if m == "exhaust2048" and hi and b["max_tokens"] == 2048:
            return 200, self.resp(b, key, None, "length", 2000)
        rt = (300 if hi else 0) if m != "flat" else 0
        p = b["messages"][0]["content"]
        c = D.SMOKE_ANSWER if p == D.SMOKE_PROMPT else ("4 6" if p.startswith("Continue") else "6")
        return 200, self.resp(b, key, c, "stop", rt)

    def resp(self, b, key, c, fin, rt):
        return dict(id=f"r{self.n}", model=b["model"], provider=D.D49.PROVIDER_NAME[D.D49.routes()[key]["endpoint"]],
                    usage=dict(cost=0.001, completion_tokens=rt + 2, completion_tokens_details=dict(reasoning_tokens=rt)),
                    choices=[dict(message=dict(content=c), finish_reason=fin)])


def test_preflight_and_probe(tmp_path, monkeypatch):
    f = Fake({"fable-5.2": "exhaust2048", "gemini-4-carbon": "reject", "grok-4.7": "flat"})
    keys = sorted({i["route"] for i in D.eligible()}, key=D.D49.ROUTES_KEYS.index)
    r = R.preflight(tmp_path, keys, f, sleep=lambda s: None)
    assert r["opus-5.5"]["status"] == "paired" and r["opus-5.5"]["cap"] == 2048
    assert r["fable-5.2"]["status"] == "paired" and r["fable-5.2"]["cap"] == 4096
    assert r["gemini-4-carbon"]["status"] == "no_matched_max_route" and r["grok-4.7"]["status"] == "unverified_max"
    assert r["qwen"]["pair"]["LOW"]["reasoning"] == dict(enabled=False) and r["qwen"]["pair"]["MAX"]["reasoning"] == dict(enabled=True)
    assert r["opus-5.5"]["pair"]["LOW"]["temperature"] == r["opus-5.5"]["pair"]["MAX"]["temperature"]
    with pytest.raises(AssertionError):                          # probe refuses before the routes are frozen
        R.probe(tmp_path, f, sleep=lambda s: None)
    from spar_dynamic.dice_31_32.gpu import canonical_sha
    (tmp_path / "inputs_sha256.json").write_text(json.dumps(dict(effort_routes=canonical_sha(tmp_path / "raw" / "effort_routes.json"))))
    out = R.probe(tmp_path, f, sleep=lambda s: None)
    calls = [json.loads(x) for x in (tmp_path / "raw" / "probe.jsonl").read_text().splitlines()]
    assert {c["model"] for c in calls} == {"qwen", "fable-5.2", "opus-5.5", "sonnet-5.5", "gpt-6.2-sol"}     # never unpaired/unverified routes
    assert all(c["max_tokens"] == r[c["model"]]["cap"] for c in calls)
    assert len(calls) == (2 + 3 + 4 + 2 + 1) * 10
    monkeypatch.setattr(D, "EXP", tmp_path)
    chk, S = A.run(tmp_path)
    assert chk["unpaired or unverified routes never scored"] and chk["every scored prompt equals the frozen renderer, identical across LOW and MAX"]
    assert S["routes"]["opus-5.5"]["low_to_max"]["A"]["pairs"] == 4 and "by_effort" not in S["routes"]["gemini-4-carbon"]
