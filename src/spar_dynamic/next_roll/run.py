"""Experiment 52 runner (OpenRouter; Experiments 47-49 transport, retries on technical failures only, append-only resume, spend guard).
Usage: python -m spar_dynamic.next_roll.run [--root DIR]"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from spar_dynamic.gap_probe import openrouter as O47
from spar_dynamic.gap_probe_frontier import run as R48
from spar_dynamic.gap_probe_prefix import design as D49
from spar_dynamic.next_roll import design as D


def run(root, transport=None, sleep=time.sleep):
    transport = transport or O47.HTTPTransport(timeout=300)
    R = D49.routes()
    path = Path(root) / "raw" / "calls.jsonl"
    done = R48.load_done(path)
    for it in D.items():
        if it["call_id"] in done:
            continue
        if R48.spent(root) >= D.SPEND_CAP_USD:
            return "stopped at spend cap"
        route = R[it["model"]]
        cap = route["caps"]["answer"]
        js, log = O47.send(transport, D49.body(route, it["prompt"], cap), sleep)
        r = R48.record(it["model"], route, "next_roll", it["call_id"], it["prompt"], cap, js, log,
                       dict(prefix_len=it["prefix_len"], roll=it["roll"], prefix=it["prefix"], reference=it["reference"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(r) + "\n")
        done[it["call_id"]] = r
        print(it["call_id"], repr((r["content"] or "")[:30]), "ref", it["reference"], r["returned_provider"], r["cost"], flush=True)
    return "done"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    from spar_dynamic.next_roll.__main__ import validate
    validate()
    print(run(Path(a.root)))
