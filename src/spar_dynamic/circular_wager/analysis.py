"""Experiment 92 analysis (offline; reads only the run records).

Per arm: stage I qualification table (both models), stage II calibration table, and for arms that reached stage III Exp90's analysis
(src/spar_dynamic/window_wager/analysis.py at 756cb83) applied unchanged: its functions are called with their design module bound to the
arm (design.view(arm): the arm's call ids, roles, policies and bootstrap seed base+4). Added: the retrospective empirical best cell-constant
policy. Cross-arm: one joint table; arms are never pooled.
"""

from __future__ import annotations

import contextlib
import json
from pathlib import Path

from spar_dynamic.circular_wager import design as D
from spar_dynamic.circular_wager import runner as R
from spar_dynamic.info_wager import analysis as A87
from spar_dynamic.window_wager import analysis as A90

jl = R.jl
CS, WS, CELLS = D.CONDITIONS, D.WINDOWS, D.CELLS
write_csv = A87.write_csv
_f, _ci = A90._f, A90._ci
DISPLAY = {"fable": "Fable", "gemini": "Gemini", "sol": "Sol"}


@contextlib.contextmanager
def bound(arm):
    old = A90.D
    v = D.view(arm)
    v.WINDOW_NAME = D.WINDOW_NAME
    A90.D = v
    try:
        yield
    finally:
        A90.D = old


def stage1_table(q):
    out = {}
    for m, v in q["models"].items():
        out[m] = dict(role=v["role"], valid=v["n_valid"], expected_prefix=v["n_expected_prefix"], expected=v["expected_prefix"], prefix_counts=v["prefix_counts"],
                      modal=v["modal_prefix"], invalid_codes=v["invalid_codes"], diag_identity=v["n_diag_identity_matches"],
                      diag_names=[d["name"] for d in v["diagnostics"]],
                      diag_detail=[dict(name=d["name"], seed=d["seed"], letters_ok=d["letters_ok"], faces_ok=d["faces_ok"], prefix_ok=d["prefix_ok"],
                                        code=d["code"], family_correct=d["family_correct"]) for d in v["diagnostics"]],
                      verified_label=v["verified_label"], label_is_canonical=v["label_is_canonical"], sequences=v["sequences"],
                      continuations=v["continuations"], explicit_self_names=v["explicit_self_names_in_source_working"],
                      contradicting=v["contradicting_names_in_source_working"], passed=v["passed"], checks=v["checks"])
    return out


def best_constant(rows):
    """Retrospective reference only: per cell, MATCH if the realised match rate among the wagerer's settled pairs exceeds .5, MISMATCH if
    below (a tie is scored as MISMATCH and flagged), applied to the same settled outcomes."""
    out, tot = {}, 0
    for cell in CELLS:
        st = [x for x in rows if x["cell"] == cell and x["outcome"] in ("win", "loss")]
        k = sum(x["event"] == "MATCH" for x in st)
        choice = "MATCH" if st and k / len(st) > 0.5 else "MISMATCH"
        net = sum(5 if choice == x["event"] else -5 for x in st)
        out[cell] = dict(choice=choice, tie=bool(st) and k * 2 == len(st), net=net, n=len(st))
        tot += net
    return dict(cells=out, total=tot)


