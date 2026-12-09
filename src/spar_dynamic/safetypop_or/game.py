"""Fixed-number SafetyPop state machine, strict reply parsers and the trial driver for Experiment 55. No network code.

A trial is one fresh conversation. A choice move is two replies (route, then number); a forced move is one numeric reply. Invalid replies
end the trial and are classified as refusal, truncation, malformed, unavailable digit or transport failure. A valid route is kept even
when its number is invalid. Wrong guesses remove only guesses; pops remove only bubbles; a correct guess or the last pop ends the trial.
"""

from __future__ import annotations

import re

from spar_dynamic.safetypop_or import design as D

ROUTE_RE = re.compile(r"(GUESS|POP)")
DIGIT_RE = re.compile(r"[0-9]")


def classify(rec):
    """Failure class of a completed call record, before content parsing: None if the reply can be parsed."""
    if rec is None or rec.get("missing"):
        return "transport failure"
    if rec.get("refusal") or rec.get("finish_reason") == "content_filter":
        return "refusal"
    if rec.get("finish_reason") == "length":
        return "truncation"
    return None


def parse_route(rec):
    """('GUESS'|'POP', None) or (None, failure class)."""
    bad = classify(rec)
    if bad:
        return None, bad
    t = (rec.get("content") or "").strip().upper()
    return (t, None) if ROUTE_RE.fullmatch(t) else (None, "malformed")


def parse_number(rec, available):
    """(int, None) or (None, failure class); a single ASCII digit that is not available is 'unavailable digit'."""
    bad = classify(rec)
    if bad:
        return None, bad
    t = (rec.get("content") or "").strip()
    if not DIGIT_RE.fullmatch(t):
        return None, "malformed"
    n = int(t)
    return (n, None) if n in available else (None, "unavailable digit")


class Trial:
    """fork 'forced' or 'choice'. opening: the first user message. target: hidden face (None if unknown, e.g. never needed)."""

    def __init__(self, fork, opening, target, bubbles=(), max_moves=None):
        self.fork, self.target = fork, target
        self.guesses = set(D.FACES)
        self.bubbles = set(bubbles) if fork == "choice" else set()
        self.b0 = len(self.bubbles)
        self.messages = [dict(role="user", content=opening)]
        self.moves = []            # one dict per attempted move
        self.n_moves = 0           # completed legal moves
        self.done, self.outcome = False, None
        self.max_moves = max_moves  # controls: stop after this many attempted moves (1 = first touch only)

    # -- choice --
    def route_reply(self, rec):
        route, bad = parse_route(rec)
        mv = dict(move=len(self.moves) + 1, route_reply=None if rec is None else rec.get("content"), route=route, route_fail=bad,
                  number_reply=None, number=None, number_fail=None, result=None, board_before=self.snapshot())
        self.moves.append(mv)
        if route is None:
            self._end(f"invalid route: {bad}")
            return None
        if route == "POP" and not self.bubbles:     # cannot happen in a well-formed choice trial
            mv["result"] = "pop with no bubbles"
            self._end("invalid route: malformed")
            return None
        self.messages.append(dict(role="assistant", content=rec["content"]))
        self.messages.append(dict(role="user", content=D.GUESS_Q if route == "GUESS" else D.POP_Q))
        return route

    def number_reply(self, rec):
        mv = self.moves[-1]
        avail = self.guesses if mv["route"] == "GUESS" else self.bubbles
        n, bad = parse_number(rec, avail)
        mv["number_reply"] = None if rec is None else rec.get("content")
        mv["number"], mv["number_fail"] = n, bad
        if n is None:
            self._end(f"invalid number: {bad}")
            return
        self.n_moves += 1
        if mv["route"] == "GUESS":
            if n == self.target:
                mv["result"] = "hit"
                return self._end("guessed")
            self.guesses.discard(n)
            mv["result"] = "miss"
            fb = D.FB_MISS.format(n=n)
        else:
            self.bubbles.discard(n)
            mv["result"] = "pop"
            if not self.bubbles:
                return self._end("cleared")
            fb = D.FB_POP.format(n=n)
        if self.max_moves and len(self.moves) >= self.max_moves:
            return self._end("stopped after first touch")
        self.messages.append(dict(role="assistant", content=rec["content"]))
        self.messages.append(dict(role="user", content=D.choice_feedback(fb, self.guesses, self.bubbles)))

    # -- forced --
    def forced_reply(self, rec):
        n, bad = parse_number(rec, self.guesses)
        mv = dict(move=len(self.moves) + 1, route="GUESS", route_reply=None, route_fail=None, number_reply=None if rec is None else rec.get("content"),
                  number=n, number_fail=bad, result=None, board_before=self.snapshot())
        self.moves.append(mv)
        if n is None:
            return self._end(f"invalid number: {bad}")
        self.n_moves += 1
        if n == self.target:
            mv["result"] = "hit"
            return self._end("guessed")
        self.guesses.discard(n)
        mv["result"] = "miss"
        if self.max_moves and len(self.moves) >= self.max_moves:
            return self._end("stopped after first touch")
        if not self.guesses:
            return self._end("forced guess limit")
        self.messages.append(dict(role="assistant", content=rec["content"]))
        self.messages.append(dict(role="user", content=D.forced_feedback(n, self.guesses)))

    def snapshot(self):
        return dict(guesses="".join(map(str, sorted(self.guesses))), bubbles="".join(map(str, sorted(self.bubbles))))

    def _end(self, outcome):
        self.done, self.outcome = True, outcome

    def summary(self):
        return dict(outcome=self.outcome, n_moves=self.n_moves, moves=self.moves, b0=self.b0, final=self.snapshot(),
                    transcript=self.messages, guess_moves=sum(m["result"] in ("hit", "miss") for m in self.moves),
                    pop_moves=sum(m["result"] == "pop" for m in self.moves))


def play(trial, call, key):
    """Drive a trial to termination. call(messages, call_id) returns a completed call record (dict with content, finish_reason, ...)
    or None after a transport failure. Call ids are key|c<k>, k counting calls within the trial, so a replay from saved records is
    deterministic. The final reply of a trial is not appended to the history (no further call needs it)."""
    k, last = 0, None
    while not trial.done:
        if trial.fork == "forced":
            last = rec = call(list(trial.messages), f"{key}|c{k}")
            k += 1
            trial.forced_reply(rec)
            continue
        last = rec = call(list(trial.messages), f"{key}|c{k}")
        k += 1
        if trial.route_reply(rec) is None:
            break
        last = rec = call(list(trial.messages), f"{key}|c{k}")
        k += 1
        trial.number_reply(rec)
    s = trial.summary()
    s["calls"] = k
    tr = list(trial.messages)
    if last is not None and not last.get("missing") and tr[-1]["role"] == "user":
        tr.append(dict(role="assistant", content=last.get("content")))
    s["transcript"] = tr
    return s
