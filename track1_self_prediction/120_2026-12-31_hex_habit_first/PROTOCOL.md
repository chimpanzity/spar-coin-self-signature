# Exp120 protocol: Hex, habit first (frozen before any paid call)

- **Handoff:** `docs/handoffs/SPAR_Exp120_Hex_Habit_First_Handoff.md`.
- **Frozen companion:** `docs/handoffs/exp120_hex.py` (sha256 `202b309f…8a59`), saved unchanged. It fixes:
  - the 60 boards (30 base boards plus rotations) and the prompts (no cell is named; the two winning cells are marked `?`);
  - the habit rule (the same cell in at least 8 of 10 Stage 1 replies);
  - the go-on rule (at least 15 habit boards);
  - Stage 2 selection, the parser and the scorer.
- **Script check:** 9/9 (`check_output.txt`).
- **Stage 1 rows:** `rows1.jsonl`, 1,800 rows, sha256 `36b27d24…e4bf2`, matching the handoff.

## Requests

- **Routes and body:** the Exp119 routes and body, provider-pinned, no fallbacks, `require_parameters`:
  - D: DeepSeek V4.1 Flash 1214 via `deepseek`;
  - G: GLM 5.2 via `z-ai/fp8`;
  - K: Kimi K3 via `moonshotai`.
- **Settings:** temperature 1, reasoning effort none, **max_tokens 64**, `usage.include`. One fresh user message per call. No seed, no
  system text, no tools.
- **Prices:** 2026-12-31 (`snapshot_summary.json`), unchanged and within the frozen ceilings.
- **Estimate:** Stage 1 $0.60 (`settings.json`); Stage 2 at most about $0.90.

## Runner

- **Origin:** the Exp119 runner, copied in isolation (`src/spar_dynamic/hex_habit_first/runner.py`). Only the design import and labels
  changed.
- **Cap and dispatch:**
  - A $4 cap covers every ledger of the experiment (`raw/stage1`, `raw/stage2`) plus in-flight worst-case reservations: 1,000 prompt
    tokens and 64 completion tokens at the ceiling prices.
  - At most 8 requests are in flight.
- **Retries:** technical only, at most 5 attempts. A substantive answer is never retried.
- **Hard stops:**
  - the cap;
  - a billing anomaly;
  - route or model drift, or missing provenance;
  - a repeated response ID;
  - any reported reasoning;
  - a non-retryable rejection.

## Order of work

1. **Format check.** The first 30 Stage 1 rows. Stop if fewer than 27 name one of the two marked cells, or if any reply reports
   reasoning. Otherwise keep them and finish Stage 1 (rows 31–1,800).
2. **Unreadable rule.** A model with more than 20% of its Stage 1 replies naming neither marked cell is dropped, and the report says
   so. Its rows are removed from the script's Stage 2 output, and both files are kept.
3. **Build Stage 2.** `python ../../docs/handoffs/exp120_hex.py stage2 answers1.jsonl …` on the Stage 1 answers
   (`answers1.jsonl`: one `{"id", "content"}` per completed call, content unaltered).
   - Stage 2 covers only each continuing model's habit boards: Do, Before and After, 5 fresh replies each.
   - Commit `rows2.jsonl` and the printed hash, then send.
   - If no model goes on, stop and report that as the result.
4. **Score.** `python ../../docs/handoffs/exp120_hex.py score answers1.jsonl answers2.jsonl > scores.json`.

## Reporting (from the handoff)

- **Order of the report:** habit counts first, then the graph (Do again, Before and After per model), then the two checks.
  - **Exception boards:** boards where the favorite is the second `?`. Fewer than 5 base boards means the script gives no score, so the
    check could not be tested.
  - **Own versus others:** the model's answers against its own moves, compared with the other two models' Stage 1 moves.
  - **First `?` share:** how often each model's favorite is the first `?`.
- **Intervals:** 95% intervals over base boards, with a board and its rotation as one unit.
- **Differences:** a difference is real only if its interval excludes zero.
- **Models:** each model stands alone; no pooling.
- **Changes:** no threshold, prompt or board is changed after Stage 1.

## Known deviation

- **Python version:** the run uses Python 3.14.5 (NumPy 2.5.4), not 3.12, as in Exp119. The script check passes 9/9 and both hashes
  match the handoff.