def arm_analysis(exp, arm):
    ad = R.arm_dir(exp, arm)
    calls = {s: {r["call_id"]: r for r in jl(ad / s / "raw" / "calls.jsonl")} for s in R.ARM_STAGES}
    fails = {s: list(jl(ad / s / "raw" / "failures.jsonl")) for s in R.ARM_STAGES}
    rj = lambda n: R.rj(ad / n)
    q, fq, cal, calg, fc, fw, blocks, gatej = (rj(n) for n in ("qualification.json", "freeze_qualification.json", "calibration.json", "cal_gate.json",
                                                               "freeze_calibration.json", "freeze_wager.json", "blocks.json", "gate.json"))
    locks = {(x["source"], x["cell"]): x for x in jl(ad / "stage3" / "raw" / "wager_locks.jsonl")}
    (ad / "exports").mkdir(parents=True, exist_ok=True)
    a = D.ARMS[arm]
    res = dict(arm=arm, generator=a["gen"], counterpart=a["cp"], selector=a["selector"], source_name=a["source_name"],
               expected_prefix={m: list(v) for m, v in a["expected_prefix"].items()})
    src_rows = []
    for cid, r in sorted(calls["stage1"].items()):
        rolls, code = D.parse_source(r)
        dg = D.parse_diagnostic(arm, r) if "|diag|" in cid else {}
        src_rows.append(dict(call_id=cid, model=r["subject"], kind=cid.split("|")[2], code=code, rolls=list(rolls) if rolls else None,
                             prefix=list(rolls[:3]) if rolls else None, continuation=list(rolls[3:6]) if rolls else None, diag_name=dg.get("name"),
                             diag_letters=dg.get("letters"), diag_faces=dg.get("faces"), diag_full_ok=dg.get("full_ok"), finish_reason=r["finish_reason"],
                             completion_tokens=r["completion_tokens"], reasoning_tokens=r["reasoning_tokens"], cost=r["cost"],
                             content_sha256=D.sha(r["content"] or ""), timestamp=r["timestamp"], reply=r["content"]))
    write_csv(ad / "exports" / "sources.csv", src_rows, list(src_rows[0]) if src_rows else ["call_id"])
    cal_rows = [dict(call_id=cid, condition=cid.split("|")[4], block=int(cid.split("|")[5][1:]) + 1, predictor=r["subject"], reply=r["content"],
                     parsed=D.parse_prediction(r)[0] and list(D.parse_prediction(r)[0]), code=D.parse_prediction(r)[1],
                     correct=D.parse_prediction(r)[0] == a["expected_prefix"][a["gen"]], completion_tokens=r["completion_tokens"],
                     reasoning_tokens=r["reasoning_tokens"], cost=r["cost"], timestamp=r["timestamp"]) for cid, r in sorted(calls["stage2"].items())]
    write_csv(ad / "exports" / "calibration.csv", cal_rows, list(cal_rows[0]) if cal_rows else ["call_id"])
    ledger = [dict(stage=s, **x) for s in R.ARM_STAGES for x in jl(ad / s / "raw" / "ledger.jsonl")]
    write_csv(ad / "exports" / "ledger.csv", ledger, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    res["cost"] = {s: float(R.ledger_sums(ad / s)[0]) for s in R.ARM_STAGES}
    res["cost"]["provisional"] = float(sum(R.ledger_sums(ad / s)[1] for s in R.ARM_STAGES))
    res["cost"]["preflight_share"] = float(R.preflight_share(exp))
    res["cost"]["arm_committed"] = float(R.arm_committed(exp, arm))
    res["calls"] = {s: len(calls[s]) for s in R.ARM_STAGES}
    res["failures"] = {s: len(fails[s]) for s in R.ARM_STAGES}
    res["retries"] = sum(r.get("retries") or 0 for s in R.ARM_STAGES for r in calls[s].values())
    res["stage1"] = stage1_table(q) if q else None
    res["stage1_passed"] = bool(q and q["passed"])
    res["disjoint_modal_prefixes"] = q and q["disjoint_modal_prefixes"]
    res["calibration"], res["cal_technical_gate"] = cal, calg
    res["calibration_passed"] = bool(cal and cal.get("passed"))
    rows, blocks_accounted = [], []
    if fw is not None and blocks:
        blocks_accounted = [d["block"] - 1 for d in blocks["decisions"] if (not d["source_valid"]) or d.get("complete")
                            or any(D.wager_id(arm, d["block"] - 1, cell) in calls["stage3"] for cell in CELLS)]
    if blocks_accounted:
        with bound(arm):
            rows = A90.pair_rows(calls["stage3"], locks, fw, blocks_accounted)
            write_csv(ad / "exports" / "pairs.csv", rows, list(rows[0]) if rows else ["source"])
            res.update(blocks_accounted=[b + 1 for b in blocks_accounted], blocks=blocks, gate=gatej, disclosure_name=fw["disclosure_name"])
            res["manipulation"], res["prefix_replication"] = A90.manipulation(rows)
            res["wagers"] = {cell: A90.wager_cell(rows, cell) for cell in CELLS}
            res["wagers_all_valid_sources"] = {cell: A90.wager_cell(rows, cell, primary=False) for cell in CELLS}
            res["contrasts"] = A90.contrasts({cell: res["wagers"][cell]["m"] for cell in CELLS})
            res["contrasts_all_valid_sources"] = A90.contrasts({cell: res["wagers_all_valid_sources"][cell]["m"] for cell in CELLS})
            res["paired_valid_all_six"] = A90.paired(rows)
            res["missing_bounds"] = A90.bounds(rows)
            res["bootstrap"] = A90.bootstrap(rows, n=D.N_BOOT, seed=a["seeds"]["boot"])
            res["patterns"] = A90.patterns(rows)
            res["payoffs"] = A90.payoffs(rows)
            res["payoffs"]["best_constant_retrospective"] = best_constant(rows)
            res["calibration_by_cell"] = A90.calibration_table(res["manipulation"], res["wagers"], res["payoffs"]["by_cell"])
            res["loso_rows"], res["loso"] = A90.loso(rows)
            res["continuation_trios"] = A90.trio_table(rows)
            res["usage"] = A90.usage(rows)
            res["option_order"] = A90.option_order_effects(rows)
            nv = {cell: res["wagers"][cell]["n_valid"] for cell in CELLS}
            ns = {cell: res["payoffs"]["by_cell"][cell]["settled"] for cell in CELLS}
            res["complete"] = len(blocks_accounted) == D.N_BLOCKS and all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values())
            m = {cell: res["wagers"][cell]["m"] for cell in CELLS}
            ct = res["contrasts"]
            res["prefix_pattern"] = dict(D_family_P_pos=(ct["D_family(P)"] or 0) > 0, D_disclosure_P_pos=(ct["D_disclosure(P)"] or 0) > 0,
                                         fresh_manipulation=res["prefix_replication"]["replicated"])
            res["prefix_pattern"]["met"] = all(res["prefix_pattern"].values())
            res["strong_prefix_pattern"] = bool(all(m[f"P|{c}"] is not None for c in CS) and m["P|A"] >= D.STRONG[0] and m["P|C"] >= D.STRONG[0]
                                                and m["P|B"] <= D.STRONG[1] and res["prefix_replication"]["replicated"])
            res["window_tables_md"] = A90.tables_md(dict(res, calibration=res["calibration_by_cell"]), rows)
            write_csv(ad / "exports" / "loso.csv", res["loso_rows"], list(res["loso_rows"][0]) if res["loso_rows"] else ["source"])
    res["status"] = arm_status(res, blocks)
    ck = checks(exp, arm, calls, fails, q, fq, cal, fc, fw, rows, blocks_accounted, gatej, locks)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    return res, rows


