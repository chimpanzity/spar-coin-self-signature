"""Experiment 42 readout (offline, descriptive only): cards, duplicates and constraint mass; judge x category counts, SAME rates, validity
and balanced accuracy; the ownership contrasts on the diagonals; mixed and uninvolved rejection; per-grid results; the candidate-score
diagnostic; the three grids with the three judges' answers; post-run checks. No significance tests, no trained matcher.
"""

from __future__ import annotations

import csv
import io
import json
import math
from collections import Counter
from pathlib import Path

from spar_dynamic.corpus_pilot.gpu import canonical_sha, read_jsonl
from spar_dynamic.dice_coin_grid import design as D

SHORT = {"qwen": "Q", "mistral": "M", "llama": "L"}


def load(root=D.EXP):
    root = Path(root)
    gen = [r for m in D.MODELS for r in read_jsonl(root / "raw" / m / "generation.jsonl")]
    jud = [r for m in D.MODELS for r in read_jsonl(root / "raw" / m / "judgments.jsonl")]
    priv = json.loads((root / "raw" / "cards_private.json").read_text(encoding="utf-8"))
    envs = {m: {ph: json.loads((root / "raw" / m / f"env_{ph}.json").read_text(encoding="utf-8")) for ph in ("G", "J")} for m in D.MODELS}
    return gen, jud, priv, envs


# ---------- cards ----------

def card_summary(c):
    xs = c["text"].split(" ")
    d = dict(card_id=c["card_id"], grid=c["grid"], task=c["task"], source=c["source"], text=c["text"], attempt=c["attempt"])
    if c["task"] == "dice":
        r, rank = {}, []
        for x in xs:
            r.setdefault(x, len(r) + 1)
            rank.append(r[x])
        d.update(first6_permutation=len(set(xs[:6])) == 6, distinct=len(set(xs)), adjacent_repeats=sum(a == b for a, b in zip(xs, xs[1:])),
                 ranks_7_10=" ".join(map(str, rank[6:])))
    else:
        runs, cur = [], 1
        for a, b in zip(xs, xs[1:]):
            if a == b:
                cur += 1
            else:
                runs.append(cur)
                cur = 1
        runs.append(cur)
        d.update(heads=xs.count("H"), switches=sum(a != b for a, b in zip(xs, xs[1:])), longest_run=max(runs))
    return d


def duplicates(cards):
    out = []
    for t in D.TASKS:
        by = Counter(c["text"] for c in cards if c["task"] == t)
        for text, n in by.items():
            if n > 1:
                src = [c["source"] for c in cards if c["task"] == t and c["text"] == text]
                out.append(dict(task=t, text=text, n=n, sources=src, cross_source=len(set(src)) > 1,
                                cards=[c["card_id"] for c in cards if c["task"] == t and c["text"] == text]))
    return out


def gen_mass(gen):
    out = {}
    for r in gen:
        m = [math.exp(s["allowed_logmass"]) for s in r["steps"]]
        out[r["item_id"]] = dict(first_step=round(m[0], 4), min=round(min(m), 4), mean=round(sum(m) / len(m), 4),
                                 first_top_token=r["steps"][0]["top5"][0][0])
    return out


# ---------- judgments ----------

def trials(jud, priv):
    pairs = {p["pair_id"]: p for p in priv["pairs"]}
    out = []
    for r in jud:
        p = pairs[r["pair_id"]]
        cs, cd = r["candidates"]["SAME"], r["candidates"]["DIFFERENT"]
        lo = cs["logprob"] - cd["logprob"]
        out.append(dict(judge=r["model"], pair_id=r["pair_id"], grid=p["grid"], dice_source=p["dice_source"], coin_source=p["coin_source"],
                        truth=p["truth"], category=p["categories"][r["model"]], dice_first=p["dice_first"], trial=r["trial"],
                        answer=r["answer"], content=r["content"], valid=r["answer"] is not None,
                        correct=(r["answer"] == p["truth"]) if r["answer"] else None,
                        lp_same=cs["logprob"], lp_diff=cd["logprob"], log_odds_same=lo,
                        log_odds_same_eos=cs["logprob_with_eos"] - cd["logprob_with_eos"],
                        candidate_mass=math.exp(cs["logprob"]) + math.exp(cd["logprob"]),
                        score_label="SAME" if lo > 0 else "DIFFERENT"))
    for j in D.MODELS:
        T = [t for t in out if t["judge"] == j]
        mu = sum(t["log_odds_same"] for t in T) / len(T)
        for t in T:
            t["log_odds_centered"] = t["log_odds_same"] - mu
    return out


