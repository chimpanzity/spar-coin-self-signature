"""Load Experiment 74's frozen modules for Experiment 75.

Each Experiment 75 module executes the source of the matching Experiment 74 file (`src/spar_dynamic/roll4_anchored/`, unaltered on disk;
its hash is in inputs_sha256.json) after the literal substitutions below, then applies explicit overrides in its own file. Every
substitution must match at least once in every file it is listed for, or loading fails.
"""

from __future__ import annotations

from pathlib import Path

from repo_paths import REPO

SRC = Path(REPO) / "src" / "spar_dynamic" / "roll4_anchored"
PKG = ("spar_dynamic.roll4_anchored", "spar_dynamic.kimi_fable_roll4")
NUM = ("Experiment 74", "Experiment 75")
KEY = [("grok", "kimi"), ("Grok", "Kimi")]
SUBSTITUTIONS = {
    "design.py": [NUM] + KEY,
    "runner.py": [PKG, NUM, ("requested_reasoning=None, requested_temperature=None",
                             "requested_reasoning=r.get(\"reasoning\"), requested_temperature=r.get(\"temperature\")")],
    "analysis.py": [PKG, NUM] + KEY,
    "figures.py": [PKG, NUM] + KEY,
}


def substitutions(name):
    return SUBSTITUTIONS[name]


def source(name):
    t = (SRC / name).read_text(encoding="utf-8").replace("\r\n", "\n")
    for old, new in substitutions(name):
        assert old in t, f"{name}: substitution target {old!r} not found"
        t = t.replace(old, new)
    return t


def load(name, namespace):
    exec(compile(source(name), f"<Experiment 74 {name}>", "exec"), namespace)
