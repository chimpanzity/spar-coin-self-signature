# Exp116: Word Paths with high reasoning (T1, T0)

The 657 archived Exp108 G keys were each asked in two formats: T1 (place given, thing hidden) and T0 (place and thing given). Each format
was sent fresh with reasoning off and with reasoning high: 2,628 calls. Answers were scored against the archived paths. Status
`AWAITING_116_REVIEW`.

- **Kimi (focal):**
  - ΔT1 +4.4 pp [−0.6, +9.5]; the gap-specific benefit is +0.0.
  - Own-over-peer specificity changed by −4.8 [−18.3, +8.7]: high reasoning raised peer agreement (+13.6) at least as much as own
    agreement (+8.7).
  - None of the three Kimi decision rules is met.
- **GLM:** ΔT1 +12.3 [+2.7, +20.9], gap-specific +15.9 [+6.4, +24.5].
- **Pooled:** ΔT1 +7.2, gap-specific +8.3.
- **Run:** 33/33 checks pass. Cost $3.90 of $60.

[Report](REPORT.md) · [tables](results/tables.md) · [protocol](PROTOCOL.md) · [approvals](APPROVALS.md) · [deviations](DEVIATIONS.md).

Reasoning text returned by the providers is kept in the gitignored `private/` folder and is not published.

**Commands** (with `PYTHONPATH="src;."`), each run as `python -m spar_dynamic.word_paths_reasoning <command>`:
- Offline: `archive`, `freeze`, `dryrun`, `validate`.
- Paid: `smoke`, then `smokereport`, then `main`.
- Results: `analyse`.
