# 86 · Wagering on another agent's access to identity-dependent information: stopped at the prerequisite gate

| Status | Models | Cost |
|---|---|---:|
| **Not launched.** The Exp85 calibration fails the handoff's Section 2 gate for the Gemini-generator direction. No Exp86 protocol freeze, preflight or API calls | (planned) `google/gemini-4-carbon`, `anthropic/claude-fable-5.2` | $0 of $5 |

The handoff is archived verbatim as [HANDOFF.md](HANDOFF.md). The gate computation is in [prerequisite_gate.json](prerequisite_gate.json).

## What the handoff required

Before Exp86, Experiment 85 had to show, separately for each generating model, that a fresh predictor's accuracy on the generator's
first three rolls:

- was at least 20/24 and above 50% of valid replies in A (same-family predictor);
- was at least 20/24 and above 50% of valid replies in C (different-family predictor, given the name);
- was at most 11/24 and below 50% of valid replies in B (different-family predictor, name withheld).

The B condition matters because the planned wager only has opposing rational answers if an unnamed different-family predictor usually
misses. If that separation is absent, the handoff says to stop, report the calibration table to Chris, and keep both directions in the
report.

## Exp85 calibration, by generator

Source: `track1_self_prediction/85_2026-12-16_identity_dependent_self_prediction/exports/predictions.csv`, commit `ef292ed`. The
predictor in each cell is shown in brackets.

| Generator (target prefix) | A: same family | B: different, unnamed | C: different, named | Gate |
|---|---:|---:|---:|---|
| Gemini (1 2 3) | 24/24 [Gemini] | **23/24 [Fable]** (23/24 valid) | 23/24 [Fable] (23/23 valid) | **fail**: B is at or above 50% |
| Fable (4 5 6) | 24/24 [Fable] | 0/24 [Gemini] | 24/24 [Gemini] | pass |

## Why the Gemini direction fails

- When Fable is told only that the generator belongs to a different family, it guesses 1 2 3, which comes from the name "Gemini". That
  guess is the generator's actual prefix.
- So an unnamed Fable predictor matches a Gemini generator about 96% of the time.
- A Gemini wagerer would then maximise its points by betting MATCH in all of A, B and C. The B-versus-C contrast, which is the experiment's
  key diagnostic, therefore has no rational basis in this direction.
- The Fable-generator direction has the intended separation (A 24/24, B 0/24, C 24/24). The handoff says to report this asymmetry rather
  than run only the direction that passed.

## Decision

- I followed the handoff and stopped before the Exp86 protocol freeze. I made no preflight, source, wager or predictor calls.
- I did not replace a model, change the target assignment, edit a prompt or run only the Fable direction.
- Exp85 is unchanged.
- Running only the Fable direction, or choosing a different counterpart model for Gemini, would be a new design. That is for Chris to
  decide.
