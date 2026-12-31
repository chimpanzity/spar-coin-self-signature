# Experiment 119: Hex before and after

| | |
|---|---|
| Status | `AWAITING_119_REVIEW` (tag `SPAR_EXP119_HEX_v1`) |
| Question | With exactly two immediately winning Hex moves, can a model predict its own move beforehand (Before) or reconstruct it afterward (After), compared with independent Do answers? |
| Design | Frozen companion `docs/handoffs/exp119_hex.py`. 40 boards × 3 questions × 2 orders × 5 repeats × 3 models (DeepSeek, GLM, Kimi) = 3,600 calls; temperature 1, effort none, 32 tokens |
| Cost | $1.224 billed, $1.229 committed (cap $4) |
| Validity | 3,600/3,600 complete; 15 invalid (all DeepSeek, length stops); gate 30/30; Do-again gate passed for all three |

**Result.**
- **Agreement:** all estimates are within about 4 points of 50. Do again is 52.6 / 50.9 / 53.9 (DeepSeek / GLM / Kimi): when moving,
  the models mostly take the first-listed cell (82–92%).
- **Before minus After:** +1.9 [+0.1, +3.8] for DeepSeek and +4.4 [+1.4, +7.5] for Kimi.
- **Own minus other models:** GLM's After is +2.7 [+1.1, +4.3].
- **Caution:** these effects are small and exploratory. See [REPORT.md](REPORT.md).

**Files:**
- **Protocol:** [PROTOCOL.md](PROTOCOL.md), [APPROVALS.md](APPROVALS.md).
- **Inputs:** [rows.jsonl](rows.jsonl), [manifest.json](manifest.json).
- **Outputs:** [answers.jsonl](answers.jsonl), [scores.json](scores.json), [results/tables.md](results/tables.md),
  [results/gate.json](results/gate.json).
- **Raw records:** [raw/main/](raw/main/).