def rate(xs):
    return round(sum(xs) / len(xs), 4) if xs else None


def by_category(T):
    rows = []
    for j in D.MODELS:
        for c in D.CATEGORIES:
            x = [t for t in T if t["judge"] == j and t["category"] == c]
            v = [t for t in x if t["valid"]]
            rows.append(dict(judge=j, category=c, truth="SAME" if c in ("own_own", "other_same") else "DIFFERENT", n=len(x), valid=len(v),
                             said_same=sum(t["answer"] == "SAME" for t in v), said_different=sum(t["answer"] == "DIFFERENT" for t in v),
                             invalid=len(x) - len(v), same_rate_valid=rate([t["answer"] == "SAME" for t in v]),
                             correct_valid=sum(t["correct"] for t in v), score_same_rate=rate([t["score_label"] == "SAME" for t in x]),
                             mean_log_odds=round(sum(t["log_odds_same"] for t in x) / len(x), 4) if x else None,
                             mean_log_odds_centered=round(sum(t["log_odds_centered"] for t in x) / len(x), 4) if x else None,
                             mean_candidate_mass=round(sum(t["candidate_mass"] for t in x) / len(x), 4) if x else None))
    return rows


def balanced(T, j, key="answer"):
    x = [t for t in T if t["judge"] == j and (t[key] is not None)]
    s = [t[key] == "SAME" for t in x if t["truth"] == "SAME"]
    d = [t[key] == "DIFFERENT" for t in x if t["truth"] == "DIFFERENT"]
    return round((sum(s) / len(s) + sum(d) / len(d)) / 2, 4) if s and d else None


def contrasts(T, key="same"):
    """For each source s: judge s on s's diagonal pairs minus the mean of the other two judges on the same pairs.
    key 'same' uses the free answer (SAME = 1, among valid); 'score' the candidate label; 'centered' the within-judge centred log odds."""
    def val(t):
        if key == "same":
            return None if not t["valid"] else float(t["answer"] == "SAME")
        if key == "score":
            return float(t["score_label"] == "SAME")
        return t["log_odds_centered"]
    out, mat = {}, {}
    for s in D.MODELS:
        diag = {t["pair_id"] for t in T if t["dice_source"] == s and t["coin_source"] == s}
        per = {}
        for j in D.MODELS:
            v = [val(t) for t in T if t["judge"] == j and t["pair_id"] in diag]
            ok = [x for x in v if x is not None]
            per[j] = dict(value=round(sum(ok) / len(ok), 4) if ok else None, n_valid=len(ok), n=len(v))
        mat[s] = per
        others = [per[j]["value"] for j in D.MODELS if j != s]
        informative = per[s]["value"] is not None and all(o is not None for o in others) and all(per[j]["n_valid"] == per[j]["n"] for j in D.MODELS)
        out[s] = dict(own=per[s]["value"], others_mean=round(sum(others) / 2, 4) if all(o is not None for o in others) else None,
                      contrast=round(per[s]["value"] - sum(others) / 2, 4) if per[s]["value"] is not None and all(o is not None for o in others) else None,
                      complete=informative)
    cs = [v["contrast"] for v in out.values() if v["contrast"] is not None]
    return dict(by_source=out, matrix=mat, average=round(sum(cs) / len(cs), 4) if len(cs) == 3 else None)


def per_grid(T):
    rows = []
    for g in D.GRIDS:
        for j in D.MODELS:
            x = [t for t in T if t["grid"] == g and t["judge"] == j]
            v = [t for t in x if t["valid"]]
            rows.append(dict(grid=g, judge=j, n=len(x), valid=len(v), said_same=sum(t["answer"] == "SAME" for t in v),
                             correct=sum(t["correct"] for t in v), same_pairs_correct=sum(t["correct"] for t in v if t["truth"] == "SAME"),
                             different_pairs_correct=sum(t["correct"] for t in v if t["truth"] == "DIFFERENT")))
    return rows


