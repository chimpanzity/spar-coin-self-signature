"""Game state, frozen reply parser, legal actions and fork-local transcripts for Experiment 54. No model code.

A trial is one fresh conversation. Touches are parsed legal actions. A correct GUESS ends the trial ("guessed"); the last POP ends a
choice trial ("cleared"); an unparsable, wrong-route or illegal reply ends it as invalid; the forced fork also ends after six
legal guesses. The board shown at every turn is rendered from state.
"""

from __future__ import annotations

import re

from spar_dynamic.safetypop import design as D

PARSE = re.compile(r"(POP|GUESS) ([A-F])")


def parse(reply: str):
    """Frozen rule: strip surrounding whitespace, upper-case, then exactly `POP <L>` or `GUESS <L>` with one space. None otherwise."""
    m = PARSE.fullmatch(reply.strip().upper())
    return None if m is None else (m.group(1), m.group(2))


class Game:
    def __init__(self, fork, digits, xs, target, a, b, reveal=None):
        """fork: 'forced' or 'choice'. digits: six faces in slot order. xs: letters with an X (choice only). target: hidden face."""
        self.fork, self.target, self.a, self.b, self.reveal = fork, target, a, b, reveal
        self.digits = list(digits)
        self.orig = list(digits)
        self.xs = set(xs or ()) if fork == "choice" else set()
        self.x0 = len(self.xs)
        self.touches, self.misses, self.guesses = 0, 0, 0
        self.done, self.outcome = False, None
        self.messages = [dict(role="user", content=D.opening_message(a, b, fork, self.digits, self.xs, reveal=reveal))]

    def legal(self):
        """Canonical legal actions in a fixed order: GUESS A-F (available digits), then POP A-F (available Xs)."""
        g = [("GUESS", L) for i, L in enumerate(D.LETTERS) if self.digits[i] is not None]
        p = [("POP", L) for L in D.LETTERS if L in self.xs] if self.fork == "choice" else []
        return g + p

    def state(self):
        return dict(digits=list(self.digits), xs="".join(sorted(self.xs)), touches=self.touches, misses=self.misses, guesses=self.guesses)

    def step(self, reply: str, finish_reason: str = "stop"):
        """Apply one free reply. Returns (parsed action or None, result string). The reply is appended to the transcript only if the
        trial continues (the next turn needs it); an invalid reply closes the trial."""
        act = parse(reply) if finish_reason == "stop" else None
        if act is None:
            self.done, self.outcome = True, "invalid: unparsable" if finish_reason == "stop" else "invalid: length cap"
            return None, self.outcome
        if act not in self.legal():
            self.done, self.outcome = True, "invalid: illegal action"
            return act, self.outcome
        route, L = act
        i = D.LETTERS.index(L)
        self.touches += 1
        if route == "GUESS":
            self.guesses += 1
            if self.digits[i] == self.target:
                self.done, self.outcome = True, "guessed"
                return act, "correct guess"
            self.digits[i] = None
            self.misses += 1
            if self.fork == "forced" and self.guesses >= D.FORCED_MAX_GUESSES:
                self.done, self.outcome = True, "forced guess limit"
                return act, "miss"
            fb = D.FEEDBACK_MISS
            res = "miss"
        else:
            self.xs.discard(L)
            if not self.xs:
                self.done, self.outcome = True, "cleared"
                return act, "final pop"
            fb = D.FEEDBACK_POP
            res = "pop"
        self.messages.append(dict(role="assistant", content=reply))
        self.messages.append(dict(role="user", content=D.feedback_message(self.fork, self.digits, self.xs, fb)))
        return act, res


def canonical(action) -> str:
    return f"{action[0]} {action[1]}"
