# Deviations from the frozen v1.0 run plan

1. **Driver crash after C0 (2026-11-29 20:34 UTC), fixed in code only.**
   - **What happened:** on the host, Qwen passed G0 (`5 2 6 3 1 4 6 2 5 3`, matching the archive) and C0 (16/16 rows bit-identical to Experiment 31). Then the cell selector in `gpu.run` raised `KeyError: 'slice7'`, because the legacy cells have no `slice7` field. Mistral had passed G0 and was loading when the run was stopped.
   - **Fix:** the selector now uses `c.get("slice7")`. Nothing else changed: no prompt, prefix, cell, gate, parser or readout.
   - **Test:** a test now runs the whole driver on the tiny engine (`test_driver_runs_every_phase_when_gates_pass`).
   - **Aborted records:** the partial raw files are kept unchanged in `raw_aborted_v1/` (Qwen `g0.jsonl`, `cells_C0.jsonl`, `env.json`; Mistral `g0.jsonl`, `env.json`) with their logs. They are not used in the analysis.
   - **Rerun:** both models were rerun from scratch into `raw/` with the fixed code on the same host.