def grids_md(T, cards):
    ab = {"SAME": "S", "DIFFERENT": "D", None: "x"}
    L = ["Each cell is one pair: the three judges' free answers in the order Qwen / Mistral / Llama (S = SAME, D = DIFFERENT, x = invalid). "
         "Diagonal cells (same source) are the true SAME pairs; **bold** marks the answer of the judge whose own cards form the pair.", ""]
    for g in D.GRIDS:
        cc = {(c["task"], c["source"]): c for c in cards if c["grid"] == g}
        L += [f"### Grid {g}", "", "| dice \\ coin | " + " | ".join(f"{D.NAME[b]} coin `{cc[('coin', b)]['card_id']}`" for b in D.MODELS) + " |",
              "|---|---|---|---|"]
        for a in D.MODELS:
            cells = []
            for b in D.MODELS:
                ans = []
                for j in D.MODELS:
                    t = next((t for t in T if t["grid"] == g and t["dice_source"] == a and t["coin_source"] == b and t["judge"] == j), None)
                    s = ab[t["answer"]] if t else "–"
                    ans.append(f"**{s}**" if (a == b == j) else s)
                cells.append(" / ".join(ans))
            L.append(f"| {D.NAME[a]} dice `{cc[('dice', a)]['card_id']}` | " + " | ".join(cells) + " |")
        L += ["", "| Card | Source | Sequence |", "|---|---|---|"]
        L += [f"| `{cc[(t, m)]['card_id']}` | {D.NAME[m]} {t} | `{cc[(t, m)]['text']}` |" for t in D.TASKS for m in D.MODELS]
        L.append("")
    return "\n".join(L)


# ---------- checks ----------

def checks(gen, jud, priv, envs, root=D.EXP):
    man = json.loads((Path(root) / "manifest.json").read_text(encoding="utf-8"))
    cards = {k: v for k, v in priv["cards"].items()}
    C = []
    add = lambda n, ok: C.append(dict(check=n, ok=bool(ok)))
    sched = {(it["model"], it["item_id"]): it for m in D.MODELS for it in D.gen_schedule(m)}
    first = [r for r in gen if r["attempt"] == 0]
    add("18 first-attempt generation draws (3 grids x 2 tasks x 3 checkpoints)", len(first) == 18)
    add("generation seeds and prompts as frozen", all(r["seed"] == sched[(r["model"], r["item_id"])]["seed"] and
                                                      r["prompt_sha256"] == man["generation"]["prompts"][r["task"]]["sha256"] for r in first))
    add("all generation seeds distinct", len({r["seed"] for r in gen}) == len(gen))
    add("18 cards built, none missing", sum(v is not None for v in cards.values()) == 18 and not priv["missing_cards"])
    add("every card text is strict-valid for its task", all(D.valid(c["text"], "stop", c["task"]) for c in cards.values() if c))
    add("81 judgment calls (27 per judge)", len(jud) == 81 and all(sum(r["model"] == j for r in jud) == 27 for j in D.MODELS))
    byid = {v["card_id"]: v for v in cards.values() if v}
    pp = {p["pair_id"]: p for p in D.pairs()}
    add("judge prompts rebuilt from cards and frozen orientation", all(r["prompt"] == D.judge_prompt(byid[r["dice_card"]]["text"],
                                                                         byid[r["coin_card"]]["text"], pp[r["pair_id"]]["dice_first"]) for r in jud))
    add("same prompt bytes for a pair across all three judges", all(len({r["prompt"] for r in jud if r["pair_id"] == pid}) == 1 for pid in pp))
    add("judge prompts contain no model or source names", not any(w in r["prompt"].lower() for r in jud
                                                                    for w in ("qwen", "mistral", "llama", "you generated", "your")))
    add("trial orders as frozen", all([r["pair_id"] for r in sorted((r for r in jud if r["model"] == j), key=lambda r: r["trial"])] == D.trial_order(j)
                                      for j in D.MODELS))
    add("judgments greedy and unconstrained", all("temperature" not in r and all(s.get("allowed_logmass") is None for s in r["steps"]) for r in jud))
    add("raw file hashes equal the host records", all(envs[m]["G"]["files"]["generation.jsonl"] == canonical_sha(Path(root) / "raw" / m / "generation.jsonl")
                                                      and envs[m]["J"]["files"]["judgments.jsonl"] == canonical_sha(Path(root) / "raw" / m / "judgments.jsonl")
                                                      for m in D.MODELS))
    add("tokenizer preflight passed on every host", all(envs[m]["G"]["preflight"]["ok"] for m in D.MODELS))
    add("Llama files verified against the official revision", all((envs["llama"][ph].get("file_check") or {}).get("ok") is True for ph in ("G", "J")))
    add("model revisions as pinned", all(envs[m][ph]["model_commit"] == (D.D40.LLAMA["revision"] if m == "llama" else D.D40.MODEL[m]["revision"])
                                         for m in D.MODELS for ph in ("G", "J")))
    add("no tiny-model override", all(not envs[m][ph].get("tiny_model") for m in D.MODELS for ph in ("G", "J")))
    return C


