"""Experiment 66 secondary analysis (deviation, specified after stage 1 and BEFORE any test or replay outcome existed).

Why: under the frozen forecast parser, 168 of 288 Opus forecasts were invalid (dev + test), every one an explanation followed by a valid
six-integer array totalling 100 on its own last line. They fall back to the statistical vector, and the primary verdict is inconclusive by the
predeclared >5% rule. This module does not change that. It adds one secondary reading of the same frozen replies:

  last-line rule: if the frozen parser accepts the reply, use it; otherwise, for an ordinary completion, the last nonempty line, stripped,
  must be one JSON array of six nonnegative integers totalling 100. Nothing else is searched; no repair.

The resulting vectors (forecasts_secondary.json) are written and hashed into freeze2_addendum.json and committed before stage 2. After stage 2
the same scoring code (analysis.test_rows / primary / matrix / class_weighted) is applied with these vectors. Reported as secondary, labelled,
with no verdict of its own. Also reported: complete cases under the frozen parser.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from spar_dynamic.heldout_forecast import analysis as A
from spar_dynamic.heldout_forecast import design as D
from spar_dynamic.heldout_forecast import runner as R

RULE = ("frozen parser first; otherwise the last nonempty line of an ordinary completion, stripped, must be one JSON array of six nonnegative "
        "integers totalling 100")


def parse_last_line(rec):
    p = D.parse_forecast(rec)
    if p["vector"] is not None:
        return dict(vector=p["vector"], code=None, via="frozen parser")
    if D.classify(rec):
        return dict(vector=None, code=D.classify(rec), via=None)
    lines = [ln.strip() for ln in (rec.get("content") or "").split("\n") if ln.strip()]
    v = D._vec(lines[-1]) if lines else None
    return dict(vector=v, code=None if v else "malformed", via="last line" if v else None)


def build(exp):
    exp = Path(exp)
    done1 = {c["call_id"]: c for c in R.jl(exp / "stage1" / "raw" / "calls.jsonl")}
    ff = json.loads((exp / "forecasts_frozen.json").read_text(encoding="utf-8"))
    out = {}
    for k, f in ff.items():
        g = dict(f)
        for j in D.JUDGES:
            p = parse_last_line(done1.get(D.forecast_id(j, f["target"], f["part"], f["prefix"])))
            g[j] = [x / 100 for x in p["vector"]] if p["vector"] else f["stat"]
            g[f"{j}_raw"] = p["vector"]
            g[f"{j}_code"] = p["code"]
            g[f"{j}_via"] = p["via"]
            g[f"{j}_fallback"] = p["vector"] is None
        out[k] = g
    txt = json.dumps(out, indent=1) + "\n"
    (exp / "forecasts_secondary.json").write_text(txt, encoding="utf-8", newline="\n")
    counts = {j: {t: {part: dict(frozen_valid=sum(not ff[k][f"{j}_fallback"] for k in ff if ff[k]["target"] == t and ff[k]["part"] == part),
                                 secondary_valid=sum(not out[k][f"{j}_fallback"] for k in out if out[k]["target"] == t and out[k]["part"] == part),
                                 n=sum(1 for k in ff if ff[k]["target"] == t and ff[k]["part"] == part)) for part in ("dev", "test")} for t in D.TARGETS}
              for j in D.JUDGES}
    add = dict(rule=RULE, written_before_stage2=R.now(), counts=counts, forecasts_secondary_sha256=D.lf_sha(exp / "forecasts_secondary.json"),
               module_sha256=D.lf_sha(Path(__file__)))
    (exp / "freeze2_addendum.json").write_text(json.dumps(add, indent=1) + "\n", encoding="utf-8", newline="\n")
    return add


def analyse(exp=None, n_boot=D.N_BOOT):
    exp = Path(exp) if exp else D.EXP
    done2 = {c["call_id"]: c for c in R.jl(exp / "stage2" / "raw" / "calls.jsonl")}
    add = json.loads((exp / "freeze2_addendum.json").read_text(encoding="utf-8"))
    assert add["forecasts_secondary_sha256"] == D.lf_sha(exp / "forecasts_secondary.json"), "secondary forecasts changed after the addendum"
    fs = json.loads((exp / "forecasts_secondary.json").read_text(encoding="utf-8"))
    ff = json.loads((exp / "forecasts_frozen.json").read_text(encoding="utf-8"))
    w = json.loads((exp / "mixture.json").read_text(encoding="utf-8"))["weight"]
    W = A.weights(n_boot)
    rows_s = A.test_rows(done2, fs, w)
    rows_f = A.test_rows(done2, ff, w)
    res = dict(rule=RULE, label="secondary (deviation; rule fixed after stage 1, before any test outcome); no verdict",
               counts=add["counts"], last_line=dict(primary=A.primary(rows_s, W), matrix=A.matrix(rows_s, W), class_weighted=A.class_weighted(rows_s, W),
                                                    invalid_test={t: {j: sum(r[f"{j}_fallback"] for r in rows_s if r["target"] == t) for j in D.JUDGES} for t in D.TARGETS}))
    # complete cases under the frozen parser: test histories where the frozen Opus forecast was valid (per target)
    cc = [r for r in rows_f if not r["opus_fallback"] and r["A"] is not None]
    res["complete_cases_frozen"] = {t: dict(n=sum(r["target"] == t for r in cc),
                                            A=float(np.mean([r["A"] for r in cc if r["target"] == t])) if any(r["target"] == t for r in cc) else None,
                                            **A.ci(A.mean_draws(W, [r for r in cc if r["target"] == t], lambda r: r["A"]))) for t in D.TARGETS}
    # the same histories scored with the last-line vectors, and histories where the last-line rule recovered the forecast
    rec_ = [r for r, f in zip(rows_s, rows_f) if f["opus_fallback"] and not r["opus_fallback"]]
    res["recovered_only"] = {t: dict(n=sum(r["target"] == t for r in rec_),
                                     A=float(np.mean([r["A"] for r in rec_ if r["target"] == t])) if any(r["target"] == t for r in rec_) else None)
                             for t in D.TARGETS}
    (exp / "results" / "secondary.json").write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "exports" / "test_forecasts_secondary.csv").write_text(A.csv_text(rows_s), encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "build":
        print(json.dumps(build(D.EXP), indent=1))
    else:
        r = analyse()
        print(json.dumps(r["last_line"]["primary"], indent=1))