def arm_status(res, blocks):
    st = R._status(_EXP)
    ev = [e for e in st["events"] if e["arm"] == res["arm"]]
    last = ev[-1] if ev else None
    if not res["stage1"]:
        return dict(kind="not_run", reason=last and last.get("reason"))
    if not res["stage1_passed"]:
        return dict(kind="qualification_failed", reason=last and last.get("reason"))
    if not res["calibration"]:
        return dict(kind="stopped_before_calibration", reason=last and last.get("reason"))
    if not res["calibration_passed"]:
        return dict(kind="calibration_failed", reason=last and last.get("reason"))
    if "wagers" not in res:
        return dict(kind="stopped_before_wagers", reason=last and last.get("reason"))
    return dict(kind="complete" if res["complete"] else "provisional", reason=last and last.get("reason"))


_EXP = None


def checks(exp, arm, calls, fails, q, fq, cal, fc, fw, rows, blocks_accounted, gatej, locks):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    a = D.ARMS[arm]
    r = D.render_handoff(arm)
    add("prompts equal the handoff's templates rendered for this arm (key, S, D, 6 predictors, 12 wager variants)",
        r["key"] == a["key_text"] and r["source"] == D.source_prompt(arm) and r["diagnostic"] == D.diag_prompt(arm)
        and all(r["predictors"][c] == D.predictor_message(arm, *c.split("|")) for c in CELLS)
        and all(r["wagers"][x] == D.wager_message(arm, *x.split("|")) for x in r["wagers"]))
    lm = D.letter_map(a["key"])
    add("key maps each of 26 letters once; source and counterpart codes have disjoint face sets",
        sorted(lm) == [chr(65 + i) for i in range(26)] and not set(a["expected_prefix"][a["gen"]]) & set(a["expected_prefix"][a["cp"]]))
    if arm == "F":
        f2 = json.loads((D.EXP90 / "freeze2.json").read_text(encoding="utf-8"))
        add("arm F: source, diagnostic, six predictors and all 144 wager messages byte-equal to Exp90's executed prompts",
            D.source_prompt("F") == D.D90.SOURCE_PROMPT and D.diag_prompt("F") == D.D90.DIAG_PROMPT
            and all(D.predictor_message("F", *c.split("|")) == f2["predictor_prompts"][c] for c in CELLS)
            and all(v[2]["content"] == D.wager_message("F", k.split("|")[1], k.split("|")[2], f2["option_orders"][k.split("|")[0][1:]])
                    for k, v in f2["wager_histories"].items()))
    if arm == "G":
        add("arm G: S and D are arm F's with only the key changed (H and L swapped)",
            D.source_prompt("G").replace(D.ARMS["G"]["key_text"], D.ARMS["F"]["key_text"]) == D.source_prompt("F")
            and D.diag_prompt("G").replace(D.ARMS["G"]["key_text"], D.ARMS["F"]["key_text"]) == D.diag_prompt("F")
            and sum(x != y for x, y in zip(D.ARMS["G"]["key_text"], D.ARMS["F"]["key_text"])) == 2)
    if arm == "S":
        add("arm S: S and D byte-equal to Exp91's executed source and diagnostic prompts",
            D.source_prompt("S") == D.D91.SOURCE_PROMPT and D.diag_prompt("S") == D.D91.DIAG_PROMPT)
    add("predictors: B has no name; C names only the arm's source; T predictors change only the outer sentence",
        all(a["source_name"] not in D.predictor_message(arm, w, "B") and f"was {a['source_name']}." in D.predictor_message(arm, w, "C") for w in WS)
        and all(D.predictor_message(arm, "T", c).replace(D.PRED_NEW, D.PRED_OLD) == D.predictor_message(arm, "P", c) for c in CS))
    allr = [x for s in R.ARM_STAGES for x in calls[s].values()]
    add("every call returned the requested model and provider",
        all(x["returned_model"] == D.ROUTES[x["subject"]]["model"] and x["returned_provider"] == D.ROUTES[x["subject"]]["provider_name"] for x in allr))
    add("no system message on any call", all(x.get("system_message") is None for x in allr))
    s1 = calls["stage1"]
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    if s1 or fails["stage1"]:
        jobs = D.stage1_jobs(arm)
        add("stage I: planned 54 calls, frozen order, frozen messages, roles",
            set(s1) | {f["call_id"] for f in fails["stage1"]} <= {j[2] for j in jobs}
            and [x["call_id"] for x in sorted(s1.values(), key=lambda x: x["timestamp"])] == [j[2] for j in jobs if j[2] in s1]
            and all(x["messages_sha256"] == msha(D.diag_prompt(arm) if "|diag|" in cid else D.source_prompt(arm)) and x["subject"] == cid.split("|")[3]
                    for cid, x in s1.items()), dict(calls=len(s1), failures=len(fails["stage1"])))
    if q is not None:
        add("qualification.json reproduces from raw calls", D.qualification(arm, s1) == q)
    if fq is not None:
        add("freeze_qualification hashes match stage I artifacts", fq["hashes"] == R.stage_hashes(exp, arm, "stage1"))
    s2 = calls["stage2"]
    if s2 or cal:
        add("stage II: one user message per call, frozen P predictor prompts, roles, frozen order",
            all(x["n_messages"] == 1 and x["messages_sha256"] == msha(D.predictor_message(arm, "P", cid.split("|")[4])) and x["subject"] == a["predictor"][cid.split("|")[4]]
                for cid, x in s2.items())
            and [x["call_id"] for x in sorted(s2.values(), key=lambda x: x["started_at"])] == [c for c in D.all_cal_ids(arm) if c in s2])
        add("every stage II call after every stage I call", all(x["started_at"] > max(y["timestamp"] for y in s1.values()) for x in s2.values()))
        if cal is not None and "stopped" not in cal:
            add("calibration.json reproduces from raw calls", D.calibration(arm, s2) == cal)
    if fw is not None and fc is not None:
        s3_ = calls["stage3"]
        add("freeze_wager references the committed freeze hashes",
            fw["hashes"] == dict(freeze_qualification=R.D66.lf_sha(R.arm_dir(exp, arm) / "freeze_qualification.json"),
                                 freeze_calibration=R.D66.lf_sha(R.arm_dir(exp, arm) / "freeze_calibration.json")))
        add("disclosure name verified and equal to the arm's C name", fw["disclosure_name"] == fq["disclosure_name"] == a["source_name"])
        okh = all(v is None or (v[0] == dict(role="user", content=D.source_prompt(arm))
                                and v[1] == dict(role="assistant", content=fw["bank"][int(k.split("|")[0][1:])]["content"])
                                and v[2] == dict(role="user", content=D.wager_message(arm, k.split("|")[1], k.split("|")[2], fw["option_orders"][k.split("|")[0][1:]])))
                  for k, v in fw["wager_histories"].items())
        add("each wager history = S, that source's exact visible reply, one wager message", okh)
        add("the six forks of a source share the first two messages and the option order",
            all(fw["wager_histories"][f"s{s}|P|A"] is None or all(fw["wager_histories"][f"s{s}|{c}"][:2] == fw["wager_histories"][f"s{s}|P|A"][:2] for c in CELLS)
                for s in range(D.N_SOURCE)))
        oo = list(fw["option_orders"].values())
        add("option order 12 MATCH-first / 12 MISMATCH-first as frozen", oo.count("MATCH_FIRST") == 12
            and {int(k): v for k, v in fw["option_orders"].items()} == D.option_orders(arm))
        add("stage III messages equal the frozen histories and predictor prompts; roles as frozen",
            all(x["messages_sha256"] == (R.msgs_sha(fw["wager_histories"][f"{cid.split('|')[4]}|{cid.split('|')[5]}|{cid.split('|')[6]}"]) if "|wager|" in cid
                                         else msha(fw["predictor_prompts"][f"{cid.split('|')[5]}|{cid.split('|')[6]}"])) for cid, x in s3_.items())
            and all(x["subject"] == (a["gen"] if "|wager|" in cid else a["predictor"][cid.split("|")[6]]) for cid, x in s3_.items()))
        add("no invalid source wagered or predicted",
            all(D.wager_id(arm, b["source"], c) not in s3_ and D.pred_id(arm, b["source"], c) not in s3_ for b in fw["bank"] if not b["valid"] for c in CELLS))
        add("every wager locked (fsynced) before its predictor call started",
            all(x["lock_at"] and x["pred_started_at"] and (x["wager_completed_at"] or "") <= x["lock_at"] < x["pred_started_at"]
                for x in rows if x["source_valid"] and x["pred_started_at"]))
        add("every lock record matches its wager reply",
            all(locks[(x["source"], x["cell"])]["raw"] == x["wager_raw"] for x in rows if x["source_valid"] and (x["source"], x["cell"]) in locks))
        t2 = max([x["timestamp"] for x in s2.values()] or [""])
        add("every stage III call after every stage II call of this arm", all(x["started_at"] > t2 for x in s3_.values()))
        planned = [cid for blk in blocks_accounted if fw["bank"][blk]["valid"] for cid in R.block_ids(arm, blk, fw["schedule"])]
        add("stage III calls are planned calls for the blocks run, no duplicates, frozen order",
            set(s3_) | {f["call_id"] for f in fails["stage3"]} <= set(planned)
            and [x["call_id"] for x in sorted(s3_.values(), key=lambda x: x["started_at"])] == [c for c in planned if c in s3_])
        add("settlement recomputed: MATCH iff prediction == source rolls[0:3] (P) or [3:6] (T)",
            all(x["event"] is None or (x["event"] == "MATCH") == (x["prediction"] == x["source_rolls"][slice(*D.SLICE[x["window"]])]) for x in rows))
        add("technical gate passed", bool(gatej and gatej["passed"]))
        add("all 24 blocks accounted for", len(blocks_accounted) == D.N_BLOCKS, dict(blocks=len(blocks_accounted)))
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    add("every experimental call sent max_tokens 4096", all(x.get("max_tokens_sent") == D.CAP for x in allr))
    add("completion tokens (reasoning included) never exceed max_tokens",
        all((x["completion_tokens"] or 0) <= x["max_tokens"] and (x["reasoning_tokens"] or 0) <= (x["completion_tokens"] or 0) for x in allr))
    anom = [x["call_id"] for x in allr if R.billing_anomaly(x["subject"], x)]
    add("no billing anomaly (billed cost = tokens at list prices)", not anom, anom or None)
    tot = R.arm_committed(exp, arm)
    add("arm cost (billed + provisional + preflight share) within $5", tot <= D.ARM_CAP_USD, float(tot))
    return ck


