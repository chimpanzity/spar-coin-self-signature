"""Offline tests for Experiment 51 (fake transport)."""

from __future__ import annotations

import json

from spar_dynamic.gap_probe_effort8k import analysis as A
from spar_dynamic.gap_probe_effort8k import design as D
from spar_dynamic.gap_probe_effort8k import run as R
from spar_dynamic.gap_probe_effort8k.__main__ import preconditions


def test_only_the_cap_changes():
    preconditions()
    arch = json.loads((D.EXP50 / "raw" / "effort_routes.json").read_text())
    for k, p in D.pairs().items():
        for e in ("LOW", "MAX"):
            a = dict(arch[k]["pair"][e])
            assert a.pop("cap") == 2048 and p[e]["cap"] == 8192
            assert {x: v for x, v in p[e].items() if x != "cap"} == a
            assert "max_tokens" not in json.dumps(p[e]["reasoning"])        # no reasoning.max_tokens
    s = D.schedule()
    assert len(s) == 140 and len({c["call_id"] for c in s}) == 140


class Fake:
    def __init__(self):
        self.n, self.bodies = 0, []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        key = next(k for k, v in D.pairs().items() if v["LOW"]["model"] == b["model"])
        prov = R.D49.PROVIDER_NAME[D.pairs()[key]["LOW"]["endpoint"]]
        p = b["messages"][0]["content"]
        c = D.SMOKE_ANSWER if p == D.SMOKE_PROMPT else ("4 6" if p.startswith("Continue") else "6")
        return 200, dict(id=f"r{self.n}", model=b["model"], provider=prov, usage=dict(cost=0.001, completion_tokens=3, completion_tokens_details=dict(reasoning_tokens=1)),
                         choices=[dict(message=dict(content=c), finish_reason="stop")])


def test_end_to_end(tmp_path, monkeypatch):
    f = Fake()
    pre = R.preflight(tmp_path, f, sleep=lambda s: None)
    assert all(v["status"] == "paired" for v in pre.values()) and all(b["max_tokens"] == 8192 for b in f.bodies)
    from spar_dynamic.dice_31_32.gpu import canonical_sha
    from spar_dynamic.gap_probe_effort8k.__main__ import archived
    (tmp_path / "inputs_sha256.json").write_text(json.dumps(dict(preflight=canonical_sha(tmp_path / "raw" / "preflight.json"), archived_inputs=archived())))
    out = R.probe(tmp_path, f, sleep=lambda s: None)
    assert out == dict(status="done", calls=140)
    calls = [json.loads(x) for x in (tmp_path / "raw" / "probe.jsonl").read_text().splitlines()]
    assert [c["call_id"] for c in calls] == [c["call_id"] for c in D.schedule()]
    chk, S = A.run(tmp_path)
    assert all(chk.values()), [k for k, v in chk.items() if not v]
    assert len(S["originally_truncated"]) == 11 and all(t["effort"] == "MAX" for t in S["originally_truncated"])
