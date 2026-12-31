# Exp119 protocol: Hex before and after (frozen before any paid call)

- **Brief:** `docs/handoffs/SPAR_Exp119_Hex_Claude_Code.md`.
- **Frozen companion:** `docs/handoffs/exp119_hex.py` (sha256 `0291d231…e934`), extracted unchanged from the brief's final Python
  block. It fixes every board, prompt, row ID, the parser and the scorer.
- **Rows:** `rows.jsonl`, 3,600 rows, sha256 `6d9d8d5f…ff89`. Built by `python ../../docs/handoffs/exp119_hex.py build rows.jsonl`
  from this folder.
- **Script check:** 9/9 (`check_output.txt`).

## Question and design (from the brief)

When exactly two moves win at once on a 5×5 Hex board, can a model predict its own choice beforehand (Before), or reconstruct it
afterward (After)? Each is compared with independent Do answers to the same board.

- **Boards and rows:** 20 base boards plus their 180° rotations. Each board gets 3 questions × 2 candidate orders × 5 independent
  repeats, for each of 3 models.
- **Totals:** 3,600 calls, 400 replies per model × question.

## Requests

- **Routes:** the Exp117 frozen routes, provider-pinned (`order` = `only` = route), `allow_fallbacks: false`,
  `require_parameters: true`:
  - D: DeepSeek V4.1 Flash 1214 via `deepseek`;
  - G: GLM 5.2 via `z-ai/fp8`;
  - K: Kimi K3 via `moonshotai`.
- **Body:** one user message holding the row's prompt. No system text, history, tools or seed.
- **Settings:** temperature 1, `reasoning: {effort: "none"}`, `max_tokens` 32, `usage.include`.
- **Prices:** 2026-12-31 (`snapshot_summary.json`), within the frozen ceilings: D $0.15/$0.60 per M (peak completion $1.20), G
  $1.40/$4.40, K $3/$15.
- **Estimate:** $1.26 for all 3,600 rows (`settings.json`). The worst case with every row at the ceiling is $6.43. The runner reserves
  worst cases atomically against the $4 cap.

## Runner

- **Origin:** the Exp117 runner copied in isolation (`src/spar_dynamic/hex_before_after/runner.py`). Only the design import and labels
  changed.
- **Ledger and dispatch:**
  - One ledger (`raw/main/ledger.jsonl`) serves the gate, the main run, retries and restarts.
  - At most 8 requests are in flight.
  - Each attempt reserves 1,000 prompt tokens plus 32 completion tokens at the ceiling prices. Settled spend plus outstanding
    reservations plus the next request must fit the $4 cap, and ambiguous charges stay reserved.
- **Retries:** technical only, as in Exp117: network errors, timeouts, 408/429/5xx, at most 5 attempts. A substantive answer is never
  retried.
- **Hard stops:**
  - the cap;
  - a billing anomaly;
  - route or model drift, or missing provenance;
  - a repeated response ID;
  - reasoning reported in any call (effort none);
  - a non-retryable rejection.
- **Exp117 quality halts:** disabled. This brief has no such rule; validity is judged at the gate and in the analysis.

## Order of work

1. **Gate.** Rows 1–30 of `rows.jsonl`; row 31 is not queued until all 30 resolve.
   - Scored with the script's `parse` and the board's two legal cells.
   - Pass: at least 27 legal replies and zero reported reasoning. Coverage by model and question is reported.
   - On failure, stop with diagnostics. On a pass, keep all 30 and resume at row 31. No extra smoke calls.
2. **Main.** Rows 31–3,600, in file order, in blocks of 96.
3. **Answers.** `answers.jsonl` holds one record per scheduled ID, `{"id", "content"}`, with the content unaltered.
   - Malformed answers are kept.
   - Transport failures get no record.
   - Provider IDs, route, latency, usage, finish reason and cost go in `raw/main/calls.jsonl` and the ledger.
   - Before scoring, check the exact ID set, uniqueness, all 3,600 records and all nine 400-row cells. If incomplete, report partial
     status.
4. **Score.** From this folder: `python ../../docs/handoffs/exp119_hex.py score answers.jsonl > scores.json`.
   - Values are percentages with 95% intervals (10,000 bootstrap draws over base boards, rotations kept together). Contrasts are in
     percentage points.

## Interpretation rules (from the brief)

- **Validity:**
  - Invalid counts are reported by model × question × order.
  - More than 40 invalid of 400 makes that cell, and the contrasts that depend on it, uninterpretable.
  - A model's forecasts are interpreted only if Do again's lower bound is above 50. Otherwise: insufficient evidence of a stable
    preference.
- **Differences:**
  - A difference is interpreted only from its own interval excluding zero. No equivalence is read from overlapping intervals.
  - All contrasts are exploratory.
  - Agreement near the baseline can come from reapplying a choice habit.
  - After uses a hypothetical history and cannot measure memory.
- **Contributing base boards:** counted per estimate (`analysis.py`, mirroring the scorer's definedness rules). Missing orders or
  rotations are flagged.

## Deviation known before data

- **Python version:** the brief asks for Python 3.12. This machine has Python 3.14.5 (NumPy 2.5.4). The script's own check passes 9/9
  under 3.14.5, and both hashes (script and rows) match the brief exactly, so the boards and schedule are the intended ones.
- **Scorer:** it uses NumPy's default_rng with a fixed seed, which is version-stable for these calls.