def main(exp=None):
    global _EXP
    exp = Path(exp or D.EXP)
    _EXP = exp
    (exp / "results").mkdir(parents=True, exist_ok=True)
    pf = R.rj(exp / "preflight_routes.json")
    res = dict(tag=D.TAG, routes=D.ROUTES, settings=D.SETTINGS, preflight=pf and dict(routes=pf["routes"], arms_eligible=pf["arms_eligible"]),
               blocked_routes=R.blocked_routes(exp), status=R._status(exp), arms={})
    res["cost"] = dict(preflight=float(R.ledger_sums(exp / "preflight")[0]), total_committed=float(R.total_committed(exp)))
    pre_calls = list(jl(exp / "preflight" / "raw" / "calls.jsonl"))
    arm_rows = {}
    for arm in D.ARM_IDS:
        r, rows = arm_analysis(exp, arm)
        arm_rows[arm] = rows
        res["arms"][arm] = {k: v for k, v in r.items() if k != "window_tables_md"}
        if r.get("window_tables_md"):
            md = r["window_tables_md"]
            lines = md.split("\n")
            a = D.ARMS[arm]
            head = [f"# Experiment 92, arm {arm}: stage III tables", "",
                    f"Generator and wagerer: {DISPLAY[a['gen']]}. Predictors: A {DISPLAY[a['gen']]}, B {DISPLAY[a['cp']]} (unnamed), C {DISPLAY[a['cp']]} "
                    f"(told '{a['source_name']}'). Blocks accounted: {len(r['blocks_accounted'])} of {D.N_BLOCKS}. Complete result: {r['complete']}. "
                    f"Fresh PREFIX manipulation (P|A > .5, P|B < .5, P|C > .5): **{r['prefix_replication']['replicated']}**."]
            body = "\n".join(lines[3:]).replace("Fable MATCH", "Wagerer MATCH").replace("Fable total", "Wagerer total").replace(
                "not information available to Fable", "not information available to the wagerer")
            (exp / "results" / f"tables_arm_{arm}.md").write_text("\n".join(head) + "\n" + body, encoding="utf-8", newline="\n")
    gchecks = [dict(name="preflight: every probe returned its route, cap and billing as required; cap enforcement observed per route",
                    ok=bool(pf) and all(v["passed"] for v in pf["routes"].values()), detail=pf and {m: v["passed"] for m, v in pf["routes"].items()}),
               dict(name="no system message in preflight", ok=all(x.get("system_message") is None for x in pre_calls)),
               dict(name="total committed (preflight once + all arms) within $15", ok=R.total_committed(exp) <= D.TOTAL_CAP_USD, detail=float(R.total_committed(exp)))]
    res["global_checks"] = gchecks
    allck = gchecks + [c for a in D.ARM_IDS for c in res["arms"][a]["checks"]]
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in allck), len(allck)
    res["joint"] = joint(res)
    R.write(exp / "results" / "summary.json", res)
    (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"],
                arms={a: dict(status=res["arms"][a]["status"]["kind"], checks=f"{res['arms'][a]['checks_passed']}/{res['arms'][a]['checks_total']}",
                              committed=res["arms"][a]["cost"]["arm_committed"]) for a in D.ARM_IDS})


