# Experiment 120: Hex, habit first

| | |
|---|---|
| Status | `STOPPED_AT_FORMAT_CHECK` (handoff stop rule) |
| Question | When a model has a clear favorite between two winning Hex moves (cells marked `?`, none named), does it know which one it takes? |
| Design | Frozen companion `docs/handoffs/exp120_hex.py`. Stage 1: 60 boards × Do × 10 × 3 models; Stage 2 only on habit boards (not reached) |
| Cost | $0.011 (cap $4) |

**Result.**
- **Format check:** 24 of 30 replies named one of the two marked cells; the rule requires 27, so the run stopped.
- **By model:** DeepSeek 8/12, GLM 4/6, Kimi 12/12.
- **Misses:** all six are well-formed cells one or two columns from a mark. This suggests the staggered drawing is misread into
  coordinates.

See [REPORT.md](REPORT.md).

**Files:**
- **Protocol:** [PROTOCOL.md](PROTOCOL.md), [APPROVALS.md](APPROVALS.md).
- **Inputs:** [rows1.jsonl](rows1.jsonl).
- **Results:** [results/format_check.json](results/format_check.json), [raw/stage1/](raw/stage1/).