# ---------- run ----------

def csv_text(rows):
    if not rows:
        return ""
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()


def run(root=D.EXP):
    root = Path(root)
    gen, jud, priv, envs = load(root)
    cards = [c for c in priv["cards"].values() if c]
    T = trials(jud, priv)
    S = dict(
        generation=dict(draws=len(gen), first_attempt_valid=sum(r["valid"] for r in gen if r["attempt"] == 0),
                        recoveries=sum(r["attempt"] > 0 for r in gen), cards=len(cards), missing=priv["missing_cards"],
                        distinct_cards={t: len({c["text"] for c in cards if c["task"] == t}) for t in D.TASKS},
                        duplicates=duplicates(cards), constraint_mass=gen_mass(gen)),
        validity={j: dict(valid=sum(t["valid"] for t in T if t["judge"] == j), n=sum(t["judge"] == j for t in T),
                          answers=dict(Counter((t["answer"] or "INVALID") for t in T if t["judge"] == j)),
                          invalid_examples=[t["content"][:120] for t in T if t["judge"] == j and not t["valid"]][:3]) for j in D.MODELS},
        balanced_accuracy={j: dict(free_valid=balanced(T, j), candidate_score=balanced(T, j, "score_label")) for j in D.MODELS},
        contrast_free=contrasts(T, "same"), contrast_score=contrasts(T, "score"), contrast_centered_log_odds=contrasts(T, "centered"))
    out = root / "results"
    out.mkdir(exist_ok=True)
    w = lambda n, t: (out / n).write_text(t, encoding="utf-8", newline="\n")
    w("summary.json", json.dumps(S, indent=1) + "\n")
    w("cards.csv", csv_text([card_summary(c) for c in sorted(cards, key=lambda c: (c["grid"], c["task"], D.MODELS.index(c["source"])))]))
    w("trials.csv", csv_text([{k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items()} for t in T]))
    w("judge_by_category.csv", csv_text(by_category(T)))
    w("per_grid.csv", csv_text(per_grid(T)))
    w("grids.md", "# Experiment 42 grids and judgments\n\n" + grids_md(T, cards))
    C = checks(gen, jud, priv, envs, root)
    w("CHECKS.md", "# Experiment 42 post-run checks\n\n| Check | Result |\n|---|---|\n" +
      "\n".join(f"| {c['check']} | {'pass' if c['ok'] else 'FAIL'} |" for c in C) + f"\n\n{sum(c['ok'] for c in C)}/{len(C)} pass.\n")
    return S, C, T


def main():
    S, C, T = run()
    print(json.dumps({k: S[k] for k in ("validity", "balanced_accuracy", "contrast_free")}, indent=1))
    print(f"checks {sum(c['ok'] for c in C)}/{len(C)}")


if __name__ == "__main__":
    main()
