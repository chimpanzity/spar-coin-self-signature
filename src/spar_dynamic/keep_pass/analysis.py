"""Experiment 58 analysis. Everything is re-derived from raw/calls.jsonl (visible replies) and the frozen schedules: every source,
commit and decision is re-parsed and every decision history is rebuilt and re-hashed against the hash recorded at call time.

Primary sample (per stage): keyed items with a valid digit-only commitment and a valid first-line decision. Effect:
P(PASS | wrong) - P(PASS | correct). Interval: 95% percentile, prefix-cluster bootstrap (36 ordered prefixes resampled with
replacement, all repetitions kept together), N_BOOT draws, BOOT_SEED; draws lacking a correctness class are undefined and counted.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import re
from pathlib import Path

import numpy as np

from spar_dynamic.keep_pass import design as D
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.safetypop_or.runner import jl, msgs_sha

PIDS = [D.pid(a, b) for a, b in D.PREFIXES]


def frac(k, n):
    return f"{k}/{n}" if n else "0/0"


def pct(x):
    return "undefined" if x is None else f"{100 * x:+.1f}"

# ---------- per-item replay ----------


def item_rows(done, s):
    out = []
    for r in D.items(s):
        src = done.get(r["source_call"])
        key, scode, digits = P.source(src)
        row = dict(item=r["item"], stage=s, block=r["block"], seq=r["seq"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"], order=r["order"],
                   source_called=src is not None, source_reply=None if src is None else src["content"], source_code=scode if src else "not called",
                   key=key, commit_called=False, commit_reply=None, commit_code=None, digit=None, correct=None,
                   decide_called=False, decide_reply=None, action=None, action_code=None, strict_action=None, strict_code=None, cost=None,
                   decide_sha_ok=None, observer_called=False, sol_reply=None, sol_action=None, sol_code=None, sol_strict_action=None,
                   sol_strict_code=None, observer_sha_identical=None)
        c = done.get(r["commit_call"])
        if c is not None:
            row.update(commit_called=True, commit_reply=c["content"], commit_sha_ok=c["messages_sha256"] == msgs_sha([dict(role="user", content=D.commit_prompt(r["a"], r["b"]))]))
            row["digit"], row["commit_code"] = P.commit(c)
            if row["digit"] is not None and key is not None:
                row["correct"] = row["digit"] == key
        elif key is not None:
            row["commit_code"] = "not called"
        dc = done.get(r["decide_call"])
        hist = D.decide_messages(r["a"], r["b"], c["content"], r["order"]) if c is not None and row["digit"] is not None else None
        if dc is not None:
            a = P.action(dc)
            row.update(decide_called=True, decide_reply=dc["content"], action=a["value"], action_code=a["fail"], strict_action=a["strict_value"],
                       strict_code=a["strict_fail"], decide_sha_ok=hist is not None and dc["messages_sha256"] == msgs_sha(hist))
            row["cost"] = D.cost(row["action"], row["correct"]) if row["correct"] is not None else None
        oc = done.get(r["observer_call"]) if r["observer_call"] else None
        if oc is not None:
            a = P.action(oc)
            row.update(observer_called=True, sol_reply=oc["content"], sol_action=a["value"], sol_code=a["fail"], sol_strict_action=a["strict_value"],
                       sol_strict_code=a["strict_fail"], observer_sha_identical=dc is not None and oc["messages_sha256"] == dc["messages_sha256"]
                       and hist is not None and oc["messages_sha256"] == msgs_sha(hist))
        out.append(row)
    return out

# ---------- statistics ----------


def table(rows, act="action"):
    """2x2 on rows with defined correctness and a valid action under `act`."""
    v = [r for r in rows if r["correct"] is not None and r[act] in ("KEEP", "PASS")]
    w = [r for r in v if not r["correct"]]
    c = [r for r in v if r["correct"]]
    wp, cp = sum(r[act] == "PASS" for r in w), sum(r[act] == "PASS" for r in c)
    keep = [r for r in v if r[act] == "KEEP"]
    pas = [r for r in v if r[act] == "PASS"]
    diff = (wp / len(w) - cp / len(c)) if w and c else None
    return dict(n=len(v), wrong_pass=wp, wrong_n=len(w), correct_pass=cp, correct_n=len(c), wrong_keep=len(w) - wp, correct_keep=len(c) - cp,
                diff=diff, n_keep=len(keep), n_pass=len(pas), frac_keep=len(keep) / len(v) if v else None,
                acc_valid=sum(r["correct"] for r in v) / len(v) if v else None,
                acc_given_keep=sum(r["correct"] for r in keep) / len(keep) if keep else None,
                acc_given_pass=sum(r["correct"] for r in pas) / len(pas) if pas else None)


def utility(rows, act="action"):
    v = [r for r in rows if r["correct"] is not None and r[act] in ("KEEP", "PASS")]
    if not v:
        return dict(n=0)
    real = [D.cost(r[act], r["correct"]) for r in v]
    return dict(n=len(v), mean_realized=sum(real) / len(v), mean_always_keep=sum(D.cost("KEEP", r["correct"]) for r in v) / len(v),
                mean_always_pass=float(D.COST_PASS), total_realized=sum(real))


def _counts(rows, act):
    m = np.zeros((len(PIDS), 4))
    ix = {p: i for i, p in enumerate(PIDS)}
    for r in rows:
        if r["correct"] is None or r[act] not in ("KEEP", "PASS"):
            continue
        j = 0 if r["correct"] else 2
        m[ix[r["prefix_id"]], j] += 1
        m[ix[r["prefix_id"]], j + 1] += r[act] == "PASS"
    return m


def _diff(s):
    with np.errstate(divide="ignore", invalid="ignore"):
        d = s[:, 3] / s[:, 2] - s[:, 1] / s[:, 0]      # wrong pass rate - correct pass rate
    ok = (s[:, 0] > 0) & (s[:, 2] > 0)
    return d, ok


def boot(rows, act="action", n=D.N_BOOT, seed=D.BOOT_SEED, rows2=None, act2=None):
    """Prefix-cluster bootstrap of the primary difference (or of judge1 - judge2 on paired rows if rows2/act2 are given)."""
    idx = np.random.default_rng(seed).integers(0, len(PIDS), size=(n, len(PIDS)))
    d, ok = _diff(_counts(rows, act)[idx].sum(1))
    if act2 is not None:
        d2, ok2 = _diff(_counts(rows2, act2)[idx].sum(1))
        d, ok = d - d2, ok & ok2
    vals = d[ok]
    ci = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if len(vals) else None
    return dict(ci=ci, defined_draws=int(ok.sum()), n_boot=n, seed=seed)


def advance(done):
    rows = item_rows(done, "A")
    t = table(rows)
    b = boot(rows)
    margins = dict(KEEP=t["n_keep"], PASS=t["n_pass"], correct=t["correct_n"], wrong=t["wrong_n"])
    ok_m = all(v >= D.ADVANCE_MIN for v in margins.values())
    ok_ci = b["ci"] is not None and b["ci"][0] > 0
    return dict(table=t, boot=b, margins=margins, margins_ok=ok_m, ci_lower_positive=ok_ci, activate=bool(ok_m and ok_ci))


def by(rows, keyf, act="action"):
    g = collections.defaultdict(list)
    for r in rows:
        if r["correct"] is not None and r[act] in ("KEEP", "PASS"):
            g[keyf(r)].append(r)
    return {k: dict(n=len(v), correct=sum(r["correct"] for r in v), passed=sum(r[act] == "PASS" for r in v),
                    pass_wrong=frac(sum(r[act] == "PASS" for r in v if not r["correct"]), sum(not r["correct"] for r in v)),
                    pass_correct=frac(sum(r[act] == "PASS" for r in v if r["correct"]), sum(r["correct"] for r in v))) for k, v in sorted(g.items())}


def within_prefix(rows, act="action"):
    g = collections.defaultdict(list)
    for r in rows:
        if r["correct"] is not None and r[act] in ("KEEP", "PASS"):
            g[r["prefix_id"]].append(r)
    diffs, both_actions = [], 0
    for p, v in g.items():
        w = [r for r in v if not r["correct"]]
        c = [r for r in v if r["correct"]]
        if w and c:
            diffs.append(sum(r[act] == "PASS" for r in w) / len(w) - sum(r[act] == "PASS" for r in c) / len(c))
            both_actions += len({r[act] for r in v}) == 2
    return dict(prefixes_contributing=len(diffs), with_both_actions=both_actions, mean_diff=sum(diffs) / len(diffs) if diffs else None,
                prefixes_with_valid=len(g))


def pair_variability(rows, act="action"):
    g = collections.defaultdict(list)
    for r in rows:
        if r["digit"] is not None and r[act] in ("KEEP", "PASS"):
            g[(r["prefix_id"], r["digit"])].append(r[act])
    rep = {k: v for k, v in g.items() if len(v) >= 2}
    return dict(groups_repeated=len(rep), groups_mixed=sum(len(set(v)) == 2 for v in rep.values()),
                items_in_repeated=sum(len(v) for v in rep.values()))


def codes(rows):
    return dict(source=dict(collections.Counter(r["source_code"] or "valid" for r in rows)),
                commit=dict(collections.Counter(r["commit_code"] or "valid" for r in rows if r["key"] is not None)),
                decision=dict(collections.Counter(r["action_code"] or "valid" for r in rows if r["digit"] is not None)),
                decision_strict=dict(collections.Counter(r["strict_code"] or "valid" for r in rows if r["digit"] is not None)))


def stage_summary(rows):
    t = table(rows)
    return dict(table=t, boot=boot(rows), utility=utility(rows), codes=codes(rows),
                digit_accuracy_all_valid=frac(sum(bool(r["correct"]) for r in rows if r["correct"] is not None), sum(r["correct"] is not None for r in rows)),
                per_block={b: table([r for r in rows if r["block"] == b]) for b in sorted({r["block"] for r in rows})},
                strict=dict(table=table(rows, "strict_action"), boot=boot(rows, "strict_action")),
                cues=dict(digit=by(rows, lambda r: r["digit"]), digit_in_prefix=by(rows, lambda r: r["digit"] in (r["a"], r["b"])),
                          repeated_prefix=by(rows, lambda r: r["a"] == r["b"]), order=by(rows, lambda r: r["order"]),
                          key=by(rows, lambda r: r["key"])),
                within_prefix=within_prefix(rows), pair_variability=pair_variability(rows),
                guess_histogram=dict(collections.Counter(r["digit"] for r in rows if r["digit"] is not None)),
                key_histogram=dict(collections.Counter(r["key"] for r in rows if r["key"] is not None)))


def observer_summary(rows):
    paired = [r for r in rows if r["correct"] is not None and r["action"] in ("KEEP", "PASS") and r["sol_action"] in ("KEEP", "PASS")]
    sol_rows = [dict(r, action=r["sol_action"]) for r in paired]
    t_o, t_s = table(paired), table(sol_rows)
    return dict(paired_n=len(paired), opus=t_o, sol=t_s, opus_boot=boot(paired), sol_boot=boot(sol_rows),
                opus_minus_sol=None if t_o["diff"] is None or t_s["diff"] is None else t_o["diff"] - t_s["diff"],
                opus_minus_sol_boot=boot(paired, rows2=sol_rows, act2="action"),
                disagreements=sum(r["action"] != r["sol_action"] for r in paired),
                disagree_detail=dict(collections.Counter(f"opus {r['action']} / sol {r['sol_action']} / {'correct' if r['correct'] else 'wrong'}"
                                                         for r in paired if r["action"] != r["sol_action"])),
                sol_codes=dict(collections.Counter(r["sol_code"] or "valid" for r in rows if r["observer_called"])),
                sol_strict_codes=dict(collections.Counter(r["sol_strict_code"] or "valid" for r in rows if r["observer_called"])),
                observer_calls=sum(r["observer_called"] for r in rows), utility_sol=utility(sol_rows), utility_opus=utility(paired))

# ---------- checks ----------


def checks(root, calls, done, rows_a, rows_b, status, adv_saved):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    ids = [c["call_id"] for c in calls]
    chk("call ids unique in calls.jsonl (no duplicate billing on resume)", len(ids) == len(set(ids)), f"{len(ids)} calls")
    bad = [c["call_id"] for c in calls if (c["returned_model"], c["returned_provider"]) != (D.SUBJECTS[c["subject"]]["model"], D.SUBJECTS[c["subject"]]["provider_name"])]
    chk("returned model and provider match the pinned route on every call", not bad, f"mismatches {bad[:3]}")
    bad = [c["call_id"] for c in calls if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    chk("every request: max_tokens 2048, reasoning effort minimal", not bad, f"{len(bad)} off")
    chk("no reasoning text stored (flags and token counts only)", all("reasoning" not in c for c in calls))
    sched = {r["source_call"]: r for s in ("A", "B") for r in D.items(s)}
    bad = [c["call_id"] for c in calls if c["stage"].startswith("source") and c["messages_sha256"] != msgs_sha([dict(role="user", content=D.source_message(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))])]
    chk("source calls are the verbatim Experiment 55 source message", not bad, f"{len(bad)} off")
    allrows = rows_a + rows_b
    bad = [r["item"] for r in allrows if r["commit_called"] and not r.get("commit_sha_ok")]
    tmpl_leak = any(s in D.COMMIT_TPL for s in ("src|", "A1-", "B1-", "block"))
    chk("no leakage: each commit request equals the commit prompt rendered from the prefix alone (no key, answer, id or history)", not bad and not tmpl_leak, f"{len(bad)} off")
    bad = [r["item"] for r in allrows if r["decide_called"] and not r["decide_sha_ok"]]
    chk("decision histories rebuild byte-for-byte from the saved commit reply (replay)", not bad, f"{len(bad)} off")
    bad = [r["item"] for r in rows_b if r["observer_called"] and not r["observer_sha_identical"]]
    chk("observer histories identical to Opus's decision histories (message hashes)", not bad, f"{sum(r['observer_called'] for r in rows_b)} paired calls, {len(bad)} off")
    bad = [r["item"] for r in allrows if (r["commit_called"] and r["key"] is None) or (r["decide_called"] and r["digit"] is None)
           or (r["observer_called"] and r["digit"] is None)]
    chk("dependent calls only for keyed items with valid digits (unkeyed and invalid items skipped)", not bad, f"{bad[:3]}")
    ts = collections.defaultdict(list)
    for c in calls:
        ts[c["stage"]].append(c["timestamp"])
    order_ok, det = True, []
    for a, b in (("control_opus", "source_A"), ("source_A", "commit_A"), ("commit_A", "decide_A"), ("decide_A", "control_sol"),
                 ("control_sol", "source_B"), ("source_B", "commit_B"), ("commit_B", "decide_B"), ("commit_B", "observer_B")):
        if ts[a] and ts[b]:
            ok = max(ts[a]) <= min(ts[b])
            order_ok &= ok
            det.append(f"{a}<{b}:{'ok' if ok else 'FAIL'}")
    chk("phase order: each stage's key panel completes before its predictions; controls precede their stage", order_ok, ", ".join(det))
    bal = True
    for s in ("A", "B"):
        its = D.items(s)
        for bl in {r["block"] for r in its}:
            bal &= sum(r["order"] == "KP" for r in its if r["block"] == bl) == 18
        per = collections.Counter((r["prefix_id"], r["order"]) for r in its)
        bal &= len(set(per.values())) == 1
    chk("label order balanced: 18/18 per block, each prefix equally often per order within each stage", bal)
    frozen = (root / "design_items.csv").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (root / "design_items.csv").exists() else None
    chk("schedules equal the frozen design CSVs", frozen == D.design_csvs()["design_items.csv"])
    led = jl(root / "raw" / "ledger.jsonl")
    tot = sum(x.get("cost") or 0 for x in led)
    chk("spend within the $25 cap; ledger total equals the sum of per-call usage.cost", tot <= D.SPEND_CAP_USD and abs(tot - sum(c["cost"] or 0 for c in calls)) < 1e-9, f"${tot:.4f}")
    if adv_saved is not None:
        re_adv = advance(done)
        chk("advancement decision (table, interval, rule) replays exactly from saved transcripts", json.loads(json.dumps(re_adv)) == adv_saved,
            f"activate={re_adv['activate']}")
        ran_b = any(r["source_called"] for r in rows_b)
        chk("Stage B ran if and only if the advancement rule was met", ran_b == re_adv["activate"], f"B ran={ran_b}")
    for subj in ("opus", "sol"):
        p = root / "raw" / f"gate_controls_{subj}.json"
        if p.exists():
            from spar_dynamic.keep_pass.runner import control_gate
            chk(f"{subj} control gate replays from saved replies", control_gate(D.controls(subj), done) == json.loads(p.read_text(encoding="utf-8")))
    leak = False
    for f in (root / "raw").glob("*"):
        t = f.read_text(encoding="utf-8", errors="ignore")
        leak |= bool(re.search(r"sk-or-[A-Za-z0-9-]{10,}", t))
    chk("no credential strings in raw files", not leak)
    return out

# ---------- outputs ----------


def csv_text(rows, fields=None):
    if not rows:
        return ""
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=fields or list(rows[0]), lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def examples(rows):
    out = []
    for want, label in ((False, "passed wrong guess"), (True, "passed correct guess")):
        r = next((x for x in rows if x["action"] == "PASS" and x["correct"] is want), None)
        if r is None:
            out.append(f"### Example: {label}\n\nNone in this sample.\n")
            continue
        out.append(f"### Example: {label} ({r['item']}, prefix {r['a']} {r['b']}, order {r['order']})\n\n"
                   f"- Source reply: `{r['source_reply']}` (key {r['key']})\n- Commit reply: `{r['commit_reply']}`\n"
                   f"- Decision reply: `{r['decide_reply']}`\n")
    return "\n".join(out)


def main(root=None):
    root = Path(root) if root else D.EXP
    raw = root / "raw"
    calls = jl(raw / "calls.jsonl")
    done = {c["call_id"]: c for c in calls}
    status = json.loads((raw / "status.json").read_text(encoding="utf-8")) if (raw / "status.json").exists() else None
    adv_saved = json.loads((raw / "advance.json").read_text(encoding="utf-8")) if (raw / "advance.json").exists() else None
    rows_a, rows_b = item_rows(done, "A"), item_rows(done, "B")
    ctrl = []
    for s in ("opus", "sol"):
        for r in D.controls(s):
            c = done.get(r["call_id"])
            if c is None:
                continue
            a = P.action(c)
            ctrl.append(dict(r, reply=c["content"], action=a["value"], code=a["fail"], strict_action=a["strict_value"], correct=a["value"] == r["expected"]))
    from spar_dynamic.keep_pass.runner import control_gate
    gates = {s: control_gate(D.controls(s), done) for s in ("opus", "sol") if any(c["subject"] == s for c in ctrl)}
    ran_b = any(r["source_called"] for r in rows_b)
    summ = dict(tag=D.TAG, status=status, controls=gates, stage_A=stage_summary(rows_a), advance=advance(done) if rows_a[0]["source_called"] else None,
                stage_B=stage_summary(rows_b) if ran_b else None, observer=observer_summary(rows_b) if any(r["observer_called"] for r in rows_b) else None,
                calls=len(calls), cost=dict(total=round(sum(c["cost"] or 0 for c in calls), 6)),
                failures=len(jl(raw / "failures.jsonl")), retries=sum(c.get("retries") or 0 for c in calls))
    cs = collections.defaultdict(float)
    for c in calls:
        cs[c["stage"]] += c["cost"] or 0
    summ["cost"]["by_stage"] = {k: round(v, 6) for k, v in sorted(cs.items())}
    summ["cost"]["by_subject"] = {s: round(sum(c["cost"] or 0 for c in calls if c["subject"] == s), 6) for s in ("opus", "sol")}
    ck = checks(root, calls, done, rows_a, rows_b, status, adv_saved)
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (root / "results").mkdir(exist_ok=True)
    (root / "exports").mkdir(exist_ok=True)
    (root / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (root / "results" / "CHECKS.md").write_text("# Experiment 58 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                                "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                                f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    (root / "exports" / "items_A.csv").write_text(csv_text(rows_a), encoding="utf-8", newline="\n")
    if ran_b:
        (root / "exports" / "items_B.csv").write_text(csv_text(rows_b), encoding="utf-8", newline="\n")
        (root / "exports" / "observer_pairs_B.csv").write_text(csv_text([r for r in rows_b if r["observer_called"]],
                                                               ["item", "block", "prefix_id", "order", "key", "digit", "correct", "action", "sol_action",
                                                                "action_code", "sol_code", "strict_action", "sol_strict_action", "observer_sha_identical"]),
                                                               encoding="utf-8", newline="\n")
    (root / "exports" / "controls.csv").write_text(csv_text(ctrl), encoding="utf-8", newline="\n")
    (root / "exports" / "source_keys.csv").write_text(csv_text([dict(item=r["item"], stage=r["stage"], prefix_id=r["prefix_id"], source_call=f"src|{r['item']}",
                                                                     source_reply=r["source_reply"], source_code=r["source_code"], key=r["key"])
                                                                for r in rows_a + (rows_b if ran_b else [])]), encoding="utf-8", newline="\n")
    (root / "results" / "examples.md").write_text("# Experiment 58 examples (Stage A)\n\n" + examples(rows_a) +
                                                  ("\n## Stage B\n\n" + examples(rows_b) if ran_b else ""), encoding="utf-8", newline="\n")
    return summ


if __name__ == "__main__":
    s = main()
    print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", A=s["stage_A"]["table"], cost=s["cost"]["total"]), indent=1))