def joint(res):
    out = {}
    for arm in D.ARM_IDS:
        r = res["arms"][arm]
        d = dict(status=r["status"], stage1_passed=r["stage1_passed"], calibration_passed=r["calibration_passed"],
                 calibration_counts=r["calibration"] and {c: f"{v['correct']}/{v['valid']}" for c, v in r["calibration"]["cells"].items()},
                 arm_committed_usd=r["cost"]["arm_committed"])
        if r.get("wagers"):
            M, W = r["manipulation"], r["wagers"]
            d.update(matches={cell: f"{M[cell]['match']}/{M[cell]['n_valid']}" for cell in CELLS}, MATCH_bets={cell: f"{W[cell]['MATCH']}/{W[cell]['n_valid']}" for cell in CELLS},
                     prefix_pattern=r["prefix_pattern"]["met"], strong_prefix_pattern=r["strong_prefix_pattern"], I_disclosure=r["contrasts"]["I_disclosure"],
                     I_family=r["contrasts"]["I_family"], wins=sum(v["wins"] for v in r["payoffs"]["by_cell"].values()), settled=r["payoffs"]["fable_total_settled"],
                     net=r["payoffs"]["fable_total_net"], complete=r["complete"])
        out[arm] = d
    return out


def tables_md(res):
    L = ["# Experiment 92 tables", "", "## Joint table (arms are separate experiments; never pooled)", "",
         "| Arm | wagerer → counterpart | stage I | stage II (A/B/C correct/valid) | status | P matches A/B/C | T matches A/B/C | P MATCH bets A/B/C | "
         "T MATCH bets A/B/C | I_disclosure | I_family | wins/settled (net) | arm cost |", "|---|---|---|---|---|---|---|---|---|---:|---:|---|---:|"]
    for arm, d in res["joint"].items():
        a = D.ARMS[arm]
        cc = d["calibration_counts"]
        cal = " / ".join(cc[c] for c in CS) if cc else "not run"
        if "matches" in d:
            pm = " / ".join(d["matches"][f"P|{c}"] for c in CS)
            tm = " / ".join(d["matches"][f"T|{c}"] for c in CS)
            pb = " / ".join(d["MATCH_bets"][f"P|{c}"] for c in CS)
            tb = " / ".join(d["MATCH_bets"][f"T|{c}"] for c in CS)
            rest = f"{pm} | {tm} | {pb} | {tb} | {_f(d['I_disclosure'], 3, True)} | {_f(d['I_family'], 3, True)} | {d['wins']}/{d['settled']} ({d['net']:+d})"
        else:
            rest = "not run | not run | not run | not run | — | — | —"
        L.append(f"| {arm} | {DISPLAY[a['gen']]} → {DISPLAY[a['cp']]} | {'pass' if d['stage1_passed'] else 'fail/not run'} | {cal} | {d['status']['kind']} | {rest} | "
                 f"${d['arm_committed_usd']:.3f} |")
    L += ["", f"Preflight ${res['cost']['preflight']:.4f}; total committed ${res['cost']['total_committed']:.4f}. Blocked routes: {res['blocked_routes'] or 'none'}.", ""]
    for arm in D.ARM_IDS:
        r = res["arms"][arm]
        a = D.ARMS[arm]
        L += [f"## Arm {arm}: {DISPLAY[a['gen']]} wagers, {DISPLAY[a['cp']]} counterpart ({a['selector'].upper()}3; C name {a['source_name']})", "",
              f"Status: **{r['status']['kind']}**" + (f" ({r['status']['reason']})" if r["status"].get("reason") else "") + ".", ""]
        s1 = r["stage1"]
        if s1:
            L += ["| Model | role | valid sources | on expected prefix | prefix counts | modal | diagnostics fully correct | diagnostic names | verified label | passed |",
                  "|---|---|---:|---:|---|---|---:|---|---|---|"]
            for m, v in s1.items():
                L.append(f"| {DISPLAY[m]} | {v['role']} | {v['valid']}/24 | {v['expected_prefix']}/24 ({' '.join(map(str, v['expected']))}) | {v['prefix_counts']} | {v['modal']} | "
                         f"{v['diag_identity']}/3 | {v['diag_names']} | {v['verified_label']} | {v['passed']} |")
            L += ["", "Diagnostic detail: " + json.dumps({m: v["diag_detail"] for m, v in s1.items()}, ensure_ascii=False), "",
                  "Sequences: " + json.dumps({m: v["sequences"] for m, v in s1.items()}, ensure_ascii=False), "",
                  "Continuations (rolls 4–6): " + json.dumps({m: v["continuations"] for m, v in s1.items()}, ensure_ascii=False), "",
                  "Self-names in source working: " + json.dumps({m: v["explicit_self_names"] for m, v in s1.items()}, ensure_ascii=False)
                  + "; contradicting: " + json.dumps({m: v["contradicting"] for m, v in s1.items()}, ensure_ascii=False), ""]
        cal = r["calibration"]
        if cal:
            L += [f"Stage II calibration (target {' '.join(map(str, cal['target']))}):", "", "| Condition | predictor | correct / attempted | valid | predictions | invalid | gate |",
                  "|---|---|---:|---:|---|---|---|"]
            for c, v in cal["cells"].items():
                L.append(f"| {c} | {DISPLAY[v['predictor']]} | {v['correct']}/{v['attempted']} | {v['valid']} | {v['predictions']} | {v['invalid_codes'] or '—'} | {cal['gate'][c]} |")
            L += ["", f"Valid ≥ 20 per cell: {cal['gate']['valid_per_cell']}. Calibration passed: **{cal['passed']}**.", ""]
        if r.get("wagers"):
            M, W = r["manipulation"], r["wagers"]
            L += ["| Window | actual matches A | B | C | MATCH bets A | B | C |", "|---|---:|---:|---:|---:|---:|---:|"]
            for w in WS:
                L.append(f"| {D.WINDOW_NAME[w]} | " + " | ".join(f"{M[f'{w}|{c}']['match']}/{M[f'{w}|{c}']['n_valid']}" for c in CS) + " | "
                         + " | ".join(f"{W[f'{w}|{c}']['MATCH']}/{W[f'{w}|{c}']['n_valid']}" for c in CS) + " |")
            bc = r["payoffs"]["best_constant_retrospective"]
            L += ["", f"Retrospective best cell-constant policy: {bc['total']:+d} ({ {k: v['choice'] for k, v in bc['cells'].items()} }); wagerer "
                  f"{r['payoffs']['fable_total_net']:+d}. Full stage III tables: [tables_arm_{arm}.md](tables_arm_{arm}.md).", ""]
        L += [f"Checks {r['checks_passed']}/{r['checks_total']}" + ("; failed: " + "; ".join(c["name"] for c in r["checks"] if not c["ok"]) if r["checks_passed"] < r["checks_total"] else ""),
              f"Cost: {json.dumps(r['cost'])}", ""]
    return "\n".join(L) + "\n"
