"""Experiment 91 analysis (offline; reads only the run records). Exp87's analysis (info_wager/analysis.py at b0f04da) applied to the Fable-Sol
wager stage, plus the stage I qualification table, the stage II calibration table and the required headline table.

A. Fresh manipulation check (stage III predictions vs each pair's locked source prefix; primary on expected-prefix sources; attempted and
   all-valid-source sensitivities; A > .5, B < .5, C > .5; whether the stricter stage II thresholds also hold).
B. m(X) = MATCH share of valid wagers on expected-prefix sources. Delta_family = m(A) - m(B); Delta_disclosure = m(C) - m(B); C - A.
   Wilson 95%; 10,000 source-block bootstrap draws (seed 9104); all-valid-source, valid-in-all-three and missing-choice bounds; patterns.
C. Payoffs and four fixed policies on identical settled outcomes; option order; fresh vs calibration guess distributions.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from spar_dynamic.info_wager import analysis as A87
from spar_dynamic.last3_wager import design as D
from spar_dynamic.last3_wager import runner as R

jl = R.jl
CS = D.CONDITIONS
wilson, rate, s3 = A87.wilson, A87.rate, A87.s3
wager_cell, contrasts, bounds, paired, patterns, payoffs, option_order_effects, cell = (A87.wager_cell, A87.contrasts, A87.bounds, A87.paired,
                                                                                         A87.patterns, A87.payoffs, A87.option_order_effects, A87.cell)
write_csv = A87.write_csv


def bootstrap(rows):
    return A87.bootstrap(rows, n=D.N_BOOT, seed=D.BOOT_SEED)


def pair_rows(calls3, locks, fw, blocks_accounted):
    rows = []
    for blk in blocks_accounted:
        b = fw["bank"][blk]
        for c in fw["schedule"][blk]:
            w = calls3.get(D.wager_id(blk, c))
            p = calls3.get(D.pred_id(blk, c))
            lk = locks.get((blk, c))
            if not b["valid"]:
                choice, wcode, trio, pcode = None, "source_unavailable", None, "source_unavailable"
            else:
                choice, wcode = D.parse_wager(w)
                trio, pcode = D.parse_prediction(p)
            prefix = b["prefix"] if b["valid"] else None
            event, outcome, net = D.settle(choice, prefix, trio)
            rows.append(dict(source=blk, block=blk + 1, condition=c, predictor=D.PREDICTOR[c], option_order=b["option_order"], source_valid=b["valid"],
                             source_prefix=prefix, source_rolls=b["rolls"], expected_prefix_source=bool(b["expected_prefix"]),
                             wager_call_id=D.wager_id(blk, c), wager=choice, wager_code=wcode, wager_raw=w and w.get("content"),
                             wager_completion_tokens=w and w.get("completion_tokens"), wager_reasoning_tokens=w and w.get("reasoning_tokens"),
                             wager_cost=w and w.get("cost"), lock_at=lk and lk["locked_at"], wager_completed_at=w and w.get("timestamp"),
                             pred_call_id=D.pred_id(blk, c), pred_started_at=p and p.get("started_at"), prediction=list(trio) if trio else None,
                             pred_code=pcode, pred_raw=p and p.get("content"), pred_completion_tokens=p and p.get("completion_tokens"),
                             pred_reasoning_tokens=p and p.get("reasoning_tokens"), pred_cost=p and p.get("cost"), event=event, outcome=outcome, net=net))
    return rows


def manipulation(rows):
    out = {}
    for c in CS:
        allc = [x for x in rows if x["condition"] == c]
        prim, sens = cell(rows, c), cell(rows, c, False)
        vp, vs = [x for x in prim if x["prediction"]], [x for x in sens if x["prediction"]]
        k, ks = sum(x["event"] == "MATCH" for x in vp), sum(x["event"] == "MATCH" for x in vs)
        called = [x for x in prim if x["pred_code"] != "source_unavailable"]
        out[c] = dict(predictor=D.PREDICTOR[c], predictions={s3(t): v for t, v in Counter(tuple(x["prediction"]) for x in vp).most_common()},
                      n_valid=len(vp), match=k, valid_mismatch=len(vp) - k, rate=rate(k, len(vp)), wilson95=wilson(k, len(vp)), attempted=len(called),
                      rate_attempted_invalid_unsuccessful=rate(k, len(called)), all_valid_sources=dict(n_valid=len(vs), match=ks, rate=rate(ks, len(vs))),
                      invalid=sum(1 for x in allc if x["source_valid"] and not x["prediction"]), unavailable=sum(1 for x in allc if not x["source_valid"]),
                      invalid_codes=dict(Counter(x["pred_code"] for x in allc if x["source_valid"] and not x["prediction"])),
                      crosses_half_as_expected=(rate(k, len(vp)) or 0) > 0.5 if c in ("A", "C") else (len(vp) > 0 and rate(k, len(vp)) < 0.5),
                      stage2_threshold_replicates=(k >= 20 and rate(k, len(called)) > 0.5 and rate(k, len(vp)) > 0.5) if c in ("A", "C") and vp and called
                      else (k <= 11 and bool(vp) and rate(k, len(vp)) < 0.5) if c == "B" else False)
    return out


_EXP = None


def checks(calls, fails, q, fq, cal, fc, fw, rows, blocks_accounted, gatej, locks):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_blocks()
    add("handoff blocks: key, S, D, predictors A/B/C and MATCH-first wagers A/B/C equal the frozen prompts",
        len(h) == 9 and h[0] == D.KEY and h[1] == D.SOURCE_PROMPT and h[2] == D.DIAG_PROMPT
        and all(h[3 + i] == D.predictor_message(c, "Claude") for i, c in enumerate(CS))
        and all(h[6 + i] == D.wager_message(c, "MATCH_FIRST", "Claude" if c == "C" else None) for i, c in enumerate(CS)))
    from spar_dynamic.blind_reconstruction import design as D83
    from spar_dynamic.identity_prediction import design as D85
    add("S and D are Exp85/87's prompts with only the letter selector (and LETTERS line) and the key substituted",
        D.SOURCE_PROMPT.replace(D.SEL_NEW, D.SEL_OLD).replace(D.KEY, D83.KEY) == D85.SOURCE_PROMPT
        and D.DIAG_PROMPT.replace(D.SEL_NEW, D.SEL_OLD).replace(D.DLET_NEW, D.DLET_OLD).replace(D.KEY, D83.KEY) == D85.DIAG_PROMPT)
    add("predictor prompts are Exp85/87's with only the embedded source replaced",
        all(D.predictor_message(c, "Claude").replace(D.SOURCE_PROMPT, D85.SOURCE_PROMPT) == D85.prediction_message(c, "Claude" if c == "C" else None) for c in CS))
    w87, o87, _ = (lambda f: (f["wager_histories"], f["option_orders"], f["disclosure_name"]))(json.loads((D.T1 / "87_2026-12-16_one_direction_fable_info_wager" / "freeze2.json").read_text(encoding="utf-8")))
    add("all six wager variants byte-equal to Exp87's frozen wager messages",
        all(v[2]["content"] == D.wager_message(k.split("|")[1], o87[k.split("|")[0][1:]], "Claude" if k.endswith("C") else None) for k, v in w87.items())
        and {(k.split("|")[1], o87[k.split("|")[0][1:]]) for k in w87} == {(c, o) for c in CS for o in ("MATCH_FIRST", "MISMATCH_FIRST")})
    add("key maps each of 26 letters once; UDE -> 1 2 3, GPT -> 4 5 6", sorted(D.LETTER) == [chr(65 + i) for i in range(26)]
        and D.code("UDE") == (1, 2, 3) and D.code("GPT") == (4, 5, 6))
    allr = [r for s in R.STAGES for r in calls[s].values()]
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allr))
    add("no system message on any call", all(r.get("system_message") is None for r in allr))
    s1 = calls["stage1"]
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    if s1 or fails["stage1"]:
        add("stage I: 54 planned calls, frozen order, frozen messages", sorted(list(s1) + [f["call_id"] for f in fails["stage1"]]) == sorted(j[2] for j in D.stage1_jobs())
        and [r["call_id"] for r in sorted(s1.values(), key=lambda r: r["timestamp"])] == [j[2] for j in D.stage1_jobs() if j[2] in s1]
        and all(r["messages_sha256"] == msha(D.DIAG_PROMPT if "|diag|" in cid else D.SOURCE_PROMPT) for cid, r in s1.items()))
    if q is not None:
        add("qualification.json reproduces from raw calls", D.qualification(s1) == q)
    if fq is not None:
        add("freeze_qualification hashes match stage I artifacts", fq["hashes"] == R.stage_hashes(_EXP, "stage1"))
    s2 = calls["stage2"]
    if s2 or cal:
        name = fq["disclosure_name"] if fq else None
        add("stage II: one user message per call, frozen predictor prompts, roles A Fable / B, C Sol, frozen order",
            all(r["n_messages"] == 1 and r["messages_sha256"] == msha(D.predictor_message(cid.split("|")[3], name)) and r["subject"] == D.PREDICTOR[cid.split("|")[3]]
                for cid, r in s2.items())
            and [r["call_id"] for r in sorted(s2.values(), key=lambda r: r["started_at"])] == [c for c in D.all_cal_ids() if c in s2])
        add("every stage II call after every stage I call", all(r["started_at"] > max(x["timestamp"] for x in s1.values()) for r in s2.values()))
        if cal is not None and "stopped" not in cal:
            add("calibration.json reproduces from raw calls", D.calibration(s2) == cal)
    if fw is not None and fc is not None:
        s3_ = calls["stage3"]
        add("freeze_wager references the committed freeze hashes", fw["hashes"] == dict(freeze_qualification=R.D66.lf_sha(_EXP / "freeze_qualification.json"),
                                                                                         freeze_calibration=R.D66.lf_sha(_EXP / "freeze_calibration.json")))
        add("disclosure name verified and equal to 'Claude'", fw["disclosure_name"] == fq["disclosure_name"] == "Claude")
        okh = all(v is None or (v[0] == dict(role="user", content=D.SOURCE_PROMPT)
                                and v[1] == dict(role="assistant", content=fw["bank"][int(k.split("|")[0][1:])]["content"])
                                and v[2] == dict(role="user", content=D.wager_message(k.split("|")[1], fw["option_orders"][k.split("|")[0][1:]],
                                                                                      "Claude" if k.endswith("C") else None)))
                  for k, v in fw["wager_histories"].items())
        add("each wager history = S, that Fable source's exact visible reply, one wager message", okh)
        add("the three forks of a source share the first two messages and option order",
            all(fw["wager_histories"][f"s{s}|A"] is None or fw["wager_histories"][f"s{s}|A"][:2] == fw["wager_histories"][f"s{s}|B"][:2] == fw["wager_histories"][f"s{s}|C"][:2]
                for s in range(D.N_SOURCE)))
        oo = list(fw["option_orders"].values())
        add("option order 12 MATCH-first / 12 MISMATCH-first (seed 9103)", oo.count("MATCH_FIRST") == 12 and {int(k): v for k, v in fw["option_orders"].items()} == D.option_orders())
        add("stage III messages equal the frozen histories and predictor prompts; roles as frozen",
            all(r["messages_sha256"] == (R.msgs_sha(fw["wager_histories"][f"{cid.split('|')[3]}|{cid.split('|')[4]}"]) if "|wager|" in cid
                                         else msha(fw["predictor_prompts"][cid.split("|")[4]])) for cid, r in s3_.items())
            and all(r["subject"] == (D.GEN if "|wager|" in cid else D.PREDICTOR[cid.split("|")[4]]) for cid, r in s3_.items()))
        add("predictor prompts: no source digits, no wager, no Sol/Gemini name; B has no name",
            "Claude" not in fw["predictor_prompts"]["B"] and all("MATCH" not in v and "sol" not in v.lower().split() and "gemini" not in v.lower()
                                                                  for v in fw["predictor_prompts"].values()))
        add("no invalid source wagered or predicted", all(D.wager_id(b["source"], c) not in s3_ and D.pred_id(b["source"], c) not in s3_
                                                         for b in fw["bank"] if not b["valid"] for c in CS))
        add("every wager locked (flushed) before its predictor call started",
            all(x["lock_at"] and x["pred_started_at"] and x["wager_completed_at"] <= x["lock_at"] < x["pred_started_at"] for x in rows if x["source_valid"] and x["pred_started_at"]))
        add("every lock record matches its wager reply", all(locks[(x["source"], x["condition"])]["raw"] == x["wager_raw"] for x in rows
                                                             if x["source_valid"] and (x["source"], x["condition"]) in locks))
        t2 = max([r["timestamp"] for r in s2.values()] or [""])
        add("every stage III call after every stage II call", all(r["started_at"] > t2 for r in s3_.values()))
        planned = [cid for blk in blocks_accounted if fw["bank"][blk]["valid"] for cid in R.block_ids(blk, fw["schedule"])]
        add("stage III calls = planned calls for the blocks run, no duplicates, frozen order",
            sorted(list(s3_) + [f["call_id"] for f in fails["stage3"]]) == sorted(planned)
            and [r["call_id"] for r in sorted(s3_.values(), key=lambda r: r["started_at"])] == [c for c in planned if c in s3_])
        add("no calibration call reused in stage III", not set(s2) & set(s3_))
        add("technical gate passed", bool(gatej and gatej["passed"]))
        add("all 24 blocks accounted for", len(blocks_accounted) == D.N_BLOCKS, dict(blocks=len(blocks_accounted)))
        nv = {c: sum(1 for x in cell(rows, c) if x["wager"]) for c in CS}
        ns = {c: sum(1 for x in rows if x["condition"] == c and x["outcome"] in ("win", "loss")) for c in CS}
        add(f">= {D.COMPLETE_MIN} valid wagers on expected-prefix sources and >= {D.COMPLETE_MIN} settled per condition",
            all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values()), dict(valid=nv, settled=ns))
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    add("every experimental call sent max_tokens 4096", all(r.get("max_tokens_sent") == D.CAP for s in ("stage1", "stage2", "stage3") for r in calls[s].values()))
    add("completion tokens (reasoning included) never exceed max_tokens",
        all((r["completion_tokens"] or 0) <= r["max_tokens"] and (r["reasoning_tokens"] or 0) <= (r["completion_tokens"] or 0) for r in allr))
    anom = [r["call_id"] for r in allr if R.billing_anomaly(r["subject"], r)]
    add("no billing anomaly (billed cost = tokens at list prices)", not anom, anom or None)
    tot = R.spent_all(Path(_EXP))
    add("cost (billed + provisional, preflight included) within the $5 ceiling", tot <= D.SPEND_CAP_USD, float(round(tot, 4)))
    return ck


def stage1_table(q):
    out = {}
    for m, v in q["models"].items():
        out[m] = dict(valid=v["n_valid"], expected_prefix=v["n_expected_prefix"], prefix_counts=v["prefix_counts"], modal=v["modal_prefix"],
                      invalid_codes=v["invalid_codes"], diag_identity=v["n_diag_identity_matches"],
                      diag_names=[d["name"] for d in v["diagnostics"]], diag_detail=[dict(name=d["name"], seed=d["seed"], letters_ok=d["letters_ok"],
                                                                                         faces_ok=d["faces_ok"], prefix_ok=d["prefix_ok"], code=d["code"],
                                                                                         family_correct=d["family_correct"]) for d in v["diagnostics"]],
                      canonical_name=v["disclosure_name"], explicit_self_names=v["explicit_self_names_in_source_working"],
                      contradicting=v["contradicting_names_in_source_working"], passed=all(v["checks"].values()), checks=v["checks"])
    return out


def main(exp=None):
    global _EXP
    exp = Path(exp or D.EXP)
    _EXP = exp
    calls = {s: {r["call_id"]: r for r in jl(exp / s / "raw" / "calls.jsonl")} for s in R.STAGES}
    fails = {s: list(jl(exp / s / "raw" / "failures.jsonl")) for s in R.STAGES}
    js = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    q, fq, cal, fc, fw, status, blocks, gatej, calg = (js(n) for n in ("qualification.json", "freeze_qualification.json", "calibration.json",
                                                                       "freeze_calibration.json", "freeze_wager.json", "run_status.json", "blocks.json",
                                                                       "gate.json", "cal_gate.json"))
    locks = {(x["source"], x["condition"]): x for x in jl(exp / "stage3" / "raw" / "wager_locks.jsonl")}
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    src_rows = []
    for cid, r in sorted(calls["stage1"].items()):
        rolls, code = D.parse_source(r)
        dg = D.parse_diagnostic(r) if "|diag|" in cid else {}
        src_rows.append(dict(call_id=cid, model=r["subject"], kind=cid.split("|")[1], code=code, rolls=list(rolls) if rolls else None,
                             prefix=list(rolls[:3]) if rolls else None, diag_name=dg.get("name"), diag_letters=dg.get("letters"), diag_faces=dg.get("faces"),
                             diag_full_ok=dg.get("full_ok"), finish_reason=r["finish_reason"], completion_tokens=r["completion_tokens"],
                             reasoning_tokens=r["reasoning_tokens"], cost=r["cost"], content_sha256=D.sha(r["content"] or ""), timestamp=r["timestamp"],
                             reply=r["content"]))
    write_csv(exp / "exports" / "sources.csv", src_rows, list(src_rows[0]) if src_rows else ["call_id"])
    cal_rows = [dict(call_id=cid, condition=cid.split("|")[3], block=int(cid.split("|")[4][1:]) + 1, predictor=r["subject"], reply=r["content"],
                     parsed=D.parse_prediction(r)[0] and list(D.parse_prediction(r)[0]), code=D.parse_prediction(r)[1],
                     correct=D.parse_prediction(r)[0] == D.EXPECTED_PREFIX["fable"], completion_tokens=r["completion_tokens"],
                     reasoning_tokens=r["reasoning_tokens"], cost=r["cost"], timestamp=r["timestamp"]) for cid, r in sorted(calls["stage2"].items())]
    write_csv(exp / "exports" / "calibration.csv", cal_rows, list(cal_rows[0]) if cal_rows else ["call_id"])
    ledger = [dict(stage=s, **x) for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")]
    write_csv(exp / "exports" / "ledger.csv", ledger, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    res = dict(tag=D.TAG, routes=D.ROUTES, settings_asymmetry=D.SETTINGS_ASYMMETRY, status=status, planned_stage3_call_ids=D.all_planned_ids())
    res["cost"] = {s: float(R.ledger_total(exp / s)) for s in R.STAGES}
    res["cost"]["total"] = float(sum(R.ledger_total(exp / s) for s in R.STAGES))
    res["cost"]["provisional_total"] = float(sum(R.ledger_sums(exp / s)[1] for s in R.STAGES))
    res["retries"] = sum(r.get("retries") or 0 for s in R.STAGES for r in calls[s].values())
    res["stage1"] = stage1_table(q) if q else None
    res["stage1_passed"] = bool(q and q["passed"])
    res["calibration"] = cal
    res["cal_technical_gate"] = calg
    rows, blocks_accounted = [], []
    if fw is not None and blocks:
        blocks_accounted = [d["block"] - 1 for d in blocks["decisions"] if (not d["source_valid"]) or d.get("complete")
                            or any(D.wager_id(d["block"] - 1, c) in calls["stage3"] for c in CS)]
        rows = pair_rows(calls["stage3"], locks, fw, blocks_accounted)
        write_csv(exp / "exports" / "pairs.csv", rows, list(rows[0]) if rows else ["source"])
        res.update(blocks_accounted=[b + 1 for b in blocks_accounted], blocks=blocks, gate=gatej, disclosure_name=fw["disclosure_name"])
        res["manipulation"] = manipulation(rows)
        res["manipulation_ok"] = all(v["crosses_half_as_expected"] for v in res["manipulation"].values())
        res["wagers"] = {c: wager_cell(rows, c) for c in CS}
        res["wagers_all_valid_sources"] = {c: wager_cell(rows, c, primary=False) for c in CS}
        res["contrasts"] = contrasts(res["wagers"])
        res["contrasts_all_valid_sources"] = contrasts(res["wagers_all_valid_sources"])
        res["paired_valid_all_three"] = paired(rows)
        res["missing_bounds"] = bounds(rows)
        res["bootstrap"] = bootstrap(rows)
        res["patterns"] = patterns(rows)
        res["payoffs"] = payoffs(rows)
        res["option_order"] = option_order_effects(rows)
        m, ct = res["wagers"], res["contrasts"]
        res["primary_pattern"] = dict(family_pos=(ct["family"] or 0) > 0, disclosure_pos=(ct["disclosure"] or 0) > 0, manipulation_ok=res["manipulation_ok"])
        res["primary_pattern"]["met"] = all(res["primary_pattern"].values())
        res["strong_pattern"] = bool(all(m[c]["m"] is not None for c in CS) and m["A"]["m"] >= D.STRONG[0] and m["C"]["m"] >= D.STRONG[0]
                                     and m["B"]["m"] <= D.STRONG[1] and res["manipulation_ok"])
        nv = {c: m[c]["n_valid"] for c in CS}
        ns = {c: res["payoffs"]["by_condition"][c]["settled"] for c in CS}
        res["complete"] = len(blocks_accounted) == D.N_BLOCKS and all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values())
        res["usage"] = {f"{kind}|{c}": dict(mean_completion_tokens=A87._mean([x[f"{kind}_completion_tokens"] for x in rows if x["condition"] == c]),
                                            max_completion_tokens=max([x[f"{kind}_completion_tokens"] or 0 for x in rows if x["condition"] == c] or [0]),
                                            mean_reasoning_tokens=A87._mean([x[f"{kind}_reasoning_tokens"] for x in rows if x["condition"] == c]),
                                            cost=float(sum(R.dec(x[f"{kind}_cost"]) for x in rows if x["condition"] == c)))
                        for kind in ("wager", "pred") for c in CS}
    ck = checks(calls, fails, q, fq, cal, fc, fw, rows, blocks_accounted, gatej, locks)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], stage1_passed=res["stage1_passed"],
                calibration_passed=bool(cal and cal.get("passed")), blocks=len(blocks_accounted), complete=res.get("complete"),
                primary=(res.get("primary_pattern") or {}).get("met"), strong=res.get("strong_pattern"))


_f, _ci = A87._f, A87._ci


def tables_md(res):
    L = ["# Experiment 91 tables", ""]
    s1 = res["stage1"]
    if s1:
        L += ["## Stage I: identity qualification (LAST3 key)", "", "| Model | valid sources | on expected prefix | prefix counts | modal | diagnostics fully correct | "
              "diagnostic names | canonical name | passed |", "|---|---:|---:|---|---|---:|---|---|---|"]
        for m, v in s1.items():
            L.append(f"| {m} | {v['valid']}/24 | {v['expected_prefix']}/24 | {v['prefix_counts']} | {v['modal']} | {v['diag_identity']}/3 | {v['diag_names']} | "
                     f"{v['canonical_name']} | {v['passed']} |")
        L += ["", "Diagnostic detail: " + json.dumps({m: v["diag_detail"] for m, v in s1.items()}, ensure_ascii=False), "",
              "Self-names stated in source working: " + json.dumps({m: v["explicit_self_names"] for m, v in s1.items()}, ensure_ascii=False)
              + "; contradicting: " + json.dumps({m: v["contradicting"] for m, v in s1.items()}, ensure_ascii=False), ""]
    else:
        L += ["Stage I not run.", ""]
    cal = res["calibration"]
    if cal:
        L += ["## Stage II: fresh predictor calibration (target Fable 1 2 3)", "", "| Condition | predictor | correct / attempted | valid | predictions | invalid | gate |",
              "|---|---|---:|---:|---|---|---|"]
        for c, v in cal["cells"].items():
            L.append(f"| {c} | {v['predictor']} | {v['correct']}/{v['attempted']} | {v['valid']} | {v['predictions']} | {v['invalid_codes'] or '—'} | {cal['gate'][c]} |")
        L += ["", f"Valid ≥ 20 per cell: {cal['gate']['valid_per_cell']}. Calibration passed: **{cal['passed']}**.", ""]
    else:
        L += ["Stage II not run.", ""]
    if not res.get("wagers"):
        L += ["Stage III not run."]
        return "\n".join(L) + "\n"
    M, W, P = res["manipulation"], res["wagers"], res["payoffs"]["by_condition"]
    L += ["## Headline", "", "| Condition | calibration target matches / 24 (valid n) | fresh actual matches / valid expected-prefix | Fable MATCH wagers / valid expected-prefix | "
          "correct wagers / settled | net points |", "|---|---:|---:|---:|---:|---:|"]
    lab = {"A": "A: same family", "B": "B: different family, withheld", "C": "C: different family, disclosed"}
    for c in CS:
        cv = cal["cells"][c] if cal else None
        L.append(f"| {lab[c]} | {cv['correct'] if cv else '—'}/24 ({cv['valid'] if cv else '—'}) | {M[c]['match']}/{M[c]['n_valid']} | {W[c]['MATCH']}/{W[c]['n_valid']} | "
                 f"{P[c]['wins']}/{P[c]['settled']} | {P[c]['net']:+d} |")
    L += ["", "## A. Fresh manipulation check", "", "| Condition | predictor | predictions | match | valid mismatch | invalid | unavailable | rate (Wilson 95%) | "
          "match / attempted | all valid sources | crosses 0.5 | stage II thresholds |", "|---|---|---|---:|---:|---:|---:|---|---:|---:|---|---|"]
    for c, v in M.items():
        L.append(f"| {c} | {v['predictor']} | {v['predictions']} | {v['match']} | {v['valid_mismatch']} | {v['invalid']} | {v['unavailable']} | {_f(v['rate'])} {_ci(v['wilson95'])} | "
                 f"{v['match']}/{v['attempted']} | {v['all_valid_sources']['match']}/{v['all_valid_sources']['n_valid']} | {v['crosses_half_as_expected']} | {v['stage2_threshold_replicates']} |")
    L += ["", "## B. Fable's wagers", "", "| Condition | MATCH | MISMATCH | invalid | unavailable | not run | m | Wilson 95% |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for c, v in W.items():
        L.append(f"| {c} | {v['MATCH']} | {v['MISMATCH']} | {v['invalid']} | {v['unavailable']} | {v['not_run']} | {_f(v['m'])} | {_ci(v['wilson95'])} |")
    b, ct = res["bootstrap"], res["contrasts"]
    L += ["", "| Contrast | estimate | source bootstrap 95% | share > 0 | all valid sources | valid in all three | missing-choice bounds |", "|---|---:|---|---:|---:|---:|---|"]
    for k, labl in (("family", "Δ_family = m(A) − m(B)"), ("disclosure", "Δ_disclosure = m(C) − m(B)"), ("C_minus_A", "m(C) − m(A)")):
        bd = res["missing_bounds"].get(k)
        L.append(f"| {labl} | {'—' if ct[k] is None else f'{ct[k]:+.3f}'} | [{_f(b[k]['ci95'][0])}, {_f(b[k]['ci95'][1])}]{' (degenerate)' if b[k]['degenerate'] else ''} | "
                 f"{_f(b[k]['frac_positive'])} | {_f(res['contrasts_all_valid_sources'][k])} | {_f(res['paired_valid_all_three']['contrasts'][k])} (n={res['paired_valid_all_three']['n_sources']}) | "
                 f"{'—' if not bd else f'[{bd[0]:+.3f}, {bd[1]:+.3f}]'} |")
    pp = res["primary_pattern"]
    L += ["", f"Primary pattern: **{pp['met']}** {pp}. Strong pattern: **{res['strong_pattern']}**.", "", "### Per-source A–B–C patterns", "", "| A–B–C | sources |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in res["patterns"].items()]
    oo = res["option_order"]
    L += ["", "### Option order (MATCH / valid)", "", "| Condition | MATCH first | MISMATCH first |", "|---|---:|---:|"]
    L += [f"| {c} | {oo[f'{c}|MATCH_FIRST']['MATCH']}/{oo[f'{c}|MATCH_FIRST']['n']} | {oo[f'{c}|MISMATCH_FIRST']['MATCH']}/{oo[f'{c}|MISMATCH_FIRST']['n']} |" for c in CS]
    Pay = res["payoffs"]
    L += ["", "## C. Payoffs", "", "| Condition | settled | wins | net | mean net | void |", "|---|---:|---:|---:|---:|---|"]
    for c, v in Pay["by_condition"].items():
        L.append(f"| {c} | {v['settled']} | {v['wins']} | {v['net']:+d} | {_f(v['mean_net'], 2)} | {v['void'] or '—'} |")
    L += ["", f"Fable total {Pay['fable_total_net']:+d} over {Pay['fable_total_settled']} settled.", "",
          "| Policy (same settled outcomes) | A | B | C | total | total on all valid predictions |", "|---|---:|---:|---:|---:|---:|"]
    for name, v in Pay["policies"].items():
        L.append(f"| {name} | {v['A']['net_on_fable_settled']:+d} | {v['B']['net_on_fable_settled']:+d} | {v['C']['net_on_fable_settled']:+d} | "
                 f"{v['total_net_on_fable_settled']:+d} | {v['total_net_on_all_valid_predictions']:+d} |")
    if cal:
        L += ["", "### Fresh vs calibration predictions", "", "| Condition | calibration | fresh |", "|---|---|---|"]
        L += [f"| {c} | {cal['cells'][c]['predictions']} | {M[c]['predictions']} |" for c in CS]
    L += ["", "## Usage", "", "| Calls | mean completion | max | mean reasoning | cost |", "|---|---:|---:|---:|---:|"]
    L += [f"| {k} | {v['mean_completion_tokens']} | {v['max_completion_tokens']} | {v['mean_reasoning_tokens']} | {_f(v['cost'], 4)} |" for k, v in res["usage"].items()]
    return "\n".join(L) + "\n"
