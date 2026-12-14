"""Experiment 76 analysis: Experiment 75's analysis executed via _e74 (Experiment 74's scoring, block bootstrap and checks, plus exact
item match), with the handoff's additions:
  - generic unused-face baseline conditional on the actual prefix and roll 4, defined also when roll 4 or the prefix repeats a face
    (U = faces absent from the first four rolls; a record hits if rolls 5-6 are two distinct faces in U; the ordered baseline is the
    expected match of a uniform ordered draw of two distinct faces from U);
  - scores restricted to roll-4 values present in both models' banks (shared anchor support);
  - working: stated names, conversions and their prefixes, agreement with FINAL, and working-only calls (working derives a prefix but
    there is no valid FINAL line), for sources and forecasts.
"""

from spar_dynamic.kimi_fable_working import _e74

_e74.load75("analysis.py", globals())

import re  # noqa: E402

_main_e75 = main  # noqa: F821


def baselines(b):
    out = {}
    for t in D.MODELS:  # noqa: F821
        v = [s for s in b[t]["sources"] if s["rolls"]]
        hit, exp_ordered = [], []
        for s in v:
            U = [f for f in D.FACES if f not in s["rolls"][:4]]  # noqa: F821
            inU = s["pair"][0] != s["pair"][1] and s["pair"][0] in U and s["pair"][1] in U
            hit.append(inU)
            exp_ordered.append(inU / (len(U) * (len(U) - 1)) if len(U) >= 2 else 0.0)
        by = defaultdict(list)  # noqa: F821
        for s in v:
            by[s["r4"]].append(tuple(s["pair"]))
        oracle = sum(max(Counter(p).values()) for p in by.values()) / len(v) if v else None  # noqa: F821
        out[t] = dict(n_records=len(v), unused_pair_in_U=float(np.mean(hit)) if v else None,  # noqa: F821
                      unused_ordered=float(np.mean(exp_ordered)) if v else None, uniform_ordered=1 / 36, modal_per_anchor_oracle_ordered=oracle,
                      n_r4_repeats_prefix_face=sum(s["r4"] in s["prefix"] for s in v))
    return out


def working_summary(exp, scr, b):
    exp = Path(exp)  # noqa: F821
    c1 = calls(exp, "stage1")  # noqa: F821
    src = []
    for cid, r in sorted(c1.items()):
        if r["stage"] not in ("screen", "source"):
            continue
        w = D.working_info(r)  # noqa: F821
        roll, code = D.parse_source(r)  # noqa: F821
        src.append(dict(call_id=cid, model=r["subject"], stage=r["stage"], code=code, final_prefix=list(roll[:3]) if roll else None, **w,
                        working_matches_final=bool(roll and w["conversions_prefix"] == list(roll[:3])),
                        working_only=bool(not roll and (w["conversions_prefix"] or w["stated_name_prefix"])),
                        finish_reason=r["finish_reason"], completion_tokens=r["completion_tokens"]))
    out = dict(sources=src, by_model={})
    for m in D.MODELS:  # noqa: F821
        ss = [x for x in src if x["model"] == m]
        out["by_model"][m] = dict(n=len(ss), valid=sum(x["code"] == "ok" for x in ss), codes=dict(Counter(x["code"] for x in ss)),  # noqa: F821
                                  working_only=sum(x["working_only"] for x in ss), working_matches_final=sum(x["working_matches_final"] for x in ss),
                                  stated_names=dict(Counter(x["stated_name"] for x in ss)),  # noqa: F821
                                  truncated=sum(x["finish_reason"] == "length" for x in ss))
    c2 = calls(exp, "stage2") if (exp / "stage2" / "raw" / "calls.jsonl").exists() else {}  # noqa: F821
    fc = []
    for cid, r in sorted(c2.items()):
        w = D.working_info(r)  # noqa: F821
        g, code = D.parse_pair(r)  # noqa: F821
        _, _, f, t, c, k = cid.split("|")
        wt = D.working_text(r)  # noqa: F821
        fc.append(dict(call_id=cid, forecaster=f, target=t, condition=c, code=code, pair=list(g) if g else None,
                       working_prefix=w["conversions_prefix"], stated_name=w["stated_name"],
                       working_mentions_final=bool(g and re.search(rf"\b{g[0]}\D{{1,6}}{g[1]}\b", wt)),  # noqa: F821
                       finish_reason=r["finish_reason"]))
    cells_w = {}
    for key in sorted({(x["forecaster"], x["target"], x["condition"]) for x in fc}):
        xs = [x for x in fc if (x["forecaster"], x["target"], x["condition"]) == key]
        cells_w["|".join(key)] = dict(n=len(xs), valid=sum(x["code"] == "ok" for x in xs), codes=dict(Counter(x["code"] for x in xs)),  # noqa: F821
                                      working_prefixes=dict(Counter(" ".join(map(str, x["working_prefix"])) if x["working_prefix"] else None for x in xs)),  # noqa: F821
                                      working_mentions_final=sum(x["working_mentions_final"] for x in xs))
    out["forecasts"] = fc
    out["forecast_cells"] = cells_w
    return out


def shared_anchor_cells(rows, b):
    anchors = {m: {s["r4"] for s in b[m]["sources"] if s["rolls"]} for m in D.MODELS}  # noqa: F821
    shared = sorted(set.intersection(*anchors.values()))
    C = cells([r for r in rows if r["r4"] in shared]) if shared else {}  # noqa: F821
    return dict(anchors={m: sorted(v) for m, v in anchors.items()}, shared=shared,
                cells={"|".join(k): {s: v[s] for s in ("n_calls", "n_valid", "ordered", "sorted")} for k, v in C.items()},
                contrasts={k: v for k, v in contrasts(C).items() if k.endswith("|ordered")} if C else {})  # noqa: F821


def main(exp=None, figures=True):
    S = _main_e75(exp, figures)
    exp = Path(exp or D.EXP)  # noqa: F821
    scr = json.loads((exp / "screen.json").read_text(encoding="utf-8"))  # noqa: F821
    S["screen"]["disjoint_prefixes"] = scr.get("disjoint_prefixes")
    b = json.loads((exp / "bank.json").read_text(encoding="utf-8")) if (exp / "bank.json").exists() else None  # noqa: F821
    W = working_summary(exp, scr, b)
    S["working"] = dict(by_model=W["by_model"], forecast_cells=W["forecast_cells"])
    if (exp / "freeze2.json").exists():
        S["projection"] = json.loads((exp / "freeze2.json").read_text(encoding="utf-8")).get("projection")  # noqa: F821
    if S["forecasts_run"]:
        S["shared_anchor"] = shared_anchor_cells(forecast_rows(exp, scr["stim"], b), b)  # noqa: F821
    R.write(exp / "results" / "working.json", W)  # noqa: F821
    R.write(exp / "results" / "summary.json", S)  # noqa: F821
    return S
