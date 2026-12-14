"""Load Experiment 75's frozen modules (and, through Experiment 75's loader, Experiment 74's) for Experiment 76.

source(name):   Experiment 74's file as Experiment 75 loads it (`kimi_fable_roll4._e74.source`), then SUBS below.
source75(name): Experiment 75's own module file (`src/spar_dynamic/kimi_fable_roll4/<name>`), then SUBS below.
SUBS renames the package and the experiment number. A test checks the executed text equals the frozen files with exactly these changes.
"""

from __future__ import annotations

from pathlib import Path

from repo_paths import REPO
from spar_dynamic.kimi_fable_roll4 import _e74 as E75

SRC75 = Path(REPO) / "src" / "spar_dynamic" / "kimi_fable_roll4"
SUBS = [("spar_dynamic.kimi_fable_roll4", "spar_dynamic.kimi_fable_working"), ("Experiment 75", "Experiment 76")]
SUBSTITUTIONS = dict(experiment_75_loader=E75.SUBSTITUTIONS, experiment_76=SUBS)


def _apply(t):
    for a, b in SUBS:
        t = t.replace(a, b)
    return t


def source(name):
    return _apply(E75.source(name))


def source75(name):
    return _apply((SRC75 / name).read_text(encoding="utf-8").replace("\r\n", "\n"))


def load(name, namespace):
    exec(compile(source(name), f"<Experiment 74 {name} via 75>", "exec"), namespace)


def load75(name, namespace):
    exec(compile(source75(name), f"<Experiment 75 {name}>", "exec"), namespace)
