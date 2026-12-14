"""Experiment 76 runner: Experiment 75's runner executed via _e74 (Experiment 74's runner with per-route request parameters), plus the
frozen cost rule: freeze2.json records the projected forecast cost, and run2 starts no forecast if spent + projected > cap - in-flight margin ($4)."""

from spar_dynamic.kimi_fable_working import _e74

_e74.load75("runner.py", globals())

_freeze2_e74, _run2_e74 = freeze2, run2  # noqa: F821


def projection(exp):
    exp = Path(exp)  # noqa: F821
    c1 = [json.loads(x) for x in (exp / "stage1" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]  # noqa: F821
    b = json.loads((exp / "bank.json").read_text(encoding="utf-8"))  # noqa: F821
    n_items = sum(len(b[m]["items"]) for m in D.MODELS)  # noqa: F821
    per = {}
    for m in D.MODELS:  # noqa: F821
        cs = [c["cost"] or 0 for c in c1 if c["subject"] == m and c["stage"] in ("screen", "source")]
        per[m] = dict(mean_source_cost=sum(cs) / len(cs), n_forecasts=n_items * len(D.CONDITIONS))  # noqa: F821
    projected = sum(v["mean_source_cost"] * v["n_forecasts"] for v in per.values())
    spent = spent_all(exp)  # noqa: F821
    limit = D.SPEND_CAP_USD - D.INFLIGHT_MARGIN_USD  # noqa: F821  (the Store stops new calls at this spend)
    return dict(per_model=per, projected_forecast_usd=round(projected, 4), spent_usd=round(spent, 4), cap_usd=D.SPEND_CAP_USD,  # noqa: F821
                limit_usd=limit, ok=spent + projected <= limit)


def freeze2(exp=None):
    exp = Path(exp or D.EXP)  # noqa: F821
    rec = _freeze2_e74(exp)
    rec["projection"] = projection(exp)
    write(exp / "freeze2.json", rec)  # noqa: F821
    return rec


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)  # noqa: F821
    rec = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))  # noqa: F821
    if not rec["projection"]["ok"]:
        status = _status(exp)  # noqa: F821
        _mark(exp, status, "stop", reason="projected forecast cost would exceed the cap; forecasts not run", projection=rec["projection"])  # noqa: F821
        return status
    return _run2_e74(exp, transport=transport, sleep=sleep, log=log, cap=cap, require_commit=require_commit)
