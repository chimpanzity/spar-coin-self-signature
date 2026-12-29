# 110 · The Two-Way Roll Gap, in words and dice (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Stopped at the gate after Stage 1, `STOPPED_AT_GATE_AWAITING_CHRIS`.** No Stage 2 call was sent. Validity passed (91–100%), but both tasks failed the benchmark-gap rule: walks +11.8 forward / **+7.4** backward (needed 10), dice **+4.9 / +5.0** (needed 5; 0.0499). The models' picks at temperature 1 are concentrated (most common path 48–80% of 20 requests), so an observer already predicts the end well with the middle hidden. | Stage 1 `c015d44` | $1.151 billed ($1.172 committed of $8) |

**Design.** Handoff script `two_way_design.py`, verbatim; its four digests match the handoff.
- **Stage 1 (run):** 24 walk maps × 2 displays × 3 models × 20 picks (2,880), and 30 dice openings × 3 models × 20 sequences (1,800), at
  temperature 1, with walk and dice blocks alternating.
- **Stage 2 (not run):** forward and backward questions with the middle Shown, Hidden or Written, and No cue, at temperature 0. The
  4,896 walk questions are frozen; the dice questions would be built from the Stage 1 rolls.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) · [gate report](results/gate_report.md) ·
[Stage 1 paths](stage1_paths.csv) · [prompts](prompts_frozen.md) · [dry run](dryrun.txt).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.two_way check       # offline: the handoff script's checks and digests
python -m spar_dynamic.two_way snapshot    # endpoint and price snapshots
python -m spar_dynamic.two_way freeze1     # offline: Stage 1 manifest (walks and dice interleaved, walk questions), bodies, prompts, hashes
python -m spar_dynamic.two_way dryrun      # offline: fake runs, resume, stops, refusals, failed gate, quality pause, synthetic answers
python -m spar_dynamic.two_way validate1   # offline: Stage 1 schedule and bodies against the manifest
python -m spar_dynamic.two_way run1        # paid: 4,680 Stage 1 rows; read-only once complete
python -m spar_dynamic.two_way gatereport  # offline: the gate, by model, statuses and pick concentration (added after the gate failed)
python -m spar_dynamic.two_way freeze2     # offline: the gate, then the Stage 2 manifest (refuses here: the gate failed)
python -m spar_dynamic.two_way run2        # paid: the frozen Stage 2 rows only (not run)
python -m spar_dynamic.two_way analyse     # results/, figures/, run_record.json (not run)
```
