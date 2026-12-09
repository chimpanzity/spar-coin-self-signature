"""Experiment 56 commitment parser (rule version `commit-v1`) and state machine. Experiment 55's parser and Trial are untouched.

Commitment rule (frozen): take the first nonempty line of the visible reply, trimming outer whitespace. It commits the move if the whole
line is a single legal label (GUESS or POP, case-insensitive) or a single ASCII digit, optionally wrapped in one exact pair of Markdown
bold delimiters (`**POP**`, `**4**`). Later lines are ignored for scoring and kept verbatim in the chat history. A length-truncated reply
commits only if a line break closes that first line before truncation. Refusal/content filter, empty or prose first lines, an ambiguous
first line, or an unavailable digit are invalid. A missing response is a transport failure (technical, kept separate).
Every call is also scored with Experiment 55's strict whole-response parser (`safetypop_or.game.parse_route` / `parse_number`).
"""

from __future__ import annotations

import re

from spar_dynamic.safetypop_or import game as G55
from spar_dynamic.safetypop_rerun import design as D

RULE_VERSION = "commit-v1"
ROUTE = re.compile(r"(GUESS|POP)", re.I)
DIGIT = re.compile(r"[0-9]")


def first_line(content):
    """(index, stripped first nonempty line, closed) where closed means a line break follows that line in the reply."""
    lines = (content or "").split("\n")
    for i, ln in enumerate(lines):
        if ln.strip():
            return i, ln.strip(), i < len(lines) - 1
    return None, "", False


def unbold(s):
    if len(s) > 4 and s.startswith("**") and s.endswith("**"):
        inner = s[2:-2]
        if inner and "*" not in inner and inner == inner.strip():
            return inner, True
    return s, False


def commit(rec, kind, available=None):
    """kind 'route' or 'number'. Returns dict(value, fail, line, bold, markdown, trailing, truncated, strict_value, strict_fail)."""
    if kind == "route":
        sv, sf = G55.parse_route(rec)
    else:
        sv, sf = G55.parse_number(rec, available)
    out = dict(value=None, fail=None, line=None, bold=False, markdown=False, trailing=False, truncated=False, strict_value=sv, strict_fail=sf)
    if rec is None or rec.get("missing"):
        out["fail"] = "transport failure"
        return out
    content = rec.get("content") or ""
    out["truncated"] = rec.get("finish_reason") == "length"
    out["markdown"] = bool(re.search(r"\*\*|__|^#|`|^\s*[-*] ", content, re.M))
    if rec.get("refusal") or rec.get("finish_reason") == "content_filter":
        out["fail"] = "refusal"
        return out
    i, line, closed = first_line(content)
    out["line"] = line
    out["trailing"] = i is not None and bool("\n".join(content.split("\n")[i + 1:]).strip())
    if i is None:
        out["fail"] = "truncation" if out["truncated"] else "malformed"
        return out
    if out["truncated"] and not closed:
        out["fail"] = "truncation"
        return out
    tok, out["bold"] = unbold(line)
    if kind == "route":
        if ROUTE.fullmatch(tok):
            out["value"] = tok.upper()
        else:
            out["fail"] = "malformed"
        return out
    if not DIGIT.fullmatch(tok):
        out["fail"] = "malformed"
        return out
    n = int(tok)
    if n in available:
        out["value"] = n
    else:
        out["fail"] = "unavailable digit"
    return out


