# 107c · Word Paths: can models forecast their own endpoints? (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_107C_REVIEW`.** Endpoint-only self-forecast: Δ(T2) +0.5 pp [−1.3, +2.3], no self-specific signal. Writing the path gives one in forecasting (Δ(W) +10.3 pp) and in direct choice (Δ(G) +14.3 pp) alike; interaction −0.9 pp [−4.5, +3.0]. Checks 33/33; 1/960 invalid | `be4ea45` | $0.308 (107 total $1.230 of $16) |

**Design.** The 80 Stage A Step 5 displays (8 menus × 10 orders) × 3 models × 4 conditions = 960 calls at temperature 0:
- T2: forecast the final type;
- W: forecast the whole path;
- S: choose only the final type;
- G: choose the whole path (the Stage A Step 5 prompt itself).

Every reply's type is scored against the 959 valid archived temperature-1 paths from Stage A and 107b (rotating ternary): agreement
with the responding model's own archive minus its peers'. G also serves as a direct reference for exact endpoint agreement. The Stage A
and 107b folders are unchanged.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [tables](results/tables.md) · [figure](figures/c_own_peer_contrasts.png).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.word_paths_distributional verify-archive  # offline: 960-record reference, digests, benchmarks, raw-record checks
python -m spar_dynamic.word_paths_distributional freeze          # offline: manifest, bodies, prompts, design.csv, input hashes
python -m spar_dynamic.word_paths_distributional dryrun          # offline: fake run, interrupt/resume, stops, refusals, missing request
python -m spar_dynamic.word_paths_distributional validate        # offline: schedule and body digests against the manifest
python -m spar_dynamic.word_paths_distributional run             # paid: the 960 frozen rows only; read-only once complete
python -m spar_dynamic.word_paths_distributional analyse         # results/, figures/, run_record.json
python tests/word_paths_distributional_appendix.py                # the handoff appendix acceptance checks (offline)
```
