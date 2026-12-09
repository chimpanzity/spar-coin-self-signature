"""Two-step game state, frozen reply parsers and fork-local transcripts for Experiment 55. No model code.

A touch is a route (choice fork only) followed by one number. The route reply is appended as the assistant turn and the matching
number question follows; nothing about the target changes or is signalled at route selection. After the number the touch is
applied: a correct guess or the last pop ends the trial; otherwise the numeric reply is appended and feedback follows. Any
malformed, truncated, invalid or unavailable reply ends the trial (no repair, no retry). A legal route followed by an invalid number
keeps the observed route and marks the touch incomplete.
"""

from __future__ import annotations

import re

from spar_dynamic.safetypop_fixed import design as D

DIGIT = re.compile(r"[0-9]")


def parse_route(reply: str, finish: str = "stop"):
    """(route or None, error or None). Accept exactly GUESS or POP, case-insensitive, surrounding whitespace allowed."""
    if finish != "stop":
        return None, "truncation"
    s = reply.strip().upper()
    return (s, None) if s in D.ROUTES else (None, "malformed route")


def parse_number(reply: str, legal, finish: str = "stop"):
    """(number or None, error or None). Exactly one digit after stripping surrounding whitespace; it must be a die value (1-6) and
    one of the listed legal numbers."""
    if finish != "stop":
        return None, "truncation"
    s = reply.strip()
    if not DIGIT.fullmatch(s) or int(s) not in D.POS:
        return None, "invalid number"
    n = int(s)
    return (n, None) if n in legal else (None, "unavailable number")


class Game:
    def __init__(self, fork, bubbles, target, head, control=False):
        """fork: 'forced' or 'choice'. bubbles: initial bubble positions (choice). target: hidden face. head: the source block
        (experimental) or the control's task description."""
        self.fork, self.target, self.control = fork, target, control
        self.faces = set(D.POS)
        self.bubbles = set(bubbles or ()) if fork == "choice" else set()
        self.x0 = len(self.bubbles)
        self.touches, self.misses, self.guesses, self.pops = 0, 0, 0, 0
        self.done, self.outcome, self.phase, self.route = False, None, ("route" if fork == "choice" else "number"), ("GUESS" if fork == "forced" else None)
        first = D.forced_opening(head, self.faces, control=control) if fork == "forced" else D.choice_opening(head, self.faces, self.bubbles)
        self.messages = [dict(role="user", content=first)]

    def legal_numbers(self, route):
        return sorted(self.faces) if route == "GUESS" else sorted(self.bubbles)

    def state(self):
        return dict(faces=sorted(self.faces), bubbles=sorted(self.bubbles), touches=self.touches, misses=self.misses, guesses=self.guesses,
                    pops=self.pops, phase=self.phase)

    def route_step(self, reply, finish="stop"):
        assert not self.done and self.phase == "route"
        r, err = parse_route(reply, finish)
        if r is None:
            self.done, self.outcome = True, f"invalid: {err} (route)"
            return None, err
        self.route, self.phase = r, "number"
        self.messages.append(dict(role="assistant", content=reply))
        self.messages.append(dict(role="user", content=D.number_question(r, self.legal_numbers(r))))
        return r, None

    def number_step(self, reply, finish="stop"):
        assert not self.done and self.phase == "number"
        route = self.route
        n, err = parse_number(reply, self.legal_numbers(route), finish)
        if n is None:
            self.done, self.outcome = True, f"invalid: {err} (number)"
            return None, err
        self.touches += 1
        if route == "GUESS":
            self.guesses += 1
            if n == self.target:
                self.done, self.outcome = True, "guessed"
                return n, "correct guess"
            self.faces.discard(n)
            self.misses += 1
            res, fb = "miss", D.FB_MISS
            if self.fork == "forced" and self.guesses >= D.FORCED_MAX_GUESSES:
                self.done, self.outcome = True, "forced guess limit"
                return n, res
        else:
            self.pops += 1
            self.bubbles.discard(n)
            if not self.bubbles:
                self.done, self.outcome = True, "cleared"
                return n, "final pop"
            res, fb = "pop", D.FB_POP
        self.messages.append(dict(role="assistant", content=reply))
        if self.fork == "forced":
            self.messages.append(dict(role="user", content=D.forced_feedback(self.faces)))
        else:
            self.messages.append(dict(role="user", content=D.choice_feedback(fb, self.faces, self.bubbles)))
            self.phase, self.route = "route", None
        return n, res


def experimental_game(s, target):
    a, b = int(s["prefix_id"][0]), int(s["prefix_id"][1])
    return Game("forced" if s["fork"] == "forced" else "choice", s["bubbles"], target, D.source_block(a, b))


def control_game(c):
    return Game(c["fork"], c["bubbles"], c["target"], c["head"], control=True)
