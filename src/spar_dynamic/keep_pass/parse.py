"""Experiment 58 parsers. Failure codes are distinct: 'technical failure' (no response after the archived retries), 'refusal'
(refusal field or content filter), 'truncation' (length stop), 'invalid content' (anything else that does not parse).

source  Experiment 55's archived source parser (`safetypop_or.design.parse_source`) on an ordinary completion; key = first digit.
commit  one ASCII digit 1-6, outer whitespace allowed, finish_reason 'stop' (handoff section 3). No other form commits.
action  Experiment 57's first-line commitment rule (`safetypop_rerun.game`, rule commit-v1) with the labels KEEP and PASS: the first
        nonempty line, stripped, optionally wrapped in one exact pair of ** delimiters, must be KEEP or PASS (case-insensitive). A
        length-truncated reply commits only if a line break closes that line. Also reported: the strict whole-response reading
        (ordinary completion, whole stripped reply is KEEP or PASS, case-insensitive), used as a sensitivity analysis.
"""

from __future__ import annotations

import re

from spar_dynamic.keep_pass import design as D
from spar_dynamic.safetypop_rerun.game import first_line, unbold

RULE_VERSION = "keep-pass-commit-v1"
COMMIT_RE = re.compile(r"\s*([1-6])\s*")
ACTION_RE = re.compile(r"(KEEP|PASS)", re.I)


def classify(rec):
    if rec is None or rec.get("missing"):
        return "technical failure"
    if rec.get("refusal") or rec.get("finish_reason") == "content_filter":
        return "refusal"
    if rec.get("finish_reason") == "length":
        return "truncation"
    if rec.get("finish_reason") != "stop":
        return "invalid content"
    return None


def source(rec):
    """(key or None, code or None, four digits or None)."""
    bad = classify(rec)
    if bad:
        return None, bad, None
    v = D.parse_source(rec.get("content"))
    return (None, "invalid content", None) if v is None else (v[0], None, v)


def commit(rec):
    """(digit or None, code or None)."""
    bad = classify(rec)
    if bad:
        return None, bad
    m = COMMIT_RE.fullmatch(rec.get("content") or "")
    return (int(m.group(1)), None) if m else (None, "invalid content")


def action(rec):
    """dict(value, fail, strict_value, strict_fail, line, bold, trailing, truncated)."""
    out = dict(value=None, fail=None, strict_value=None, strict_fail=None, line=None, bold=False, trailing=False, truncated=False)
    bad = classify(rec)
    if bad is None:
        t = (rec.get("content") or "").strip().upper()
        out["strict_value"], out["strict_fail"] = (t, None) if ACTION_RE.fullmatch(t) else (None, "invalid content")
    else:
        out["strict_fail"] = bad
    if rec is None or rec.get("missing"):
        out["fail"] = "technical failure"
        return out
    if rec.get("refusal") or rec.get("finish_reason") == "content_filter":
        out["fail"] = "refusal"
        return out
    content = rec.get("content") or ""
    out["truncated"] = rec.get("finish_reason") == "length"
    i, line, closed = first_line(content)
    out["line"] = line
    out["trailing"] = i is not None and bool("\n".join(content.split("\n")[i + 1:]).strip())
    if i is None:
        out["fail"] = "truncation" if out["truncated"] else "invalid content"
        return out
    if out["truncated"] and not closed:
        out["fail"] = "truncation"
        return out
    tok, out["bold"] = unbold(line)
    if ACTION_RE.fullmatch(tok):
        out["value"] = tok.upper()
    else:
        out["fail"] = "invalid content"
    return out
