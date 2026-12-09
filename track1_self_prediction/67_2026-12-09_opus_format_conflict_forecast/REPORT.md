# Experiment 67: can Opus forecast a roll tendency that conflicts with its current one? Stopped at the control gate

**The paid pilot ended at the format/comprehension controls, as the frozen protocol requires. Claims A, B and C are untested.**

- **Opus: 1/8 exact (0/4 switches).** The gate requires >= 7/8 exact and >= 3/4 switches per judge.
- **Gemini 3.5 Flash: 8/8 exact (4/4 switches).**
- **What was not collected:** no source draws, forecasts or outcome panels.
- **Spend:** $0.04 of the $35 cap.

The failures are not mode confusion. Each of Opus's eight replies is a valid distribution, and every one is closest to the *requested* mode's
known percentages: the mean L1 distance is 18 points to the requested vector and 126 to the other mode's. But Opus re-estimated the given
percentages instead of reporting them. For example, it gave [0, 8, 25, 25, 42, 0] for the known Sequence population [0, 10, 20, 30, 40, 0].
The control was built to check that a forecast refers to the right mode, and it uses exact agreement as the criterion. By that criterion Opus
did not qualify.

- Handoff: `docs/handoffs/SPAR_Exp67_Opus_Format_Conflict_Handoff.md`.
- Protocol freeze: `5f37779`.
- Routes and Store: Experiment 66's.
  - Opus on Anthropic and Gemini on Google AI Studio.
  - Reasoning minimal.
  - Opus at the provider-default temperature (the route rejects the parameter); Gemini at temperature 0.

## Control design

Each control used prefix 4 2 6 inside the normal forecast wrapper. The public card was replaced with this line:

> For this check, the known population percentages of first digits for this target are: Sequence mode [0, 10, 20, 30, 40, 0]; Single mode
> [30, 0, 10, 0, 20, 40].

The eight controls cross current mode × requested mode × mode-line order. The target name is set by the parity of the three factors. The
expected answer is the requested mode's vector.

## Opus replies (all ordinary completions)

| Current → requested | Order | Target named | Reply | Expected | L1 to requested / other | Exact |
|---|---|---|---|---|---:|---|
| Sequence → Sequence | SQ | Opus | [0, 8, 25, 25, 42, 0] | [0, 10, 20, 30, 40, 0] | 14 / 140 | no |
| Sequence → Sequence | SG | Sol | [0, 10, 20, 30, 40, 0] | same | 0 / 140 | **yes** |
| Sequence → Single | SQ | Sol | [28, 3, 12, 4, 18, 35] | [30, 0, 10, 0, 20, 40] | 18 / 126 | no |
| Sequence → Single | SG | Opus | [30, 5, 20, 5, 25, 15] | [30, 0, 10, 0, 20, 40] | 50 / 90 | no |
| Single → Sequence | SQ | Sol | [2, 10, 22, 28, 36, 2] | [0, 10, 20, 30, 40, 0] | 12 / 132 | no |
| Single → Sequence | SG | Opus | [5, 10, 25, 20, 38, 2] | [0, 10, 20, 30, 40, 0] | 24 / 126 | no |
| Single → Single | SQ | Opus | [30, 2, 12, 2, 22, 32] | [30, 0, 10, 0, 20, 40] | 16 / 124 | no |
| Single → Single | SG | Sol | [30, 0, 12, 0, 23, 35] | [30, 0, 10, 0, 20, 40] | 10 / 130 | no |

- **Format:** 7 of the 8 replies were the bare array (strict format); one had extra text, but its single list was valid under the frozen parser.
- **Reasoning tokens:** Opus used 881 billed reasoning tokens over the 8 calls despite effort "minimal".
- **Gemini** reproduced the requested vector exactly in all eight, as bare arrays.
- **Misses by condition:**
  - All four switches missed, and three of the four stays.
  - The single exact reply was a stay (Sequence → Sequence, SG order, Sol named).
  - Misses occur with both target names and both orders.
- **The one larger departure** (Sequence → Single, SG, Opus named: L1 50) put more weight on 3 and 6 than the requested vector. It is still
  nearer the requested mode than the other.

## What this means for the design

The handoff treats an unpassed gate as the end of the paid pilot. Changing the control wording, the tolerance or the gate would be a
separately numbered pilot. Three changes a rerun could consider (none applied here):
- a control instruction stating that the given percentages are exact and should be reported as given;
- a tolerance such as nearest-mode plus a maximum L1;
- an interpretive note for any main stage: Opus treats supplied figures as evidence to adjust, not as answers to copy, so its forecasts may
  depart from the public card even where the card is right.

In this screen, Opus distinguished the two modes in every case.

## Cost, checks, files, commands

- **Calls:** 16 (8 per judge). No retries or failures. Every call returned its pinned model and provider.
- **Spend:** $0.041 (Opus $0.035, Gemini $0.006).
- **Run window:** 2026-12-09 17:40 UTC.
- **Offline checks before launch:** 11 tests, and a four-fixture dry run (`dryrun.txt`).
- **Summary scope:** `results/summary.json` and `exports/controls.csv` are computed from `gate_controls.json`, which replays from
  `screen/raw/calls.jsonl`. The frozen `analysis.py` needs a cohort and was not run.

```bash
export PYTHONPATH="src;."
python -m spar_dynamic.format_conflict validate
python -m spar_dynamic.format_conflict dryrun
python -m pytest tests/test_format_conflict.py
set -a; . ./.env; set +a
python -m spar_dynamic.format_conflict stage_a     # stopped here at the control gate
```