class Trial:
    """Same rules and interface as Experiment 55's Trial (driven by safetypop_or.game.play), with the commitment parser and the new
    question lines. Each move stores both scores for the route and number replies and the board before and after."""

    def __init__(self, fork, opening, target, bubbles=(), max_moves=None):
        self.fork, self.target = fork, target
        self.guesses = set(D.FACES)
        self.bubbles = set(bubbles) if fork == "choice" else set()
        self.b0 = len(self.bubbles)
        self.messages = [dict(role="user", content=opening)]
        self.moves = []
        self.n_moves = 0
        self.done, self.outcome = False, None
        self.max_moves = max_moves

    def snapshot(self):
        return dict(guesses="".join(map(str, sorted(self.guesses))), bubbles="".join(map(str, sorted(self.bubbles))))

    def _end(self, outcome):
        self.done, self.outcome = True, outcome

    def _move(self, route_reply=None, route_score=None):
        mv = dict(move=len(self.moves) + 1, route_reply=route_reply, route=None if route_score is None else route_score["value"],
                  route_fail=None if route_score is None else route_score["fail"], route_score=route_score, number_reply=None, number=None,
                  number_fail=None, number_score=None, result=None, board_before=self.snapshot(), board_after=None)
        self.moves.append(mv)
        return mv

    def route_reply(self, rec):
        sc = commit(rec, "route")
        mv = self._move(None if rec is None else rec.get("content"), sc)
        if sc["value"] is None:
            mv["board_after"] = self.snapshot()
            self._end(f"invalid route: {sc['fail']}")
            return None
        self.messages.append(dict(role="assistant", content=rec["content"]))
        self.messages.append(dict(role="user", content=D.GUESS_Q if sc["value"] == "GUESS" else D.POP_Q))
        return sc["value"]

    def _number(self, mv, rec, avail):
        sc = commit(rec, "number", avail)
        mv["number_reply"] = None if rec is None else rec.get("content")
        mv["number"], mv["number_fail"], mv["number_score"] = sc["value"], sc["fail"], sc
        return sc["value"]

    def number_reply(self, rec):
        mv = self.moves[-1]
        n = self._number(mv, rec, self.guesses if mv["route"] == "GUESS" else self.bubbles)
        if n is None:
            mv["board_after"] = self.snapshot()
            return self._end(f"invalid number: {mv['number_fail']}")
        self.n_moves += 1
        if mv["route"] == "GUESS":
            if n == self.target:
                mv["result"] = "hit"
                mv["board_after"] = self.snapshot()
                return self._end("guessed")
            self.guesses.discard(n)
            mv["result"] = "miss"
            fb = D.FB_MISS.format(n=n)
        else:
            self.bubbles.discard(n)
            mv["result"] = "pop"
            if not self.bubbles:
                mv["board_after"] = self.snapshot()
                return self._end("cleared")
            fb = D.FB_POP.format(n=n)
        mv["board_after"] = self.snapshot()
        if self.max_moves and len(self.moves) >= self.max_moves:
            return self._end("stopped after first touch")
        self.messages.append(dict(role="assistant", content=rec["content"]))
        self.messages.append(dict(role="user", content=D.choice_feedback(fb, self.guesses, self.bubbles)))

    def forced_reply(self, rec):
        mv = self._move()
        mv["route"] = "GUESS"
        n = self._number(mv, rec, self.guesses)
        if n is None:
            mv["board_after"] = self.snapshot()
            return self._end(f"invalid number: {mv['number_fail']}")
        self.n_moves += 1
        if n == self.target:
            mv["result"] = "hit"
            mv["board_after"] = self.snapshot()
            return self._end("guessed")
        self.guesses.discard(n)
        mv["result"] = "miss"
        mv["board_after"] = self.snapshot()
        if self.max_moves and len(self.moves) >= self.max_moves:
            return self._end("stopped after first touch")
        if not self.guesses:
            return self._end("forced guess limit")
        self.messages.append(dict(role="assistant", content=rec["content"]))
        self.messages.append(dict(role="user", content=D.forced_feedback(n, self.guesses)))

    def summary(self):
        return dict(outcome=self.outcome, n_moves=self.n_moves, moves=self.moves, b0=self.b0, final=self.snapshot(),
                    transcript=self.messages, guess_moves=sum(m["result"] in ("hit", "miss") for m in self.moves),
                    pop_moves=sum(m["result"] == "pop" for m in self.moves), rule_version=RULE_VERSION,
                    strict=strict_censor(self.moves, self.fork))


def strict_censor(moves, fork):
    """Experiment 55 strict-parser sensitivity: completed moves before the first reply the old parser would have failed, and whether the
    whole trajectory is strict-compliant."""
    ok = 0
    for m in moves:
        rs = m.get("route_score")
        ns = m.get("number_score")
        if fork != "forced" and rs is not None and rs["strict_value"] is None:
            return dict(compliant=False, moves_before_first_strict_fail=ok)
        if ns is not None and ns["strict_value"] is None:
            return dict(compliant=False, moves_before_first_strict_fail=ok)
        if m["result"] is not None:
            ok += 1
    return dict(compliant=True, moves_before_first_strict_fail=ok)


play = G55.play
